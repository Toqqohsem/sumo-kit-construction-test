/**
 * The workflow stack (M4 design §8, §12; R5.2, R8.3–R8.6, R9, R11.3). Synthesized offline with the fixture
 * config; nothing here calls AWS.
 */
import * as path from 'node:path';
import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { StageConfig } from '../lib/config';
import { ComputeStack } from '../lib/compute-stack';
import { DataStack } from '../lib/data-stack';
import { checkTemplate, render } from '../lib/guardrails';
import { applyTags } from '../lib/naming';
import { NetworkStack } from '../lib/network-stack';
import { projectStackProps } from '../lib/project-stack';
import { kpiParameterCount, placeholders, readKpiSql, readTemplate } from '../lib/workflow-template';
import { WorkflowStack } from '../lib/workflow-stack';
import { FIXTURES, fixtureConfig } from './helpers';

const FIXTURE_SIM = path.join(FIXTURES, 'sim');

function synth(config: StageConfig = fixtureConfig()) {
  const app = new App();
  const network = new NetworkStack(app, 'Network', projectStackProps(config, 'network', 'network'));
  const data = new DataStack(app, 'Data', projectStackProps(config, 'data', 'data'));
  const compute = new ComputeStack(app, 'Compute', { ...projectStackProps(config, 'compute', 'compute'), network, data, simDirectory: FIXTURE_SIM });
  const stack = new WorkflowStack(app, 'Workflow', { ...projectStackProps(config, 'workflow', 'workflow'), network, data, compute });
  applyTags(app, config);
  return { stack, t: Template.fromStack(stack) };
}

const { stack, t } = synth();
const json = t.toJSON();
const resources: Record<string, any> = json.Resources;
const ofType = (type: string) => Object.values<any>(resources).filter((r) => r.Type === type);
const stateMachine = ofType('AWS::StepFunctions::StateMachine')[0].Properties;
const substitutions: Record<string, any> = stateMachine.DefinitionSubstitutions;
const role = (name: string) => ofType('AWS::IAM::Role').find((r) => r.Properties.RoleName === name).Properties;
const statements = (name: string) => role(name).Policies[0].PolicyDocument.Statement as any[];
const sids = (name: string) => statements(name).map((s) => s.Sid);
const bySid = (name: string, sid: string) => statements(name).find((s) => s.Sid === sid);
const ruleNamed = (name: string) => ofType('AWS::Events::Rule').find((r) => r.Properties.Name === name).Properties;

describe('the workflow stack', () => {
  test('DefinitionSubstitutions supply exactly the template placeholders', () => {
    expect(Object.keys(substitutions).sort()).toEqual(placeholders(readTemplate()));
  });

  test('child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql', () => {
    expect(substitutions.ChildTimeoutSeconds).toBe('7200');
    expect(substitutions.SpotRetries).toBe('2');
    expect(substitutions.SpotEnabled).toBe('true');
    expect(substitutions.ToleratedFailurePercentage).toBe('5');
    expect(substitutions.KpiParameterCount).toBe(String(kpiParameterCount(readKpiSql())));
    expect(substitutions.KpiParameterCount).toBe('6');
    expect(JSON.parse(substitutions.KpiQuery)).toBe(readKpiSql());
    expect(substitutions.EventSource).toBe('sumo-sim.test');
    expect(JSON.parse(substitutions.Tables)).toEqual(['conflicts', 'edgedata', 'gate_queue', 'stats', 'tripinfo', 'runs']);
    expect(substitutions.GlueDatabase).toBe('sumo_sim');
  });

  test('the values design §6 takes from config follow config, away from their defaults', () => {
    const tpl = Template.fromStack(synth(fixtureConfig((r) => {
      r.fargateSpot = false;
      r.workflow = { ...r.workflow, childTimeoutSeconds: 3600, spotRetries: 4, toleratedFailurePercentage: 12.5 };
    })).stack).toJSON();
    const subs = Object.values<any>(tpl.Resources).find((r) => r.Type === 'AWS::StepFunctions::StateMachine').Properties.DefinitionSubstitutions;
    expect([subs.ChildTimeoutSeconds, subs.SpotRetries, subs.ToleratedFailurePercentage, subs.SpotEnabled]).toEqual(['3600', '4', '12.5', 'false']);
  });

  test('MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped', () => {
    const mc = (change: (r: any) => void) =>
      Template.fromStack(synth(fixtureConfig(change)).stack).toJSON();
    const value = (tpl: any) =>
      Object.values<any>(tpl.Resources).find((r) => r.Type === 'AWS::StepFunctions::StateMachine').Properties.DefinitionSubstitutions.MaxConcurrency;
    expect(substitutions.MaxConcurrency).toBe('200');
    expect(value(mc((r) => { r.quotas = { fargateSpotVcpu: 300, fargateOnDemandVcpu: 100 }; }))).toBe('100');
    expect(value(mc((r) => { r.fargateSpot = false; r.quotas = { fargateSpotVcpu: 50, fargateOnDemandVcpu: 100 }; r.tasks.session = { cpu: 2048, memoryMiB: 4096 }; }))).toBe('50');
    expect(value(mc((r) => { r.workflow.maxConcurrency = 12; }))).toBe('12');
  });

  test('names start with the project prefix (R8.6)', () => {
    expect(stateMachine.StateMachineName).toBe('sumo-sim-test-study-runner');
    expect(ofType('AWS::Lambda::Function').map((f) => f.Properties.FunctionName).sort()).toEqual(['sumo-sim-test-expand', 'sumo-sim-test-summary']);
    expect(ofType('AWS::SNS::Topic')[0].Properties.TopicName).toBe('sumo-sim-test-alerts');
    expect(ofType('AWS::Events::Rule').map((r) => r.Properties.Name).sort()).toEqual([
      'sumo-sim-test-late-runs', 'sumo-sim-test-study-failed', 'sumo-sim-test-zero-valid',
    ]);
    expect(ofType('AWS::IAM::Role').map((r) => r.Properties.RoleName).sort()).toEqual([
      'sumo-sim-test-expand', 'sumo-sim-test-study-runner', 'sumo-sim-test-summary',
    ]);
  });

  test('log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21)', () => {
    expect(ofType('AWS::Logs::LogGroup').map((g) => [g.Properties.LogGroupName, g.Properties.RetentionInDays]).sort()).toEqual([
      ['/aws/vendedlogs/states/sumo-sim-test-study-runner', 14],
      ['/sumo-sim/test/lambda/expand', 14],
      ['/sumo-sim/test/lambda/summary', 14],
    ]);
    expect(stateMachine.LoggingConfiguration.Level).toBe('ERROR');
    expect(stateMachine.LoggingConfiguration.IncludeExecutionData).toBe(false);
    expect(stateMachine.StateMachineType).toBe('STANDARD');
    for (const f of ofType('AWS::Lambda::Function')) {
      expect(f.Properties.LoggingConfig.LogGroup).toBeDefined();
      expect(f.Properties.MemorySize).toBe(1024);
      expect(f.Properties.Timeout).toBe(900);
      expect(f.Properties.PackageType).toBe('Image');
      expect(f.Properties.Architectures).toEqual(['x86_64']);
    }
  });

  test('the state machine role holds exactly the statements of design §8 (R8.4, P13)', () => {
    expect(sids('sumo-sim-test-study-runner')).toEqual([
      'RunSessionTask', 'TrackTasks', 'TagTasks', 'PassTaskRoles', 'SyncRules', 'StartChildExecutions', 'ChildExecutions',
      'InvokeLambdas', 'ReadVariants', 'WriteMapResults', 'AthenaQuery', 'AthenaReadTables', 'AthenaListPrefixes',
      'AthenaBucket', 'AthenaResults', 'Catalog', 'PutEvents', 'LogDelivery',
    ]);
    const rm = 'sumo-sim-test-study-runner';
    expect(bySid(rm, 'RunSessionTask').Action).toBe('ecs:RunTask');
    expect(JSON.stringify(bySid(rm, 'RunSessionTask').Resource)).toContain('task-definition/sumo-sim-test-session:*');
    expect(bySid(rm, 'RunSessionTask').Condition.ArnEquals['ecs:cluster']).toBeDefined();
    expect(bySid(rm, 'TagTasks').Condition).toEqual({ StringEquals: { 'ecs:CreateAction': 'RunTask' } });
    expect(bySid(rm, 'PassTaskRoles').Condition).toEqual({ StringEquals: { 'iam:PassedToService': 'ecs-tasks.amazonaws.com' } });
    const child = JSON.stringify(bySid(rm, 'ChildExecutions').Resource);
    expect(child).toContain('execution:sumo-sim-test-study-runner:*');
    expect(child).toContain('execution:sumo-sim-test-study-runner/*');
    expect(bySid(rm, 'AthenaQuery').Action).toEqual([
      'athena:StartQueryExecution', 'athena:GetQueryExecution', 'athena:GetQueryResults', 'athena:StopQueryExecution',
    ]);
    expect(bySid(rm, 'AthenaListPrefixes').Condition).toEqual({ StringLike: { 's3:prefix': ['results/*', 'runs/*', 'athena-results/*'] } });
    expect(bySid(rm, 'Catalog').Action).not.toContain('glue:CreateTable');
    expect(bySid(rm, 'LogDelivery').Resource).toBe('*');
    // no statement anywhere grants a write outside the prefixes design §8 names
    const writes = statements(rm).filter((s) => [].concat(s.Action).some((a: string) => /^s3:(Put|Delete)/.test(a)));
    expect(writes.map((s) => s.Sid).sort()).toEqual(['AthenaResults', 'WriteMapResults']);
    expect(role(rm).AssumeRolePolicyDocument.Statement[0].Principal.Service).toBe('states.amazonaws.com');
    expect(role(rm).ManagedPolicyArns).toBeUndefined();
  });

  /** Every statement's actions, resources (rendered to text) and conditions, against design §8. */
  const rendered = (name: string) =>
    Object.fromEntries(statements(name).map((st) => [st.Sid, {
      actions: [].concat(st.Action),
      resources: [].concat(st.Resource).map((r: any) => render(r)),
      conditionKeys: st.Condition ? Object.entries<any>(st.Condition).flatMap(([op, kv]) => Object.keys(kv).map((k) => `${op} ${k}`)) : [],
    }]));
  const expectStatements = (name: string, table: Record<string, [string[], RegExp[], string[]?]>) => {
    const got = rendered(name);
    expect(Object.keys(got)).toEqual(Object.keys(table));
    for (const [sid, [actions, resources, conditionKeys = []]] of Object.entries(table)) {
      expect([sid, got[sid].actions]).toEqual([sid, actions]);
      expect([sid, got[sid].conditionKeys]).toEqual([sid, conditionKeys]);
      expect([sid, got[sid].resources.length]).toEqual([sid, resources.length]);
      resources.forEach((re, i) => expect([sid, got[sid].resources[i]]).toEqual([sid, expect.stringMatching(re)]));
    }
  };
  const BUCKET = String.raw`\$\{Import:[^}]*Bucket[^}]*\}`;
  const obj = (key: string) => new RegExp(`^${BUCKET}/${key.replace(/[.*]/g, (c) => (c === '*' ? '\\*' : '\\.'))}$`);

  test('every state machine role statement has exactly the actions and resources of design §8', () => {
    expectStatements('sumo-sim-test-study-runner', {
      RunSessionTask: [['ecs:RunTask'], [/:ecs:.*:task-definition\/sumo-sim-test-session:\*$/], ['ArnEquals ecs:cluster']],
      TrackTasks: [['ecs:DescribeTasks', 'ecs:StopTask'], [/:ecs:.*:task\/.*Cluster.*\/\*$/]],
      TagTasks: [['ecs:TagResource'], [/:ecs:.*:task\/.*Cluster.*\/\*$/], ['StringEquals ecs:CreateAction']],
      PassTaskRoles: [['iam:PassRole'], [/TaskRole/, /ExecutionRole/], ['StringEquals iam:PassedToService']],
      SyncRules: [['events:PutTargets', 'events:PutRule', 'events:DescribeRule'],
        [/:events:.*:rule\/StepFunctionsGetEventsForECSTaskRule$/, /:events:.*:rule\/StepFunctionsGetEventsForStepFunctionsExecutionRule$/]],
      StartChildExecutions: [['states:StartExecution'], [/:states:.*:stateMachine:sumo-sim-test-study-runner$/]],
      ChildExecutions: [['states:DescribeExecution', 'states:StopExecution', 'states:RedriveExecution'],
        [/:states:.*:execution:sumo-sim-test-study-runner:\*$/, /:states:.*:execution:sumo-sim-test-study-runner\/\*$/]],
      InvokeLambdas: [['lambda:InvokeFunction'], [/ExpandFunction.*\.Arn/, /SummaryFunction.*\.Arn/]],
      ReadVariants: [['s3:GetObject'], [obj('studies/*/variants*.jsonl')]],
      WriteMapResults: [['s3:PutObject', 's3:GetObject', 's3:AbortMultipartUpload', 's3:ListMultipartUploadParts'], [obj('studies/*/map-results/*')]],
      AthenaQuery: [['athena:StartQueryExecution', 'athena:GetQueryExecution', 'athena:GetQueryResults', 'athena:StopQueryExecution'],
        [/:athena:.*:workgroup\/sumo-sim-test$/]],
      AthenaReadTables: [['s3:GetObject'], [obj('results/*'), obj('runs/*')]],
      AthenaListPrefixes: [['s3:ListBucket'], [new RegExp(`^${BUCKET}$`)], ['StringLike s3:prefix']],
      AthenaBucket: [['s3:ListBucketMultipartUploads', 's3:GetBucketLocation'], [new RegExp(`^${BUCKET}$`)]],
      AthenaResults: [['s3:PutObject', 's3:GetObject', 's3:AbortMultipartUpload', 's3:ListMultipartUploadParts'], [obj('athena-results/*')]],
      Catalog: [['glue:GetDatabase', 'glue:GetTable', 'glue:GetPartition', 'glue:GetPartitions', 'glue:BatchGetPartition', 'glue:BatchCreatePartition'],
        [/:glue:.*:catalog$/, /:glue:.*:database\/sumo_sim$/, /:glue:.*:table\/sumo_sim\/\*$/]],
      PutEvents: [['events:PutEvents'], [/:events:.*:event-bus\/default$/]],
      LogDelivery: [['logs:CreateLogDelivery', 'logs:GetLogDelivery', 'logs:UpdateLogDelivery', 'logs:DeleteLogDelivery',
        'logs:ListLogDeliveries', 'logs:PutResourcePolicy', 'logs:DescribeResourcePolicies', 'logs:DescribeLogGroups'], [/^\*$/]],
    });
  });

  test('every Lambda role statement has exactly the actions and resources of design §8 (R8.5)', () => {
    expectStatements('sumo-sim-test-expand', {
      ReadSpecsAndManifests: [['s3:GetObject'], [obj('studies/*/spec.yaml'), obj('studies/*/variants.jsonl'),
        obj('inputs/net/*/manifest.json'), obj('worlds/*/manifest.json'), obj('studies/*/libraries/*')]],
      WriteVariants: [['s3:PutObject'], [obj('studies/*/variants.jsonl')]],
      ListPrefixes: [['s3:ListBucket'], [new RegExp(`^${BUCKET}$`)], ['StringLike s3:prefix']],
      WriteLogs: [['logs:CreateLogStream', 'logs:PutLogEvents'], [/ExpandLogGroup.*\.Arn/]],
    });
    expectStatements('sumo-sim-test-summary', {
      ReadRecordsAndResults: [['s3:GetObject'], [obj('runs/*'), obj('studies/*/spec.yaml'), obj('studies/*/variants*.jsonl'),
        obj('athena-results/*')]],
      ListPrefixes: [['s3:ListBucket'], [new RegExp(`^${BUCKET}$`)], ['StringLike s3:prefix']],
      WriteSummary: [['s3:PutObject'], [obj('viewer-data/*')]],
      ReadQuery: [['athena:GetQueryResults', 'athena:GetQueryExecution'], [/:athena:.*:workgroup\/sumo-sim-test$/]],
      WriteLogs: [['logs:CreateLogStream', 'logs:PutLogEvents'], [/SummaryLogGroup.*\.Arn/]],
    });
  });

  test('each rule targets the alerts topic, and the topic policy names exactly those three rules', () => {
    const topicId = Object.entries(resources).find(([, r]) => r.Type === 'AWS::SNS::Topic')![0];
    const ruleIds = Object.entries(resources).filter(([, r]) => r.Type === 'AWS::Events::Rule').map(([id]) => id).sort();
    for (const id of ruleIds) expect(resources[id].Properties.Targets[0].Arn).toEqual({ Ref: topicId });
    const policy = ofType('AWS::SNS::TopicPolicy')[0].Properties;
    expect(policy.Topics).toEqual([{ Ref: topicId }]);
    const sources = policy.PolicyDocument.Statement[0].Condition.ArnEquals['aws:SourceArn'];
    expect(sources.map((a: any) => a['Fn::GetAtt'][0]).sort()).toEqual(ruleIds);
    expect(policy.PolicyDocument.Statement[0].Resource).toEqual({ Ref: topicId });
  });

  test('the Lambda roles reach only the keys their Lambdas read and write (R8.5)', () => {
    expect(sids('sumo-sim-test-expand')).toEqual(['ReadSpecsAndManifests', 'WriteVariants', 'ListPrefixes', 'WriteLogs']);
    expect(sids('sumo-sim-test-summary')).toEqual(['ReadRecordsAndResults', 'ListPrefixes', 'WriteSummary', 'ReadQuery', 'WriteLogs']);
    expect(JSON.stringify(bySid('sumo-sim-test-expand', 'WriteVariants').Resource)).toContain('/studies/*/variants.jsonl');
    expect(JSON.stringify(bySid('sumo-sim-test-summary', 'WriteSummary').Resource)).toContain('/viewer-data/*');
    expect(bySid('sumo-sim-test-expand', 'ListPrefixes').Condition).toEqual({ StringLike: { 's3:prefix': ['studies/*', 'inputs/*', 'worlds/*'] } });
    expect(bySid('sumo-sim-test-summary', 'ListPrefixes').Condition).toEqual({ StringLike: { 's3:prefix': ['runs/*', 'studies/*', 'athena-results/*'] } });
    for (const name of ['sumo-sim-test-expand', 'sumo-sim-test-summary']) {
      expect(role(name).AssumeRolePolicyDocument.Statement[0].Principal.Service).toBe('lambda.amazonaws.com');
      expect(ofType('AWS::IAM::Policy')).toEqual([]); // no construct added a policy of its own
    }
  });

  test('the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9)', () => {
    const failed = ruleNamed('sumo-sim-test-study-failed').EventPattern;
    expect(failed.source).toEqual(['aws.states']);
    expect(failed['detail-type']).toEqual(['Step Functions Execution Status Change']);
    expect(failed.detail.status).toEqual(['FAILED', 'TIMED_OUT', 'ABORTED']);
    expect(failed.detail.stateMachineArn).toHaveLength(1);
    const zero = ruleNamed('sumo-sim-test-zero-valid').EventPattern;
    expect(zero).toEqual({ source: ['sumo-sim.test'], 'detail-type': ['study.completed'],
      detail: { valid_runs: [{ numeric: ['=', 0] }], late_runs: [{ numeric: ['=', 0] }] } });
    const late = ruleNamed('sumo-sim-test-late-runs');
    expect(late.EventPattern.detail).toEqual({ late_runs: [{ numeric: ['>', 0] }] });
    const message = JSON.stringify(late.Targets[0].InputTransformer);
    expect(message).toContain('<detail-study_id>');
    expect(message).toContain('sim study publish');
  });

  test('the topic emails the alert address, and only the three rules may publish to it', () => {
    expect(ofType('AWS::SNS::Subscription').map((s) => [s.Properties.Protocol, s.Properties.Endpoint])).toEqual([['email', 'budget@example.com']]);
    const policies = ofType('AWS::SNS::TopicPolicy');
    expect(policies).toHaveLength(1);
    const stmts = policies[0].Properties.PolicyDocument.Statement;
    expect(stmts).toHaveLength(1);
    expect(stmts[0].Principal).toEqual({ Service: 'events.amazonaws.com' });
    expect(stmts[0].Condition.ArnEquals['aws:SourceArn']).toHaveLength(3);
    for (const r of ofType('AWS::Events::Rule')) expect(r.Properties.Targets).toHaveLength(1);
  });

  test("M1's guardrails pass on the workflow stack, and every resource carries the project tags", () => {
    expect(checkTemplate(json)).toEqual([]);
    for (const type of ['AWS::StepFunctions::StateMachine', 'AWS::Lambda::Function', 'AWS::SNS::Topic', 'AWS::IAM::Role']) {
      for (const r of ofType(type)) {
        const tags = r.Properties.Tags ?? r.Properties.TagsEntries;
        const list = Array.isArray(tags) ? tags : [];
        const map = Object.fromEntries(list.map((x: any) => [x.Key, x.Value]));
        expect([type, map.project, map.stage, map.owner]).toEqual([type, 'sumo-sim', 'test', 'ahmad']);
      }
    }
  });

  test('each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11)', () => {
    const fs = require('node:fs') as typeof import('node:fs');
    const os = require('node:os') as typeof import('node:os');
    const outdir = fs.mkdtempSync(path.join(os.tmpdir(), 'sumo-sim-assets-'));
    try {
      const config = fixtureConfig();
      const app = new App({ outdir });
      const network = new NetworkStack(app, 'Network', projectStackProps(config, 'network', 'network'));
      const data = new DataStack(app, 'Data', projectStackProps(config, 'data', 'data'));
      const compute = new ComputeStack(app, 'Compute', { ...projectStackProps(config, 'compute', 'compute'), network, data, simDirectory: FIXTURE_SIM });
      new WorkflowStack(app, 'Workflow', { ...projectStackProps(config, 'workflow', 'workflow'), network, data, compute });
      app.synth();
      const manifest = JSON.parse(fs.readFileSync(path.join(outdir, 'Workflow.assets.json'), 'utf8'));
      const images = Object.values<any>(manifest.dockerImages);
      expect(images.map((i) => i.source.dockerFile).sort()).toEqual([
        path.join('lambdas', 'expand', 'Dockerfile'), path.join('lambdas', 'summary', 'Dockerfile'),
      ]);
      const kept = /^(sim\/simkit\/|sim\/pyproject\.toml$|lambdas\/|scenarios\/schema\/|\.dockerignore$)/;
      for (const image of images) {
        const root = path.join(outdir, image.source.directory);
        const files = (fs.readdirSync(root, { recursive: true }) as string[])
          .map((f) => f.split(path.sep).join('/'))
          .filter((f) => fs.statSync(path.join(root, f)).isFile());
        const bytes = files.reduce((n, f) => n + fs.statSync(path.join(root, f)).size, 0);
        console.log(`${image.source.dockerFile}: ${files.length} files, ${bytes} bytes staged`);
        expect(files.filter((f) => !kept.test(f))).toEqual([]);
        expect(files.filter((f) => /__pycache__|\.pyc$|egg-info/.test(f))).toEqual([]);
        expect(files).toEqual(expect.arrayContaining(['sim/pyproject.toml', 'sim/simkit/study.py', 'lambdas/requirements.lock',
          'lambdas/expand/sumo_expand/handler.py', 'lambdas/summary/sumo_summary/kpi.py']));
      }
    } finally {
      fs.rmSync(outdir, { recursive: true, force: true });
    }
  });

  test('the outputs the sim command reads', () => {
    expect(Object.keys(json.Outputs)).toEqual(expect.arrayContaining(['StudyRunnerArn', 'AlertsTopicArn']));
    expect(stack.stackName).toBe('sumo-sim-test-workflow');
  });
});
