/**
 * Fargate task definitions for the simulation image (design §7, R5.4–R5.6, R5.8, D5).
 *
 * `session` runs at the session size from config; `world` (when config sets a size) is on-demand only,
 * which its name and its `launch=on-demand` tag say. Both run M2's image, which CDK builds from `sim/`
 * as a Docker asset. No command: M4 passes S3 pointers per run (FS › How a study runs, step 3).
 */
import { Tags } from 'aws-cdk-lib';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';
import { Architecture, TaskSize } from '../config';
import { assetPlatform } from './platform';

export type SimTaskKind = 'session' | 'world';

export interface SimTaskDefinitionProps {
  readonly kind: SimTaskKind;
  readonly family: string;
  readonly size: TaskSize;
  readonly architecture: Architecture;
  /** The folder holding the simulation Dockerfile (`sim/`). */
  readonly imageDirectory: string;
  readonly taskRole: iam.IRole;
  readonly executionRole: iam.IRole;
  readonly logGroup: logs.ILogGroup;
  readonly environment: Record<string, string>;
}

export const SIM_CONTAINER_NAME = 'sim';

export class SimTaskDefinition extends Construct {
  readonly taskDefinition: ecs.FargateTaskDefinition;

  constructor(scope: Construct, id: string, props: SimTaskDefinitionProps) {
    super(scope, id);
    this.taskDefinition = new ecs.FargateTaskDefinition(this, 'TaskDefinition', {
      family: props.family,
      cpu: props.size.cpu,
      memoryLimitMiB: props.size.memoryMiB,
      runtimePlatform: {
        cpuArchitecture: ecs.CpuArchitecture.of(props.architecture),
        operatingSystemFamily: ecs.OperatingSystemFamily.LINUX,
      },
      taskRole: props.taskRole,
      executionRole: props.executionRole,
    });
    this.taskDefinition.addContainer(SIM_CONTAINER_NAME, {
      image: ecs.ContainerImage.fromAsset(props.imageDirectory, { platform: assetPlatform(props.architecture) }),
      essential: true,
      logging: ecs.LogDrivers.awsLogs({ logGroup: props.logGroup, streamPrefix: props.kind }),
      environment: props.environment,
    });
    if (props.kind === 'world') Tags.of(this.taskDefinition).add('launch', 'on-demand');
  }
}
