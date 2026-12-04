import * as path from 'node:path';
import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { StageConfig } from '../lib/config';
import { CapacityStack } from '../lib/capacity-stack';
import { ComputeStack } from '../lib/compute-stack';
import { DataStack } from '../lib/data-stack';
import { NetworkStack } from '../lib/network-stack';
import { projectStackProps } from '../lib/project-stack';
import { FIXTURES, fixtureConfig } from './helpers';

function synth(config: StageConfig): Template {
  const app = new App();
  const network = new NetworkStack(app, 'Network', projectStackProps(config, 'network', 'network'));
  const data = new DataStack(app, 'Data', projectStackProps(config, 'data', 'data'));
  const compute = new ComputeStack(app, 'Compute', {
    ...projectStackProps(config, 'compute', 'compute'),
    network,
    data,
    simDirectory: path.join(FIXTURES, 'sim'),
  });
  const stack = new CapacityStack(app, 'Capacity', { ...projectStackProps(config, 'capacity', 'capacity'), compute });
  return Template.fromStack(stack);
}

describe('capacity stack', () => {
  test('fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2)', () => {
    const t = synth(fixtureConfig((r) => (r.fargateSpot = true)));
    t.resourceCountIs('AWS::ECS::ClusterCapacityProviderAssociations', 1);
    t.hasResourceProperties('AWS::ECS::ClusterCapacityProviderAssociations', {
      CapacityProviders: ['FARGATE', 'FARGATE_SPOT'],
      DefaultCapacityProviderStrategy: [],
    });
  });

  test('fargateSpot: false associates FARGATE only (R5.2, OQ-14)', () => {
    const t = synth(fixtureConfig((r) => (r.fargateSpot = false)));
    t.hasResourceProperties('AWS::ECS::ClusterCapacityProviderAssociations', { CapacityProviders: ['FARGATE'] });
  });

  test('the default strategy is empty, so every RunTask must name its capacity (design §8)', () => {
    const t = synth(fixtureConfig());
    const [assoc] = Object.values<any>(t.findResources('AWS::ECS::ClusterCapacityProviderAssociations'));
    expect(assoc.Properties.DefaultCapacityProviderStrategy).toEqual([]);
  });

  test('the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4)', () => {
    const t = synth(fixtureConfig());
    expect(Object.values<any>(t.toJSON().Resources).map((r) => r.Type)).toEqual(['AWS::ECS::ClusterCapacityProviderAssociations']);
  });
});
