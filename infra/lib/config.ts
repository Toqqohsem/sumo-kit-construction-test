/**
 * Stage config: infra/config/<stage>.json (design §3, R1.1–R1.4, R1.6).
 *
 * Every account, Region, size, quota and address the app needs comes from this file.
 * validate() fails with `config/<stage>.json: <field>: <reason>` for each problem it finds.
 */
import * as fs from 'node:fs';
import * as path from 'node:path';

/** The folder that holds <stage>.json and regions.json. Tests pass their own stage folder. */
export const CONFIG_DIR = path.join(__dirname, '..', 'config');

const REGIONS = JSON.parse(fs.readFileSync(path.join(CONFIG_DIR, 'regions.json'), 'utf8')) as {
  defaultRegion: string;
  wafOnlyRegion: string;
};
/** The Region every stack uses when the stage config names none (R1.2). From config/regions.json (R1.3). */
export const DEFAULT_REGION: string = REGIONS.defaultRegion;
/** CloudFront requires its WAF in this Region; M1's stacks never go there (R1.6, AGENTS §1). */
export const WAF_ONLY_REGION: string = REGIONS.wafOnlyRegion;

export type Architecture = 'X86_64' | 'ARM64';
export type OidcProviderMode = 'create' | 'import';

export interface TaskSize {
  readonly cpu: number;
  readonly memoryMiB: number;
}

export interface StageConfig {
  readonly stage: string;
  /** 12 digits, or null: the account then comes from the deploy credentials (CDK_DEFAULT_ACCOUNT). */
  readonly account: string | null;
  readonly region: string;
  readonly availabilityZones: readonly [string, string];
  readonly vpcCidr: string;
  readonly network: { readonly s3PrefixListId: string };
  readonly cdkQualifier: string;
  readonly tags: { readonly owner: string };
  readonly github: {
    readonly owner: string;
    readonly repo: string;
    readonly environment: string;
    /**
     * GitHub's numeric ids of the owner and the repository. The repository uses GitHub's immutable OIDC
     * subject, `repo:<owner>@<ownerId>/<repo>@<repoId>:…`, so the deploy role's trust names both ids.
     */
    readonly ownerId: number;
    readonly repoId: number;
    /** "create" makes the GitHub OIDC provider; "import" uses the one already in the account. */
    readonly oidcProvider: OidcProviderMode;
  };
  readonly fargateSpot: boolean;
  readonly tasks: {
    readonly architecture: Architecture;
    readonly session: TaskSize;
    readonly world: TaskSize | null;
    readonly smoke: TaskSize;
  };
  readonly quotas: { readonly fargateSpotVcpu: number; readonly fargateOnDemandVcpu: number };
  readonly logs: { readonly retentionDays: number };
  readonly athena: { readonly bytesScannedCutoffGb: number; readonly resultsExpiryDays: number | null };
  readonly budget: {
    readonly enabled: boolean;
    readonly limitsUsd: readonly number[];
    readonly email: string | null;
    /**
     * Region for the cost stack. CloudFormation offers AWS::Budgets::Budget only in some Regions, not
     * the default Region, so AGENTS §1 puts it in the nearest Region that has it (OQ-10). Default: `region`.
     */
    readonly region: string;
  };
  readonly smoke: { readonly egressHost: string; readonly egressPort: number; readonly timeoutS: number };
  /** The study runner (M4 design §8). */
  readonly workflow: {
    /** Failed runs the Distributed Map tolerates, 0–100 % (R5.1). */
    readonly toleratedFailurePercentage: number;
    /** The child's 2-hour Task timeout (R5.3), 120–86,400 s. */
    readonly childTimeoutSeconds: number;
    /** SIMKIT_DEADLINE_S = childTimeoutSeconds - this (design §4.1), from 60 s to half the timeout. */
    readonly deadlineMarginSeconds: number;
    /** Spot retries after an interruption (P12), 0–5. */
    readonly spotRetries: number;
    readonly logRetentionDays: number;
    /** A cap below the quota-derived MaxConcurrency (OQ-19, P9); null means no cap. */
    readonly maxConcurrency: number | null;
  };
  /** Alerts (R9). A null email means budget.email (OQ-10). */
  readonly alerts: { readonly email: string | null };
}

export class ConfigError extends Error {
  constructor(readonly problems: readonly string[]) {
    super(problems.join('\n'));
    this.name = 'ConfigError';
  }
}

/** The shell command README §5 gives for the S3 prefix-list id (OQ-17). Printed when the id is missing. */
export function prefixListLookupHint(region: string): string {
  return (
    `look it up once (README §5, step 2): aws ec2 describe-managed-prefix-lists --region ${region} ` +
    `--filters Name=prefix-list-name,Values=com.amazonaws.${region}.s3 --query "PrefixLists[0].PrefixListId" --output text`
  );
}

/** CloudWatch Logs accepts only these retention periods. */
const LOG_RETENTION_DAYS = new Set([
  1, 3, 5, 7, 14, 30, 60, 90, 120, 150, 180, 365, 400, 545, 731, 1096, 1827, 2192, 2557, 2922, 3288, 3653,
]);

/** Fargate CPU units → valid memory sizes in MiB (AWS Fargate task size table; 32 vCPU sizes from FS › Scale). */
function fargateMemoryFor(cpu: number): number[] {
  const range = (from: number, to: number, step: number): number[] => {
    const out: number[] = [];
    for (let m = from; m <= to; m += step) out.push(m);
    return out;
  };
  switch (cpu) {
    case 256:
      return [512, 1024, 2048];
    case 512:
      return range(1024, 4096, 1024);
    case 1024:
      return range(2048, 8192, 1024);
    case 2048:
      return range(4096, 16384, 1024);
    case 4096:
      return range(8192, 30720, 1024);
    case 8192:
      return range(16384, 61440, 4096);
    case 16384:
      return range(32768, 122880, 8192);
    case 32768:
      return [61440, 122880, 249856];
    default:
      return [];
  }
}

const FIELDS: Record<string, readonly string[]> = {
  '': [
    'stage', 'account', 'region', 'availabilityZones', 'vpcCidr', 'network', 'cdkQualifier', 'tags', 'github',
    'fargateSpot', 'tasks', 'quotas', 'logs', 'athena', 'budget', 'smoke', 'workflow', 'alerts',
  ],
  network: ['s3PrefixListId'],
  tags: ['owner'],
  github: ['owner', 'ownerId', 'repo', 'repoId', 'environment', 'oidcProvider'],
  tasks: ['architecture', 'session', 'world', 'smoke'],
  quotas: ['fargateSpotVcpu', 'fargateOnDemandVcpu'],
  logs: ['retentionDays'],
  athena: ['bytesScannedCutoffGb', 'resultsExpiryDays'],
  budget: ['enabled', 'limitsUsd', 'email', 'region'],
  smoke: ['egressHost', 'egressPort', 'timeoutS'],
  workflow: ['toleratedFailurePercentage', 'childTimeoutSeconds', 'deadlineMarginSeconds', 'spotRetries', 'logRetentionDays', 'maxConcurrency'],
  alerts: ['email'],
};

type Json = unknown;
const isObject = (v: Json): v is Record<string, Json> => typeof v === 'object' && v !== null && !Array.isArray(v);
const isPositiveInt = (v: Json): v is number => typeof v === 'number' && Number.isInteger(v) && v > 0;

/** True for a CIDR block inside 10/8, 172.16/12 or 192.168/16, /16 to /24, written as its network address. */
function isPrivateCidr(cidr: string): boolean {
  const m = /^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\/(\d{1,2})$/.exec(cidr);
  if (!m) return false;
  const octets = m.slice(1, 5).map(Number);
  const bits = Number(m[5]);
  if (octets.some((o) => o > 255) || bits < 16 || bits > 24) return false;
  const ip = ((octets[0] << 24) >>> 0) + (octets[1] << 16) + (octets[2] << 8) + octets[3];
  const mask = bits === 0 ? 0 : (0xffffffff << (32 - bits)) >>> 0;
  if ((ip & mask) >>> 0 !== ip) return false;
  const inside = (base: number, baseBits: number): boolean => {
    const baseMask = (0xffffffff << (32 - baseBits)) >>> 0;
    return bits >= baseBits && ((ip & baseMask) >>> 0) === base;
  };
  return inside(0x0a000000, 8) || inside(0xac100000, 12) || inside(0xc0a80000, 16);
}

/**
 * Check a parsed config object. Returns the typed config, or throws ConfigError listing every problem.
 * `stage` is the name the file was loaded under; the file's own `stage` field must match it.
 */
export function validate(raw: Json, stage: string): StageConfig {
  const file = `config/${stage}.json`;
  const problems: string[] = [];
  const fail = (field: string, reason: string): void => {
    problems.push(`${file}: ${field}: ${reason}`);
  };

  if (!isObject(raw)) throw new ConfigError([`${file}: (root): must be a JSON object`]);

  // Unknown keys are refused so a misspelt field cannot be silently ignored.
  for (const [section, allowed] of Object.entries(FIELDS)) {
    const obj = section === '' ? raw : raw[section];
    if (!isObject(obj)) continue;
    for (const key of Object.keys(obj)) {
      if (!allowed.includes(key)) fail(section === '' ? key : `${section}.${key}`, 'unknown field');
    }
  }

  const section = (name: string): Record<string, Json> => {
    const v = raw[name];
    if (!isObject(v)) {
      fail(name, v === undefined ? 'required' : 'must be an object');
      return {};
    }
    return v;
  };
  const requireString = (obj: Record<string, Json>, key: string, field: string, re?: RegExp, hint?: string): string => {
    const v = obj[key];
    if (typeof v !== 'string' || v.length === 0) {
      fail(field, v === undefined ? 'required' : 'must be a non-empty string');
      return '';
    }
    if (re && !re.test(v)) fail(field, hint ?? `must match ${re}`);
    return v;
  };
  const requireBool = (obj: Record<string, Json>, key: string, field: string): boolean => {
    const v = obj[key];
    if (typeof v !== 'boolean') fail(field, v === undefined ? 'required' : 'must be true or false');
    return v === true;
  };
  const taskSize = (v: Json, field: string): TaskSize => {
    if (!isObject(v)) {
      fail(field, v === undefined ? 'required' : 'must be an object with cpu and memoryMiB');
      return { cpu: 0, memoryMiB: 0 };
    }
    for (const key of Object.keys(v)) if (key !== 'cpu' && key !== 'memoryMiB') fail(`${field}.${key}`, 'unknown field');
    const { cpu, memoryMiB } = v;
    if (!isPositiveInt(cpu)) fail(`${field}.cpu`, 'must be a positive integer (CPU units)');
    if (!isPositiveInt(memoryMiB)) fail(`${field}.memoryMiB`, 'must be a positive integer (MiB)');
    if (isPositiveInt(cpu) && isPositiveInt(memoryMiB)) {
      const valid = fargateMemoryFor(cpu);
      if (valid.length === 0) fail(`${field}.cpu`, `${cpu} is not a Fargate CPU size`);
      else if (!valid.includes(memoryMiB)) fail(field, `${cpu} CPU with ${memoryMiB} MiB is not a valid Fargate size`);
    }
    return { cpu: cpu as number, memoryMiB: memoryMiB as number };
  };

  // stage
  const fileStage = requireString(raw, 'stage', 'stage', /^[a-z][a-z0-9]{0,9}$/, 'must be 1–10 lowercase letters or digits');
  if (fileStage && fileStage !== stage) fail('stage', `is "${fileStage}" but the file was loaded as stage "${stage}"`);

  // account (OQ-1)
  const account = raw.account;
  if (account === undefined) fail('account', 'required (12 digits, or null to take it from the deploy credentials)');
  else if (account !== null && (typeof account !== 'string' || !/^\d{12}$/.test(account)))
    fail('account', 'must be a 12-digit string or null');

  // region (R1.2, R1.6)
  let region = DEFAULT_REGION;
  if (raw.region !== undefined) {
    region = requireString(raw, 'region', 'region', /^[a-z]{2}(-[a-z]+)+-\d$/, 'must be an AWS Region name');
  }
  if (region === WAF_ONLY_REGION) fail('region', `${WAF_ONLY_REGION} holds only the viewer's WAF stack (M6); M1's stacks may not go there`);

  // availability zones (R1.5: given, never looked up)
  const azs = raw.availabilityZones;
  if (!Array.isArray(azs) || azs.length !== 2 || !azs.every((a) => typeof a === 'string')) {
    fail('availabilityZones', azs === undefined ? 'required' : 'must be a list of exactly two zone names');
  } else {
    azs.forEach((az, i) => {
      if (!new RegExp(`^${region}[a-z]$`).test(az as string)) fail(`availabilityZones[${i}]`, `"${az}" is not a zone in ${region}`);
    });
    if (azs[0] === azs[1]) fail('availabilityZones', 'the two zones must differ');
  }

  // VPC CIDR (OQ-12)
  const vpcCidr = requireString(raw, 'vpcCidr', 'vpcCidr');
  if (vpcCidr && !isPrivateCidr(vpcCidr)) fail('vpcCidr', 'must be a private network address (10/8, 172.16/12 or 192.168/16) from /16 to /24');

  // S3 prefix list (OQ-17): required, because the task security group's S3 egress rule needs it.
  const network = section('network');
  const pl = network.s3PrefixListId;
  if (pl === undefined || pl === null) fail('network.s3PrefixListId', `required for the task security group's S3 egress rule; ${prefixListLookupHint(region)}`);
  else if (typeof pl !== 'string' || !/^pl-[0-9a-f]{8,17}$/.test(pl)) fail('network.s3PrefixListId', 'must be a managed prefix-list id such as pl-0123abcd');

  // CDK qualifier (OQ-2)
  const cdkQualifier = requireString(raw, 'cdkQualifier', 'cdkQualifier', /^[a-z0-9]{1,10}$/, 'must be 1–10 lowercase letters or digits (it must match the CDK bootstrap)');

  // tags
  const tags = section('tags');
  const owner = requireString(tags, 'owner', 'tags.owner', /^[a-z0-9][a-z0-9_.:/=+\-@]*$/, 'must be a lowercase tag value');

  // GitHub (R6.3, OQ-3)
  const gh = section('github');
  const ghOwner = requireString(gh, 'owner', 'github.owner', /^[A-Za-z0-9][A-Za-z0-9-]*$/, 'must be a GitHub user or organisation name');
  const ghRepo = requireString(gh, 'repo', 'github.repo', /^[A-Za-z0-9._-]+$/, 'must be a repository name');
  const ghEnv = requireString(gh, 'environment', 'github.environment', /^[A-Za-z0-9._-]+$/, 'must be a GitHub environment name');
  // The ids in GitHub's immutable OIDC subject (deviation 22).
  const ghId = (key: 'ownerId' | 'repoId'): number => {
    const v = gh[key];
    if (!(typeof v === 'number' && Number.isSafeInteger(v) && v > 0))
      fail(
        `github.${key}`,
        `${v === undefined ? 'required' : 'must be a positive integer'} (GitHub's numeric id, as in the OIDC subject; ` +
          `gh api repos/<owner>/<repo> --jq '.owner.id, .id')`,
      );
    return v as number;
  };
  const ghOwnerId = ghId('ownerId');
  const ghRepoId = ghId('repoId');
  const oidcProvider = gh.oidcProvider;
  if (oidcProvider !== 'create' && oidcProvider !== 'import')
    fail('github.oidcProvider', oidcProvider === undefined ? 'required ("create" or "import")' : 'must be "create" or "import"');

  // Spot switch (OQ-14)
  const fargateSpot = requireBool(raw, 'fargateSpot', 'fargateSpot');

  // tasks (R5.4, R5.5, R5.7, R5.8)
  const tasks = section('tasks');
  const architecture = tasks.architecture;
  if (architecture !== 'X86_64' && architecture !== 'ARM64')
    fail('tasks.architecture', architecture === undefined ? 'required (X86_64 or ARM64)' : 'must be X86_64 or ARM64');
  const session = taskSize(tasks.session, 'tasks.session');
  const world = tasks.world === null ? null : taskSize(tasks.world, 'tasks.world');
  const smokeSize = taskSize(tasks.smoke, 'tasks.smoke');

  // quotas
  const quotas = section('quotas');
  if (!isPositiveInt(quotas.fargateSpotVcpu)) fail('quotas.fargateSpotVcpu', 'must be a positive integer (vCPU)');
  if (!isPositiveInt(quotas.fargateOnDemandVcpu)) fail('quotas.fargateOnDemandVcpu', 'must be a positive integer (vCPU)');

  // logs
  const logs = section('logs');
  if (!LOG_RETENTION_DAYS.has(logs.retentionDays as number))
    fail('logs.retentionDays', 'must be a CloudWatch Logs retention period (1, 3, 5, 7, 14, 30, …)');

  // Athena (R4.4, OQ-5)
  const athena = section('athena');
  const cutoff = athena.bytesScannedCutoffGb;
  if (typeof cutoff !== 'number' || !(cutoff > 0)) fail('athena.bytesScannedCutoffGb', 'must be a positive number (GB)');
  const expiry = athena.resultsExpiryDays;
  if (expiry === undefined) fail('athena.resultsExpiryDays', 'required (days, or null for no expiry)');
  else if (expiry !== null && !isPositiveInt(expiry)) fail('athena.resultsExpiryDays', 'must be a positive integer or null');

  // budget (R7.1)
  const budget = section('budget');
  const budgetEnabled = requireBool(budget, 'enabled', 'budget.enabled');
  const limits = budget.limitsUsd;
  if (!Array.isArray(limits) || limits.length === 0 || !limits.every((l) => typeof l === 'number' && l > 0)) {
    fail('budget.limitsUsd', 'must be a non-empty list of positive amounts (USD)');
  } else if (limits.some((l, i) => i > 0 && (l as number) <= (limits[i - 1] as number))) {
    fail('budget.limitsUsd', 'must be in ascending order with no repeats');
  }
  const email = budget.email;
  if (email === undefined) fail('budget.email', 'required (an address, or null to leave the cost stack out)');
  else if (email !== null && (typeof email !== 'string' || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)))
    fail('budget.email', 'must be an email address or null');
  let budgetRegion = region;
  if (budget.region !== undefined) {
    budgetRegion = requireString(budget, 'region', 'budget.region', /^[a-z]{2}(-[a-z]+)+-\d$/, 'must be an AWS Region name');
  }
  if (budgetRegion === WAF_ONLY_REGION) fail('budget.region', `${WAF_ONLY_REGION} holds only the viewer's WAF stack (M6); AGENTS §1`);

  // smoke test (R8.1, OQ-15)
  const smoke = section('smoke');
  const egressHost = requireString(smoke, 'egressHost', 'smoke.egressHost');
  const port = smoke.egressPort;
  if (!isPositiveInt(port) || port > 65535) fail('smoke.egressPort', 'must be a TCP port (1–65535)');
  const timeoutS = smoke.timeoutS;
  if (typeof timeoutS !== 'number' || !(timeoutS > 0)) fail('smoke.timeoutS', 'must be a positive number of seconds');

  // study runner (M4 design §8)
  const workflow = section('workflow');
  const intIn = (v: Json, lo: number, hi: number): v is number => typeof v === 'number' && Number.isInteger(v) && v >= lo && v <= hi;
  const tolerated = workflow.toleratedFailurePercentage;
  if (typeof tolerated !== 'number' || tolerated < 0 || tolerated > 100)
    fail('workflow.toleratedFailurePercentage', 'must be a number from 0 to 100');
  const childTimeout = workflow.childTimeoutSeconds;
  const childOk = intIn(childTimeout, 120, 86400);
  if (!childOk) fail('workflow.childTimeoutSeconds', 'must be a whole number of seconds from 120 to 86400');
  const margin = workflow.deadlineMarginSeconds;
  if (!Number.isInteger(margin) || (margin as number) < 60 || (childOk && (margin as number) > (childTimeout as number) / 2))
    fail('workflow.deadlineMarginSeconds', 'must be a whole number of seconds from 60 to half of workflow.childTimeoutSeconds');
  if (!intIn(workflow.spotRetries, 0, 5)) fail('workflow.spotRetries', 'must be a whole number from 0 to 5');
  if (!LOG_RETENTION_DAYS.has(workflow.logRetentionDays as number))
    fail('workflow.logRetentionDays', 'must be a CloudWatch Logs retention period (1, 3, 5, 7, 14, 30, …)');
  const cap = workflow.maxConcurrency;
  if (cap === undefined) fail('workflow.maxConcurrency', 'required (a positive integer, or null for no cap)');
  else if (cap !== null && !isPositiveInt(cap)) fail('workflow.maxConcurrency', 'must be a positive integer or null');

  // alerts (R9, OQ-10)
  const alerts = section('alerts');
  const alertEmail = alerts.email;
  if (alertEmail === undefined) fail('alerts.email', 'required (an address, or null to use budget.email)');
  else if (alertEmail !== null && (typeof alertEmail !== 'string' || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(alertEmail)))
    fail('alerts.email', 'must be an email address or null');
  else if (alertEmail === null && email === null)
    fail('alerts.email', 'is null and so is budget.email: the alerts topic would have no subscriber, and every alert would be lost');

  if (problems.length > 0) throw new ConfigError(problems);

  return {
    stage: fileStage,
    account: account as string | null,
    region,
    availabilityZones: [(azs as string[])[0], (azs as string[])[1]],
    vpcCidr,
    network: { s3PrefixListId: pl as string },
    cdkQualifier,
    tags: { owner },
    github: {
      owner: ghOwner,
      ownerId: ghOwnerId,
      repo: ghRepo,
      repoId: ghRepoId,
      environment: ghEnv,
      oidcProvider: oidcProvider as OidcProviderMode,
    },
    fargateSpot,
    tasks: { architecture: architecture as Architecture, session, world, smoke: smokeSize },
    quotas: { fargateSpotVcpu: quotas.fargateSpotVcpu as number, fargateOnDemandVcpu: quotas.fargateOnDemandVcpu as number },
    logs: { retentionDays: logs.retentionDays as number },
    athena: { bytesScannedCutoffGb: cutoff as number, resultsExpiryDays: expiry as number | null },
    budget: { enabled: budgetEnabled, limitsUsd: limits as number[], email: email as string | null, region: budgetRegion },
    smoke: { egressHost, egressPort: port as number, timeoutS: timeoutS as number },
    workflow: {
      toleratedFailurePercentage: tolerated as number,
      childTimeoutSeconds: childTimeout as number,
      deadlineMarginSeconds: margin as number,
      spotRetries: workflow.spotRetries as number,
      logRetentionDays: workflow.logRetentionDays as number,
      maxConcurrency: cap as number | null,
    },
    alerts: { email: alertEmail as string | null },
  };
}

/** The run deadline every session task gets as SIMKIT_DEADLINE_S (M4 design §4.1, R3.5). */
export function runDeadlineSeconds(config: StageConfig): number {
  return config.workflow.childTimeoutSeconds - config.workflow.deadlineMarginSeconds;
}

/** The address the alerts topic emails: alerts.email, or else budget.email (OQ-10). */
export function alertEmail(config: StageConfig): string {
  const email = config.alerts.email ?? config.budget.email;
  if (email === null) throw new Error('validate() refuses a config with no alert address');
  return email;
}

/**
 * The Distributed Map's MaxConcurrency (R5.2, P11, P9): the vCPU quota ÷ the session task's vCPU, at least 1.
 * The quota is min(Spot, on-demand) while Spot is on, so one study's on-demand attempts fit the on-demand
 * quota, and the on-demand quota while it is off. workflow.maxConcurrency caps it.
 */
export function maxConcurrency(config: StageConfig): number {
  const quota = config.fargateSpot
    ? Math.min(config.quotas.fargateSpotVcpu, config.quotas.fargateOnDemandVcpu)
    : config.quotas.fargateOnDemandVcpu;
  const fromQuota = Math.max(1, Math.floor(quota / (config.tasks.session.cpu / 1024)));
  return config.workflow.maxConcurrency === null ? fromQuota : Math.min(fromQuota, config.workflow.maxConcurrency);
}

/** Load and validate infra/config/<stage>.json (R1.1). */
export function loadConfig(stage: string, dir: string = CONFIG_DIR): StageConfig {
  if (!/^[a-z][a-z0-9]{0,9}$/.test(stage)) throw new ConfigError([`stage "${stage}": must be 1–10 lowercase letters or digits`]);
  const file = path.join(dir, `${stage}.json`);
  if (!fs.existsSync(file)) throw new ConfigError([`config/${stage}.json: (file): not found at ${file}`]);
  let raw: Json;
  try {
    raw = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (e) {
    throw new ConfigError([`config/${stage}.json: (file): not valid JSON (${(e as Error).message})`]);
  }
  return validate(raw, stage);
}
