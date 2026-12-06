/**
 * Builds the M1 app (design §1). bin/sumo-sim.ts calls this; the tests call it too.
 *
 *   sumo-sim-<stage>-network    VPC, isolated subnets, endpoints, security groups
 *   sumo-sim-<stage>-data       bucket, Glue database and tables, Athena workgroup
 *   sumo-sim-<stage>-compute    cluster, task log group, task role, execution role, task definitions
 *   sumo-sim-<stage>-capacity   capacity provider association (FARGATE, + FARGATE_SPOT when enabled)
 *   sumo-sim-<stage>-workflow   study runner state machine, expand and summary Lambdas, alerts (M4)
 *   sumo-sim-<stage>-cost       budget, in budget.region (only when budget.enabled and an email is set)
 *   sumo-sim-<stage>-bootstrap  GitHub OIDC deploy role (only with -c bootstrap=true; Ahmad deploys it)
 */
import { App, Annotations } from 'aws-cdk-lib';
import { BootstrapStack } from './bootstrap-stack';
import { CapacityStack } from './capacity-stack';
import { ComputeStack } from './compute-stack';
import { StageConfig } from './config';
import { budgetWanted, CostStack } from './cost-stack';
import { DataStack } from './data-stack';
import { applyTags } from './naming';
import { NetworkStack } from './network-stack';
import { projectStackProps } from './project-stack';
import { WorkflowStack } from './workflow-stack';

export interface BuildOptions {
  /** Add the bootstrap stack (R6.5). Only Ahmad's one-time deploy sets this. */
  readonly bootstrap: boolean;
  /** Overrides for tests: the simulation image folder and the schema locations. */
  readonly simDirectory?: string;
  readonly tableSchemaDir?: string;
  readonly runRecordSchemaFile?: string | null;
}

export interface SumoSimStacks {
  readonly network: NetworkStack;
  readonly data: DataStack;
  readonly compute: ComputeStack;
  readonly capacity: CapacityStack;
  readonly workflow: WorkflowStack;
  readonly cost?: CostStack;
  readonly bootstrap?: BootstrapStack;
}

export function buildApp(app: App, config: StageConfig, options: BuildOptions): SumoSimStacks {
  const network = new NetworkStack(app, 'Network', projectStackProps(config, 'network', 'VPC, isolated subnets, endpoints, security groups'));
  const data = new DataStack(app, 'Data', {
    ...projectStackProps(config, 'data', 'bucket, Glue database and tables, Athena workgroup'),
    tableSchemaDir: options.tableSchemaDir,
    runRecordSchemaFile: options.runRecordSchemaFile,
  });
  const compute = new ComputeStack(app, 'Compute', {
    ...projectStackProps(config, 'compute', 'ECS cluster, task roles, task definitions'),
    network,
    data,
    simDirectory: options.simDirectory,
  });
  const capacity = new CapacityStack(app, 'Capacity', {
    ...projectStackProps(config, 'capacity', 'cluster capacity providers'),
    compute,
  });
  const workflow = new WorkflowStack(app, 'Workflow', {
    ...projectStackProps(config, 'workflow', 'study runner state machine, expand and summary Lambdas, alerts'),
    network,
    data,
    compute,
  });

  let cost: CostStack | undefined;
  if (budgetWanted(config)) {
    cost = new CostStack(app, 'Cost', projectStackProps(config, 'cost', 'monthly cost budget on the project tag', config.budget.region));
  } else {
    Annotations.of(app).addWarningV2(
      'sumo-sim:noBudget',
      `config/${config.stage}.json: the cost stack is left out (budget.enabled is false or budget.email is null), so there is no budget alarm`,
    );
  }

  const bootstrap = options.bootstrap
    ? new BootstrapStack(app, 'Bootstrap', projectStackProps(config, 'bootstrap', 'GitHub OIDC deploy role'))
    : undefined;

  applyTags(app, config);
  return { network, data, compute, capacity, workflow, cost, bootstrap };
}
