/**
 * Capacity stack (design §8; R5.2, R5.3, D4).
 *
 * The cluster's capacity providers, in a stack of their own: FARGATE always, FARGATE_SPOT only while
 * `fargateSpot` is true. Fargate Spot is not confirmed in the stage Region, so if associating it fails,
 * only this stack rolls back. No default strategy: every RunTask names its capacity (M4: Spot first,
 * then FARGATE), so the on-demand path never depends on Spot.
 */
import * as ecs from 'aws-cdk-lib/aws-ecs';
import { Construct } from 'constructs';
import { ComputeStack } from './compute-stack';
import { ProjectStack, ProjectStackProps } from './project-stack';

export interface CapacityStackProps extends ProjectStackProps {
  readonly compute: ComputeStack;
}

export class CapacityStack extends ProjectStack {
  readonly associations: ecs.CfnClusterCapacityProviderAssociations;

  constructor(scope: Construct, id: string, props: CapacityStackProps) {
    super(scope, id, props);
    const providers = props.config.fargateSpot ? ['FARGATE', 'FARGATE_SPOT'] : ['FARGATE'];
    this.associations = new ecs.CfnClusterCapacityProviderAssociations(this, 'CapacityProviders', {
      cluster: props.compute.cluster.clusterName,
      capacityProviders: providers,
      defaultCapacityProviderStrategy: [],
    });
  }
}
