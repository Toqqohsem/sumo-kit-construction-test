# M1 Infra baseline: completion report (stage 50)

Built by Claude Code (Opus 5.5) from `.kiro/specs/m1-infra-baseline/` as merged in PR #2, task by task, on branch `build/m1-infra-baseline`. Ahmad's answers to the open questions came with the build prompt (3 Dec 2026); three more came during the build (4 Dec 2026). The verification output for every task is in `docs/60-evidence/m1-infra-baseline.md`.

## Summary

All 15 tasks in `tasks.md` are done. No command in this build was an AWS call: the verifications are `npm test` (in-process synthesis, R9.3), local `docker`, `bash -n`, and package-registry lookups; `cdk synth` ran only in a container with no network and no credentials. The laptop holds AWS credentials and nothing blocks a host-side call, so this rests on what the commands are (docs/60 › Build host).

- `npm test`: 133 tests in 11 suites pass on Node 24 (the CI-equivalent run, docs/60 › Task 15). Each suite also passes on the host's Node 26 (docs/60 › Tasks 2–13).
- `cdk synth -c stage=dev` passes in a container with no network and no credentials. It gives five stacks:

  | Stack | Region | Resources |
  | --- | --- | --- |
  | `sumo-sim-dev-network` | ap-southeast-5 | 17 |
  | `sumo-sim-dev-data` | ap-southeast-5 | 10 |
  | `sumo-sim-dev-compute` | ap-southeast-5 | 6 |
  | `sumo-sim-dev-capacity` | ap-southeast-5 | 1 |
  | `sumo-sim-dev-cost` | ap-southeast-1 | 2 |

  `sumo-sim-dev-bootstrap` is added only with `-c bootstrap=true`. The cost stack's second resource is CDK's own `CDK::Metadata` (version reporting). CDK added it to the `ap-southeast-1` stack but to none of the `ap-southeast-5` stacks.
- **Done-when** (CI deploys; a test task writes to S3 with no internet route) needs AWS. Ahmad runs it after the merge, in README §5 steps 8–10.
- **Read these first:**
  - Deviation 7: the task security group's egress is written inline, because CDK's default leaves AWS's allow-all egress in place.
  - Deviation 14: the budget lives in `ap-southeast-1`, because CloudFormation has no `AWS::Budgets::Budget` in `ap-southeast-5` (Ahmad's answer to OQ-10).
  - Needs attention 1: Athena cannot read the `runs` table until M2 writes each run record on one line.

## Where the answers came from

The build prompt (from Ahmad's orchestrator, 3 Dec 2026) carried these answers, quoted as given:

> - OQ-1 account and budget email: commit both in infra/config/dev.json. account: 614817374855, budgetEmail: hilman@pepperlabs.my. The repo is public. Ahmad accepts that and will make it private later.
> - OQ-2 CDK qualifier: sumosim, through DefaultStackSynthesizer({ qualifier: 'sumosim' }) on every stack. The bootstrap commands in README.md §5 also set --toolkit-stack-name CDKToolkit-sumosim, so they never overwrite another POC's CDKToolkit stack in this shared account. Ahmad bootstraps both ap-southeast-5 and us-east-1.
> - OQ-3 GitHub OIDC provider: config switch githubOidcProvider: "create" | "import", default "create". "import" builds the ARN from the deploying account (arn:aws:iam::${AWS::AccountId}:oidc-provider/token.actions.githubusercontent.com), so no ARN goes in config. README §5 says: if the bootstrap stack fails because the provider already exists, set "import" and deploy again.
> - OQ-11 architecture: X86_64, because M2's image is linux/amd64.
> - OQ-12 VPC CIDR: 10.0.0.0/16.
> - OQ-14 fargateSpot: false for the first deploy. Fargate Spot is not confirmed in ap-southeast-5; Ahmad flips it to true after one Spot test task succeeds.
> - OQ-17 S3 prefix-list id: pl-8fa045e6. If it is null, `cdk synth -c stage=dev` fails with a clear message that names the lookup command in README §5. The tests use a fixture value.
> - OQ-6 Glue: M1 owns the database and the tables. Generate each table's columns from scenarios/schema/tables/*.json, never from a hand-copied list, and include conflicts. The runs table reads the JSON run records (OpenX JSON SerDe), because AGENTS §4 writes them as .json. aws.md says Parquet, so list this under "Proposed spec or rule changes". M4 owns partition registration.
> - Every other OQ: ship the spec's default.

During the build Ahmad answered three questions in the Claude Code session (4 Dec 2026), each by choosing an option:

| Question | Ahmad's choice |
| --- | --- |
| M2 writes run records across many lines, but the OpenX SerDe needs one per line. How should M1 handle `runs`? | "OpenX + M2 fix later": keep OpenX, flag it, propose an M2 follow-up |
| Generate every `runs` field from the run-record schema (structs and maps), or only the top-level scalars? | "Full mapping" |
| `AWS::Budgets::Budget` is not offered in ap-southeast-5. Where should the budget live? | "ap-southeast-1", the nearest Region that has it (AGENTS §1) |

## Build environment

- Windows 11, Git Bash, Docker Desktop (engine 29.9.3, linux/x86_64). Host Node v26.13.1, npm 11.20.0.
- CI uses Node 24, so the CI-equivalent run used `node:24-bookworm-slim` (Node v24.23.0, npm 11.21.3). There, `npm ci` ran with network but without credentials; `npm test` and `cdk synth` ran with `--network none`.
- **Docker Desktop** was not running at the start of the build. Ahmad started it.
- **No AWS from this laptop.** The laptop holds AWS credentials, and the CDK CLI asks STS for the default account before synthesizing (design §16). So `cdk synth` ran only inside the container above, with no `~/.aws` mounted and no network.

## Pinned versions (task 1)

Exact versions in `infra/package.json`, from npm on 3 Dec 2026:

| Package | Version | Note |
| --- | --- | --- |
| `aws-cdk-lib` | 2.278.0 | latest |
| `constructs` | 10.8.1 | latest |
| `aws-cdk` (CLI) | 2.1149.0 | latest |
| `typescript` | 6.0.3 | not the latest (7.0.2): deviation 1 |
| `ts-node` | 10.9.2 | latest |
| `jest` | 30.5.2 | latest |
| `ts-jest` | 29.4.15 | latest |
| `@types/jest` | 30.0.0 | latest |
| `@types/node` | 24.19.4 | the Node 24 line, not the latest (26.6.11): deviation 1 |

The smoke image (task 7):
- base: `python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016`, the same multi-platform index digest M2 uses;
- `boto3` 1.44.18 and its six dependencies, each exact with hashes, generated with `pip-compile --generate-hashes` (pip-tools 7.7.0) in that image.

`npm audit` reports 18 moderate findings, all in Jest's dev-only dependency tree (`glob`, `minimatch` through `@jest/*` and `babel-plugin-istanbul`). They run only in tests and never ship.

## Open questions: answered or default shipped

| OQ | Status | What the build does |
| --- | --- | --- |
| OQ-1 account id in a public repo | **Answered by Ahmad** | `account: "614817374855"` and `budget.email` are committed in `infra/config/dev.json`. Ahmad accepts the public repo and will make it private later. |
| OQ-2 CDK qualifier | **Answered by Ahmad** | `sumosim`, through `DefaultStackSynthesizer({ qualifier })` on every stack (`lib/project-stack.ts`). README §5 bootstraps with `--qualifier sumosim --toolkit-stack-name CDKToolkit-sumosim`. |
| OQ-3 GitHub OIDC provider | **Answered by Ahmad** | `github.oidcProvider`: `"create"` (default) or `"import"`. "import" trusts `arn:<partition>:iam::<AWS::AccountId>:oidc-provider/token.actions.githubusercontent.com`, built from the deploying account, so no ARN goes in config. README §5 step 6 says when to switch. |
| OQ-4 CloudFormation execution policy | Default shipped | The bootstrap keeps CDK's default execution policy (AdministratorAccess). Still open: see Needs attention 5. |
| OQ-5 Athena results prefix | Default shipped | Results go under `athena-results/` (P1). `athena.resultsExpiryDays` is `null`, so there is no expiry rule. |
| OQ-6 Glue tables | **Answered by Ahmad** (plus two answers during the build) | M1 owns the database and the tables. Columns are generated from `scenarios/schema/tables/*.json`, never copied by hand, so `conflicts` is included. `runs` reads the JSON run records with the OpenX JSON SerDe. M4 owns partition registration. During the build Ahmad chose: (a) the full type mapping for `runs` (nested blocks become structs, open objects become maps); (b) keep OpenX although M2 writes records across many lines, flag it, and fix M2 in a follow-up (Needs attention 1). |
| OQ-7 owner of the sim task definitions | Default shipped | M1 owns them behind `sim/Dockerfile` (D5). That file now exists, so `dev` gets `sumo-sim-dev-session`. |
| OQ-8 second stage | Default shipped | One Glue database, `sumo_sim`. |
| OQ-9 world task size | Default shipped | `tasks.world` is `null`, so there is no world task definition until M4b sets a size. |
| OQ-10 Budgets in ap-southeast-5 | **Answered by Ahmad during the build** (4 Dec) | CDK's offline registry says CloudFormation has no `AWS::Budgets::Budget` in `ap-southeast-5` (docs/60 › Task 10, extra). Ahmad chose `ap-southeast-1`, the nearest Region that has it (AGENTS §1). New config field `budget.region`. |
| OQ-11 CPU architecture | **Answered by Ahmad** | `X86_64`, because M2's image is `linux/amd64`. The asset platform follows config (R5.8). |
| OQ-12 VPC CIDR | **Answered by Ahmad** | `10.0.0.0/16`. |
| OQ-13 separate ECR repository | Default shipped | None. Images go to the qualifier's CDK asset repository, `cdk-sumosim-container-assets-<account>-<region>`. |
| OQ-14 first `fargateSpot` | **Answered by Ahmad** | `false`. README §5 step 10 flips it for the one Spot test task (Needs attention 2). |
| OQ-15 smoke details | Default shipped | `runs/study_id=smoke-m1/<task-id>.json`; egress target `1.1.1.1:443` with a 5-second timeout. |
| OQ-16 post-merge evidence | Default shipped | Through a follow-up PR (README §5 step 11). |
| OQ-17 S3 prefix-list id | **Answered by Ahmad** | `pl-8fa045e6`. When it is `null`, synthesis fails with a message that names the field and the README §5 lookup command. The tests use the fixture value `pl-0123abcd`. |

## Tasks

1. **Scaffold.** `infra/` with exact pins; `cdk.json` has only the `app` entry. `.gitignore` is unchanged: its existing `node_modules/` and `cdk.out/` patterns already match `infra/node_modules/` and `infra/cdk.out/` (deviation 2).
2. **Config.**
   - `lib/config.ts` holds the type, `loadConfig()` and `validate()`. `validate()` reports every problem at once as `config/<stage>.json: <field>: <reason>`, refuses unknown fields so a typo cannot be ignored, and checks Fargate CPU/memory pairs.
   - `dev.json` carries the answers above.
   - `test/fixtures/config.json` uses the fake account `111111111111`.
3. **Names and tags.** `lib/naming.ts`. `applyTags()` adds the three tags with `Tags.of(app)` and also tags the raw CfnResources that `Tags.of()` cannot reach (deviation 9).
4. **Network.**
   - Flagged task. Nothing added a route, an AZ lookup or a prefix-list lookup.
   - `restrictDefaultSecurityGroup` adds a Lambda function and its role, as the flag expected.
   - The S3 egress rule uses the prefix-list id from config.
   - The interface endpoints set `open: false`: the default would add ingress from the whole VPC CIDR.
   - The task group's egress is written inline (deviation 7).
5. **Data.** The bucket, the `sumo_sim` database and the workgroup `sumo-sim-dev`, exactly as design §6. The bucket name follows FS › Storage layout (`sumo-sim-<account>-<region>`), so it carries `sumo-sim` but not the stage.
6. **Glue tables** (`lib/constructs/glue-table.ts`).
   - Five Parquet tables from `scenarios/schema/tables/*.json`, with the design §6 type map. Each column comment is the file's `unit` and `doc`, cut to Glue's 255 characters.
   - `runs` from `scenarios/schema/run-record.schema.json`: `integer`→`bigint`, `number`→`double`, X-or-null→X, `enum`/`const`→`string`, an object with properties→`struct<…>`, an object with only `additionalProperties`→`map<string,…>`, an array→`array<…>`, the `depart_range_s` pair→`array<double>`.
   - Any other construct fails synthesis, naming the file and the path.
   - `study_id` is not a `runs` column, because it is the partition key; Hive refuses a name in both.
   - Each table records its source file in `sumo_sim.schema_source`. The generated `runs` mapping is printed in docs/60 › Task 6.
7. **Smoke container.**
   - Non-root (uid 10001).
   - `pip install --require-hashes --no-deps`.
   - The `FROM` line carries no `--platform`, so the CDK asset platform, which follows config, picks the image (deviation 18).
   - Self-test under `--network none`: `egress_blocked: true`, exit 0. Two extra checks: exit 1 with the network on, and exit 2 outside ECS without calling AWS.
8. **Compute.**
   - The task and execution roles hold exactly the statements of design §7, as inline policies.
   - The task definitions get them through `withoutPolicyUpdates()`, so neither `ContainerImage.fromAsset` nor the `awslogs` driver can attach a grant of its own. The test asserts the stack has no `AWS::IAM::Policy`.
   - Both roles trust only `ecs-tasks.amazonaws.com` with `aws:SourceAccount` (deviation 16).
9. **Capacity.** One `ClusterCapacityProviderAssociations`: `["FARGATE"]` in `dev` (OQ-14), with an empty default strategy.
10. **Cost.**
    - Flagged task. The first test run showed that CloudFormation has no `AWS::Budgets::Budget` in `ap-southeast-5`. I stopped and asked; Ahmad chose `ap-southeast-1`.
    - The tag filter is `CostFilters.TagKeyValue = ["user:project$sumo-sim"]`. aws-cdk-lib 2.278 also offers `FilterExpression`, but the tag-key form it expects could not be confirmed without AWS, so the documented `CostFilters` form is used (design §9 asked for this to be recorded).
11. **Bootstrap.** Flagged task. `CfnOIDCProvider` in 2.278 does not require a thumbprint list, so none is set. The deploy role may only `sts:AssumeRole` on `cdk-sumosim-*` in this account, which covers all three bootstrapped Regions.
12. **App wiring.**
    - `lib/app.ts` builds the stacks; `bin/sumo-sim.ts` reads `-c stage` and `-c bootstrap`, and prints config errors and exits 1.
    - When the budget is off, synthesis prints a warning.
    - `app.test.ts` covers design §15 and the build prompt:
      - every stack, with and without `bootstrap`;
      - no missing context;
      - every taggable resource carries the three tags, including the raw ones;
      - every name M1 sets, and every stack name, starts with `sumo-sim`;
      - the qualifier on every stack;
      - Regions, with no stack in `us-east-1`;
      - no account, ARN or Region literal in `lib/` or `bin/`;
      - a real run of `bin/sumo-sim.ts`.
13. **Guardrails** (`lib/guardrails.ts`). Eleven pure checks. `guardrails.test.ts` breaks a template for each one; the stack tests and `app.test.ts` run them all.
    - The R9.1 items, plus the build prompt's: NAT gateway; internet, attachment or egress-only gateway; public subnet; default route; public bucket; a bucket that allows non-TLS requests; a task role writing outside its four prefixes; any ingress other than 443 from a security group; ingress into the task group; Glue crawler.
    - Two more: a security group with no inline egress, which keeps AWS's default allow-all (deviation 7), and egress to `0.0.0.0/0` or `::/0`.
14. **Smoke-task script.** `infra/scripts/smoke-task.sh`, checked with `bash -n` only. Its header says agents never run it. It takes the Region from `AWS_REGION` and holds no account or ARN. It exits 3 when the task never ran its container (deviation 17).
15. **CI-equivalent run, this report, evidence, PR.** `infra/scripts/ci-local.sh` runs CI's CDK step on Node 24 with no network and no credentials. README §5 is rewritten as Ahmad's first-deploy steps (deviation 20).

## Deviations from the plan

Items the build prompt answered are not deviations; they are in the OQ table. Items asked and answered during the build are marked "asked".

| # | Task | Plan says | Built | Why |
| --- | --- | --- | --- | --- |
| 1 | 1 | "Latest releases on the build date" | TypeScript 6.0.3 (latest is 7.0.2); `@types/node` 24.19.4 (latest is 26.6.11) | `ts-jest` 29.4.15 (the latest) declares `typescript >=4.3 <7`. Node is 24 (AGENTS §3), so the Node 24 typings. |
| 2 | 1 | Add `infra/cdk.out/` and `infra/node_modules/` to `.gitignore` | No change | The existing `node_modules/` and `cdk.out/` lines already match them at any depth. |
| 3 | 1 | — | `tsconfig.json` uses `module`/`moduleResolution: node16` and `isolatedModules: true` | TypeScript 6 deprecates `node10` resolution. `ts-jest` warns about hybrid module kinds without `isolatedModules`. |
| 4 | 2–13 | — | `jest.config.js` sets `reporters: ['default']` and `verbose: true` | Jest 30 switches to an "agent" reporter that prints only failures when it sees `CLAUDECODE` or `AI_AGENT`. The evidence must list test names (AGENTS §6.4). |
| 5 | 2 | Design §3: `github.oidcProviderArn`; a `null` prefix-list id omits the S3 rule with a warning | `github.oidcProvider: "create" \| "import"`; a `null` prefix-list id fails synthesis, naming README §5's lookup command; new `budget.region` | Ahmad's answers to OQ-3, OQ-17 and OQ-10. The prompt's `budgetEmail` maps to the design's existing `budget.email`. |
| 6 | 2 | `lib/config.ts` holds the default Region | `infra/config/regions.json` holds the default Region and the WAF-only Region; `lib/config.ts` reads it | R1.2 needs a default, and R1.3 forbids Region literals outside `infra/config/`. The grep in `app.test.ts` is now strict, with no exemption. |
| 7 | 4 | Design §5: `taskSg` egress via rules to the endpoint group and the prefix list | The two egress rules are written inline on the group (`addPropertyOverride('SecurityGroupEgress', …)`) | CDK cannot inline a rule whose peer is a security group or a prefix list. It writes separate `AWS::EC2::SecurityGroupEgress` resources and removes the "no traffic" placeholder, leaving the group with **no inline egress**. AWS then keeps its default allow-all egress, and the separate rules only add to it. The mutation in docs/60 › Task 4 shows the guard catching it. Proposed for AGENTS §9 (M1-P7). |
| 8 | 4 | — | `Validations.of(vpc).acknowledge('CloudFormation-Validate::W3010')` | CDK 2.278 validates templates at synthesis and warns about hard-coded AZs. They come from config on purpose (R1.5). |
| 9 | 3, 12 | `Tags.of(app)` | Also an aspect that adds the three tags to raw `AWS::IAM::Role` and `AWS::Lambda::Function` CfnResources | The Lambda and role behind `restrictDefaultSecurityGroup` are raw CfnResources, which `Tags.of()` skips. They would have been untagged (R2.2). |
| 10 | all | Design §2 file layout | Extra files: `lib/project-stack.ts` (stack base: name, env, qualifier, AZs), `lib/app.ts` (the builder `bin/` and the tests share), `lib/constructs/platform.ts`, `config/regions.json`, `smoke/.dockerignore`, `test/helpers.ts`, a run-record fixture and a broken table fixture | Shared code, and fixtures the tests need. |
| 11 | 4 | Design §2: no `cdk.context.json` | None exists; `app.test.ts` checks this | — |
| 12 | 6 | Design §6: Parquet tables from the schema files | Plus `runs` (JSON, OpenX) from the run-record JSON Schema, column comments, and `sumo_sim.schema_source` | Ahmad's OQ-6 answer and the full mapping (asked). |
| 13 | 6, 8, 12 | R2.1: every name M1 sets starts with `sumo-sim-<stage>` or `sumo_sim` | Glue table names are the bare table names (`tripinfo`, `runs`, …) inside `sumo_sim`. The bucket is `sumo-sim-<account>-<region>`. The task log group is `/sumo-sim/<stage>/tasks`, so the prefix test in `app.test.ts` accepts one leading `/`. Inline IAM policy names are prefixed; CDK's own (`Inline`) are not. | aws.md › Data names the tables that way, and their names are scoped to the database. The bucket follows FS › Storage layout. The log group name is design §7's, written with CloudWatch's usual leading slash. Inline policy names are scoped to their role. |
| 14 | 10 | R1.6: no M1 resource outside the configured Region | The cost stack deploys to `budget.region` = `ap-southeast-1` | Asked. CloudFormation has no `AWS::Budgets::Budget` in `ap-southeast-5`. AGENTS §1 sends a missing service to the nearest Region that has it. Proposed change to R1.6 (M1-P5). |
| 15 | 10 | `costFilters` or `filterExpression` | `costFilters.TagKeyValue` | See task 10. |
| 16 | 8 | Design §7 sets `aws:SourceAccount` on the task role's trust | Also on the execution role's trust | Same confused-deputy guard; ECS supports it for both roles. |
| 17 | 14 | The script exits with the container's exit code | Also exits 3 when the task never ran its container, for example with no Spot capacity | Otherwise that case would print `None` and exit oddly. |
| 18 | 7 | `ContainerImage.fromAsset(…, { platform })` | Also, the Dockerfile's `FROM` has no `--platform` | The base digest is a multi-platform index, so the asset's platform chooses. |
| 19 | 7 | Design §11 fields | The JSON line also carries `self_test` | It makes the self-test output unambiguous. |
| 20 | 15 | README §5 (P4) | §5 rewritten as eleven steps. §7 now points to §5 instead of repeating it. §5 bootstraps three Regions (`ap-southeast-1` added, OQ-10) and orders the Spot test after `fargateSpot` is flipped (Needs attention 2). | The build prompt asked for exact first-deploy steps; two copies of them could drift apart. |
| 21 | 15 | — | Three scripts in `infra/scripts/`: `ci-local.sh` (the CI-equivalent run, Task 15), `synth-summary.js` (stack list and resource counts from `cdk.out`) and `budget-regions.ts` (the OQ-10 probe) | Added after the Kiro review of this PR, so every evidence block comes from a committed command. None calls AWS. |
| 22 | 11 | R6.3: `sub` = `repo:<owner>/<repo>:environment:dev` | `sub` = `repo:<owner>@<ownerId>/<repo>@<repoId>:environment:dev`, the ids from config (post-merge fix, 9 Dec 2026) | The repository uses GitHub's immutable subject, so the name-only form never matched and the first `deploy-dev` could not sign in. Ahmad chose this over turning the setting off. See "Post-merge fix: the first deploy". |

## Needs attention (Ahmad)

1. **Athena cannot read the `runs` table yet.** M2 writes each run record with `model_dump_json(indent=2)` (`sim/simkit/record.py:106`), across many lines. The OpenX JSON SerDe reads one record per line, so a query on `runs` will fail until M2 writes each record compactly on one line. As you chose: the table ships with OpenX, and a small M2 follow-up PR is proposed (write the record without `indent`, and check the golden tests that read records).
2. **The Spot test needs the switch flipped first.** With `fargateSpot: false`, `FARGATE_SPOT` is not associated with the cluster, and ECS refuses a RunTask that names it. README §5 step 10 therefore sets `fargateSpot: true` through a small PR, deploys, then runs the Spot smoke task, and reverts the switch if that fails. Is that the order you want?
3. **Deviations made, then recorded.** 1–4, 6–11, 13 and 15–21 were not asked first; 12 and 14 were asked. The ones that change behaviour: 7 (inline egress), 9 (tagging raw resources), 6 (Region constants in config) and 1 (tool versions). Approve or reverse each.
4. **Cross-stack reference strength.** `cdk synth` warns that cross-stack references default to "strong" (exports, which protect the producer). The compute and capacity stacks import the bucket ARN, VPC and cluster name that way. Keep "strong" (set the feature flag `@aws-cdk/core:defaultCrossStackReferences` to `"strong"` to silence the warning), or plan the move to "weak"? The build changes neither.
5. **OQ-4 is still open.** Every merge deploys through the bootstrap's CloudFormation execution role, which has AdministratorAccess in a shared account. A narrower `--cloudformation-execution-policies` would be added to README §5 step 5.
6. **Unverified until the first deploy or query:**
   - Budgets in `ap-southeast-1` (from CDK's offline registry);
   - Fargate Spot in `ap-southeast-5`;
   - the three interface endpoint services in both configured zones;
   - the budget's `CostFilters` tag form;
   - struct fields named after SQL keywords in `runs` (`window.start`, `window.end`, `tables[…].key`, `rows`), which need double quotes in Athena queries.

## Review of PR #9 (Kiro, Claude Opus 5.5)

**Evidence gaps, fixed in docs/60** (no code change):

- Task 7 now shows the exact `tasks.md` command and its full output, plus a no-cache build that shows the hashed `pip install`.
- A fresh `pip-compile` reproduces the committed lock exactly.
- The host's Node, npm and Docker versions are recorded.
- `npm view` and `npm audit` output backs the version choices (deviation 1) and the audit note.
- The egress mutation runs from a patch file, and blob hashes show the file restored.
- Jest's agent detection is quoted from its own code.
- The W3010 warning is shown without its acknowledgement.
- The Budgets probe and the CI-equivalent run come from committed scripts (deviation 21), so no block's command is a comment.

**Findings answered here, not changed:**

- **Rule findings already disclosed:**
  - `athena-results/` (P1);
  - `runs` as JSON (M1-P6, Ahmad's OQ-6 answer);
  - the `conflicts` table (named in that answer);
  - `fargateSpot: false` (OQ-14);
  - the budget in ap-southeast-1 (OQ-10, M1-P5);
  - the account id in README §5 (OQ-1);
  - deviations made before asking (Needs attention 3).
- **The log group's leading `/`:** now listed in deviation 13. The name is design §7's.
- **Node 24:** `engines` stays `>=24`. CI and the Task 15 run use Node 24; the host runs used Node 26.
- **"Agents never hold AWS credentials":** the build ran on Ahmad's laptop, which holds credentials, as CLAUDE.md describes. Keeping AWS out rests on the commands used (see Summary).

**Risks the review raised, for Ahmad** (not changed in this PR):

1. **ARM64 is not usable yet.** `sim/Dockerfile` pins `FROM --platform=linux/amd64`. Setting `tasks.architecture: ARM64` would give ARM64 session and world tasks with an amd64 image, which fails at start ("exec format error"). The ARM64 test checks the task definitions only. M2 would need a multi-platform base first. Since 11 Dec 2026 synthesis refuses that pair: see "Ticket #40: synthesis refuses a task architecture the simulation image is not built for", below.
2. **The Spot flip updates the capacity association in place.** If `FARGATE_SPOT` is refused, CloudFormation rolls that one resource back to its previous state (`FARGATE` only). This is not tested; README §5 step 10 is where it would show.
3. **Any task can overwrite `worlds/` and `results/`.** The task role writes `worlds/*` and `results/*`, as aws.md › IAM specifies, so any session could overwrite a cached world or another study's results. IAM does not enforce AGENTS §8's "never overwrite". A spec question for M4/M4b: per-study conditions, or a separate world role?
4. **The image can change on redeploy.** `deploy-dev` rebuilds `sim/` on every merge, and `sim/Dockerfile` runs `apt-get update` and then installs six Debian packages without version pins (M2 deviation 1 records the versions seen, but does not pin them). So the image digest can change between builds, and a changed digest changes `world_id`. Worth a look before M4b.
5. **No stage name on shared resources.** The bucket, the `sumo_sim` database and the OIDC provider carry no stage, so a second stage in the same account and Region would collide (OQ-8, default kept).
6. **The smoke egress check counts any `OSError` as blocked.** That includes "network unreachable", which is what blocked egress looks like inside the VPC. A failure for some other reason would also read as blocked. The check probes one target, `1.1.1.1:443` (OQ-15).
7. **Task logs are deleted with the stack.** The log group uses `RemovalPolicy.DESTROY`, as design §7 sets (logs are disposable).

## Proposed changes to the full spec or rules

From the spec (unchanged): P1 (`athena-results/` in the storage layout and AGENTS §8), P2 (AGENTS §7 ingress wording), P3 (`capacity` and `cost` in aws.md's stack list). P4 is done: README §5.

New in this build:

- **M1-P5** FS › Malaysia first and R1.6: the budget's CloudFormation resource runs in `ap-southeast-1`, the nearest Region that has `AWS::Budgets::Budget` (OQ-10). Add a "Budgets (CloudFormation)" row to the "what runs where" table, and `ap-southeast-1` to README §5's SCP check.
- **M1-P6** aws.md › Data: `runs` is a JSON table (OpenX JSON SerDe) over `runs/…/<variant_id>.json`, not Parquet (OQ-6).
- **M1-P7** AGENTS §9 silent failure: a security group with no inline egress keeps AWS's default allow-all egress. CDK's `addEgressRule()` to a security-group or prefix-list peer writes a separate rule and drops the no-traffic placeholder, so the group ends up open.
- **M1-P8** AGENTS §9 silent failure: Athena's JSON SerDes read one record per line. A pretty-printed JSON file fails or misreads.
- **M1-P9** AGENTS §9, from design §14:
  - A tag-filtered budget reports USD 0 until `project` is activated as a cost allocation tag.
  - Fargate spend is untagged unless RunTask sets `propagateTags: TASK_DEFINITION`. M4 must set it and needs `ecs:TagResource`.

## SUMO options

None added, removed or changed.

## Post-merge fix: the first deploy (9 Dec 2026)

Ahmad ran README §5 steps 5 and 6 on 9 Dec 2026, on the agent host as the Linux user `sumo-deploy`, signed in with his own IAM user (not the host's instance role). Steps 5 and 6 failed as written; corrected commands deployed `sumo-sim-dev-bootstrap`. The first `deploy-dev` run (48246808982) then failed at `configure-aws-credentials`: `Not authorized to perform sts:AssumeRoleWithWebIdentity`, twelve attempts. Nothing else was deployed.

**Cause.** The repository uses GitHub's immutable OIDC subject. `gh api repos/Toqqohsem/sumo-kit-construction-test/actions/oidc/customization/sub` returns `use_immutable_subject: true` and the prefix `repo:Toqqohsem@87747350/sumo-kit-construction-test@1481547847`. So a `deploy-dev` job's token carries `sub` = `repo:Toqqohsem@87747350/sumo-kit-construction-test@1481547847:environment:dev`. The role trusted `repo:Toqqohsem/sumo-kit-construction-test:environment:dev` (R6.3, aws.md › IAM), which never matches.

**Fix, as Ahmad chose (9 Dec 2026, in chat):** trust the immutable subject. It is also the stricter form: a repository that takes this name after a rename or a deletion carries other ids, so it cannot assume the role. The other option, turning the repository's immutable subject off, was declined.
- `infra/config/dev.json`: `github.ownerId` and `github.repoId`, the numeric ids GitHub reports.
- `infra/lib/config.ts`: both are required positive integers; a missing or wrong one fails with the field named (R1.4).
- `infra/lib/bootstrap-stack.ts`: `githubSubject()` builds `repo:<owner>@<ownerId>/<repo>@<repoId>:environment:<environment>`, and the trust's `sub` condition uses it. `aud` and the rest of the stack are unchanged.
- Tests: the trust test expects the new form; a new test checks that the committed dev config gives exactly the prefix GitHub reported; seven config cases cover the two ids (missing, a string, zero, a fraction, `null`, above 2^53); `app.test.ts` pins the construct id `Bootstrap` that README §5 step 6 selects.

**Deviation 22 (R6.3).** R6.3 and aws.md › IAM specify `sub` = `repo:<owner>/<repo>:environment:dev`. The role now requires the immutable form instead. Proposed text: M1-P10.

**README §5, corrected:**
- Step 5: `cdk bootstrap` run from `infra/` runs the app first, and the app stops without a stage ("sumo-sim: pass the stage"). The command now carries `-c stage=dev`.
- Step 6: the CDK CLI selects a stack by its construct id. `sumo-sim-dev-bootstrap` gave "No stacks match the name(s)"; `Bootstrap` deploys it. The step now also says how to check the subject GitHub sends, and that the same command updates the stack.
- Step 8: M4 added `sumo-sim-dev-workflow`, so the first deploy makes six stacks, not five.
- `infra/bin/sumo-sim.ts`'s header had the same stack name; corrected. The M1 design still shows the old commands (M1-P10).
- The CLI's own code backs the first two (docs/60, same section): it runs the app whenever there is one, even for `cdk bootstrap` with explicit environments, and it matches selectors against `hierarchicalId`.

**After the merge (Ahmad):** as `sumo-deploy`, `git pull` and run step 6 again to update the role's trust. Then `deploy-dev` (step 8). The `deploy-dev` run the merge itself starts fails the same way until the role is updated.

## Proposed changes, added 9 Dec 2026

- **M1-P10** The deploy role's subject and the first-deploy commands (spec and steering text; not edited here):
  - R6.3: "`sub` = `repo:<owner>@<owner id>/<repo>@<repo id>:environment:dev` (GitHub's immutable subject), with owner, repo and their numeric ids taken from config".
  - aws.md › IAM, the deploy role bullet: the same `sub` form.
  - Design §3: add `github.ownerId` and `github.repoId` (positive integers, GitHub's numeric ids) to the config example and the field table.
  - Design §10: the deploy command selects `Bootstrap`, not `sumo-sim-dev-bootstrap`; the `sub` bullet takes the immutable form.
  - Design §12: step 3's `cdk bootstrap` carries `-c stage=dev`; step 4 selects `Bootstrap`; step 5's "five non-bootstrap stacks" becomes six (M4's workflow stack).

## Fargate Spot turned on for the Spot test (10 Dec 2026)

README §5 step 10. OQ-14's answer was `false` for the first deploy, then `true` "after one Spot test task succeeds". The test needs the switch on first (Needs attention 2), so this change comes before it. The first deploy and the on-demand smoke task passed on 9 Dec, and Ahmad asked for this PR on 10 Dec, in chat.

- **`infra/config/dev.json`:** `fargateSpot` is `true`. `config.test.ts` pins the committed value, so its expectation changes with it.
- **What it changes** (docs/60, same heading: both values synthesised and compared):
  - the capacity stack associates `FARGATE_SPOT` beside `FARGATE`;
  - the workflow stack's `SpotEnabled` becomes `true`, so every study run in `dev` tries Spot first (M4 R5.3);
  - the other four stacks are identical. `MaxConcurrency` stays the same, because both vCPU quotas in the config are 200 (until 11 Dec, below).
- **README §5 step 10, corrected.** It said "only the capacity stack is affected", which stopped being true when M4 added the workflow stack. It now also says what to do when the Spot task never stops.
- **If Spot is missing in `ap-southeast-5`.** None of these cases has been seen on AWS; they come from the template, the CDK CLI and the AWS documentation.
  - **The association fails:** `deploy-dev` stops at the capacity stack, before the workflow stack, so `SpotEnabled` stays `false` and studies keep running on-demand. Every later deploy stops at the same place until the switch is reverted.
  - **RunTask is refused:** the run goes on to on-demand, after up to six retries if ECS reports a failure rather than an error.
  - **The task is stopped with `SpotInterruption`,** which ECS also uses when there is no Spot capacity: the run tries Spot again, at most twice, then on-demand (P12).
  - **The task is accepted but never placed or stopped:** only the 2-hour `TimeoutSeconds` ends the attempt, then on-demand. AWS documents that Spot tasks can be delayed, and gives no limit. A study could be held up for hours this way.
- **The way back** is `fargateSpot: false` through a PR. ECS removes a capacity provider only when no task uses it, so stop any Spot task first.
- **`smoke-task.sh` is unchanged, and weak in these cases:** it stops waiting after about 10 minutes (exit 255) without showing the task or stopping it, and it does not print RunTask's `failures`. README §5 step 10 gives the commands to run by hand.

**After the merge (Ahmad),** once `deploy-dev` is green: `smoke-task.sh dev FARGATE_SPOT` (README §5 step 10). Only if it exits 0, M4's `golden-m4-spot` (M4 design §13 step 8), which is meant to end FAILED and send the failure email. Their output goes into each module's docs/60.

**Result (10 Dec 2026).** PR #60 deployed cleanly, and the Spot smoke task exited 0 on `FARGATE_SPOT`. Fargate Spot works in `ap-southeast-5`, so `fargateSpot` stays `true` in `dev`, and OQ-14 is settled. None of the "Spot is missing" cases above happened.

## Fargate quotas set to the granted 512 (11 Dec 2026)

README §5 step 3 says to put the granted quotas in `infra/config/dev.json`. On 11 Dec 2026 Ahmad read them in `ap-southeast-5` (docs/60, same heading): 512 vCPU for Fargate on-demand and 512 for Fargate Spot. The config said 200 each, the figure README §5 asks to request.

- **Ahmad's choice, 11 Dec 2026, in chat:** raise both to 512, rather than keep 200.
- **The effect** (docs/60, both values synthesised and compared): the study runner's `MaxConcurrency` goes from 200 to 512. Each session run takes 1 vCPU, and Spot is on, so this is `min(512, 512) / 1` (M4 R5.2; M4 design §6, `${MaxConcurrency}`). No other template changes.
- **What to watch.** None of this has been seen on AWS yet: the golden studies ran 3 to 40 runs.
  - **ECS limits how fast tasks start, per account and Region.**
    - Both reviews read AWS's limit on RunTask as well under 200 launches at once, but they read different figures, so the exact rate in `ap-southeast-5` is unverified. 200 was already far above it; 512 makes that gap bigger, it does not create it.
    - `RunOnSpot` and `RunOnDemand` retry `AmazonECS.Unknown`, `ECS.AmazonECSException` and `ECS.ServerException`, 6 times from 5 s, about 5 minutes at most. Which error name ECS throttling arrives as is to be confirmed by the first large study (M4 design §6, "Retries of the API call").
    - On Spot, a launch still refused after the retries, or refused with an error the list does not name, goes to on-demand. There it is tried again, and if it still fails, the run fails.
    - A failed run counts against `toleratedFailurePercentage` (5). Past that, the Map Run fails, and with it the whole study, which sends the failure email (M4 design §10). If throttling does not match the retry list, a large study can fail in its first wave.
  - **The quota is per account and Region, and shared.** At 200 there were 312 vCPU spare in each quota; at 512 there are none. While anything else holds Fargate vCPU in `ap-southeast-5`, some of this study's tasks cannot be placed. That includes the other POCs, a second study of this project, a smoke task, or M4b's world tasks later. On Spot those runs go to on-demand; on on-demand they fail, with the same 5% rule.
  - **Quota is not Spot capacity.** One Spot task has been proven. If Spot capacity runs short at this scale, tasks stop with `SpotInterruption`, retry Spot twice (P12), then run on-demand, at on-demand price.
  - **Polling.** Step Functions waits for each task by polling ECS (`ecs:DescribeTasks`), which counts against the account's ECS read limits, also shared. How often it polls per task is not documented.
  - **How to limit it:** `workflow.maxConcurrency`, now `null`, caps the map below the quota without touching it. A retry for ECS throttling under its documented name, `ThrottlingException`, would be an M4 change.

## Ticket #40: synthesis refuses a task architecture the simulation image is not built for (11 Dec 2026)

This is about risk 1 of the PR #9 review, "ARM64 is not usable yet". That risk stays: ARM64 is still not usable. The guard only stops the pair (ARM64 tasks with an amd64 image) at synthesis, instead of at task start. Built in the AIOps loop on the agent host, with no AWS call. The command output is in docs/60, under the same heading.

**What was accepted before.** `infra/lib/config.ts` takes `tasks.architecture: ARM64`. The task definitions and the Docker asset then ask for ARM64. `sim/Dockerfile` line 4 pins `FROM --platform=linux/amd64`. A `--platform` on `FROM` decides that stage's platform whatever the build asks for, so the image stays amd64.
- **That behaviour of Docker is the ticket's statement.** It could not be measured on the agent host: its Docker has only the legacy builder, and its store holds only the amd64 content of the base image. One build was tried: that `FROM`, built with `--platform linux/arm64`. Its image is `linux/amd64`. That agrees with the statement but shows nothing either way, because no build without the pin could be compared with it (docs/60, "Extra: a build with a pinned `FROM`").
- **Nothing caught the pair.** With `main`'s code, synthesis accepts it: the refusal tests below all fail there with "nothing was thrown". The first sign would have been at task start ("exec format error", design §13).

**The rule, as built.** When the simulation image folder holds a `Dockerfile`, `ComputeStack` calls `checkImagePlatform` before it builds the session and world task definitions. The guard takes the `--platform=` value of the Dockerfile's last `FROM`. It compares the value's first two parts, split on `/`, with `assetPlatform(tasks.architecture).platform` (`linux/amd64` or `linux/arm64`). The asset takes its platform from the same function, so the guard and the asset cannot drift.
- **Equal:** accepted. `linux/arm64/v8` is accepted for `ARM64`.
- **A literal value that differs:** refused, also one that is neither, such as `linux/arm/v7`.
- **No `--platform` on the last `FROM`:** accepted with either architecture.
- **A value that starts with `$`** (a build variable, such as `$BUILDPLATFORM`): accepted, because it cannot be compared.
- **A folder with no `Dockerfile`:** as before, no simulation task definitions and no error.

**The refusal** is a `ConfigError` with one line, thrown while the stack is built. `bin/sumo-sim.ts` already prints a `ConfigError` and exits 1, so it is unchanged. With `ARM64` put into a copy of `dev.json`, `cdk synth -c stage=dev` exits 1 and prints:

```
sumo-sim: the stage config is not valid:
config/dev.json: tasks.architecture: is ARM64 (linux/arm64) but /w/sim/Dockerfile pins --platform=linux/amd64 on its last FROM: the image would be built for that platform, and the tasks would stop at start ("exec format error")
```

`cdk.out` then holds two staged `asset.*` folders, and no template.

**How the Dockerfile is read.** The smallest reading that follows Docker's own:
- lines are split on LF or CRLF;
- comment lines (first non-blank character `#`) and blank lines are dropped, also inside a continued instruction;
- a line that ends in a backslash, with or without spaces or tabs after it, is joined with the next kept line;
- the `FROM` instructions are the joined lines whose first word is `FROM`, in any letter case. The last one counts, because the last stage is the image that is built;
- its platform is the value of the `--platform=` word in it, up to the next blank.

Of these steps, the ticket's rule names only the last `FROM` instruction, written in any letter case, and the platform pinned on it. Every other step is how Docker itself delimits an instruction: line ends, comment lines, blank lines and continuations. The guard needs them to find the same `FROM` as Docker does. Without the comment, blank-line and continuation steps it can misread a file and accept a mismatch: a `FROM` whose platform is on a continuation line, for one, would be read as having no platform. The agent host's Docker reads a `FROM` continued across a blank after the backslash, a comment line and an empty line as one instruction (docs/60, "Extra: how Docker reads a continued `FROM`").

**Cases the rule does not settle,** and what the code does. None of these has a test.
- **Compared as written, so refused:** a quoted value; a value with a variable after its start (`linux/$TARGETARCH`); other spellings Docker accepts (`linux/x86_64`, `linux/aarch64`, upper case, a bare `amd64`); an empty value.
- **A last stage that builds on an earlier named stage** (`FROM base`) inherits that stage's platform. The last `FROM` has no flag, so it is accepted.
- **No `FROM` at all:** nothing to compare, so accepted. The build itself fails.
- **Not handled:** the `# escape=` directive, heredoc bodies, and a line that ends in two backslashes (read as continued). In each of the three the guard can take another line for the last `FROM` than Docker does. A mismatch can then be accepted, and a matching pair refused. `sim/Dockerfile` uses none of the three.

**Files changed.**
- `infra/lib/constructs/platform.ts`: `checkImagePlatform`, next to `assetPlatform`.
- `infra/lib/compute-stack.ts`: its import, and one call inside the existing `if (fs.existsSync(...))` block.
- `infra/test/platform.test.ts`: new.
- Nothing under `infra/bin/`, no other lib file, no existing test, not `sim/Dockerfile`, not `infra/config/dev.json`.

**Tests added:** one suite, `infra/test/platform.test.ts`, with 26 tests: 14 expect a refusal and 12 expect none. No existing test is changed. All 15 suites and 268 tests pass, and `tsc --noEmit` passes.
- **How they reach the guard:** only through `ComputeStack`, and once through `buildApp`.
- **Dockerfiles used:** the real `sim/Dockerfile`, the `FROM scratch` fixture, and texts written to temporary folders. None is built.
- **A refusal test** checks that the error is a `ConfigError` with one line, and that the line names `tasks.architecture` with its value, the Dockerfile's path, and the pinned platform as `--platform=<value> on its last FROM`.
- **An acceptance test** checks that the session task definition is in the template with the architecture asked for. A wrong folder path gives no task definition and no error, so it would otherwise pass.
- **Cases:**
  - the real `sim/Dockerfile` with `ARM64` (refused, also through `buildApp`) and with `X86_64` (accepted);
  - a pin that matches or differs, in both directions;
  - no platform, and a build variable, with both architectures;
  - a folder with no `Dockerfile`;
  - a two-stage file, where only the last `FROM` counts;
  - a commented-out `FROM` after the real one;
  - a lower-case `from`;
  - `linux/arm64/v8` and `linux/arm/v7`;
  - a continued `RUN` whose next line starts with `from`;
  - a `FROM` whose platform is on its continuation line, also with a blank after the backslash, a comment line and an empty line in between;
  - CRLF line endings.
- **Before and after:** against `main`'s `infra/lib/`, the 14 refusal tests fail with "nothing was thrown: the pair was accepted", and the other 12 pass. With the guard, all 26 pass.
- **Each reading rule broken in turn,** in a container's copy of the guard (eleven changes, one at a time): every change makes at least one of the 26 tests fail.

**What this does not do.**
- **No ARM64 support.** M1 OQ-11 is answered `X86_64`. Whether tasks ever run on ARM64 is Ahmad's decision.
- **Only the simulation image is guarded.** `assetPlatform(tasks.architecture)` also builds the smoke image and the two Lambda images. The same mismatch can reach an image in two ways: a `--platform` on its `FROM`, which is the case this guard knows, or a base digest that names a single platform.
  - **The smoke image** (`infra/smoke/Dockerfile`):
    - its `FROM`, on line 4, has no `--platform` flag, so the first case does not apply today. A flag added later would not be caught;
    - its base is the digest `sim/Dockerfile` uses. In the agent host's Docker store that digest is an OCI image index that lists eight platforms, among them `linux/amd64` and `linux/arm64/v8`, so it does not name a single platform;
    - not checked: an ARM64 build of it. The store holds content for `linux/amd64` only.
  - **The expand Lambda image** (`lambdas/expand/Dockerfile`):
    - its `FROM`, on line 5, has no `--platform` flag. A flag added later would not be caught;
    - its base is the Lambda Python image, pinned by digest. The file's comment calls that digest a multi-architecture index;
    - that could not be checked: the image is not in the agent host's Docker store, and no registry lookup was made.
  - **The summary Lambda image** (`lambdas/summary/Dockerfile`): the same on every point. Its `FROM` is on line 5 too, with the same base digest and the same comment.

**Proposed spec changes (M1-P11; not made here).** M1 design §13, the row "Image built for the wrong CPU architecture | task start (`exec format error`) | task fails loudly | asset `platform` follows `tasks.architecture` (R5.8)":
- for the simulation image, a platform pinned on the last `FROM` of its Dockerfile that differs from `tasks.architecture` is now caught at synthesis, which fails with the field and the file named;
- the row stays as it is for the smoke and Lambda images, and for a simulation image whose platform comes from somewhere the guard does not read (a single-platform base digest, an earlier stage).
