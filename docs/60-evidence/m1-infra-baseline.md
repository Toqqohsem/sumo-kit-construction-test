# M1 Infra baseline: evidence (stage 60)

Real output of every task verification, in task order, then the CI-equivalent run. Commands ran from the repository root in Git Bash on Ahmad's Windows 11 laptop (Docker Desktop, engine 29.9.3, linux/x86_64). No command called AWS: the verification commands are `npm test`, `docker` against a local image, `bash -n` and, in the CI-equivalent run, `cdk synth` inside a container with no network and no credentials.

- **Host:** Node v26.13.1, npm 11.20.0. CI uses Node 24, so the CI-equivalent run below uses `node:24-bookworm-slim`.
- **Final runs.** Every block below was produced by re-running the task's verification against the code in this PR, after all tasks were done. `NO_COLOR=1` was set to keep colour codes out of the text.
- **Test names.** Jest 30 switches to an "agent" reporter that prints only failures when it detects an AI agent (here, the `CLAUDECODE` and `AI_AGENT` environment variables). `jest.config.js` sets `reporters: ['default']` and `verbose: true`, so every test is listed by name, in CI too.

## Task 1: scaffold the CDK app

Clean install from `package-lock.json`, then a type-check of the whole project.

```
$ npm --prefix infra ci && npm --prefix infra run build
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 312 packages, and audited 335 packages in 27s

51 packages are looking for funding
  run `npm fund` for details

18 moderate severity vulnerabilities

To address all issues (including breaking changes), run:
  npm audit fix --force

Run `npm audit` for details.
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.

> sumo-sim-infra@0.1.0 build
> tsc --noEmit

exit 0
```

## Task 2: stage config and validation

```
$ npm --prefix infra test -- config.test.ts

> sumo-sim-infra@0.1.0 test
> jest config.test.ts

PASS test/config.test.ts
  stage config
    √ the fixture validates (2 ms)
    √ the committed dev config validates and carries the answers from the spec review (1 ms)
    √ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    √ Region defaults to ap-southeast-5 when omitted (R1.2)
    √ us-east-1 is refused (R1.6) (1 ms)
    √ account: a wrong or missing value fails with the field named (case 0)
    √ account: a wrong or missing value fails with the field named (case 1)
    √ availabilityZones: a wrong or missing value fails with the field named (case 2) (1 ms)
    √ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    √ vpcCidr: a wrong or missing value fails with the field named (case 4)
    √ vpcCidr: a wrong or missing value fails with the field named (case 5) (1 ms)
    √ vpcCidr: a wrong or missing value fails with the field named (case 6)
    √ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    √ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    √ tags.owner: a wrong or missing value fails with the field named (case 9) (1 ms)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    √ fargateSpot: a wrong or missing value fails with the field named (case 12)
    √ tasks.architecture: a wrong or missing value fails with the field named (case 13)
    √ tasks.session: a wrong or missing value fails with the field named (case 14)
    √ tasks.session.cpu: a wrong or missing value fails with the field named (case 15)
    √ tasks.world: a wrong or missing value fails with the field named (case 16) (1 ms)
    √ tasks.smoke: a wrong or missing value fails with the field named (case 17)
    √ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18)
    √ logs.retentionDays: a wrong or missing value fails with the field named (case 19)
    √ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    √ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    √ budget.limitsUsd: a wrong or missing value fails with the field named (case 22)
    √ budget.email: a wrong or missing value fails with the field named (case 23)
    √ smoke.egressPort: a wrong or missing value fails with the field named (case 24) (1 ms)
    √ an unknown field: a wrong or missing value fails with the field named (case 25)
    √ an unknown nested field: a wrong or missing value fails with the field named (case 26)
    √ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    √ null is allowed for account, world size, budget email and Athena expiry
    √ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    √ every problem is reported at once, not only the first
    √ loadConfig refuses a file whose stage field differs from its name (13 ms)

Test Suites: 1 passed, 1 total
Tests:       37 passed, 37 total
Snapshots:   0 total
Time:        0.327 s, estimated 1 s
Ran all test suites matching config.test.ts.
exit 0
```

## Task 3: names and tags

```
$ npm --prefix infra test -- naming.test.ts

> sumo-sim-infra@0.1.0 test
> jest naming.test.ts

PASS test/naming.test.ts
  names and tags
    √ prefixes follow sumo-sim-<stage> (1 ms)
    √ a name part with upper case, spaces or underscores is refused (9 ms)
    √ the Glue database uses an underscore, because Glue forbids hyphens
    √ the bucket name is sumo-sim-<account>-<region> (1 ms)
    √ project tags carry project, stage and owner from config (1 ms)
    √ applyTags reaches a resource deep in the tree (733 ms)

Test Suites: 1 passed, 1 total
Tests:       6 passed, 6 total
Snapshots:   0 total
Time:        1.032 s, estimated 3 s
Ran all test suites matching naming.test.ts.
exit 0
```

## Task 4: network stack

```
$ npm --prefix infra test -- network.test.ts

> sumo-sim-infra@0.1.0 test
> jest network.test.ts

PASS test/network.test.ts
  network stack
    √ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (5 ms)
    √ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    √ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (5 ms)
    √ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    √ the S3 gateway endpoint is on every route table (R3.3)
    √ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (1 ms)
    √ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4)
    √ the endpoint security group allows only 443 from the task security group (R3.5)
    √ the default security group loses its rules (restrictDefaultSecurityGroup)
    √ outputs give the subnet ids and the task security group for RunTask (1 ms)
    √ nothing in the stack needs a context lookup (R1.5) (32 ms)

Test Suites: 1 passed, 1 total
Tests:       11 passed, 11 total
Snapshots:   0 total
Time:        1.164 s, estimated 2 s
Ran all test suites matching network.test.ts.
exit 0
```

### Task 4, extra: the egress guard catches CDK's default behaviour

A mutation, run once and then reverted. `lib/network-stack.ts` was changed to add the two task egress rules with `addEgressRule()`, as CDK does by default. CDK then writes them as separate `AWS::EC2::SecurityGroupEgress` resources and drops the group's "no traffic" placeholder, so the group keeps AWS's default allow-all egress. Two network tests fail on it, one of them the `defaultEgressKept` guard. Output trimmed to the failing assertions and the summary; the file was restored from a copy before any other run.


```
$ # mutation: lib/network-stack.ts uses addEgressRule() (CDK default) instead of inline egress
$ npm --prefix infra test -- network.test.ts
    × every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (3 ms)
    √ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    √ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (6 ms)
    √ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    √ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    √ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3)
    × the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (2 ms)
    √ the endpoint security group allows only 443 from the task security group (R3.5)
    √ the default security group loses its rules (restrictDefaultSecurityGroup)
    √ outputs give the subnet ids and the task security group for RunTask (1 ms)
    √ nothing in the stack needs a context lookup (R1.5) (34 ms)
    +   "defaultEgressKept: TaskSecurityGroup2D2EA438: no inline egress, so AWS's default allow-all egress stays",
      24 |     expect(defaultEgressKept(t.toJSON())).toEqual([]);
    Expected: [{"Description": "HTTPS to the interface endpoints", "DestinationSecurityGroupId": {"Fn::GetAtt": ["EndpointSecurityGroupF840B798", "GroupId"]}, "FromPort": 443, "IpProtocol": "tcp", "ToPort": 443}, {"Description": "HTTPS to S3 through the gateway endpoint", "DestinationPrefixListId": "pl-0123abcd", "FromPort": 443, "IpProtocol": "tcp", "ToPort": 443}]
Test Suites: 1 failed, 1 total
Tests:       2 failed, 9 passed, 11 total
exit 1
```

## Task 5: data stack

```
$ npm --prefix infra test -- data.test.ts

> sumo-sim-infra@0.1.0 test
> jest data.test.ts

PASS test/data.test.ts
  data stack
    √ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (3 ms)
    √ the bucket is named sumo-sim-<account>-<region> (R4.1) (6 ms)
    √ with no account in config, the bucket name takes the deploying account (59 ms)
    √ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    √ the bucket policy denies every request that is not TLS (R4.1) (1 ms)
    √ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (50 ms)
    √ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    √ the Glue database is sumo_sim, and there is no crawler (R4.3)
    √ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4) (1 ms)
    √ outputs name the bucket, database and workgroup (1 ms)

Test Suites: 1 passed, 1 total
Tests:       10 passed, 10 total
Snapshots:   0 total
Time:        1.172 s, estimated 2 s
Ran all test suites matching data.test.ts.
exit 0
```

## Task 6: Glue table construct

The `console.log` block is the full `runs` column mapping generated from `scenarios/schema/run-record.schema.json`, printed by the last test so it can be reviewed.

```
$ npm --prefix infra test -- glue-table.test.ts

> sumo-sim-infra@0.1.0 test
> jest glue-table.test.ts

  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>

      at Object.<anonymous> (test/glue-table.test.ts:162:13)

PASS test/glue-table.test.ts
  Glue tables from schema files
    √ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (692 ms)
    √ an unknown type fails synthesis with the file and the column named (4 ms)
    √ a table file must be partitioned by study_id only, and may not carry study_id as a column (4 ms)
    √ no schema files and no run-record schema → no tables (19 ms)
    √ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (21 ms)
    √ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    √ a schema construct with no obvious Glue type fails with its path named: a free-form object
    √ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types
    √ a schema construct with no obvious Glue type fails with its path named: an array without items
    √ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    √ a schema construct with no obvious Glue type fails with its path named: allOf
    √ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    √ a recursive $ref fails instead of looping
    √ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (7 ms)
    √ every runs column type in the real run record, printed for review (8 ms)

Test Suites: 1 passed, 1 total
Tests:       15 passed, 15 total
Snapshots:   0 total
Time:        1.014 s, estimated 4 s
Ran all test suites matching glue-table.test.ts.
exit 0
```

## Task 7: smoke container

The image was already built once in this session; `-q` prints only its id. The first, full build log (`--progress=plain`) is not repeated here.

```
$ docker build -t sumo-sim-smoke infra/smoke && docker run --rm --network none sumo-sim-smoke --self-test
sha256:34ea663fec6f7065543552c5a55686443859bf5c0b55fa02c627bc14bc4c7eb9
{"egress_blocked": true, "egress_target": "1.1.1.1:443", "self_test": true, "utc": "2026-12-04T00:52:27+00:00"}
exit 0
```

### Task 7, extra: the other exit paths and the user

Not part of the task's verification. With the default Docker network the egress check connects to `1.1.1.1:443`, so the self-test must report `"egress_blocked": false` and exit 1. Without `--self-test` and outside ECS there is no task metadata, so the run must exit 2 before any AWS call. The container runs as uid 10001.


```
$ docker run --rm sumo-sim-smoke --self-test   # default bridge network: egress open, must exit 1
{"egress_blocked": false, "egress_target": "1.1.1.1:443", "self_test": true, "utc": "2026-12-04T00:34:35+00:00"}
exit 1

$ docker run --rm --network none sumo-sim-smoke   # no --self-test, no ECS metadata: must exit 2 without any AWS call
{"egress_blocked": true, "egress_target": "1.1.1.1:443", "error": "KeyError: 'ECS_CONTAINER_METADATA_URI_V4'", "s3_key": null, "s3_write_ok": false, "self_test": false, "utc": "2026-12-04T00:34:40+00:00"}
exit 2

$ docker run --rm --entrypoint id sumo-sim-smoke
uid=10001(smoke) gid=10001(smoke) groups=10001(smoke)
exit 0
```

## Task 8: compute stack

```
$ npm --prefix infra test -- compute.test.ts

> sumo-sim-infra@0.1.0 test
> jest compute.test.ts

PASS test/compute.test.ts
  compute stack
    √ every guardrail passes: the task role writes only under its four prefixes (R9.1) (3 ms)
    √ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (6 ms)
    √ the task log group keeps 14 days (R5.1)
    √ only this account’s ECS tasks may assume the task and execution roles (1 ms)
    √ the task role has exactly the three statements of design §7, and nothing else (R6.1)
    √ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    √ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    √ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    √ session and world are absent while sim/Dockerfile does not exist (D5) (100 ms)
    √ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    √ the world task is absent while tasks.world is null (R5.5, OQ-9)
    √ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (107 ms)
    √ ARM64 in config makes every task definition ARM64 (R5.8) (95 ms)
    √ outputs give the cluster, log group and task definitions (2 ms)

Test Suites: 1 passed, 1 total
Tests:       14 passed, 14 total
Snapshots:   0 total
Time:        1.61 s, estimated 2 s
Ran all test suites matching compute.test.ts.
exit 0
```

## Task 9: capacity stack

```
$ npm --prefix infra test -- capacity.test.ts

> sumo-sim-infra@0.1.0 test
> jest capacity.test.ts

PASS test/capacity.test.ts
  capacity stack
    √ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (1042 ms)
    √ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (112 ms)
    √ the default strategy is empty, so every RunTask must name its capacity (design §8) (115 ms)
    √ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (107 ms)

Test Suites: 1 passed, 1 total
Tests:       4 passed, 4 total
Snapshots:   0 total
Time:        1.631 s, estimated 2 s
Ran all test suites matching capacity.test.ts.
exit 0
```

## Task 10: cost stack

```
$ npm --prefix infra test -- cost.test.ts

> sumo-sim-infra@0.1.0 test
> jest cost.test.ts

PASS test/cost.test.ts
  cost stack
    √ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (4 ms)
    √ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (5 ms)
    √ the budget is filtered on the project tag (R7.1)
    √ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (1 ms)
    √ the budget is the only resource in its stack (R7.2, D4) (1 ms)
    √ no cost stack is wanted when the email is null or the budget is disabled (design §9) (3 ms)

Test Suites: 1 passed, 1 total
Tests:       6 passed, 6 total
Snapshots:   0 total
Time:        0.97 s, estimated 1 s
Ran all test suites matching cost.test.ts.
exit 0
```

### Task 10, extra: where CloudFormation offers `AWS::Budgets::Budget` (OQ-10)

CDK 2.278 validates every template at synthesis with a bundled, offline CloudFormation registry (`@aws/cloudformation-validate` 1.17.1). On the first run of this task it warned `Resource type 'AWS::Budgets::Budget' does not exist in 'ap-southeast-5'`. This throwaway probe (not committed) asked the same validator about nearby Regions. Ahmad chose `ap-southeast-1`, the nearest one listed (AGENTS §1). The registry is offline data; the first deploy confirms it.


```
$ npx ts-node --prefer-ts-exts .probe/budget-regions.ts   # in infra/; a throwaway probe, not committed
ap-southeast-5  not offered (Type: Resource type 'AWS::Budgets::Budget' does not exist in 'ap-southeast-5')
ap-southeast-1  offered
ap-southeast-3  not offered (Type: Resource type 'AWS::Budgets::Budget' does not exist in 'ap-southeast-3')
ap-southeast-7  not offered (Type: Resource type 'AWS::Budgets::Budget' does not exist in 'ap-southeast-7')
ap-east-1       not offered (Type: Resource type 'AWS::Budgets::Budget' does not exist in 'ap-east-1')
us-east-1       offered
exit 0
```

## Task 11: bootstrap stack

```
$ npm --prefix infra test -- bootstrap.test.ts

> sumo-sim-infra@0.1.0 test
> jest bootstrap.test.ts

PASS test/bootstrap.test.ts
  bootstrap stack
    √ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (684 ms)
    √ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (13 ms)
    √ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (13 ms)
    √ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (12 ms)
    √ the stack holds only the provider and the role, and outputs the role ARN (13 ms)

Test Suites: 1 passed, 1 total
Tests:       5 passed, 5 total
Snapshots:   0 total
Time:        1.043 s
Ran all test suites matching bootstrap.test.ts.
exit 0
```

## Task 12: app wiring

```
$ npm --prefix infra test -- app.test.ts

> sumo-sim-infra@0.1.0 test
> jest app.test.ts

PASS test/app.test.ts
  the dev app
    √ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (101 ms)
    √ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    √ every stack passes every guardrail (R9.1) (7 ms)
    √ no stack needs a context lookup (R1.5)
    √ every stack uses the project qualifier sumosim (OQ-2)
    √ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10)
    √ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    √ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    √ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    √ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (2 ms)
    √ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (1752 ms)

Test Suites: 1 passed, 1 total
Tests:       11 passed, 11 total
Snapshots:   0 total
Time:        3.434 s, estimated 4 s
Ran all test suites matching app.test.ts.
exit 0
```

## Task 13: guardrail checks

```
$ npm --prefix infra test -- guardrails.test.ts

> sumo-sim-infra@0.1.0 test
> jest guardrails.test.ts

PASS test/guardrails.test.ts
  guardrails
    √ every template of the dev app passes every guard (with the bootstrap stack too) (1064 ms)
    √ a NAT gateway is caught (1 ms)
    √ an internet gateway, its attachment and an egress-only gateway are caught
    √ a public subnet is caught
    √ a default route, IPv4 or IPv6, is caught
    √ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught
    √ a bucket whose policy does not deny non-TLS requests is caught
    √ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket
    √ ingress into the task security group is caught, inline or as its own resource
    √ endpoint ingress other than 443 from a security group is caught (1 ms)
    √ a security group with no inline egress (AWS default allow-all stays) is caught
    √ egress to 0.0.0.0/0 or ::/0 is caught
    √ a Glue crawler is caught
    √ checkTemplate runs every guard and labels each violation

Test Suites: 1 passed, 1 total
Tests:       14 passed, 14 total
Snapshots:   0 total
Time:        1.32 s, estimated 2 s
Ran all test suites matching guardrails.test.ts.
exit 0
```

## Task 14: smoke-task script

Syntax check only. The script calls AWS, so it was never run.

```
$ bash -n infra/scripts/smoke-task.sh
exit 0
```

## Task 15: CI-equivalent run on Node 24, with no network and no AWS credentials

The same commands as `ci.yml`'s "CDK assertion tests and synth" step, in `node:24-bookworm-slim` (`node@sha256:f3690d9da7fcdea20facb2f14f08cbd0f6e442164d8b4bae44f11e850597b48f`).

1. A first container (network on, nothing from `~/.aws` mounted) copied the repository into a Docker volume, without `.git` and without the host's `node_modules`, and ran `npm ci --no-audit --no-fund` in `infra/`.
2. A second container ran everything below with `--network none` and `CDK_DISABLE_CLI_TELEMETRY=true`. With no credentials and no network, `cdk synth` cannot reach AWS, so CLAUDE.md's "No AWS from this machine" holds even though this laptop holds credentials (design §16).

The last block reads the stack list and each stack's resource count from `cdk.out`.


```
$ node --version && npm --version
v24.23.0
11.21.3
$ env | grep -c ^AWS_ ; ls ~/.aws   # no AWS credentials in this container
0
ls: cannot access '/root/.aws': No such file or directory
$ npm test

> sumo-sim-infra@0.1.0 test
> jest

  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>

      at Object.<anonymous> (test/glue-table.test.ts:162:13)

PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (1234 ms)
    ✓ an unknown type fails synthesis with the file and the column named (11 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (3 ms)
    ✓ no schema files and no run-record schema → no tables (45 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (58 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    ✓ a recursive $ref fails instead of looping
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (2 ms)
    ✓ every runs column type in the real run record, printed for review (22 ms)

PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (2151 ms)
    ✓ a NAT gateway is caught (1 ms)
    ✓ an internet gateway, its attachment and an egress-only gateway are caught (1 ms)
    ✓ a public subnet is caught
    ✓ a default route, IPv4 or IPv6, is caught (1 ms)
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (1 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught (1 ms)
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (3 ms)
    ✓ ingress into the task security group is caught, inline or as its own resource (1 ms)
    ✓ endpoint ingress other than 443 from a security group is caught
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation

PASS test/config.test.ts
  stage config
    ✓ the fixture validates (2 ms)
    ✓ the committed dev config validates and carries the answers from the spec review (1 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (17 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2)
    ✓ us-east-1 is refused (R1.6) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 0)
    ✓ account: a wrong or missing value fails with the field named (case 1)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2) (1 ms)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7) (4 ms)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11) (1 ms)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 12)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 13)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 14) (1 ms)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 15)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 16) (1 ms)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 17)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18) (1 ms)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 19) (1 ms)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 22) (1 ms)
    ✓ budget.email: a wrong or missing value fails with the field named (case 23)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 24)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 25) (1 ms)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 26)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (5 ms)
    ✓ every problem is reported at once, not only the first (1 ms)
    ✓ loadConfig refuses a file whose stage field differs from its name (10 ms)

PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (8 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (3 ms)
    ✓ the task log group keeps 14 days (R5.1) (1 ms)
    ✓ only this account’s ECS tasks may assume the task and execution roles (1 ms)
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (3 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (206 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9) (1 ms)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (118 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (109 ms)
    ✓ outputs give the cluster, log group and task definitions (1 ms)

PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (2 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (2 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (5 ms)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5) (10 ms)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (94 ms)

PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (22 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (2 ms)
    ✓ with no account in config, the bucket name takes the deploying account (59 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (4 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (60 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3) (1 ms)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4)
    ✓ outputs name the bucket, database and workgroup (1 ms)

PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (824 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (25 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (12 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (15 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (20 ms)

PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (2 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (3 ms)
    ✓ the budget is filtered on the project tag (R7.1) (1 ms)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (1 ms)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (7 ms)

PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (2 ms)
    ✓ a name part with upper case, spaces or underscores is refused (3 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens
    ✓ the bucket name is sumo-sim-<account>-<region>
    ✓ project tags carry project, stage and owner from config (3 ms)
    ✓ applyTags reaches a resource deep in the tree (1090 ms)

PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (1429 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (117 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (98 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (113 ms)

PASS test/app.test.ts (5.101 s)
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (186 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    ✓ every stack passes every guardrail (R9.1) (4 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2) (1 ms)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (2935 ms)

Test Suites: 11 passed, 11 total
Tests:       133 passed, 133 total
Snapshots:   0 total
Time:        7.264 s
Ran all test suites.
exit 0
$ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /w/infra/cdk.out
Supply a stack id (Network, Data, Compute, Capacity, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
exit 0
$ # stacks and resource count per stack, read from cdk.out
sumo-sim-dev-network     aws://614817374855/ap-southeast-5     17 resources
    EC2::VPC x1, EC2::Subnet x2, EC2::RouteTable x2, EC2::SubnetRouteTableAssociation x2, Custom::VpcRestrictDefaultSG x1, EC2::VPCEndpoint x4, IAM::Role x1, Lambda::Function x1, EC2::SecurityGroup x2, EC2::SecurityGroupIngress x1
sumo-sim-dev-data        aws://614817374855/ap-southeast-5     10 resources
    S3::Bucket x1, S3::BucketPolicy x1, Glue::Database x1, Athena::WorkGroup x1, Glue::Table x6
sumo-sim-dev-compute     aws://614817374855/ap-southeast-5      6 resources
    ECS::Cluster x1, Logs::LogGroup x1, IAM::Role x2, ECS::TaskDefinition x2
sumo-sim-dev-capacity    aws://614817374855/ap-southeast-5      1 resources
    ECS::ClusterCapacityProviderAssociations x1
sumo-sim-dev-cost        aws://614817374855/ap-southeast-1      2 resources
    Budgets::Budget x1, CDK::Metadata x1
```

## Not yet evidenced: the done-when checks (post-merge)

M1's done-when (CI deploys; a test task writes to S3 with no internet route) needs AWS, so it runs after the merge, by Ahmad, in README §5 steps 8–10. Their output goes into this file through a follow-up PR (OQ-16, default kept).
