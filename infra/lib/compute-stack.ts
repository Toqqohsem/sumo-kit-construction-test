/**
 * Compute stack (design §7; R5.1, R5.4–R5.8, R6.1, R6.2, R2.3).
 *
 * The ECS cluster (Container Insights off), the task log group, the task role and the task execution role,
 * written statement by statement, and the task definitions: smoke always; session and world only once
 * `sim/Dockerfile` exists (D5); world only when config sets its size (R5.5).
 *
 * Capacity providers are not here: they live in the capacity stack (D4, R5.3).
 */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { CfnOutput, RemovalPolicy, Stack } from 'aws-cdk-lib';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';
import { assetPlatform, checkImagePlatform } from './constructs/platform';
import { SimTaskDefinition } from './constructs/sim-task-definition';
import { runDeadlineSeconds } from './config';
import { DataStack, REPO_ROOT } from './data-stack';
import { resourceName } from './naming';
import { NetworkStack } from './network-stack';
import { ProjectStack, ProjectStackProps } from './project-stack';

/** Prefixes the task role may read and write (FS › Security and guardrails; aws.md › IAM). */
export const READ_PREFIXES = ['inputs/', 'studies/', 'worlds/'] as const;
export const WRITE_PREFIXES = ['results/', 'runs/', 'viewer-data/', 'worlds/'] as const;
export const SMOKE_CONTAINER_NAME = 'smoke';

export interface ComputeStackProps extends ProjectStackProps {
  readonly network: NetworkStack;
  readonly data: DataStack;
  /** The simulation image folder. Default: the repository's `sim/`. Tests point it at a fixture. */
  readonly simDirectory?: string;
  /** The smoke image folder. Default: `infra/smoke/`. */
  readonly smokeDirectory?: string;
}

export class ComputeStack extends ProjectStack {
  readonly cluster: ecs.Cluster;
  readonly logGroup: logs.LogGroup;
  readonly taskRole: iam.Role;
  readonly executionRole: iam.Role;
  readonly smokeTaskDefinition: ecs.FargateTaskDefinition;
  readonly sessionTaskDefinition?: ecs.FargateTaskDefinition;
  readonly worldTaskDefinition?: ecs.FargateTaskDefinition;

  constructor(scope: Construct, id: string, props: ComputeStackProps) {
    super(scope, id, props);
    const { config, data } = props;
    const stage = config.stage;
    const stack = Stack.of(this);
    const bucket = data.bucket;

    this.cluster = new ecs.Cluster(this, 'Cluster', {
      clusterName: resourceName(stage, 'cluster'),
      vpc: props.network.vpc,
      containerInsightsV2: ecs.ContainerInsights.DISABLED,
    });

    this.logGroup = new logs.LogGroup(this, 'TaskLogGroup', {
      logGroupName: `/sumo-sim/${stage}/tasks`,
      retention: config.logs.retentionDays as logs.RetentionDays,
      removalPolicy: RemovalPolicy.DESTROY,
    });

    // Only this account's ECS tasks may assume the roles (confused-deputy guard).
    const ecsTasks = (): iam.IPrincipal =>
      new iam.ServicePrincipal('ecs-tasks.amazonaws.com').withConditions({ StringEquals: { 'aws:SourceAccount': stack.account } });

    // Task role: read inputs/, studies/, worlds/; write results/, runs/, viewer-data/, worlds/; nothing else (R6.1).
    // Written statement by statement: grantRead/grantWrite would add s3:List* and GetBucket* actions.
    this.taskRole = new iam.Role(this, 'TaskRole', {
      roleName: resourceName(stage, 'task'),
      description: 'sumo-sim tasks: read inputs, studies and worlds; write results, runs, viewer-data and worlds',
      assumedBy: ecsTasks(),
      inlinePolicies: {
        [resourceName(stage, 'task-s3')]: new iam.PolicyDocument({
          statements: [
            new iam.PolicyStatement({
              sid: 'ReadInputs',
              actions: ['s3:GetObject'],
              resources: READ_PREFIXES.map((p) => bucket.arnForObjects(`${p}*`)),
            }),
            new iam.PolicyStatement({
              sid: 'ListReadPrefixes',
              actions: ['s3:ListBucket'],
              resources: [bucket.bucketArn],
              conditions: { StringLike: { 's3:prefix': READ_PREFIXES.map((p) => `${p}*`) } },
            }),
            new iam.PolicyStatement({
              sid: 'WriteOutputs',
              actions: ['s3:PutObject'],
              resources: WRITE_PREFIXES.map((p) => bucket.arnForObjects(`${p}*`)),
            }),
          ],
        }),
      },
    });

    // Execution role: pull from this project's CDK asset repository and write to the task log group (R6.2).
    const assetRepositoryArn = stack.formatArn({
      service: 'ecr',
      resource: 'repository',
      resourceName: `cdk-${config.cdkQualifier}-container-assets-${stack.account}-${stack.region}`,
    });
    this.executionRole = new iam.Role(this, 'ExecutionRole', {
      roleName: resourceName(stage, 'task-exec'),
      description: 'sumo-sim task execution: pull the project images and write the task log group',
      assumedBy: ecsTasks(),
      inlinePolicies: {
        [resourceName(stage, 'task-exec')]: new iam.PolicyDocument({
          statements: [
            new iam.PolicyStatement({
              sid: 'EcrAuth',
              actions: ['ecr:GetAuthorizationToken'],
              resources: ['*'], // the action supports no resource-level scoping
            }),
            new iam.PolicyStatement({
              sid: 'PullProjectImages',
              actions: ['ecr:BatchCheckLayerAvailability', 'ecr:BatchGetImage', 'ecr:GetDownloadUrlForLayer'],
              resources: [assetRepositoryArn],
            }),
            new iam.PolicyStatement({
              sid: 'WriteTaskLogs',
              actions: ['logs:CreateLogStream', 'logs:PutLogEvents'],
              resources: [this.logGroup.logGroupArn],
            }),
          ],
        }),
      },
    });

    // Task definitions get the roles as immutable references, so no construct can add a grant to them:
    // ContainerImage.fromAsset and the awslogs driver would otherwise each attach their own policy.
    const taskRole = this.taskRole.withoutPolicyUpdates();
    const executionRole = this.executionRole.withoutPolicyUpdates();

    // Smoke task (R5.7): the post-merge check that a task writes to S3 and cannot reach the internet.
    this.smokeTaskDefinition = new ecs.FargateTaskDefinition(this, 'SmokeTaskDefinition', {
      family: resourceName(stage, 'smoke'),
      cpu: config.tasks.smoke.cpu,
      memoryLimitMiB: config.tasks.smoke.memoryMiB,
      runtimePlatform: {
        cpuArchitecture: ecs.CpuArchitecture.of(config.tasks.architecture),
        operatingSystemFamily: ecs.OperatingSystemFamily.LINUX,
      },
      taskRole,
      executionRole,
    });
    this.smokeTaskDefinition.addContainer(SMOKE_CONTAINER_NAME, {
      image: ecs.ContainerImage.fromAsset(props.smokeDirectory ?? path.join(REPO_ROOT, 'infra', 'smoke'), {
        platform: assetPlatform(config.tasks.architecture),
      }),
      essential: true,
      logging: ecs.LogDrivers.awsLogs({ logGroup: this.logGroup, streamPrefix: 'smoke' }),
      environment: {
        SUMO_SIM_BUCKET: bucket.bucketName,
        SMOKE_EGRESS_HOST: config.smoke.egressHost,
        SMOKE_EGRESS_PORT: String(config.smoke.egressPort),
        SMOKE_TIMEOUT_S: String(config.smoke.timeoutS),
        AWS_REGION: stack.region,
      },
    });

    // Simulation task definitions, once M2's image exists (D5).
    const simDirectory = props.simDirectory ?? path.join(REPO_ROOT, 'sim');
    if (fs.existsSync(path.join(simDirectory, 'Dockerfile'))) {
      checkImagePlatform(config.stage, config.tasks.architecture, simDirectory);
      const common = {
        architecture: config.tasks.architecture,
        imageDirectory: simDirectory,
        taskRole,
        executionRole,
        logGroup: this.logGroup,
        environment: { SUMO_SIM_BUCKET: bucket.bucketName, AWS_REGION: stack.region },
      };
      this.sessionTaskDefinition = new SimTaskDefinition(this, 'Session', {
        ...common,
        // M4 design §4.1: every session task stops itself before the study runner's state times out (R3.5).
        environment: { ...common.environment, SIMKIT_DEADLINE_S: String(runDeadlineSeconds(config)) },
        kind: 'session',
        family: resourceName(stage, 'session'),
        size: config.tasks.session,
      }).taskDefinition;
      if (config.tasks.world) {
        this.worldTaskDefinition = new SimTaskDefinition(this, 'World', {
          ...common,
          kind: 'world',
          family: resourceName(stage, 'world'),
          size: config.tasks.world,
        }).taskDefinition;
      }
    }

    new CfnOutput(this, 'ClusterName', { value: this.cluster.clusterName });
    new CfnOutput(this, 'TaskLogGroupName', { value: this.logGroup.logGroupName });
    new CfnOutput(this, 'SmokeTaskDefinitionArn', { value: this.smokeTaskDefinition.taskDefinitionArn });
    if (this.sessionTaskDefinition) new CfnOutput(this, 'SessionTaskDefinitionArn', { value: this.sessionTaskDefinition.taskDefinitionArn });
    if (this.worldTaskDefinition) new CfnOutput(this, 'WorldTaskDefinitionArn', { value: this.worldTaskDefinition.taskDefinitionArn });
  }
}
