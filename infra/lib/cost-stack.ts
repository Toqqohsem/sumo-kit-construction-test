/**
 * Cost stack (design §9; R7.1, R7.2, D4, OQ-10).
 *
 * A monthly cost budget filtered on the project tag, alerting the configured email when actual spend
 * crosses each configured limit (USD 100 and 200 in dev). In a stack of its own, deployed to
 * `budget.region`: CloudFormation does not offer AWS::Budgets::Budget in the stage Region, so AGENTS §1
 * puts it in the nearest Region that has it (OQ-10). A failure here rolls back nothing else (D4).
 *
 * Tag filter: `CostFilters.TagKeyValue = ["user:project$sumo-sim"]`, the documented Budgets form.
 * The pinned aws-cdk-lib also offers `FilterExpression`, but the tag-key form it expects could not be
 * confirmed without an AWS call, so the documented form is used (docs/50).
 *
 * The budget sees spend only after `project` is activated as a cost allocation tag (design §14).
 */
import * as budgets from 'aws-cdk-lib/aws-budgets';
import { Construct } from 'constructs';
import { StageConfig } from './config';
import { PROJECT, resourceName } from './naming';
import { ProjectStack, ProjectStackProps } from './project-stack';

/** True when config asks for a budget and names someone to tell (design §9). */
export function budgetWanted(config: StageConfig): boolean {
  return config.budget.enabled && config.budget.email !== null;
}

export class CostStack extends ProjectStack {
  readonly budget: budgets.CfnBudget;

  constructor(scope: Construct, id: string, props: ProjectStackProps) {
    super(scope, id, props);
    const { config } = props;
    if (!config.budget.email) throw new Error('CostStack needs budget.email; the app leaves this stack out when it is null');
    const email = config.budget.email;
    const limits = config.budget.limitsUsd;

    this.budget = new budgets.CfnBudget(this, 'MonthlyBudget', {
      budget: {
        budgetName: resourceName(config.stage, 'monthly'),
        budgetType: 'COST',
        timeUnit: 'MONTHLY',
        budgetLimit: { amount: Math.max(...limits), unit: 'USD' },
        costFilters: { TagKeyValue: [`user:project$${PROJECT}`] },
      },
      notificationsWithSubscribers: limits.map((limit) => ({
        notification: {
          notificationType: 'ACTUAL',
          comparisonOperator: 'GREATER_THAN',
          threshold: limit,
          thresholdType: 'ABSOLUTE_VALUE',
        },
        subscribers: [{ subscriptionType: 'EMAIL', address: email }],
      })),
    });
  }
}
