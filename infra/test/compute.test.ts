import * as path from 'node:path';
import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { StageConfig } from '../lib/config';
import { ComputeStack } from '../lib/compute-stack';
import { DataStack } from '../lib/data-stack';
import { checkTemplate, taskRoleWritesOutsidePrefixes } from '../lib/guardrails';
import { NetworkStack } from '../lib/network-stack';
import { projectStackProps } from '../lib/project-stack';
import { FIXTURES, fixtureConfig } from './helpers';

const FIXTURE_SIM = path.join(FIXTURES, 'sim');
const NO_SIM = path.join(FIXTURES, 'no-sim-here');

function synth(config: StageConfig = fixtureConfig(), simDirectory: string = FIXTURE_SIM) {
  const app = new App();
  const network = new NetworkStack(app, 'Network', projectStackProps(config, 'network', 'network'));
  const data = new DataStack(app, 'Data', projectStackProps(config, 'data', 'data'));
  const stack = new ComputeStack(app, 'Compute', { ...projectStackProps(config, 'compute', 'compute'), network, data, simDirectory });
  return { stack, data, t: Template.fromStack(stack) };
}

const { stack, data, t } = synth();
const resources = t.toJSON().Resources as Record<string, any>;
const role = (name: string) => Object.values<any>(resources).find((r) => r.Type === 'AWS::IAM::Role' && r.Properties.RoleName === name).Properties;
const taskDef = (template: Template, family: string) =>
  Object.values<any>(template.toJSON().Resources).find((r) => r.Type === 'AWS::ECS::TaskDefinition' && r.Properties.Family === family);
const bucketArnExport = {
  'Fn::ImportValue': `sumo-sim-test-data:ExportsOutputFnGetAttBucket83908E77Arn063C8555`,
};
const obj = (key: string) => ({ 'Fn::Join': ['', [bucketArnExport, `/${key}`]] });

describe('compute stack', () => {
  test('every guardrail passes: the task role writes only under its four prefixes (R9.1)', () => {
    expect(taskRoleWritesOutsidePrefixes(t.toJSON())).toEqual([]);
    expect(checkTemplate(t.toJSON())).toEqual([]);
  });

  test('one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1)', () => {
    t.resourceCountIs('AWS::ECS::Cluster', 1);
    t.hasResourceProperties('AWS::ECS::Cluster', {
      ClusterName: 'sumo-sim-test-cluster',
      ClusterSettings: [{ Name: 'containerInsights', Value: 'disabled' }],
    });
  });

  test('the task log group keeps 14 days (R5.1)', () => {
    t.resourceCountIs('AWS::Logs::LogGroup', 1);
    t.hasResourceProperties('AWS::Logs::LogGroup', { LogGroupName: '/sumo-sim/test/tasks', RetentionInDays: 14 });
  });

  test('only this account’s ECS tasks may assume the task and execution roles', () => {
    for (const name of ['sumo-sim-test-task', 'sumo-sim-test-task-exec']) {
      expect(role(name).AssumeRolePolicyDocument.Statement).toEqual([
        {
          Action: 'sts:AssumeRole',
          Effect: 'Allow',
          Principal: { Service: 'ecs-tasks.amazonaws.com' },
          Condition: { StringEquals: { 'aws:SourceAccount': '111111111111' } },
        },
      ]);
    }
  });

  test('the task role has exactly the three statements of design §7, and nothing else (R6.1)', () => {
    const r = role('sumo-sim-test-task');
    expect(r.ManagedPolicyArns).toBeUndefined();
    expect(r.Policies).toHaveLength(1);
    expect(r.Policies[0].PolicyName).toBe('sumo-sim-test-task-s3');
    expect(r.Policies[0].PolicyDocument.Statement).toEqual([
      { Sid: 'ReadInputs', Effect: 'Allow', Action: 's3:GetObject', Resource: [obj('inputs/*'), obj('studies/*'), obj('worlds/*')] },
      {
        Sid: 'ListReadPrefixes',
        Effect: 'Allow',
        Action: 's3:ListBucket',
        Resource: bucketArnExport,
        Condition: { StringLike: { 's3:prefix': ['inputs/*', 'studies/*', 'worlds/*'] } },
      },
      {
        Sid: 'WriteOutputs',
        Effect: 'Allow',
        Action: 's3:PutObject',
        Resource: [obj('results/*'), obj('runs/*'), obj('viewer-data/*'), obj('worlds/*')],
      },
    ]);
  });

  test('the execution role can only pull this qualifier’s asset images and write the task log group (R6.2)', () => {
    const logGroupId = stack.getLogicalId(stack.logGroup.node.defaultChild as any);
    const r = role('sumo-sim-test-task-exec');
    expect(r.ManagedPolicyArns).toBeUndefined();
    expect(r.Policies).toHaveLength(1);
    expect(r.Policies[0].PolicyDocument.Statement).toEqual([
      { Sid: 'EcrAuth', Effect: 'Allow', Action: 'ecr:GetAuthorizationToken', Resource: '*' },
      {
        Sid: 'PullProjectImages',
        Effect: 'Allow',
        Action: ['ecr:BatchCheckLayerAvailability', 'ecr:BatchGetImage', 'ecr:GetDownloadUrlForLayer'],
        Resource: {
          'Fn::Join': [
            '',
            ['arn:', { Ref: 'AWS::Partition' }, ':ecr:ap-southeast-5:111111111111:repository/cdk-testqual-container-assets-111111111111-ap-southeast-5'],
          ],
        },
      },
      { Sid: 'WriteTaskLogs', Effect: 'Allow', Action: ['logs:CreateLogStream', 'logs:PutLogEvents'], Resource: { 'Fn::GetAtt': [logGroupId, 'Arn'] } },
    ]);
  });

  test('no other IAM policy is attached anywhere in the stack (no construct added its own grant)', () => {
    t.resourceCountIs('AWS::IAM::Policy', 0);
    t.resourceCountIs('AWS::IAM::ManagedPolicy', 0);
    t.resourceCountIs('AWS::IAM::Role', 2);
    expect(data).toBeDefined();
  });

  test('the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8)', () => {
    const td = taskDef(t, 'sumo-sim-test-smoke').Properties;
    expect(td.Cpu).toBe('256');
    expect(td.Memory).toBe('512');
    expect(td.RequiresCompatibilities).toEqual(['FARGATE']);
    expect(td.NetworkMode).toBe('awsvpc');
    expect(td.RuntimePlatform).toEqual({ CpuArchitecture: 'X86_64', OperatingSystemFamily: 'LINUX' });
    expect(td.TaskRoleArn).toEqual({ 'Fn::GetAtt': [stack.getLogicalId(stack.taskRole.node.defaultChild as any), 'Arn'] });
    expect(td.ExecutionRoleArn).toEqual({ 'Fn::GetAtt': [stack.getLogicalId(stack.executionRole.node.defaultChild as any), 'Arn'] });
    const [c] = td.ContainerDefinitions;
    expect(c.Name).toBe('smoke');
    expect(c.LogConfiguration.LogDriver).toBe('awslogs');
    expect(c.LogConfiguration.Options['awslogs-stream-prefix']).toBe('smoke');
    const env = Object.fromEntries(c.Environment.map((e: any) => [e.Name, e.Value]));
    expect(Object.keys(env).sort()).toEqual(['AWS_REGION', 'SMOKE_EGRESS_HOST', 'SMOKE_EGRESS_PORT', 'SMOKE_TIMEOUT_S', 'SUMO_SIM_BUCKET']);
    expect(env.SMOKE_EGRESS_HOST).toBe('1.1.1.1');
    expect(env.SMOKE_EGRESS_PORT).toBe('443');
    expect(env.SMOKE_TIMEOUT_S).toBe('5');
    expect(env.AWS_REGION).toBe('ap-southeast-5');
  });

  test('session and world are absent while sim/Dockerfile does not exist (D5)', () => {
    const { t: t2 } = synth(fixtureConfig(), NO_SIM);
    t2.resourceCountIs('AWS::ECS::TaskDefinition', 1);
    expect(taskDef(t2, 'sumo-sim-test-session')).toBeUndefined();
  });

  test('with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6)', () => {
    const td = taskDef(t, 'sumo-sim-test-session').Properties;
    expect(td.Cpu).toBe('1024');
    expect(td.Memory).toBe('4096');
    expect(td.RuntimePlatform).toEqual({ CpuArchitecture: 'X86_64', OperatingSystemFamily: 'LINUX' });
    const [c] = td.ContainerDefinitions;
    expect(c.Name).toBe('sim');
    expect(c.Command).toBeUndefined();
    expect(JSON.stringify(c.Image)).toContain('cdk-testqual-container-assets-111111111111-ap-southeast-5');
    expect(c.LogConfiguration.Options['awslogs-stream-prefix']).toBe('session');
  });

  test('the world task is absent while tasks.world is null (R5.5, OQ-9)', () => {
    expect(taskDef(t, 'sumo-sim-test-world')).toBeUndefined();
    t.resourceCountIs('AWS::ECS::TaskDefinition', 2);
  });

  test('with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5)', () => {
    const { t: t2 } = synth(fixtureConfig((r) => (r.tasks.world = { cpu: 4096, memoryMiB: 30720 })));
    const td = taskDef(t2, 'sumo-sim-test-world').Properties;
    expect(td.Cpu).toBe('4096');
    expect(td.Memory).toBe('30720');
    expect(td.Tags).toEqual(expect.arrayContaining([{ Key: 'launch', Value: 'on-demand' }]));
    expect(td.ContainerDefinitions[0].LogConfiguration.Options['awslogs-stream-prefix']).toBe('world');
    expect(taskDef(t2, 'sumo-sim-test-session').Properties.Tags ?? []).not.toEqual(expect.arrayContaining([{ Key: 'launch', Value: 'on-demand' }]));
  });

  test('ARM64 in config makes every task definition ARM64 (R5.8)', () => {
    const { t: t2 } = synth(fixtureConfig((r) => (r.tasks.architecture = 'ARM64')));
    for (const td of Object.values<any>(t2.findResources('AWS::ECS::TaskDefinition'))) {
      expect(td.Properties.RuntimePlatform.CpuArchitecture).toBe('ARM64');
    }
  });

  test("M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5)", () => {
    const envOf = (template: Template, family: string) =>
      Object.fromEntries(taskDef(template, family).Properties.ContainerDefinitions[0].Environment.map((e: any) => [e.Name, e.Value]));
    const session = envOf(t, 'sumo-sim-test-session');
    expect(session.SIMKIT_DEADLINE_S).toBe('6900');
    expect(Number(session.SIMKIT_DEADLINE_S)).toBeLessThan(7200);
    const { t: t2 } = synth(fixtureConfig((r) => {
      r.tasks.world = { cpu: 4096, memoryMiB: 30720 };
      r.workflow.childTimeoutSeconds = 600;
      r.workflow.deadlineMarginSeconds = 120;
    }));
    expect(envOf(t2, 'sumo-sim-test-session').SIMKIT_DEADLINE_S).toBe('480');
    expect(envOf(t2, 'sumo-sim-test-world').SIMKIT_DEADLINE_S).toBeUndefined();
  });

  test('outputs give the cluster, log group and task definitions', () => {
    for (const name of ['ClusterName', 'TaskLogGroupName', 'SmokeTaskDefinitionArn', 'SessionTaskDefinitionArn']) t.hasOutput(name, {});
    expect(t.findOutputs('WorldTaskDefinitionArn')).toEqual({});
  });
});
