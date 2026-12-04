/**
 * The base for every M1 stack: name, environment, synthesizer and Availability Zones from config.
 *
 * - Stack name `sumo-sim-<stage>-<concern>`, so every name CloudFormation generates carries the prefix (R2.1).
 * - `env` from config (R1.1). A null account falls back to the deploy credentials' account (OQ-1).
 * - `DefaultStackSynthesizer` with the project qualifier, so assets and deploy roles are this project's own
 *   bootstrap resources in the shared account (OQ-2, R6.4).
 * - `availabilityZones` returns the configured zones, so nothing ever asks AWS for them (R1.5).
 */
import { DefaultStackSynthesizer, Stack, StackProps } from 'aws-cdk-lib';
import { Construct } from 'constructs';
import { StageConfig } from './config';
import { stackName } from './naming';

export interface ProjectStackProps extends StackProps {
  readonly config: StageConfig;
}

/**
 * Props for one M1 stack. `region` defaults to the stage Region; only the cost stack passes another
 * (`budget.region`, OQ-10).
 */
export function projectStackProps(config: StageConfig, concern: string, description: string, region: string = config.region): ProjectStackProps {
  return {
    config,
    stackName: stackName(config.stage, concern),
    description: `sumo-sim ${config.stage}: ${description}`,
    env: { account: config.account ?? process.env.CDK_DEFAULT_ACCOUNT, region },
    synthesizer: new DefaultStackSynthesizer({ qualifier: config.cdkQualifier }),
  };
}

export class ProjectStack extends Stack {
  readonly config: StageConfig;

  constructor(scope: Construct, id: string, props: ProjectStackProps) {
    super(scope, id, props);
    this.config = props.config;
  }

  /** The zones from config. The default getter would run a context lookup once the env is concrete. */
  override get availabilityZones(): string[] {
    return [...this.config.availabilityZones];
  }
}
