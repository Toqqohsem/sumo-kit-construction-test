import { App, Stack } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { applyTags, bucketName, GLUE_DATABASE, prefix, projectTags, resourceName, stackName } from '../lib/naming';
import { fixtureConfig } from './helpers';

describe('names and tags', () => {
  test('prefixes follow sumo-sim-<stage>', () => {
    expect(prefix('dev')).toBe('sumo-sim-dev');
    expect(resourceName('dev', 'cluster')).toBe('sumo-sim-dev-cluster');
    expect(resourceName('dev', 'task-exec')).toBe('sumo-sim-dev-task-exec');
    expect(stackName('dev', 'network')).toBe('sumo-sim-dev-network');
  });

  test('a name part with upper case, spaces or underscores is refused', () => {
    expect(() => resourceName('dev', 'Cluster')).toThrow(/must be lowercase letters, digits and hyphens/);
    expect(() => resourceName('dev', 'my part')).toThrow();
    expect(() => resourceName('dev', 'a_b')).toThrow();
  });

  test('the Glue database uses an underscore, because Glue forbids hyphens', () => {
    expect(GLUE_DATABASE).toBe('sumo_sim');
  });

  test('the bucket name is sumo-sim-<account>-<region>', () => {
    expect(bucketName('111111111111', 'ap-southeast-5')).toBe('sumo-sim-111111111111-ap-southeast-5');
  });

  test('project tags carry project, stage and owner from config', () => {
    expect(projectTags(fixtureConfig())).toEqual({ project: 'sumo-sim', stage: 'test', owner: 'ahmad' });
  });

  test('applyTags reaches a resource deep in the tree', () => {
    const app = new App();
    const stack = new Stack(app, 'S');
    new sqs.Queue(stack, 'Q');
    applyTags(app, fixtureConfig());
    Template.fromStack(stack).hasResourceProperties('AWS::SQS::Queue', {
      Tags: [
        { Key: 'owner', Value: 'ahmad' },
        { Key: 'project', Value: 'sumo-sim' },
        { Key: 'stage', Value: 'test' },
      ],
    });
  });
});
