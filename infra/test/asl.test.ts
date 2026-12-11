/**
 * The study-runner template (M4 design §6, §12; AGENTS §7; R5, R6, R7.4, R7.7, R8.1, R8.2, R11.1).
 * The file is parsed after a typed test value replaces every `${...}`. Nothing here calls AWS.
 */
import { placeholders } from '../lib/workflow-template';
import { asl, raw, TEST_VALUES } from './workflow-helpers';

const top: Record<string, any> = asl.States;
const child: Record<string, any> = top.RunVariants.ItemProcessor.States;
const partitions: Record<string, any> = top.RegisterPartitions.ItemProcessor.States;

/** Every state, with the path of state maps it sits in. */
function allStates(states: Record<string, any> = top, where = 'top'): Array<[string, string, any]> {
  const out: Array<[string, string, any]> = [];
  for (const [name, s] of Object.entries(states)) {
    out.push([where, name, s]);
    if (s.ItemProcessor) out.push(...allStates(s.ItemProcessor.States, `${where}/${name}`));
  }
  return out;
}

describe('the study-runner template', () => {
  test('every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata', () => {
    expect(placeholders(raw)).toEqual(Object.keys(TEST_VALUES).sort());
    expect(asl.QueryLanguage).toBe('JSONata');
    expect(raw).toContain('"QueryLanguage": "JSONata"');
  });

  test('AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency', () => {
    for (const [where, name, s] of allStates()) {
      if (s.Type === 'Task') {
        expect([where, name, typeof s.TimeoutSeconds]).toEqual([where, name, 'number']);
        expect(s.Retry?.length).toBeGreaterThan(0);
        for (const r of s.Retry) expect([name, r.JitterStrategy]).toEqual([name, 'FULL']);
      }
      if (s.Type === 'Map') expect([name, typeof s.MaxConcurrency]).toEqual([name, 'number']);
    }
  });

  test('the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1)', () => {
    const map = top.RunVariants;
    expect(map.ItemProcessor.ProcessorConfig).toEqual({ Mode: 'DISTRIBUTED', ExecutionType: 'STANDARD' });
    expect(map.ToleratedFailurePercentage).toBe(5);
    expect(map.ResultWriter.Resource).toBe('arn:aws:states:::s3:putObject');
    expect(map.ResultWriter.Arguments.Prefix).toContain("'/map-results'"); // Step Functions adds /<uuid>/
    expect(map.ItemReader.ReaderConfig.InputType).toBe('JSONL');
    expect(map.Retry).toBeUndefined();
  });

  test('only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only)', () => {
    const withCatch = allStates().filter(([, , s]) => s.Catch).map(([w, n]) => `${w}/${n}`);
    expect(withCatch.sort()).toEqual(['top/RegisterPartitions/CreatePartition', 'top/RunVariants/RunOnSpot']);
    expect(child.RunOnSpot.Catch).toEqual([expect.objectContaining({ ErrorEquals: ['States.ALL'], Next: 'AfterSpotFailure' })]);
    expect(partitions.CreatePartition.Catch).toEqual([{ ErrorEquals: ['Glue.AlreadyExistsException'], Next: 'PartitionExists' }]);
    expect(partitions.PartitionExists.Type).toBe('Pass');
    // R7.4: no top-level Catch at all, so none can reach a Fail
    for (const s of Object.values(top)) expect((s as any).Catch).toBeUndefined();
  });

  test('Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7)', () => {
    const mode = top.Mode;
    expect(top[asl.StartAt]).toBe(mode);
    const targets = mode.Choices.map((c: any) => c.Next);
    expect(targets).toEqual([...Array(7).fill('BadInput'), 'Audit', 'RunVariants']);
    expect(mode.Default).toBe('Expand');
    expect(top.BadInput).toEqual(expect.objectContaining({ Type: 'Fail', Error: 'InvalidExecutionInput' }));
    expect(mode.Choices[0].Condition).toContain("$type($states.input.study_id) = 'string'");
    expect(mode.Choices[2].Condition).toContain('/^-a([2-9]|[1-9][0-9]+)$/');
  });

  test('no top-level state after Mode reads $states.input.study_id', () => {
    for (const [name, s] of Object.entries(top)) {
      if (name === 'Mode') continue;
      const own = { ...(s as object), ItemProcessor: undefined }; // a Map's children read their own item
      expect([name, JSON.stringify(own).includes('$states.input.study_id')]).toEqual([name, false]);
    }
  });

  test('Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions', () => {
    expect(top['Refused?'].Choices).toEqual([{ Condition: '{% $audit.refused %}', Next: 'AnnounceRefused' }]);
    expect(top['Refused?'].Default).toBe('RegisterPartitions');
    expect(top.AnnounceRefused.Next).toBe('StudyRefused');
    expect(top.StudyRefused.Type).toBe('Fail');
  });

  test('both Announce states write the counts the alert rules read (R6.6)', () => {
    for (const name of ['Announce', 'AnnounceRefused']) {
      const entry = top[name].Arguments.Entries[0];
      expect(entry.DetailType).toBe('study.completed');
      expect(entry.Source).toBe('sumo-sim.test');
      for (const key of ['study_id', 'execution', 'status', 'valid_runs', 'invalid_runs', 'failed_runs', 'late_runs'])
        expect([name, entry.Detail.includes(`'${key}':`)]).toEqual([name, true]);
    }
  });

  test('KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8)', () => {
    const args = top.KpiQuery.Arguments;
    expect(args.ExecutionParameters).toContain('[$map([1..6], function($i)');
    expect(args.ExecutionParameters).toContain('$states.context.Execution.Input.study_id');
    expect(args.QueryExecutionContext).toEqual({ Catalog: 'AwsDataCatalog', Database: 'sumo_sim' });
    expect(top.KpiQuery.Assign.queryExecutionId).toBe('{% $states.result.QueryExecution.QueryExecutionId %}');
  });

  test('both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed', () => {
    for (const name of ['RunOnSpot', 'RunOnDemand']) {
      const s = child[name];
      expect(s.Arguments.PropagateTags).toBe('TASK_DEFINITION');
      expect(s.Arguments.Overrides.ContainerOverrides).toEqual([
        {
          Name: 'sim',
          Command: ['simkit', 'run', '--store', 's3://test-bucket', '--study-id', '{% $states.input.study_id %}',
            '--variant-id', '{% $states.input.variant_id %}'],
        },
      ]);
      expect(s.TimeoutSeconds).toBe(7200);
      for (const r of s.Retry) expect(r.ErrorEquals).not.toContain('States.TaskFailed');
    }
    expect(child.RunOnSpot.Arguments.CapacityProviderStrategy).toEqual([{ CapacityProvider: 'FARGATE_SPOT', Weight: 1 }]);
    expect(child.RunOnDemand.Arguments.CapacityProviderStrategy).toEqual([{ CapacityProvider: 'FARGATE', Weight: 1 }]);
    expect(child.RunOnDemand.Catch).toBeUndefined();
  });

  test('both RunTask states retry the RunTask call errors, ECS throttling included (R8.2; design §6)', () => {
    // ECS documents its throttling error code, ThrottlingException; the name Step Functions gives it is not
    // documented, so the documented code is kept beside the other undocumented candidates (docs/50, M4).
    for (const name of ['RunOnSpot', 'RunOnDemand']) {
      expect(child[name].Retry).toHaveLength(1);
      expect(child[name].Retry[0].ErrorEquals).toEqual(
        ['AmazonECS.Unknown', 'ECS.AmazonECSException', 'ECS.ServerException', 'ECS.ThrottlingException']);
    }
  });

  test('the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12)', () => {
    const after = child.AfterSpotFailure;
    expect(after.Choices).toHaveLength(1);
    expect(after.Choices[0].Next).toBe('WaitBeforeSpot');
    expect(after.Choices[0].Condition).toContain('$states.input.spot_interrupted = true');
    expect(after.Choices[0].Condition).toContain('$states.input.spot_attempt');
    expect(after.Choices[0].Condition).toContain('< 2');
    expect(after.Default).toBe('RunOnDemand');
    expect(child.WaitBeforeSpot.Next).toBe('RunOnSpot');
    const intoSpot = Object.entries(child).filter(([, s]: [string, any]) =>
      s.Next === 'RunOnSpot' || s.Choices?.some((c: any) => c.Next === 'RunOnSpot'));
    expect(intoSpot.map(([n]) => n).sort()).toEqual(['SpotOrOnDemand', 'WaitBeforeSpot']);
  });

  test('the child holds no variable, so a redrive has nothing to restore beyond state data', () => {
    for (const s of Object.values(child)) expect((s as any).Assign).toBeUndefined();
  });

  test('the file holds no account id, Region or account-bearing ARN', () => {
    expect(raw).not.toMatch(/\b\d{12}\b/);
    expect(raw).not.toMatch(/\b[a-z]{2}-(?:central|north|south|east|west|northeast|southeast|northwest|southwest)-\d\b/);
    for (const arn of raw.match(/arn:aws[a-z-]*:[^"\s]*/g) ?? []) expect(arn).toMatch(/^arn:aws:states:::/);
  });
});
