# M1 Infra baseline: design

Stage 40 (plan, part 1). Requirement ids (R…), decisions (D…) and open questions (OQ-…) refer to `requirements.md`.

## 1. Overview

One CDK v2 app in TypeScript under `infra/` holds six stacks. Each stack takes the stage config and the stacks it needs as constructor props; there are no named CloudFormation exports for later modules to import by string.

```
sumo-sim-<stage>-network    VPC, isolated subnets, endpoints, security groups
sumo-sim-<stage>-data       bucket, Glue database (+ tables when schema files exist), Athena workgroup
sumo-sim-<stage>-compute    cluster, task log group, task role, execution role, task definitions
sumo-sim-<stage>-capacity   capacity provider association (FARGATE, + FARGATE_SPOT when enabled)
sumo-sim-<stage>-cost       budget (only when budget.enabled and an email is set)
sumo-sim-<stage>-bootstrap  GitHub OIDC deploy role (only with -c bootstrap=true; Ahmad deploys it)
```

Dependencies: `data` and `compute` need `network`; `compute` needs `data` (the bucket, for the task role); `capacity` needs `compute` (the cluster). `cost` and `bootstrap` stand alone. Every stack has `env = { account, region }` from config (R1.1), with `account` possibly `null` (OQ-1, §3).

M4 adds `workflow` and M6 adds `viewer` plus the WAF stack in the same app, taking M1's constructs as props.

## 2. File layout

```
infra/
  package.json              exact versions: aws-cdk-lib, constructs, aws-cdk (CLI), typescript, ts-node, jest, ts-jest, @types/*
  package-lock.json
  tsconfig.json
  jest.config.js
  cdk.json                  "app": "npx ts-node --prefer-ts-exts bin/sumo-sim.ts"; no stored context
  bin/sumo-sim.ts           reads -c stage (required) and -c bootstrap; builds the stacks; applies tags
  lib/config.ts             StageConfig type, loadConfig(stage), validate() → named-field errors (R1.4)
  lib/naming.ts             prefix(stage), resourceName(stage, part), applyTags(scope, config)
  lib/network-stack.ts
  lib/data-stack.ts
  lib/compute-stack.ts
  lib/capacity-stack.ts
  lib/cost-stack.ts
  lib/bootstrap-stack.ts
  lib/constructs/glue-table.ts          GlueTable from a schema file (R4.5)
  lib/constructs/sim-task-definition.ts session/world task definition (R5.4–R5.6)
  lib/guardrails.ts         pure checks over a synthesized template, used by the tests (R9.1)
  config/dev.json
  smoke/Dockerfile          python:3.12-slim pinned by digest, non-root user
  smoke/requirements.txt    boto3, exact version with hashes
  smoke/smoke.py
  scripts/smoke-task.sh     Ahmad only; agents never run it (R8.3)
  test/config.test.ts  test/naming.test.ts  test/network.test.ts  test/data.test.ts
  test/glue-table.test.ts  test/compute.test.ts  test/capacity.test.ts  test/cost.test.ts
  test/bootstrap.test.ts  test/app.test.ts  test/guardrails.test.ts
  test/fixtures/config.json             a full valid config with a fake account (111111111111)
  test/fixtures/sim/Dockerfile          stands in for sim/Dockerfile (D5)
  test/fixtures/schema/tables/example.json
```

`infra/cdk.out/` and `infra/node_modules/` go in `.gitignore`. There is no `cdk.context.json`: a lookup would create one, and `app.test.ts` fails if the synthesized app reports missing context (R1.5).

## 3. Stage config

`infra/config/dev.json`. Values marked "pending" depend on an open question; the build ships the value shown, and the agent replaces it with Ahmad's answer if the spec review gives one.

```json
{
  "stage": "dev",
  "account": null,
  "region": "ap-southeast-5",
  "availabilityZones": ["ap-southeast-5a", "ap-southeast-5b"],
  "vpcCidr": "10.0.0.0/16",
  "network": { "s3PrefixListId": null },
  "cdkQualifier": "hnb659fds",
  "tags": { "owner": "ahmad" },
  "github": {
    "owner": "Toqqohsem",
    "repo": "sumo-kit-construction-test",
    "environment": "dev",
    "oidcProviderArn": null
  },
  "fargateSpot": true,
  "tasks": {
    "architecture": "X86_64",
    "session": { "cpu": 1024, "memoryMiB": 4096 },
    "world": null,
    "smoke": { "cpu": 256, "memoryMiB": 512 }
  },
  "quotas": { "fargateSpotVcpu": 200, "fargateOnDemandVcpu": 200 },
  "logs": { "retentionDays": 14 },
  "athena": { "bytesScannedCutoffGb": 10, "resultsExpiryDays": null },
  "budget": { "enabled": true, "limitsUsd": [100, 200], "email": null },
  "smoke": { "egressHost": "1.1.1.1", "egressPort": 443, "timeoutS": 5 }
}
```

| Field | Rule | Source |
| --- | --- | --- |
| `account` | 12 digits, or `null`: the stack's account then comes from `CDK_DEFAULT_ACCOUNT`, which the CLI sets from the deploy credentials. In CI's synth (no credentials) it stays unresolved, and the bucket name uses the `AWS::AccountId` token | OQ-1 |
| `region` | defaults to `ap-southeast-5`; must not be `us-east-1` for these stacks | R1.2, R1.6 |
| `availabilityZones` | exactly two names in `region`; given explicitly so no lookup runs. Pending: whether all three endpoint services exist in both (FS › Malaysia first: "interface endpoints: test in-account") | R3.1, R1.5 |
| `vpcCidr` | a private range, `/16` to `/24`. Pending OQ-12; `10.0.0.0/16` is CDK's own default | R3.1 |
| `network.s3PrefixListId` | `pl-` id of `com.amazonaws.<region>.s3`, or `null` (S3 egress rule left out, with a warning). Pending OQ-17 | R3.4 |
| `cdkQualifier` | 1–10 lowercase letters/digits; must match the bootstrap. Pending OQ-2; `hnb659fds` is CDK's default | R6.4 |
| `github.oidcProviderArn` | `null` = create the provider; an ARN = use it. Pending OQ-3 | R6.6 |
| `fargateSpot` | boolean. Pending OQ-14; `true` lets the first smoke test confirm Spot (FS › Malaysia first, step 3) | R5.2 |
| `tasks.session` | Fargate-valid pair; `dev` = 1 vCPU and 4 GB | FS › Architecture, Compute row |
| `tasks.world` | `null` or a Fargate-valid pair. `null` until M4b measures (OQ-9) | R5.5 |
| `tasks.smoke` | the smallest Fargate size; the smoke script needs nothing more | R5.7 |
| `quotas.*` | the quotas actually granted. 200 is what README §5 asks for; Ahmad corrects it to the granted figure. M4 derives `MaxConcurrency` from it | FS › How a study runs, step 2 |
| `athena.bytesScannedCutoffGb` | 10 in `dev` | aws.md › Data |
| `athena.resultsExpiryDays` | `null` = no lifecycle rule on `athena-results/`. Pending OQ-5 | R4.4 |
| `budget.email` | `null` = the cost stack is left out and synthesis prints a warning. Pending OQ-1 (a personal email in a public repo) | R7.1 |

`validate()` checks types, ranges and Fargate CPU/memory pairs, and fails with `config/<stage>.json: <field>: <reason>` (R1.4).

## 4. Names and tags

- `resourceName(stage, part)` = `sumo-sim-<stage>-<part>`, e.g. `sumo-sim-dev-cluster`, `sumo-sim-dev-session`. Glue: `sumo_sim` (OQ-8). The bucket: `sumo-sim-<account>-<region>` (FS › Storage layout), not stage-prefixed, as the spec writes it.
- Physical names are set only where another module or Ahmad's script must find the resource: the bucket, the cluster, task families, log group, roles, workgroup, budget. Everything else keeps CDK-generated names, which carry the stack name and so the prefix.
- `applyTags` uses `Tags.of(app).add` for `project=sumo-sim`, `stage=<stage>`, `owner=<tags.owner>` (R2.2). `app.test.ts` walks every taggable resource in every template and fails on a missing tag.

## 5. Network stack

- `ec2.Vpc` with `ipAddresses: IpAddresses.cidr(vpcCidr)`, `availabilityZones` from config, `natGateways: 0`, one subnet group `{ name: "isolated", subnetType: PRIVATE_ISOLATED, cidrMask: 20 }`. With only isolated subnets CDK creates no internet gateway (R3.1, R3.2). `restrictDefaultSecurityGroup: true` (removes the default group's rules).
- `GatewayVpcEndpoint` for S3 on every isolated subnet's route table (R3.3).
- `InterfaceVpcEndpoint` for `ECR`, `ECR_DOCKER`, `CLOUDWATCH_LOGS`, `privateDnsEnabled: true`, in the isolated subnets, with `endpointSg` (R3.3).
- `taskSg`: `allowAllOutbound: false`; egress `tcp/443` to `endpointSg`; egress `tcp/443` to `ec2.Peer.prefixList(network.s3PrefixListId)`. No ingress rule (R3.4). Where the prefix list id comes from is the open point below.
- `endpointSg`: ingress `tcp/443` from `taskSg` only; no other ingress (R3.5).
- Outputs: `TaskSubnetIds` (comma-joined), `TaskSecurityGroupId` (read by `smoke-task.sh`).

**Open point for the build (task 4, flagged; OQ-17).** A security group rule needs the Region's S3 managed prefix list id (`pl-…`). `AWS::EC2::VPCEndpoint` returns no attribute that gives it, and CDK's `PrefixList.fromLookup` is a context lookup (forbidden by R1.5). Options, in order of preference:
- (a) put the id in config (`network.s3PrefixListId`), read once by Ahmad from the VPC console's Managed prefix lists page (`com.amazonaws.ap-southeast-5.s3`); no agent AWS call;
- (b) allow egress 443 to `0.0.0.0/0` on the task security group and rely on the missing internet route. This is weaker: the rule stops documenting intent, and the AGENTS §7 test would have to allow it.

The build uses (a). Until Ahmad gives the id, `dev.json` holds `null`, and the network stack then omits the S3 egress rule and prints a synthesis warning. Tasks could not reach S3 in that state, so it must be fixed before the first deploy (§12 step 1).

## 6. Data stack

- **Bucket** `s3.Bucket`: `bucketName: sumo-sim-<account>-<region>`, `versioned: true`, `blockPublicAccess: BLOCK_ALL`, `encryption: S3_MANAGED`, `enforceSSL: true`, `objectOwnership: BUCKET_OWNER_ENFORCED`, lifecycle rule `noncurrentVersionExpiration: 30 days`, `removalPolicy: RETAIN`, `autoDeleteObjects: false` (R4.1, R4.2, D3). When `athena.resultsExpiryDays` is set, a second rule expires `athena-results/` (OQ-5).
- **Glue database** `glue.CfnDatabase` `sumo_sim` (R4.3). No crawler anywhere in the app; `guardrails.ts` fails on `AWS::Glue::Crawler`.
- **Athena workgroup** `athena.CfnWorkGroup` `sumo-sim-<stage>`: `enforceWorkGroupConfiguration: true`, `resultConfiguration.outputLocation: s3://<bucket>/athena-results/`, `encryptionConfiguration: SSE_S3`, `bytesScannedCutoffPerQuery: bytesScannedCutoffGb × 1024³`, `publishCloudWatchMetricsEnabled: true` (R4.4).
- **Glue tables** (R4.5). `GlueTable` reads every `*.json` under `scenarios/schema/tables/` at synth time; none exist until M2's build merges, so `dev` has no tables at first (OQ-6). Schema file contract (M2 writes these files; this is the shape M1 reads):

```json
{ "table": "tripinfo",
  "columns": [ { "name": "vehicle_id", "type": "string" }, { "name": "duration_s", "type": "float64" } ],
  "partition_keys": [ { "name": "study_id", "type": "string" } ] }
```

  Type map: `string→string`, `int64→bigint`, `int32→int`, `float64→double`, `float32→float`, `bool→boolean`. Any other type fails synthesis with the file and column named. Table: `EXTERNAL_TABLE`, `classification=parquet`, `location: s3://<bucket>/results/<table>/`, Parquet SerDe and input/output formats. Partitions are registered per study by M4 (FS › How a study runs, step 4); M1 adds no partition projection.
- Outputs: `BucketName`, `GlueDatabaseName`, `AthenaWorkGroupName`.

## 7. Compute stack

- **Cluster** `ecs.Cluster` `sumo-sim-<stage>-cluster`, `vpc` from network, `containerInsightsV2: DISABLED` (R5.1). No capacity providers here (§8).
- **Task log group** `logs.LogGroup` `/sumo-sim/<stage>/tasks`, retention 14 days from config, `removalPolicy: DESTROY` (logs are disposable; FS › Architecture, Observability row).
- **Task role** `sumo-sim-<stage>-task`, trust `ecs-tasks.amazonaws.com` with `aws:SourceAccount` = this account. Policy written statement by statement (not `grantRead`/`grantWrite`, which add `s3:List*` and `GetBucket*`):

| Sid | Actions | Resources | Condition |
| --- | --- | --- | --- |
| `ReadInputs` | `s3:GetObject` | `<bucket>/inputs/*`, `<bucket>/studies/*`, `<bucket>/worlds/*` | — |
| `ListReadPrefixes` | `s3:ListBucket` | `<bucket>` | `StringLike s3:prefix` ∈ `inputs/*`, `studies/*`, `worlds/*` |
| `WriteOutputs` | `s3:PutObject` | `<bucket>/results/*`, `<bucket>/runs/*`, `<bucket>/viewer-data/*`, `<bucket>/worlds/*` | — |

  `ListBucket` lets a task tell "absent" (404) from "forbidden" (403) on a read prefix, which the world cache check needs (AGENTS §4, Worlds and sessions). It is limited to the read prefixes (R6.1).
- **Execution role** `sumo-sim-<stage>-task-exec`: `ecr:GetAuthorizationToken` (resource `*`, which the action requires), `ecr:BatchGetImage`, `ecr:GetDownloadUrlForLayer`, `ecr:BatchCheckLayerAvailability` on the CDK asset repository ARN for this qualifier (`cdk-<qualifier>-container-assets-<account>-<region>`), `logs:CreateLogStream`/`logs:PutLogEvents` on the task log group (R6.2). The build writes these statements explicitly instead of letting each `ContainerImage.fromAsset` grant its own, so one role serves all task definitions.
- **Smoke task definition** `sumo-sim-<stage>-smoke`: Fargate, `tasks.smoke` size, `runtimePlatform` from config, one container `smoke` from `ContainerImage.fromAsset("infra/smoke", { platform: LINUX_AMD64 or LINUX_ARM64 to match })`, `awslogs` to the task log group with stream prefix `smoke`, environment `SUMO_SIM_BUCKET`, `SMOKE_EGRESS_HOST`, `SMOKE_EGRESS_PORT`, `SMOKE_TIMEOUT_S`, `AWS_REGION` (R5.7).
- **Simulation task definitions** (`SimTaskDefinition` construct; only when `sim/Dockerfile` exists, D5):
  - `sumo-sim-<stage>-session`: `tasks.session` size; container `sim` from `ContainerImage.fromAsset("sim", { platform })`; `awslogs` stream prefix `session`; environment `SUMO_SIM_BUCKET`, `AWS_REGION`. No command: M4 passes the command per run (FS › How a study runs, step 3: S3 pointers only).
  - `sumo-sim-<stage>-world`: only when `tasks.world` is set (R5.5); tag `launch=on-demand`; stream prefix `world`.
  - Both use the task role and execution role above; both carry the stack tags, so M4 can propagate them to tasks (§14).
- Outputs: `ClusterName`, `SmokeTaskDefinitionArn`, `TaskLogGroupName`, and `SessionTaskDefinitionArn` / `WorldTaskDefinitionArn` when they exist.

## 8. Capacity stack

One `ecs.CfnClusterCapacityProviderAssociations` on the cluster name: `capacityProviders: ["FARGATE"]`, plus `"FARGATE_SPOT"` when `fargateSpot` is `true`; `defaultCapacityProviderStrategy: []` (R5.2, R5.3). With no default strategy every RunTask must name its capacity, which M4 does: Spot first, then `FARGATE` (aws.md › Workflows).

If the first deploy fails on this stack because Spot is unavailable, only this stack rolls back; Ahmad sets `fargateSpot: false` and redeploys. The on-demand path is unaffected because it needs only `FARGATE` (D4).

## 9. Cost stack

Created only when `budget.enabled` is `true` and `budget.email` is set (R7.1, R7.2).

- `budgets.CfnBudget`: `budgetName: sumo-sim-<stage>-monthly`, `budgetType: COST`, `timeUnit: MONTHLY`, `budgetLimit: { amount: max(limitsUsd), unit: USD }`.
- Tag filter on `user:project$sumo-sim`: `costFilters: { TagKeyValue: [...] }`, or the newer filter-expression property if the pinned `aws-cdk-lib` offers it for `AWS::Budgets::Budget`. The build records which in `docs/50`.
- One notification per entry in `limitsUsd`: `ACTUAL`, `GREATER_THAN`, `thresholdType: ABSOLUTE_VALUE`, threshold = the limit; subscriber `EMAIL` = `budget.email`.

A tag-filtered budget sees spend only for tagged resources, and only after the tag is activated as a cost allocation tag (§14).

## 10. Bootstrap stack

Present only with `-c bootstrap=true` (R6.5, D2). Ahmad deploys it once from his machine: `npx cdk deploy -c stage=dev -c bootstrap=true sumo-sim-dev-bootstrap`.

- **OIDC provider.** If `github.oidcProviderArn` is `null`: `iam.CfnOIDCProvider` for `https://token.actions.githubusercontent.com`, client id `sts.amazonaws.com` (a native resource, no custom-resource Lambda). Otherwise reference the ARN (R6.6).
- **Deploy role** `sumo-sim-<stage>-github-deploy`, `maxSessionDuration: 1h`, trust `sts:AssumeRoleWithWebIdentity` from the provider with:
  - `StringEquals token.actions.githubusercontent.com:aud = sts.amazonaws.com`
  - `StringEquals token.actions.githubusercontent.com:sub = repo:<owner>/<repo>:environment:<github.environment>` (aws.md › IAM explains why `environment:dev`, not the branch ref) (R6.3).
- **Permissions:** one statement, `sts:AssumeRole` on `arn:aws:iam::<account>:role/cdk-<qualifier>-*`. That covers the deploy, file-publishing, image-publishing and lookup roles of this qualifier in both bootstrapped Regions, and nothing else (R6.4). Everything the deploy then does runs as the bootstrap's CloudFormation execution role (OQ-4).
- Output: `DeployRoleArn` → repository variable `AWS_DEPLOY_ROLE_ARN` (README §7).

## 11. Smoke container and script

`infra/smoke/smoke.py` (Python 3.12, standard library plus `boto3`):

1. Egress check: `socket.create_connection((SMOKE_EGRESS_HOST, SMOKE_EGRESS_PORT), timeout=SMOKE_TIMEOUT_S)`. A connection means egress is open; a timeout or `OSError` means blocked.
2. Unless `--self-test`: read the task ARN and `ImageID` from `$ECS_CONTAINER_METADATA_URI_V4/task`; `put_object` to `runs/study_id=smoke-m1/<task-id>.json` with `{"task_arn", "image_id", "utc", "egress_blocked", "egress_target"}`.
3. Print one JSON line with the same fields plus `s3_key` and `s3_write_ok`.
4. Exit 0 if egress was blocked and the write succeeded (or in `--self-test`, if egress was blocked); exit 1 if egress was open; exit 2 if the write failed (R8.1, R8.2).

`--self-test` makes no AWS call: it runs step 1 only. Run with `docker run --network none`, it must report `egress_blocked: true`.

`infra/scripts/smoke-task.sh <stage> <FARGATE|FARGATE_SPOT>` (Ahmad only; the header says agents never run it, R8.3): reads the stack outputs with `aws cloudformation describe-stacks`, starts the smoke task with `aws ecs run-task` (capacity provider strategy as given, `assignPublicIp=DISABLED`, `--propagate-tags TASK_DEFINITION`), waits with `aws ecs wait tasks-stopped`, prints the container exit code and `stoppedReason`, lists `runs/study_id=smoke-m1/`, and exits with the container's exit code.

## 12. Post-merge checks (Ahmad runs these; they are the done-when)

1. Put the answers to OQ-1, OQ-2, OQ-3, OQ-12 and the S3 prefix list id (§5) in `infra/config/dev.json` (a small PR), and the budget email if it goes in config.
2. In the payer account's Billing console, activate `project` as a cost allocation tag. Until then the budget sees no spend (§14).
3. Bootstrap both Regions with the chosen qualifier: `npx cdk bootstrap aws://<account>/ap-southeast-5 aws://<account>/us-east-1 --qualifier <q>` (P4).
4. `npx cdk deploy -c stage=dev -c bootstrap=true sumo-sim-dev-bootstrap`; set `AWS_DEPLOY_ROLE_ARN` and `AWS_REGION=ap-southeast-5`; create the `dev` environment (README §7).
5. Run `deploy-dev` (workflow_dispatch or the next merge). **Done-when part 1:** the run is green and the five non-bootstrap stacks exist.
6. `infra/scripts/smoke-task.sh dev FARGATE`. **Done-when part 2:** exit 0, `egress_blocked: true`, and the object exists under `runs/study_id=smoke-m1/`.
7. If `fargateSpot` is `true`: `infra/scripts/smoke-task.sh dev FARGATE_SPOT`. Exit 0 confirms Spot in `ap-southeast-5` (FS › Malaysia first, step 3). A capacity error, or a failed capacity stack, means set `fargateSpot: false`.
8. Paste the outputs of 5–7 into `docs/60-evidence/m1-infra-baseline.md` (OQ-16).

## 13. Failure handling

| What fails | Where it shows | Effect | Response |
| --- | --- | --- | --- |
| Invalid or incomplete stage config | synth (CI and tests) | nothing deploys | message names the field (R1.4) |
| A lookup sneaks in | `app.test.ts` (missing context) | CI red | remove it; put the value in config (R1.5) |
| `FARGATE_SPOT` not available | capacity stack deploy | only that stack rolls back | `fargateSpot: false` (D4) |
| `AWS::Budgets::Budget` not available in the Region | cost stack deploy | only that stack rolls back | `budget.enabled: false`; OQ-10 |
| An endpoint service missing in an AZ | network stack deploy | network and its dependants fail | choose AZs that have all three (§3) |
| OIDC provider already exists | bootstrap stack deploy | bootstrap fails, CI not affected | set `github.oidcProviderArn` (OQ-3) |
| Qualifier differs from the bootstrap | any deploy ("SSM parameter /cdk-bootstrap/<q>/version not found") | deploy fails | match `cdkQualifier` to the bootstrap (OQ-2) |
| Bucket name taken | data stack deploy | data and compute fail | the name holds account and Region, so it already exists in this account: investigate before anything else |
| S3 gateway endpoint missing from a route table | task start (`CannotPullContainerError`) | task fails loudly | the network test asserts the endpoint on every route table |
| Image built for the wrong CPU architecture | task start (`exec format error`) | task fails loudly | asset `platform` follows `tasks.architecture` (R5.8) |
| Fargate quota lower than config | M4's RunTask throttling | children fail or wait | config holds the granted quota (§3) |

## 14. Silent failures that apply here

From AGENTS §9:

- **An Athena partition that was never registered returns zero rows.** M1's workgroup and tables make this possible; M4 registers partitions. M1 adds no partition projection, so the failure stays where M4 can test for it.
- **Step Functions log delivery is best effort.** Not M1's; M1's bucket holds the run records that are the audit trail.

New ones this module introduces (proposed for AGENTS §9 in the build PR):

- **A tag-filtered budget reports USD 0** until `project` is activated as a cost allocation tag, and it never sees untagged spend. §12 step 2.
- **Fargate spend is untagged unless the task is.** Tasks inherit tags only when RunTask asks for it (`propagateTags: TASK_DEFINITION`). Without it the largest cost line is invisible to the budget. M4 must set it, and its state machine role needs `ecs:TagResource` for tagged RunTask calls.
- **A smoke test that "passes" with egress open** is impossible by construction: the script exits 1 when the connection succeeds.

## 15. Testing

All tests are Jest with `aws-cdk-lib/assertions`, synthesize in-process, and need no credentials (R9.3). `npm test` runs them; CI also runs `npx cdk synth --quiet -c stage=dev`.

| File | Asserts |
| --- | --- |
| `config.test.ts` | the fixture validates; each missing or wrong field fails with its name; Region defaults to `ap-southeast-5`; `us-east-1` is refused; Fargate CPU/memory pairs are checked |
| `naming.test.ts` | prefixes and the Glue name |
| `network.test.ts` | no `NatGateway`, `InternetGateway`, `VPCGatewayAttachment`, `EgressOnlyInternetGateway`; no subnet with `MapPublicIpOnLaunch: true`; no route to `0.0.0.0/0` or `::/0`; S3 gateway endpoint on every route table; three interface endpoints with private DNS; task SG rules exactly as §5; endpoint SG ingress exactly 443 from the task SG |
| `data.test.ts` | bucket name, versioning, all four BPA flags, SSE-S3, TLS-deny statement, 30-day noncurrent expiry, `DeletionPolicy: Retain`; Glue database; workgroup enforced, output location under `athena-results/`, cutoff = 10 GB in bytes |
| `glue-table.test.ts` | the fixture schema becomes a Parquet table partitioned by `study_id`; an unknown type fails with file and column named; no schema files → no tables |
| `compute.test.ts` | task role statements exactly as §7 (no other action or resource); execution role statements as §7; log retention 14; Container Insights off; smoke task definition present; session/world absent without `sim/Dockerfile`, present with the fixture; world absent while `tasks.world` is `null`; world tagged `launch=on-demand` |
| `capacity.test.ts` | `fargateSpot: true` → both providers; `false` → `FARGATE` only; empty default strategy |
| `cost.test.ts` | tag filter, two ACTUAL notifications at 100 and 200 to the email; no cost stack when the email is `null` or `budget.enabled` is `false` |
| `bootstrap.test.ts` | stack absent without `-c bootstrap=true`; trust conditions exactly `aud` and `sub` as §10; permissions exactly `sts:AssumeRole` on `cdk-<qualifier>-*`; provider created only when the ARN is `null` |
| `app.test.ts` | every stack of `dev` synthesizes with and without `bootstrap`; no missing context; every taggable resource has the three tags; no stack in `us-east-1`; no ARN, account id or Region literal in `lib/` or `bin/` (a grep in the test) |
| `guardrails.test.ts` | each guard in `lib/guardrails.ts` catches a template deliberately broken in the test (NAT, IGW, public subnet, default route, public bucket, task role writing to `inputs/*`, task SG ingress, Glue crawler), so a guard that silently passes everything fails here |

## 16. Running synth on a laptop

Agents verify with `npm test`, which synthesizes every stack in-process. `npx cdk synth` runs in CI, where there are no credentials. On a machine that holds AWS credentials, the CDK CLI asks STS for the default account before synthesizing, which is an AWS API call; so on Ahmad's laptop agents run only `npm test` (CLAUDE.md, "No AWS from this machine").
