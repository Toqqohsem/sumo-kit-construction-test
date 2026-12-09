#!/usr/bin/env node
/**
 * The M1 CDK app (design §1). Usage:
 *   npx cdk synth -c stage=dev                     every stack but the bootstrap stack (what CI deploys)
 *   npx cdk deploy -c stage=dev -c bootstrap=true --toolkit-stack-name CDKToolkit-sumosim Bootstrap
 *                                                  Ahmad only (README §5 step 6); the CLI selects by construct id
 *
 * The stage config is infra/config/<stage>.json. A bad config stops synthesis with the field named (R1.4).
 */
import { App } from 'aws-cdk-lib';
import { buildApp } from '../lib/app';
import { ConfigError, loadConfig } from '../lib/config';

const app = new App();
const stage = app.node.tryGetContext('stage');
if (typeof stage !== 'string' || stage.length === 0) {
  console.error('sumo-sim: pass the stage, for example: npx cdk synth -c stage=dev');
  process.exit(1);
}
const bootstrap = String(app.node.tryGetContext('bootstrap') ?? 'false') === 'true';

try {
  buildApp(app, loadConfig(stage), { bootstrap });
} catch (e) {
  if (e instanceof ConfigError) {
    console.error(`sumo-sim: the stage config is not valid:\n${e.message}`);
    process.exit(1);
  }
  throw e;
}
