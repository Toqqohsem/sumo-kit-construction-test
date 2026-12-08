/**
 * Workflow stack (M4 design §8; R5–R9): the study runner and its alerts.
 *
 *   - the expand and summary Lambdas, container images built from the repository root (design §5);
 *   - the state machine `sumo-sim-<stage>-study-runner`, from workflows/study-runner.asl.json with
 *     DefinitionSubstitutions (R8.1), logging ERROR to /aws/vendedlogs/states/ (R8.3, OQ-21);
 *   - the alerts topic and three rules: failed executions, zero valid runs, late runs (R9).
 *
 * Every role is written statement by statement (R8.4, R8.5): no grant* call, and the roles are handed to
 * their constructs as immutable references, so no construct can add a statement of its own.
 */
import * as path from 'node:path';
import { ArnFormat, CfnOutput, Duration, IgnoreMode, RemovalPolicy, Stack } from 'aws-cdk-lib';
import * as events from 'aws-cdk-lib/aws-events';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as logs from 'aws-cdk-lib/aws-logs';
import * as sns from 'aws-cdk-lib/aws-sns';
import * as subs from 'aws-cdk-lib/aws-sns-subscriptions';
import * as sfn from 'aws-cdk-lib/aws-stepfunctions';
import { Construct } from 'constructs';
import { ComputeStack } from './compute-stack';
import { alertEmail, maxConcurrency } from './config';
import { assetPlatform } from './constructs/platform';
import { ATHENA_RESULTS_PREFIX, DataStack, REPO_ROOT } from './data-stack';
import { GLUE_DATABASE, PROJECT, resourceName } from './naming';
import { NetworkStack } from './network-stack';
import { ProjectStack, ProjectStackProps } from './project-stack';
import { KPI_SQL_FILE, kpiParameterCount, readKpiSql, TEMPLATE_FILE } from './workflow-template';

export interface WorkflowStackProps extends ProjectStackProps {
  readonly network: NetworkStack;
  readonly data: DataStack;
  readonly compute: ComputeStack;
  /** Overrides for tests: the template and the KPI query. */
  readonly templateFile?: string;
  readonly kpiSqlFile?: string;
}

/** A statement with a Sid, so the tests can compare the role with design §8 row by row. */
function statement(sid: string, actions: string[], resources: string[], conditions?: Record<string, unknown>): iam.PolicyStatement {
  return new iam.PolicyStatement({ sid, actions, resources, conditions });
}

/** The event source the study runner writes `study.completed` events under. */
export function eventSource(stage: string): string {
  return `${PROJECT}.${stage}`;
}

export class WorkflowStack extends ProjectStack {
  readonly stateMachine: sfn.StateMachine;
  readonly expandFunction: lambda.DockerImageFunction;
  readonly summaryFunction: lambda.DockerImageFunction;
  readonly topic: sns.Topic;
  readonly rules: Record<'studyFailed' | 'zeroValid' | 'lateRuns', events.Rule>;

  constructor(scope: Construct, id: string, props: WorkflowStackProps) {
    super(scope, id, props);
    const { config, network, data, compute } = props;
    const stage = config.stage;
    const stack = Stack.of(this);
    const bucket = data.bucket;
    const retention = config.workflow.logRetentionDays as logs.RetentionDays;
    const stateMachineName = resourceName(stage, 'study-runner');
    const workGroupArn = stack.formatArn({ service: 'athena', resource: 'workgroup', resourceName: data.workGroup.name });

    // ---------------------------------------------------------------- the Lambdas (design §5, §8)
    // No condition: Lambda's execution-role documentation shows none, and iam:PassRole already limits who can
    // hand the role to a function.
    const lambdaPrincipal = new iam.ServicePrincipal('lambda.amazonaws.com');
    const lambdaLogGroup = (name: string): logs.LogGroup =>
      new logs.LogGroup(this, `${name[0].toUpperCase()}${name.slice(1)}LogGroup`, {
        logGroupName: `/sumo-sim/${stage}/lambda/${name}`,
        retention,
        removalPolicy: RemovalPolicy.DESTROY,
      });
    const expandLogs = lambdaLogGroup('expand');
    const summaryLogs = lambdaLogGroup('summary');
    const writeLogs = (group: logs.ILogGroup) => statement('WriteLogs', ['logs:CreateLogStream', 'logs:PutLogEvents'], [group.logGroupArn]);

    const expandRole = new iam.Role(this, 'ExpandRole', {
      roleName: resourceName(stage, 'expand'),
      description: 'sumo-sim expand Lambda: read study specs and input manifests, write variant lists',
      assumedBy: lambdaPrincipal,
      inlinePolicies: {
        [resourceName(stage, 'expand')]: new iam.PolicyDocument({
          statements: [
            statement('ReadSpecsAndManifests', ['s3:GetObject'], [
              bucket.arnForObjects('studies/*/spec.yaml'),
              bucket.arnForObjects('studies/*/variants.jsonl'),
              bucket.arnForObjects('inputs/net/*/manifest.json'),
              bucket.arnForObjects('worlds/*/manifest.json'),
              bucket.arnForObjects('studies/*/libraries/*'), // M5b: the fleets, for the lorry-ban warning
            ]),
            statement('WriteVariants', ['s3:PutObject'], [bucket.arnForObjects('studies/*/variants.jsonl')]),
            statement('ListPrefixes', ['s3:ListBucket'], [bucket.bucketArn], {
              StringLike: { 's3:prefix': ['studies/*', 'inputs/*', 'worlds/*'] },
            }),
            writeLogs(expandLogs),
          ],
        }),
      },
    });
    const summaryRole = new iam.Role(this, 'SummaryRole', {
      roleName: resourceName(stage, 'summary'),
      description: 'sumo-sim summary Lambda: read run records, specs, variant lists and query results; write summary.json',
      assumedBy: lambdaPrincipal,
      inlinePolicies: {
        [resourceName(stage, 'summary')]: new iam.PolicyDocument({
          statements: [
            statement('ReadRecordsAndResults', ['s3:GetObject'], [
              bucket.arnForObjects('runs/*'),
              bucket.arnForObjects('studies/*/spec.yaml'),
              bucket.arnForObjects('studies/*/variants*.jsonl'),
              bucket.arnForObjects(`${ATHENA_RESULTS_PREFIX}*`),
            ]),
            statement('ListPrefixes', ['s3:ListBucket'], [bucket.bucketArn], {
              StringLike: { 's3:prefix': ['runs/*', 'studies/*', `${ATHENA_RESULTS_PREFIX}*`] },
            }),
            statement('WriteSummary', ['s3:PutObject'], [bucket.arnForObjects('viewer-data/*')]),
            statement('ReadQuery', ['athena:GetQueryResults', 'athena:GetQueryExecution'], [workGroupArn]),
            writeLogs(summaryLogs),
          ],
        }),
      },
    });

    const architecture = config.tasks.architecture === 'ARM64' ? lambda.Architecture.ARM_64 : lambda.Architecture.X86_64;
    const lambdaFunction = (name: 'expand' | 'summary', role: iam.Role, logGroup: logs.LogGroup): lambda.DockerImageFunction =>
      new lambda.DockerImageFunction(this, `${name[0].toUpperCase()}${name.slice(1)}Function`, {
        functionName: resourceName(stage, name),
        description: `sumo-sim ${stage}: the ${name} step of the study runner (M4 design §5)`,
        // The repository root, through its .dockerignore (ignore mode DOCKER), as the local docker build sees it.
        code: lambda.DockerImageCode.fromImageAsset(REPO_ROOT, {
          file: path.join('lambdas', name, 'Dockerfile'),
          platform: assetPlatform(config.tasks.architecture),
          ignoreMode: IgnoreMode.DOCKER,
        }),
        architecture,
        memorySize: 1024,
        timeout: Duration.seconds(900),
        role: role.withoutPolicyUpdates(),
        logGroup,
        environment: { BUCKET: bucket.bucketName },
      });
    this.expandFunction = lambdaFunction('expand', expandRole, expandLogs);
    this.summaryFunction = lambdaFunction('summary', summaryRole, summaryLogs);

    // ---------------------------------------------------------------- the state machine role (design §8)
    const sessionFamily = resourceName(stage, 'session');
    const familyArn = (resourceName: string) => stack.formatArn({ service: 'ecs', resource: 'task-definition', resourceName });
    const tasksArn = stack.formatArn({ service: 'ecs', resource: 'task', resourceName: `${compute.cluster.clusterName}/*` });
    const syncRule = (name: string) => stack.formatArn({ service: 'events', resource: 'rule', resourceName: name });
    const statesArn = (resource: string, resourceName: string) =>
      stack.formatArn({ service: 'states', resource, resourceName, arnFormat: ArnFormat.COLON_RESOURCE_NAME });
    const glueArn = (resource: string, resourceName?: string) =>
      stack.formatArn({ service: 'glue', resource, resourceName, arnFormat: resourceName ? ArnFormat.SLASH_RESOURCE_NAME : ArnFormat.NO_RESOURCE_NAME });

    const stateMachineRole = new iam.Role(this, 'StateMachineRole', {
      roleName: stateMachineName,
      description: 'sumo-sim study runner: run session tasks, its own child executions, the two Lambdas, Athena and Glue partitions',
      assumedBy: new iam.ServicePrincipal('states.amazonaws.com').withConditions({ StringEquals: { 'aws:SourceAccount': stack.account } }),
      inlinePolicies: {
        [stateMachineName]: new iam.PolicyDocument({
          statements: [
            statement('RunSessionTask', ['ecs:RunTask'], [familyArn(`${sessionFamily}:*`)], {
              ArnEquals: { 'ecs:cluster': compute.cluster.clusterArn },
            }),
            statement('TrackTasks', ['ecs:DescribeTasks', 'ecs:StopTask'], [tasksArn]),
            statement('TagTasks', ['ecs:TagResource'], [tasksArn], { StringEquals: { 'ecs:CreateAction': 'RunTask' } }),
            statement('PassTaskRoles', ['iam:PassRole'], [compute.taskRole.roleArn, compute.executionRole.roleArn], {
              StringEquals: { 'iam:PassedToService': 'ecs-tasks.amazonaws.com' },
            }),
            statement('SyncRules', ['events:PutTargets', 'events:PutRule', 'events:DescribeRule'], [
              syncRule('StepFunctionsGetEventsForECSTaskRule'),
              syncRule('StepFunctionsGetEventsForStepFunctionsExecutionRule'),
            ]),
            statement('StartChildExecutions', ['states:StartExecution'], [statesArn('stateMachine', stateMachineName)]),
            statement('ChildExecutions', ['states:DescribeExecution', 'states:StopExecution', 'states:RedriveExecution'], [
              statesArn('execution', `${stateMachineName}:*`),
              statesArn('execution', `${stateMachineName}/*`),
            ]),
            statement('InvokeLambdas', ['lambda:InvokeFunction'], [this.expandFunction.functionArn, this.summaryFunction.functionArn]),
            statement('ReadVariants', ['s3:GetObject'], [bucket.arnForObjects('studies/*/variants*.jsonl')]),
            statement('WriteMapResults', ['s3:PutObject', 's3:GetObject', 's3:AbortMultipartUpload', 's3:ListMultipartUploadParts'], [
              bucket.arnForObjects('studies/*/map-results/*'),
            ]),
            statement('AthenaQuery', [
              'athena:StartQueryExecution', 'athena:GetQueryExecution', 'athena:GetQueryResults', 'athena:StopQueryExecution',
            ], [workGroupArn]),
            statement('AthenaReadTables', ['s3:GetObject'], [bucket.arnForObjects('results/*'), bucket.arnForObjects('runs/*')]),
            statement('AthenaListPrefixes', ['s3:ListBucket'], [bucket.bucketArn], {
              StringLike: { 's3:prefix': ['results/*', 'runs/*', `${ATHENA_RESULTS_PREFIX}*`] },
            }),
            statement('AthenaBucket', ['s3:ListBucketMultipartUploads', 's3:GetBucketLocation'], [bucket.bucketArn]),
            statement('AthenaResults', ['s3:PutObject', 's3:GetObject', 's3:AbortMultipartUpload', 's3:ListMultipartUploadParts'], [
              bucket.arnForObjects(`${ATHENA_RESULTS_PREFIX}*`),
            ]),
            statement('Catalog', [
              'glue:GetDatabase', 'glue:GetTable', 'glue:GetPartition', 'glue:GetPartitions', 'glue:BatchGetPartition',
              'glue:BatchCreatePartition',
            ], [glueArn('catalog'), glueArn('database', GLUE_DATABASE), glueArn('table', `${GLUE_DATABASE}/*`)]),
            statement('PutEvents', ['events:PutEvents'], [stack.formatArn({ service: 'events', resource: 'event-bus', resourceName: 'default' })]),
            // These actions take no resource ARN; Step Functions log delivery needs them.
            statement('LogDelivery', [
              'logs:CreateLogDelivery', 'logs:GetLogDelivery', 'logs:UpdateLogDelivery', 'logs:DeleteLogDelivery',
              'logs:ListLogDeliveries', 'logs:PutResourcePolicy', 'logs:DescribeResourcePolicies', 'logs:DescribeLogGroups',
            ], ['*']),
          ],
        }),
      },
    });

    // ---------------------------------------------------------------- the state machine (design §6)
    const sql = readKpiSql(props.kpiSqlFile ?? KPI_SQL_FILE);
    const subnetIds = network.vpc.selectSubnets(network.taskSubnets).subnetIds;
    const stateMachineLogs = new logs.LogGroup(this, 'StateMachineLogGroup', {
      // aws.md › Workflows fixes the path; the project prefix follows it (OQ-21, P8).
      logGroupName: `/aws/vendedlogs/states/${stateMachineName}`,
      retention,
      removalPolicy: RemovalPolicy.DESTROY,
    });
    this.stateMachine = new sfn.StateMachine(this, 'StudyRunner', {
      stateMachineName,
      stateMachineType: sfn.StateMachineType.STANDARD,
      definitionBody: sfn.DefinitionBody.fromFile(props.templateFile ?? TEMPLATE_FILE),
      definitionSubstitutions: {
        Bucket: bucket.bucketName,
        Cluster: compute.cluster.clusterArn,
        SessionTaskDefinition: familyArn(sessionFamily),
        Subnets: stack.toJsonString(subnetIds),
        SecurityGroup: network.taskSecurityGroup.securityGroupId,
        SpotEnabled: config.fargateSpot ? 'true' : 'false',
        MaxConcurrency: String(maxConcurrency(config)),
        ToleratedFailurePercentage: String(config.workflow.toleratedFailurePercentage),
        ChildTimeoutSeconds: String(config.workflow.childTimeoutSeconds),
        SpotRetries: String(config.workflow.spotRetries),
        ExpandFunction: this.expandFunction.functionArn,
        SummaryFunction: this.summaryFunction.functionArn,
        WorkGroup: data.workGroup.name,
        GlueDatabase: GLUE_DATABASE,
        Tables: JSON.stringify(Object.keys(data.tables)),
        KpiQuery: JSON.stringify(sql),
        KpiParameterCount: String(kpiParameterCount(sql)),
        EventSource: eventSource(stage),
      },
      role: stateMachineRole.withoutPolicyUpdates(),
      logs: { destination: stateMachineLogs, level: sfn.LogLevel.ERROR, includeExecutionData: false },
    });

    // ---------------------------------------------------------------- alerts (R9)
    this.topic = new sns.Topic(this, 'AlertsTopic', {
      topicName: resourceName(stage, 'alerts'),
      displayName: `sumo-sim ${stage} alerts`,
    });
    this.topic.addSubscription(new subs.EmailSubscription(alertEmail(config)));
    // The rules publish to the topic directly; the topic policy below names exactly these three rules.
    const toTopic = (input: events.RuleTargetInput): events.IRuleTarget => ({ bind: () => ({ arn: this.topic.topicArn, input }) });
    const field = events.EventField.fromPath;

    const studyFailed = new events.Rule(this, 'StudyFailedRule', {
      ruleName: resourceName(stage, 'study-failed'),
      description: 'sumo-sim study runner executions that end FAILED, TIMED_OUT or ABORTED (R9.1)',
      eventPattern: {
        source: ['aws.states'],
        detailType: ['Step Functions Execution Status Change'],
        detail: { status: ['FAILED', 'TIMED_OUT', 'ABORTED'], stateMachineArn: [this.stateMachine.stateMachineArn] },
      },
      targets: [toTopic(events.RuleTargetInput.fromText(
        `sumo-sim ${stage}: study execution ${field('$.detail.name')} ended ${field('$.detail.status')}. ` +
        'Look at it in the Step Functions console, then redrive it, or run sim study rerun-failed or sim study publish.'))],
    });
    const zeroValid = new events.Rule(this, 'ZeroValidRule', {
      ruleName: resourceName(stage, 'zero-valid'),
      description: 'a study that finished with zero valid runs and no late run (R9.2)',
      eventPattern: {
        source: [eventSource(stage)],
        detailType: ['study.completed'],
        detail: { valid_runs: events.Match.equal(0), late_runs: events.Match.equal(0) },
      },
      targets: [toTopic(events.RuleTargetInput.fromText(
        `sumo-sim ${stage}: study ${field('$.detail.study_id')} (execution ${field('$.detail.execution')}) finished ` +
        'with zero valid runs. Look at the quality gate in its run records.'))],
    });
    const lateRuns = new events.Rule(this, 'LateRunsRule', {
      ruleName: resourceName(stage, 'late-runs'),
      description: 'a study whose summary left out run records that came after the KPI query (R9.3)',
      eventPattern: {
        source: [eventSource(stage)],
        detailType: ['study.completed'],
        detail: { late_runs: events.Match.greaterThan(0) },
      },
      targets: [toTopic(events.RuleTargetInput.fromText(
        `sumo-sim ${stage}: study ${field('$.detail.study_id')} has ${field('$.detail.late_runs')} late run records, ` +
        `left out of its summary.json. Run: sim study publish ${field('$.detail.study_id')}`))],
    });
    this.rules = { studyFailed, zeroValid, lateRuns };
    this.topic.addToResourcePolicy(new iam.PolicyStatement({
      sid: 'OnlyTheStudyRunnerRules',
      principals: [new iam.ServicePrincipal('events.amazonaws.com')],
      actions: ['sns:Publish'],
      resources: [this.topic.topicArn],
      conditions: { ArnEquals: { 'aws:SourceArn': [studyFailed.ruleArn, zeroValid.ruleArn, lateRuns.ruleArn] } },
    }));

    new CfnOutput(this, 'StudyRunnerArn', { value: this.stateMachine.stateMachineArn });
    new CfnOutput(this, 'AlertsTopicArn', { value: this.topic.topicArn });
  }
}
