/**
 * The template's own JSONata, evaluated locally with the `jsonata` package pinned at 2.0.6, the version Step
 * Functions implements (M4 design §6, §12, §14). The strings are read from the substituted template, so the
 * JSON escaping is tested too. This proves the expressions' logic and escaping, not the service.
 */
import jsonata from 'jsonata';
import { readTemplate, substitute } from '../lib/workflow-template';
import { asl, TEST_VALUES } from './workflow-helpers';

const top: Record<string, any> = asl.States;
const child: Record<string, any> = top.RunVariants.ItemProcessor.States;
const partitions: Record<string, any> = top.RegisterPartitions.ItemProcessor.States;

const strip = (s: string): string => {
  const m = /^\{%([\s\S]*)%\}$/.exec(s);
  if (!m) throw new Error(`not a JSONata string: ${s}`);
  return m[1].trim();
};
const evaluate = (s: string, bindings: Record<string, unknown>): Promise<any> => jsonata(strip(s)).evaluate({}, bindings);

const ids = { study_id: 'golden-m4', variant_id: '266e04d88cf1' };
const stopped = (stopCodeKey: string, code: string) =>
  JSON.stringify({ Attachments: [], [stopCodeKey]: code, StoppedReason: 'x', Containers: [{ Name: 'sim', ExitCode: 0 }] });

describe('the Spot path (P12)', () => {
  const catchOut = (errorOutput: object, input: object = ids) =>
    evaluate(child.RunOnSpot.Catch[0].Output, { states: { input, errorOutput } });
  const after = (input: object) => evaluate(child.AfterSpotFailure.Choices[0].Condition, { states: { input } });
  const waitSeconds = (input: object) => evaluate(child.WaitBeforeSpot.Seconds, { states: { input } });
  const waitOutput = (input: object) => evaluate(child.WaitBeforeSpot.Output, { states: { input } });

  test.each([
    ['StopCode SpotInterruption', { Error: 'States.TaskFailed', Cause: stopped('StopCode', 'SpotInterruption') }, true],
    ['stopCode SpotInterruption', { Error: 'States.TaskFailed', Cause: stopped('stopCode', 'SpotInterruption') }, true],
    ['EssentialContainerExited (exit 7)', { Error: 'States.TaskFailed', Cause: stopped('StopCode', 'EssentialContainerExited') }, false],
    ['States.Timeout', { Error: 'States.Timeout', Cause: 'Task timed out' }, false],
    ['AmazonECS.Unknown with no Cause', { Error: 'AmazonECS.Unknown' }, false],
    ['a Cause that is not JSON', { Error: 'States.TaskFailed', Cause: 'something went wrong' }, false],
  ])('Catch output: %s', async (_case, errorOutput, interrupted) => {
    expect(await catchOut(errorOutput)).toEqual({ ...ids, spot_interrupted: interrupted });
  });

  test('the Catch keeps spot_attempt from the input', async () => {
    const out = await catchOut({ Error: 'States.TaskFailed', Cause: stopped('StopCode', 'SpotInterruption') }, { ...ids, spot_attempt: 1 });
    expect(out).toEqual({ ...ids, spot_attempt: 1, spot_interrupted: true });
  });

  test('AfterSpotFailure sends work back to Spot until SpotRetries (2)', async () => {
    expect(await after({ ...ids, spot_interrupted: true })).toBe(true);
    expect(await after({ ...ids, spot_interrupted: true, spot_attempt: 1 })).toBe(true);
    expect(await after({ ...ids, spot_interrupted: true, spot_attempt: 2 })).toBe(false);
    expect(await after({ ...ids, spot_interrupted: false })).toBe(false);
  });

  test.each([[{}, 30], [{ spot_attempt: 1 }, 60]])('WaitBeforeSpot gives whole seconds in [1, %#]', async (extra, hi) => {
    let min = Infinity;
    let max = -Infinity;
    for (let i = 0; i < 2000; i++) {
      const v = await waitSeconds({ ...ids, ...extra });
      expect(Number.isInteger(v)).toBe(true);
      min = Math.min(min, v);
      max = Math.max(max, v);
    }
    expect(min).toBeGreaterThanOrEqual(1);
    expect(max).toBeLessThanOrEqual(hi);
  });

  test('WaitBeforeSpot raises spot_attempt by one', async () => {
    expect(await waitOutput({ ...ids, spot_interrupted: true })).toEqual({ ...ids, spot_interrupted: true, spot_attempt: 1 });
    expect(await waitOutput({ ...ids, spot_attempt: 1 })).toEqual({ ...ids, spot_attempt: 2 });
  });

  test('under repeated interruptions a child goes Spot, Spot, then on-demand', async () => {
    let input: object = ids;
    const route: string[] = [];
    for (let k = 0; k < 4; k++) {
      input = await catchOut({ Error: 'States.TaskFailed', Cause: stopped('StopCode', 'SpotInterruption') }, input);
      if (await after(input)) {
        input = await waitOutput(input);
        route.push('Spot');
      } else {
        route.push('OnDemand');
        break;
      }
    }
    expect(route).toEqual(['Spot', 'Spot', 'OnDemand']);
  });

  test('the first child state follows SpotEnabled', async () => {
    expect(await evaluate(child.SpotOrOnDemand.Choices[0].Condition, {})).toBe(true);
    const off = JSON.parse(substitute(readTemplate(), { ...TEST_VALUES, SpotEnabled: 'false' }));
    expect(await evaluate(off.States.RunVariants.ItemProcessor.States.SpotOrOnDemand.Choices[0].Condition, {})).toBe(false);
  });
});

describe('Mode (D8, R1.3, R7.7)', () => {
  const route = async (input: Record<string, unknown>, name: string): Promise<string> => {
    const bindings = { states: { input, context: { Execution: { Name: name, Input: input } } } };
    const choices = top.Mode.Choices;
    for (let i = 0; i < choices.length; i++) {
      const v = await evaluate(choices[i].Condition, bindings);
      if (typeof v !== 'boolean') throw new Error(`rule ${i + 1} returned ${JSON.stringify(v)}`);
      if (v) return choices[i].Next === 'BadInput' ? `BadInput (${i + 1})` : choices[i].Next;
    }
    return top.Mode.Default;
  };
  const id = 'golden-m4';
  const vk = (n: number) => `studies/golden-m4/variants-a${n}.jsonl`;

  test.each([
    ['start', { study_id: id }, id, 'Expand'],
    ['rerun -a2', { study_id: id, variants_key: vk(2) }, `${id}-a2`, 'RunVariants'],
    ['rerun -a12', { study_id: id, variants_key: vk(12) }, `${id}-a12`, 'RunVariants'],
    ['publish -a3', { study_id: id, publish_only: true }, `${id}-a3`, 'Audit'],
    ['publish -a10', { study_id: id, publish_only: true }, `${id}-a10`, 'Audit'],
    ['id ending in -a with no digits', { study_id: 'study-a' }, 'study-a', 'Expand'],
    ['64-character id', { study_id: 'a'.repeat(64) }, 'a'.repeat(64), 'Expand'],
    ['missing id', { variants_key: 'k' }, 'x', 'BadInput (1)'],
    ['null id', { study_id: null }, 'x', 'BadInput (1)'],
    ['numeric id', { study_id: 42 }, '42', 'BadInput (1)'],
    ['id ending in -a2', { study_id: `${id}-a2` }, `${id}-a2`, 'BadInput (2)'],
    ['id with a quote', { study_id: "x' OR '1'='1" }, 'x', 'BadInput (2)'],
    ['upper-case id', { study_id: 'Golden' }, 'Golden', 'BadInput (2)'],
    ['65-character id', { study_id: 'a'.repeat(65) }, 'a'.repeat(65), 'BadInput (2)'],
    ['another name', { study_id: id }, 'my-test', 'BadInput (3)'],
    ['name <id>-a', { study_id: id }, `${id}-a`, 'BadInput (3)'],
    ['name <id>-a2x', { study_id: id }, `${id}-a2x`, 'BadInput (3)'],
    ['name of a longer id', { study_id: 'golden' }, 'golden-m4', 'BadInput (3)'],
    ['name shorter than the id', { study_id: id }, 'golden', 'BadInput (3)'],
    ['name <id>-a0', { study_id: id, publish_only: true }, `${id}-a0`, 'BadInput (3)'],
    ['name <id>-a1', { study_id: id, publish_only: true }, `${id}-a1`, 'BadInput (3)'],
    ['name <id>-a01', { study_id: id, variants_key: 'studies/golden-m4/variants-a01.jsonl' }, `${id}-a01`, 'BadInput (3)'],
    ['publish_only "true"', { study_id: id, publish_only: 'true' }, `${id}-a2`, 'BadInput (4)'],
    ['publish_only false', { study_id: id, publish_only: false }, `${id}-a2`, 'BadInput (4)'],
    ['publish_only with variants_key', { study_id: id, publish_only: true, variants_key: vk(2) }, `${id}-a2`, 'BadInput (4)'],
    ['bare name with variants_key', { study_id: id, variants_key: vk(2) }, id, 'BadInput (5)'],
    ['bare name with publish_only', { study_id: id, publish_only: true }, id, 'BadInput (5)'],
    ['-a7 with a start input', { study_id: id }, `${id}-a7`, 'BadInput (6)'],
    ['-a2 with the -a3 list', { study_id: id, variants_key: vk(3) }, `${id}-a2`, 'BadInput (7)'],
    ['-a2 with the full list', { study_id: id, variants_key: 'studies/golden-m4/variants.jsonl' }, `${id}-a2`, 'BadInput (7)'],
    ["-a2 with another study's list", { study_id: id, variants_key: 'studies/other/variants-a2.jsonl' }, `${id}-a2`, 'BadInput (7)'],
    ['-a2 with a null variants_key', { study_id: id, variants_key: null }, `${id}-a2`, 'BadInput (7)'],
    ['-a2 with a numeric variants_key', { study_id: id, variants_key: 2 }, `${id}-a2`, 'BadInput (7)'],
  ])('%s', async (_case, input, name, expected) => {
    expect(await route(input as Record<string, unknown>, name)).toBe(expected);
  });
});

describe('KpiQuery, the partitions and the events', () => {
  const ctx = { Execution: { Name: 'golden-m4', Input: { study_id: 'golden-m4' } } };

  test('ExecutionParameters are N quoted copies of the study id, taken from the execution context', async () => {
    const params = await evaluate(top.KpiQuery.Arguments.ExecutionParameters, { states: { context: ctx, input: [{}] } });
    expect(params).toEqual(Array(6).fill("'golden-m4'"));
    const one = JSON.parse(substitute(readTemplate(), { ...TEST_VALUES, KpiParameterCount: '1' }));
    expect(await evaluate(one.States.KpiQuery.Arguments.ExecutionParameters, { states: { context: ctx } })).toEqual(["'golden-m4'"]);
  });

  test('the map reads the execution study id and writes its results under studies/<id>/map-results', async () => {
    const mapCtx = { ...ctx, Map: { Item: { Value: { variant_id: 'abc' } } } };
    expect(await evaluate(top.RunVariants.ItemSelector.study_id, { states: { context: mapCtx } })).toBe('golden-m4');
    expect(await evaluate(top.RunVariants.ItemSelector.variant_id, { states: { context: mapCtx } })).toBe('abc');
    expect(await evaluate(top.RunVariants.ResultWriter.Arguments.Prefix, { states: { context: ctx } }))
      .toBe('studies/golden-m4/map-results');
  });

  test("a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4)", async () => {
    const table = { Name: 'tripinfo', StorageDescriptor: { Location: 's3://b/results/tripinfo/', InputFormat: 'x', Columns: [{ Name: 'a' }] } };
    const sd = await evaluate(partitions.CreatePartition.Arguments.PartitionInputList[0].StorageDescriptor,
      { states: { input: table, context: ctx } });
    expect(sd).toEqual({ ...table.StorageDescriptor, Location: 's3://b/results/tripinfo/study_id=golden-m4/' });
  });

  test.each([
    ['no Errors', {}, false],
    ['empty Errors', { Errors: [] }, false],
    ['AlreadyExists only', { Errors: [{ ErrorDetail: { ErrorCode: 'AlreadyExistsException' } }] }, false],
    ['another code', { Errors: [{ ErrorDetail: { ErrorCode: 'InvalidInputException' } }] }, true],
    ['both', { Errors: [{ ErrorDetail: { ErrorCode: 'AlreadyExistsException' } }, { ErrorDetail: { ErrorCode: 'X' } }] }, true],
  ])('PartitionErrors?: %s', async (_case, input, fails) => {
    expect(await evaluate(partitions['PartitionErrors?'].Choices[0].Condition, { states: { input } })).toBe(fails);
  });

  test('Announce turns $summary into the event detail with numeric counts and the right status', async () => {
    const detail = (summary: object) => evaluate(top.Announce.Arguments.Entries[0].Detail, { states: { context: ctx }, summary });
    expect(await detail({ valid: 3, invalid: 1, failed: 0, late: 2 })).toEqual({
      study_id: 'golden-m4', execution: 'golden-m4', status: 'completed',
      valid_runs: 3, invalid_runs: 1, failed_runs: 0, late_runs: 2,
    });
    expect((await detail({ valid: 0, invalid: 0, failed: 4, late: 0 })).status).toBe('completed_with_failures');
  });

  test('AnnounceRefused turns $audit into the same detail with status refused and no late runs', async () => {
    const detail = await evaluate(top.AnnounceRefused.Arguments.Entries[0].Detail,
      { states: { context: ctx }, audit: { valid: 2, invalid: 0, failed: 1, refused: true } });
    expect(detail).toEqual({ study_id: 'golden-m4', execution: 'golden-m4', status: 'refused',
      valid_runs: 2, invalid_runs: 0, failed_runs: 1, late_runs: 0 });
  });
});
