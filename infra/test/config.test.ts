import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { alertEmail, ConfigError, loadConfig, maxConcurrency, runDeadlineSeconds, validate } from '../lib/config';
import { fixtureConfig, rawFixture } from './helpers';

/** Run validate on a broken copy of the fixture and return the error lines. */
function problemsFor(change: (raw: Record<string, any>) => void): string[] {
  const raw = rawFixture();
  change(raw);
  try {
    validate(raw, 'test');
  } catch (e) {
    expect(e).toBeInstanceOf(ConfigError);
    return [...(e as ConfigError).problems];
  }
  throw new Error('expected validate() to fail');
}

describe('stage config', () => {
  test('the fixture validates', () => {
    const c = fixtureConfig();
    expect(c.account).toBe('111111111111');
    expect(c.region).toBe('ap-southeast-5');
    expect(c.availabilityZones).toEqual(['ap-southeast-5a', 'ap-southeast-5b']);
    expect(c.tasks.world).toBeNull();
  });

  test('the committed dev config validates and carries the answers from the spec review', () => {
    const c = loadConfig('dev');
    expect(c.stage).toBe('dev');
    expect(c.account).toMatch(/^\d{12}$/); // OQ-1: committed
    expect(c.cdkQualifier).toBe('sumosim'); // OQ-2
    expect(c.github.oidcProvider).toBe('create'); // OQ-3
    expect(c.tasks.architecture).toBe('X86_64'); // OQ-11
    expect(c.vpcCidr).toBe('10.0.0.0/16'); // OQ-12
    expect(c.fargateSpot).toBe(true); // OQ-14: false for the first deploy, then on for the Spot test (README §5 step 10)
    expect(c.network.s3PrefixListId).toMatch(/^pl-/); // OQ-17
    expect(c.budget.email).not.toBeNull(); // OQ-1
    expect(c.budget.region).toBe('ap-southeast-1'); // OQ-10: nearest Region with AWS::Budgets::Budget (AGENTS §1)
  });

  test('budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1)', () => {
    expect(fixtureConfig((r) => delete r.budget.region).budget.region).toBe('ap-southeast-5');
    expect(problemsFor((r) => (r.budget.region = 'us-east-1'))).toContainEqual(expect.stringMatching(/budget\.region: us-east-1 holds only/));
    expect(problemsFor((r) => (r.budget.region = 'singapore'))).toContainEqual(expect.stringMatching(/budget\.region: must be an AWS Region name/));
  });

  test('Region defaults to ap-southeast-5 when omitted (R1.2)', () => {
    expect(fixtureConfig((r) => delete r.region).region).toBe('ap-southeast-5');
  });

  test('us-east-1 is refused (R1.6)', () => {
    const p = problemsFor((r) => {
      r.region = 'us-east-1';
      r.availabilityZones = ['us-east-1a', 'us-east-1b'];
    });
    expect(p).toContainEqual(expect.stringMatching(/^config\/test\.json: region: us-east-1 holds only/));
  });

  test.each([
    ['account', (r: any) => delete r.account, /^config\/test\.json: account: required/],
    ['account', (r: any) => (r.account = '12345'), /^config\/test\.json: account: must be a 12-digit string or null/],
    ['availabilityZones', (r: any) => (r.availabilityZones = ['ap-southeast-5a']), /availabilityZones: must be a list of exactly two/],
    ['availabilityZones[1]', (r: any) => (r.availabilityZones = ['ap-southeast-5a', 'ap-southeast-1b']), /availabilityZones\[1\]: "ap-southeast-1b" is not a zone in ap-southeast-5/],
    ['vpcCidr', (r: any) => (r.vpcCidr = '8.8.0.0/16'), /vpcCidr: must be a private network address/],
    ['vpcCidr', (r: any) => (r.vpcCidr = '10.0.0.0/8'), /vpcCidr: must be a private network address/],
    ['vpcCidr', (r: any) => (r.vpcCidr = '10.0.0.1/16'), /vpcCidr: must be a private network address/],
    ['network.s3PrefixListId', (r: any) => (r.network.s3PrefixListId = 'abc'), /network\.s3PrefixListId: must be a managed prefix-list id/],
    ['cdkQualifier', (r: any) => (r.cdkQualifier = 'Way-Too-Long-Qualifier'), /cdkQualifier: must be 1–10 lowercase letters or digits/],
    ['tags.owner', (r: any) => delete r.tags.owner, /tags\.owner: required/],
    ['github.oidcProvider', (r: any) => (r.github.oidcProvider = 'arn'), /github\.oidcProvider: must be "create" or "import"/],
    ['github.oidcProvider', (r: any) => delete r.github.oidcProvider, /github\.oidcProvider: required/],
    ['github.ownerId', (r: any) => delete r.github.ownerId, /github\.ownerId: required \(GitHub's numeric id/],
    ['github.ownerId', (r: any) => (r.github.ownerId = '87747350'), /github\.ownerId: must be a positive integer/],
    ['github.repoId', (r: any) => delete r.github.repoId, /github\.repoId: required \(GitHub's numeric id/],
    ['github.repoId', (r: any) => (r.github.repoId = 0), /github\.repoId: must be a positive integer/],
    ['github.repoId', (r: any) => (r.github.repoId = 1.5), /github\.repoId: must be a positive integer/],
    ['github.repoId', (r: any) => (r.github.repoId = null), /github\.repoId: must be a positive integer/],
    ['github.ownerId', (r: any) => (r.github.ownerId = 2 ** 53), /github\.ownerId: must be a positive integer/],
    ['fargateSpot', (r: any) => (r.fargateSpot = 'yes'), /fargateSpot: must be true or false/],
    ['tasks.architecture', (r: any) => (r.tasks.architecture = 'ARM'), /tasks\.architecture: must be X86_64 or ARM64/],
    ['tasks.session', (r: any) => (r.tasks.session = { cpu: 1024, memoryMiB: 1024 }), /tasks\.session: 1024 CPU with 1024 MiB is not a valid Fargate size/],
    ['tasks.session.cpu', (r: any) => (r.tasks.session = { cpu: 3000, memoryMiB: 4096 }), /tasks\.session\.cpu: 3000 is not a Fargate CPU size/],
    ['tasks.world', (r: any) => (r.tasks.world = { cpu: 4096, memoryMiB: 4096 }), /tasks\.world: 4096 CPU with 4096 MiB is not a valid Fargate size/],
    ['tasks.smoke', (r: any) => delete r.tasks.smoke, /tasks\.smoke: required/],
    ['quotas.fargateSpotVcpu', (r: any) => (r.quotas.fargateSpotVcpu = 0), /quotas\.fargateSpotVcpu: must be a positive integer/],
    ['logs.retentionDays', (r: any) => (r.logs.retentionDays = 15), /logs\.retentionDays: must be a CloudWatch Logs retention period/],
    ['athena.bytesScannedCutoffGb', (r: any) => (r.athena.bytesScannedCutoffGb = -1), /athena\.bytesScannedCutoffGb: must be a positive number/],
    ['athena.resultsExpiryDays', (r: any) => delete r.athena.resultsExpiryDays, /athena\.resultsExpiryDays: required/],
    ['budget.limitsUsd', (r: any) => (r.budget.limitsUsd = [200, 100]), /budget\.limitsUsd: must be in ascending order/],
    ['budget.email', (r: any) => (r.budget.email = 'not-an-email'), /budget\.email: must be an email address or null/],
    ['smoke.egressPort', (r: any) => (r.smoke.egressPort = 70000), /smoke\.egressPort: must be a TCP port/],
    ['an unknown field', (r: any) => (r.vpcCdir = '10.0.0.0/16'), /^config\/test\.json: vpcCdir: unknown field/],
    ['an unknown nested field', (r: any) => (r.github.oidcProviderArn = null), /github\.oidcProviderArn: unknown field/],
  ])('%s: a wrong or missing value fails with the field named (case %#)', (_name, change, message) => {
    expect(problemsFor(change)).toContainEqual(expect.stringMatching(message));
  });

  test('a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17)', () => {
    const p = problemsFor((r) => (r.network.s3PrefixListId = null));
    expect(p).toHaveLength(1);
    expect(p[0]).toMatch(/^config\/test\.json: network\.s3PrefixListId: required/);
    expect(p[0]).toContain('README §5');
    expect(p[0]).toContain('aws ec2 describe-managed-prefix-lists --region ap-southeast-5');
    expect(p[0]).toContain('com.amazonaws.ap-southeast-5.s3');
  });

  test('null is allowed for account, world size, budget email and Athena expiry', () => {
    const c = fixtureConfig((r) => {
      r.account = null;
      r.tasks.world = null;
      r.budget.email = null;
      r.alerts.email = 'alerts@example.com'; // M4: some address must take the alerts (design §8)
      r.athena.resultsExpiryDays = null;
    });
    expect(c.account).toBeNull();
    expect(c.budget.email).toBeNull();
  });

  test('every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes', () => {
    for (const world of [
      { cpu: 4096, memoryMiB: 30720 },
      { cpu: 8192, memoryMiB: 61440 },
      { cpu: 16384, memoryMiB: 122880 },
      { cpu: 32768, memoryMiB: 249856 },
    ]) {
      expect(fixtureConfig((r) => (r.tasks.world = world)).tasks.world).toEqual(world);
    }
  });

  test('every problem is reported at once, not only the first', () => {
    const p = problemsFor((r) => {
      r.vpcCidr = 'nope';
      r.fargateSpot = 1;
      r.smoke.timeoutS = 0;
    });
    expect(p.length).toBeGreaterThanOrEqual(3);
  });

  test('loadConfig refuses a file whose stage field differs from its name', () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sumo-sim-config-'));
    try {
      fs.writeFileSync(path.join(dir, 'prod.json'), JSON.stringify(rawFixture()));
      expect(() => loadConfig('prod', dir)).toThrow(/config\/prod\.json: stage: is "test" but the file was loaded as stage "prod"/);
      expect(() => loadConfig('nostage', dir)).toThrow(/config\/nostage\.json: \(file\): not found/);
      fs.writeFileSync(path.join(dir, 'bad.json'), '{ not json');
      expect(() => loadConfig('bad', dir)).toThrow(/config\/bad\.json: \(file\): not valid JSON/);
    } finally {
      fs.rmSync(dir, { recursive: true, force: true });
    }
  });
});

describe('the study runner config (M4 design §8)', () => {
  test('dev carries the workflow defaults and no separate alert address', () => {
    const c = loadConfig('dev');
    expect(c.workflow).toEqual({ toleratedFailurePercentage: 5, childTimeoutSeconds: 7200, deadlineMarginSeconds: 300,
      spotRetries: 2, logRetentionDays: 14, maxConcurrency: null });
    expect(c.alerts.email).toBeNull();
    expect(alertEmail(c)).toBe(c.budget.email);
    expect(runDeadlineSeconds(c)).toBe(6900);
  });

  test('childTimeoutSeconds 119 is refused; 120 accepts a margin of 60', () => {
    expect(problemsFor((r) => { r.workflow.childTimeoutSeconds = 119; r.workflow.deadlineMarginSeconds = 60; }).join('\n'))
      .toContain('workflow.childTimeoutSeconds');
    const c = fixtureConfig((r) => { r.workflow.childTimeoutSeconds = 120; r.workflow.deadlineMarginSeconds = 60; });
    expect(runDeadlineSeconds(c)).toBe(60);
  });

  test.each([
    ['a margin under 60 s', (r: any) => { r.workflow.deadlineMarginSeconds = 59; }, 'workflow.deadlineMarginSeconds'],
    ['a margin over half the timeout', (r: any) => { r.workflow.deadlineMarginSeconds = 3601; }, 'workflow.deadlineMarginSeconds'],
    ['a tolerance over 100', (r: any) => { r.workflow.toleratedFailurePercentage = 101; }, 'workflow.toleratedFailurePercentage'],
    ['six Spot retries', (r: any) => { r.workflow.spotRetries = 6; }, 'workflow.spotRetries'],
    ['a retention CloudWatch lacks', (r: any) => { r.workflow.logRetentionDays = 10; }, 'workflow.logRetentionDays'],
    ['a zero cap', (r: any) => { r.workflow.maxConcurrency = 0; }, 'workflow.maxConcurrency'],
    ['an unknown workflow field', (r: any) => { r.workflow.extra = 1; }, 'workflow.extra'],
    ['no workflow block', (r: any) => { delete r.workflow; }, 'workflow'],
    ['a bad alert address', (r: any) => { r.alerts.email = 'not-an-address'; }, 'alerts.email'],
  ])('refuses %s', (_case, change, field) => {
    expect(problemsFor(change).join('\n')).toContain(`config/test.json: ${field}`);
  });

  test('alerts.email and budget.email both null are refused: no one would get the alerts', () => {
    const problems = problemsFor((r) => { r.alerts.email = null; r.budget.email = null; });
    expect(problems.join('\n')).toContain('alerts.email: is null and so is budget.email');
    expect(alertEmail(fixtureConfig((r) => { r.alerts.email = 'ops@example.com'; }))).toBe('ops@example.com');
  });

  test('MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2)', () => {
    const at = (change: (r: any) => void) => maxConcurrency(fixtureConfig(change));
    expect(at((r) => { r.fargateSpot = true; r.quotas = { fargateSpotVcpu: 300, fargateOnDemandVcpu: 120 }; })).toBe(120);
    expect(at((r) => { r.fargateSpot = false; r.quotas = { fargateSpotVcpu: 30, fargateOnDemandVcpu: 120 }; })).toBe(120);
    expect(at((r) => { r.tasks.session = { cpu: 2048, memoryMiB: 4096 }; r.quotas = { fargateSpotVcpu: 200, fargateOnDemandVcpu: 200 }; })).toBe(100);
    expect(at((r) => { r.workflow.maxConcurrency = 25; })).toBe(25);
    expect(at((r) => { r.quotas = { fargateSpotVcpu: 1, fargateOnDemandVcpu: 1 }; r.tasks.session = { cpu: 2048, memoryMiB: 4096 }; })).toBe(1);
  });
});
