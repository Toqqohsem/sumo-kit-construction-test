import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { budgetWanted, CostStack } from '../lib/cost-stack';
import { projectStackProps } from '../lib/project-stack';
import { fixtureConfig } from './helpers';

function synth(): { stack: CostStack; t: Template } {
  const app = new App();
  const config = fixtureConfig();
  const stack = new CostStack(app, 'Cost', projectStackProps(config, 'cost', 'cost', config.budget.region));
  return { stack, t: Template.fromStack(stack) };
}

describe('cost stack', () => {
  const { stack, t } = synth();

  test('the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10)', () => {
    expect(stack.region).toBe('ap-southeast-1');
  });

  test('one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1)', () => {
    t.resourceCountIs('AWS::Budgets::Budget', 1);
    t.hasResourceProperties('AWS::Budgets::Budget', {
      Budget: {
        BudgetName: 'sumo-sim-test-monthly',
        BudgetType: 'COST',
        TimeUnit: 'MONTHLY',
        BudgetLimit: { Amount: 200, Unit: 'USD' },
      },
    });
  });

  test('the budget is filtered on the project tag (R7.1)', () => {
    t.hasResourceProperties('AWS::Budgets::Budget', { Budget: { CostFilters: { TagKeyValue: ['user:project$sumo-sim'] } } });
  });

  test('two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1)', () => {
    const [b] = Object.values<any>(t.findResources('AWS::Budgets::Budget'));
    expect(b.Properties.NotificationsWithSubscribers).toEqual(
      [100, 200].map((threshold) => ({
        Notification: { NotificationType: 'ACTUAL', ComparisonOperator: 'GREATER_THAN', Threshold: threshold, ThresholdType: 'ABSOLUTE_VALUE' },
        Subscribers: [{ SubscriptionType: 'EMAIL', Address: 'budget@example.com' }],
      })),
    );
  });

  test('the budget is the only resource in its stack (R7.2, D4)', () => {
    expect(Object.values<any>(t.toJSON().Resources).map((r) => r.Type)).toEqual(['AWS::Budgets::Budget']);
  });

  test('no cost stack is wanted when the email is null or the budget is disabled (design §9)', () => {
    expect(budgetWanted(fixtureConfig())).toBe(true);
    expect(budgetWanted(fixtureConfig((r) => { r.budget.email = null; r.alerts.email = 'alerts@example.com'; }))).toBe(false);
    expect(budgetWanted(fixtureConfig((r) => (r.budget.enabled = false)))).toBe(false);
    expect(() => new CostStack(new App(), 'Cost', projectStackProps(fixtureConfig((r) => { r.budget.email = null; r.alerts.email = 'alerts@example.com'; }), 'cost', 'cost'))).toThrow(
      /needs budget\.email/,
    );
  });
});
