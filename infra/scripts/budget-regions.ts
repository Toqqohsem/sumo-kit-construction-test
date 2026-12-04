/**
 * Asks CDK's bundled, offline CloudFormation validator which Regions offer AWS::Budgets::Budget
 * (OQ-10; docs/60-evidence/m1-infra-baseline.md, task 10). No AWS call: aws-cdk-lib validates each
 * synthesized template against registry data shipped in @aws/cloudformation-validate.
 *
 * Usage, from infra/: npx ts-node --prefer-ts-exts scripts/budget-regions.ts
 * The Regions and the account below are inputs to the probe, not configuration.
 */
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { App, Stack } from 'aws-cdk-lib';
import * as budgets from 'aws-cdk-lib/aws-budgets';

const REGIONS = ['ap-southeast-5', 'ap-southeast-1', 'ap-southeast-3', 'ap-southeast-7', 'ap-east-1', 'us-east-1'];
const validatorVersion = JSON.parse(
  fs.readFileSync(path.join(require.resolve('aws-cdk-lib/package.json'), '..', 'node_modules', '@aws', 'cloudformation-validate', 'package.json'), 'utf8'),
).version;
console.log(`aws-cdk-lib ${require('aws-cdk-lib/package.json').version}, @aws/cloudformation-validate ${validatorVersion}`);

for (const region of REGIONS) {
  const outdir = fs.mkdtempSync(path.join(os.tmpdir(), `budget-probe-${region}-`));
  const app = new App({ outdir });
  const stack = new Stack(app, 'Probe', { env: { account: '111111111111', region } });
  new budgets.CfnBudget(stack, 'Budget', { budget: { budgetType: 'COST', timeUnit: 'MONTHLY', budgetLimit: { amount: 1, unit: 'USD' } } });
  const messages: string[] = [];
  const original = console.error;
  console.error = (...args: unknown[]) => messages.push(args.join(' '));
  try {
    app.synth();
  } finally {
    console.error = original;
    fs.rmSync(outdir, { recursive: true, force: true });
  }
  const hit = messages.join('\n').match(/Resource type 'AWS::Budgets::Budget' does not exist in '[^']+'/);
  console.log(`${region.padEnd(15)} ${hit ? `not offered: ${hit[0]}` : 'offered'}`);
}
