import { execFileSync } from 'node:child_process';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { App, CfnResource, Stack, TagManager } from 'aws-cdk-lib';
import { buildApp, SumoSimStacks } from '../lib/app';
import { loadConfig, StageConfig, WAF_ONLY_REGION } from '../lib/config';
import { checkTemplate } from '../lib/guardrails';
import { RAW_TAGGABLE_TYPES } from '../lib/naming';

const INFRA = path.resolve(__dirname, '..');
const dev: StageConfig = loadConfig('dev');

function synthDev(bootstrap: boolean): { app: App; stacks: SumoSimStacks; all: Stack[] } {
  const app = new App();
  const stacks = buildApp(app, dev, { bootstrap });
  return { app, stacks, all: app.node.children.filter((c): c is Stack => Stack.isStack(c)) };
}

const withBootstrap = synthDev(true);
const withoutBootstrap = synthDev(false);
const assembly = withBootstrap.app.synth();
const templateOf = (s: Stack) => assembly.getStackByName(s.stackName).template;

/** The tags a resource carries in its template, from a list of {Key, Value} or a map. */
function templateTags(props: any, propName: string): Record<string, string> {
  const t = props?.[propName];
  if (Array.isArray(t)) return Object.fromEntries(t.map((x: any) => [x.Key, x.Value]));
  if (t && typeof t === 'object') return t;
  return {};
}

/** Where each resource type keeps its physical name, when M1 sets one (design §4). */
const NAME_OF: Record<string, (p: any) => string | undefined> = {
  'AWS::S3::Bucket': (p) => p.BucketName,
  'AWS::ECS::Cluster': (p) => p.ClusterName,
  'AWS::ECS::TaskDefinition': (p) => p.Family,
  'AWS::Logs::LogGroup': (p) => p.LogGroupName,
  'AWS::IAM::Role': (p) => p.RoleName,
  'AWS::Lambda::Function': (p) => p.FunctionName,
  'AWS::Athena::WorkGroup': (p) => p.Name,
  'AWS::Glue::Database': (p) => p.DatabaseInput?.Name,
  'AWS::Budgets::Budget': (p) => p.Budget?.BudgetName,
  'AWS::EC2::SecurityGroup': (p) => p.GroupName,
  'AWS::StepFunctions::StateMachine': (p) => p.StateMachineName,
  'AWS::SNS::Topic': (p) => p.TopicName,
  'AWS::Events::Rule': (p) => p.Name,
};

/**
 * A name starts with the project prefix. The one allowance (OQ-21, P8): aws.md › Workflows fixes the Step
 * Functions log group path /aws/vendedlogs/states/, so the prefix may follow exactly that path.
 */
function hasProjectPrefix(name: string, stage: string): boolean {
  return /^\/?sumo[-_]sim([-_/]|$)/.test(name) || name.startsWith(`/aws/vendedlogs/states/sumo-sim-${stage}-`);
}

describe('the dev app', () => {
  test('every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2)', () => {
    expect(withoutBootstrap.all.map((s) => s.stackName)).toEqual([
      'sumo-sim-dev-network',
      'sumo-sim-dev-data',
      'sumo-sim-dev-compute',
      'sumo-sim-dev-capacity',
      'sumo-sim-dev-workflow',
      'sumo-sim-dev-cost',
    ]);
    const asm = withoutBootstrap.app.synth();
    for (const s of withoutBootstrap.all) expect(asm.getStackByName(s.stackName).template.Resources).toBeDefined();
  });

  test('with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)', () => {
    expect(withBootstrap.all.map((s) => s.stackName)).toContain('sumo-sim-dev-bootstrap');
    // README §5 step 6 selects the stack by this construct id: the CDK CLI matches ids, not stack names.
    expect(withBootstrap.stacks.bootstrap!.node.id).toBe('Bootstrap');
    expect(withBootstrap.stacks.bootstrap!.artifactId).toBe('Bootstrap');
    expect(withBootstrap.all).toHaveLength(7);
    expect(withoutBootstrap.stacks.bootstrap).toBeUndefined();
  });

  test('every stack passes every guardrail (R9.1)', () => {
    for (const s of withBootstrap.all) expect([s.stackName, checkTemplate(templateOf(s))]).toEqual([s.stackName, []]);
  });

  test('no stack needs a context lookup (R1.5)', () => {
    expect(assembly.manifest.missing ?? []).toEqual([]);
    expect(fs.existsSync(path.join(INFRA, 'cdk.context.json'))).toBe(false);
  });

  test('every stack uses the project qualifier sumosim (OQ-2)', () => {
    for (const s of withBootstrap.all) {
      expect(templateOf(s).Parameters.BootstrapVersion.Default).toBe('/cdk-bootstrap/sumosim/version');
    }
  });

  test('every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10)', () => {
    for (const s of withBootstrap.all) {
      expect(s.region).not.toBe(WAF_ONLY_REGION);
      expect(s.account).toBe(dev.account);
      expect(s.region).toBe(s.stackName.endsWith('-cost') ? dev.budget.region : dev.region);
    }
  });

  test('every taggable resource carries project, stage and owner, raw CfnResources included (R2.2)', () => {
    let checked = 0;
    const missing: string[] = [];
    for (const s of withBootstrap.all) {
      const resources = templateOf(s).Resources;
      for (const c of s.node.findAll()) {
        if (!(c instanceof CfnResource) || Stack.of(c) !== s) continue;
        let prop: string | undefined;
        if (TagManager.isTaggable(c)) prop = c.tags.tagPropertyName;
        else if (TagManager.isTaggableV2(c)) prop = c.cdkTagManager.tagPropertyName;
        else if (RAW_TAGGABLE_TYPES.has(c.cfnResourceType)) prop = 'tags';
        if (!prop) continue;
        const id = s.getLogicalId(c);
        const tags = templateTags(resources[id]?.Properties, prop[0].toUpperCase() + prop.slice(1));
        checked += 1;
        for (const [k, v] of Object.entries({ project: 'sumo-sim', stage: 'dev', owner: 'ahmad' })) {
          if (tags[k] !== v) missing.push(`${s.stackName}/${id} (${c.cfnResourceType}): ${k}`);
        }
      }
    }
    expect(missing).toEqual([]);
    // VPC, subnets, route tables, endpoints, security groups, the custom-resource Lambda and role, bucket,
    // workgroup, cluster, log group, task and execution roles, task definitions, budget, OIDC provider, deploy role.
    expect(checked).toBeGreaterThanOrEqual(24);
  });

  test('every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)', () => {
    const wrong: string[] = [];
    for (const s of withBootstrap.all) {
      if (!s.stackName.startsWith('sumo-sim-dev-')) wrong.push(`stack ${s.stackName}`);
      for (const [id, r] of Object.entries<any>(templateOf(s).Resources)) {
        const name = NAME_OF[r.Type]?.(r.Properties ?? {});
        if (name === undefined) continue; // CloudFormation names it after the stack, which carries the prefix
        const plain = typeof name === 'string' ? name : JSON.stringify(name);
        if (!hasProjectPrefix(plain, 'dev')) wrong.push(`${s.stackName}/${id}: ${plain}`);
      }
    }
    expect(wrong).toEqual([]);
  });

  test('the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)', () => {
    expect(hasProjectPrefix('/aws/vendedlogs/states/sumo-sim-dev-study-runner', 'dev')).toBe(true);
    expect(hasProjectPrefix('/aws/vendedlogs/states/other-project', 'dev')).toBe(false);
    expect(hasProjectPrefix('/aws/vendedlogs/states/sumo-sim-prod-x', 'dev')).toBe(false);
    expect(hasProjectPrefix('/aws/lambda/sumo-sim-dev-expand', 'dev')).toBe(false);
    expect(hasProjectPrefix('/sumo-sim/dev/lambda/expand', 'dev')).toBe(true);
  });

  test('the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database', () => {
    const data = withBootstrap.stacks.data;
    const tables = Object.values<any>(templateOf(data).Resources).filter((r) => r.Type === 'AWS::Glue::Table');
    expect(tables.map((t) => t.Properties.TableInput.Name).sort()).toEqual(['conflicts', 'edgedata', 'gate_queue', 'runs', 'stats', 'tripinfo']);
    for (const t of tables) expect(t.Properties.DatabaseName).toBe('sumo_sim');
  });

  test('no account id, ARN or Region literal in lib/ or bin/ (R1.3)', () => {
    const files = ['lib', 'bin'].flatMap((d) =>
      (fs.readdirSync(path.join(INFRA, d), { recursive: true }) as string[]).filter((f) => f.endsWith('.ts')).map((f) => path.join(INFRA, d, f)),
    );
    expect(files.length).toBeGreaterThan(10);
    const literal = /\b\d{12}\b|arn:aws|\b(?:us|eu|ap|sa|ca|me|af|il|mx)-(?:north|south|east|west|central|northeast|southeast|northwest|southwest)-\d\b/;
    const hits = files.flatMap((f) =>
      fs
        .readFileSync(f, 'utf8')
        .split('\n')
        .map((line, i) => [line, i] as const)
        .filter(([line]) => literal.test(line))
        .map(([line, i]) => `${path.relative(INFRA, f)}:${i + 1}: ${line.trim()}`),
    );
    expect(hits).toEqual([]);
  });

  test('bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4)', () => {
    const out = fs.mkdtempSync(path.join(os.tmpdir(), 'sumo-sim-synth-'));
    const run = (context: object) =>
      execFileSync(process.execPath, ['-r', 'ts-node/register', 'bin/sumo-sim.ts'], {
        cwd: INFRA,
        env: { ...process.env, CDK_CONTEXT_JSON: JSON.stringify(context), CDK_OUTDIR: out, TS_NODE_TRANSPILE_ONLY: 'true' },
        stdio: 'pipe',
        encoding: 'utf8',
      });
    try {
      run({ stage: 'dev' });
      const manifest = JSON.parse(fs.readFileSync(path.join(out, 'manifest.json'), 'utf8'));
      const stacks = Object.entries<any>(manifest.artifacts)
        .filter(([, a]) => a.type === 'aws:cloudformation:stack')
        .map(([, a]) => a.properties.stackName);
      expect(stacks.sort()).toEqual(['sumo-sim-dev-capacity', 'sumo-sim-dev-compute', 'sumo-sim-dev-cost', 'sumo-sim-dev-data',
        'sumo-sim-dev-network', 'sumo-sim-dev-workflow']);
      let error: any;
      try {
        run({ stage: 'nostage' });
      } catch (e) {
        error = e;
      }
      expect(error?.status).toBe(1);
      expect(String(error?.stderr)).toContain('config/nostage.json: (file): not found');
    } finally {
      fs.rmSync(out, { recursive: true, force: true });
    }
  });
});
