/**
 * Names and tags (design §4, R2.1, R2.2).
 *
 * Physical names are set only where another module or Ahmad's scripts must find the resource.
 * Everything else keeps the name CloudFormation generates, which starts with the stack name
 * (`sumo-sim-<stage>-<stack>`), so it carries the prefix too.
 */
import { IConstruct } from 'constructs';
import { Aspects, CfnResource, IAspect, TagManager, Tags } from 'aws-cdk-lib';
import { StageConfig } from './config';

export const PROJECT = 'sumo-sim';
/** Glue forbids hyphens in database names (aws.md › Data; OQ-8 keeps one database). */
export const GLUE_DATABASE = 'sumo_sim';

/** `sumo-sim-<stage>`: the start of every stack name and every physical name M1 sets. */
export function prefix(stage: string): string {
  return `${PROJECT}-${stage}`;
}

/** `sumo-sim-<stage>-<part>`, for example `sumo-sim-dev-cluster`. */
export function resourceName(stage: string, part: string): string {
  if (!/^[a-z0-9][a-z0-9-]*$/.test(part)) throw new Error(`resource name part "${part}" must be lowercase letters, digits and hyphens`);
  return `${prefix(stage)}-${part}`;
}

/** The stack name for one concern, for example `sumo-sim-dev-network`. */
export function stackName(stage: string, concern: string): string {
  return resourceName(stage, concern);
}

/** The bucket, as FS › Architecture › Storage layout writes it: `sumo-sim-<account>-<region>`. */
export function bucketName(account: string, region: string): string {
  return `${PROJECT}-${account}-${region}`;
}

/** The project tags every taggable resource carries (aws.md › CDK). */
export function projectTags(config: StageConfig): Record<string, string> {
  return { project: PROJECT, stage: config.stage, owner: config.tags.owner };
}

/**
 * CloudFormation types that take Tags but that CDK sometimes creates as raw CfnResources, which
 * Tags.of() skips. CDK's own custom-resource providers do this: restrictDefaultSecurityGroup adds a
 * Lambda function and its role that way.
 */
export const RAW_TAGGABLE_TYPES: ReadonlySet<string> = new Set(['AWS::IAM::Role', 'AWS::Lambda::Function']);

/** Tags the raw CfnResources that Tags.of() cannot reach (R2.2). */
class TagRawResources implements IAspect {
  constructor(private readonly tags: Record<string, string>) {}

  visit(node: IConstruct): void {
    if (!(node instanceof CfnResource) || !RAW_TAGGABLE_TYPES.has(node.cfnResourceType)) return;
    if (TagManager.isTaggable(node) || TagManager.isTaggableV2(node)) return; // Tags.of() handles these
    node.addPropertyOverride(
      'Tags',
      Object.entries(this.tags)
        .sort(([a], [b]) => a.localeCompare(b))
        .map(([Key, Value]) => ({ Key, Value })),
    );
  }
}

/** Apply the project tags to everything under `scope` (normally the whole app). */
export function applyTags(scope: IConstruct, config: StageConfig): void {
  const tags = projectTags(config);
  for (const [key, value] of Object.entries(tags)) Tags.of(scope).add(key, value);
  Aspects.of(scope).add(new TagRawResources(tags));
}
