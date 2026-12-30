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

This is about risk 1 of the PR #9 review, "ARM64 is not usable yet". That risk stays: ARM64 is still not usable. The guard only stops the pair (`tasks.architecture: ARM64` with a `sim/Dockerfile` that pins `linux/amd64`) at synthesis; that the pair would otherwise stop at task start is the ticket's premise, which was not measured. Built in the AIOps loop on the agent host, with no AWS call. The command output is in docs/60, under the same heading. Ticket #73 corrected lines of this section in place on 29 Dec 2026 and added the part "Ticket #73 (29 Dec 2026)" at its end; that part lists each corrected line with its old words.

**What was accepted before.** `infra/lib/config.ts` takes `tasks.architecture: ARM64`. The task definitions and the Docker asset then ask for ARM64. `sim/Dockerfile` line 4 pins `FROM --platform=linux/amd64`. By the ticket's statement, which was not measured, a `--platform` on `FROM` decides that stage's platform whatever the build asks for, so the image stays amd64.
- **That behaviour of Docker is the ticket's statement.** It could not be measured on the agent host: its Docker has only the legacy builder, and its store holds only the amd64 content of the base image. Two builds were made there (docs/60). One is that `FROM`, built with `--platform linux/arm64`: its image is `linux/amd64`. That agrees with the statement but shows nothing either way, because no build without the pin could be compared with it ("Extra: a build with a pinned `FROM`"). The other is a `FROM` that pins `linux/arm64` on `scratch`, built with `--platform linux/amd64`: its image is `linux/amd64` too, so there the image took the build's platform and not the pin ("Extra: how Docker reads a continued `FROM`"). In the two builds the image is `linux/amd64`, once with the pin and once against it.
- **Nothing caught the pair.** With `main`'s code as it was before #40, synthesis accepted it: the 14 refusal tests of #40 all failed there with "nothing was thrown" (docs/60, "Before: the new tests against `main`'s `infra/lib/`"). By the ticket's premise, which was not measured, the first sign would have been at task start ("exec format error", design §13).

**The rule, as built.** When the simulation image folder holds a `Dockerfile`, `ComputeStack` calls `checkImagePlatform` before it builds the session and world task definitions. The guard takes the `--platform=` value of the Dockerfile's last `FROM`. It compares the value's first two parts, split on `/`, with `assetPlatform(tasks.architecture).platform` (`linux/amd64` or `linux/arm64`). The asset takes its platform from the same function, so the guard and the asset cannot drift.
- **Equal:** accepted. `linux/arm64/v8` is accepted for `ARM64`.
- **A literal value that differs:** refused, also one that is neither, such as `linux/arm/v7`.
- **No `--platform` on the last `FROM`:** accepted with either architecture.
- **A value that starts with `$`** (written as a build variable, such as `$BUILDPLATFORM`): accepted, because it cannot be compared. Such a value can itself be the mismatch, when it stands for another platform than the tasks need: that was not measured, and neither was what Docker puts in its place. The Docker asset passes `platform` and no build argument (`infra/lib/constructs/sim-task-definition.ts`, line 50).
- **A folder with no `Dockerfile`:** as before, no simulation task definitions and no error.

**The refusal** is a `ConfigError` with one line, thrown while the stack is built. `bin/sumo-sim.ts` already prints a `ConfigError` and exits 1, so it is unchanged. With `ARM64` put into a copy of `dev.json`, `cdk synth -c stage=dev` exited 1 on 11 Dec 2026 and printed the two lines below. They are #40's: ticket #73 changed the words after "on its last FROM:", and that run was not made again. The line as the code builds it now is under "Ticket #73 (29 Dec 2026)", below.

```
sumo-sim: the stage config is not valid:
config/dev.json: tasks.architecture: is ARM64 (linux/arm64) but /w/sim/Dockerfile pins --platform=linux/amd64 on its last FROM: the image would be built for that platform, and the tasks would stop at start ("exec format error")
```

`cdk.out` then holds two staged `asset.*` folders, and no template.

**How the Dockerfile is read.** The smallest reading with which the guard finds the last `FROM` and its platform. That Docker reads a file in the same way was not measured, except for the one case that ends the paragraph under this list:
- lines are split on LF or CRLF;
- comment lines (first non-blank character `#`) and blank lines are dropped, also inside a continued instruction;
- a line that ends in a backslash, with or without spaces or tabs after it, is joined with the next kept line;
- the `FROM` instructions are the joined lines whose first word is `FROM`, in any letter case. The last one counts: the ticket takes the last stage for the image that is built, which was not measured;
- its platform is the value of the `--platform=` word in it, up to the next blank.

Of these steps, the ticket's rule names only the last `FROM` instruction, written in any letter case, and the platform pinned on it. Every other step is how the guard delimits an instruction: line ends, comment lines, blank lines and continuations. That Docker delimits an instruction in the same way was not measured, except for one case. The guard needs these steps to find the last `FROM` and its platform when an instruction runs over several lines. Without the comment, blank-line and continuation steps it can misread a file and accept a mismatch: a `FROM` whose platform is on a continuation line, for one, would be read as having no platform. The one case measured: the agent host's Docker reads a `FROM` continued across a blank after the backslash, a comment line and an empty line as one instruction (docs/60, "Extra: how Docker reads a continued `FROM`").

**Cases the rule does not settle,** and what the code does. None of these has a test. The list is not complete: it holds the cases that #40's build and the review of #40 found. What the code does is read from the guard as it ends with ticket #73 (`infra/lib/constructs/platform.ts`, lines 41 to 53), and was not run.
- **Compared as written, so refused** (line 53): a value wholly in quotes (`"linux/amd64"`); a value with a variable after its start and inside its first two parts (`linux/$TARGETARCH`); other spellings, which Docker may accept (not measured): `linux/x86_64`, `linux/aarch64`, upper case in the first two parts (`LINUX/AMD64`), a bare `amd64`; `linux` alone; an empty value. Each is refused with either architecture, because its first two parts are neither `linux/amd64` nor `linux/arm64`. A variable or upper case that stands after the first two parts (`linux/arm64/$VARIANT`, `linux/arm64/V8`) does not come into the comparison: such a value is accepted with `ARM64` and refused with `X86_64`, by its first two parts.
- **A last stage that builds on an earlier named stage** (`FROM base`): the last `FROM` has no flag, so it is accepted (line 51). That such a stage inherits the earlier stage's platform was not measured. With a flag on such a `FROM`, or on `FROM scratch`, the guard compares the flag: lines 50 to 53 look at the flag only, never at the base. What Docker does with a flag on a stage built on an earlier stage is not known. With a flag on `FROM scratch`, the one build made gave the build's platform and not the pin (docs/60, "Extra: how Docker reads a continued `FROM`", on the agent host's legacy builder), and the guard refuses that Dockerfile with `X86_64`; what BuildKit does there is not known.
- **No `FROM` at all:** nothing to compare, so accepted (line 51). That the build itself fails was not measured. Two more cases in which the guard finds no `FROM`, or no flag on it. A next-line character (U+0085) before `FROM`: JavaScript's `\s` does not hold it, so line 48 does not take that line for a `FROM`; with no other `FROM` the pair is accepted, and otherwise the guard reads the last of the others. A quote or a backslash inside the flag's name (`--pl"at"form=`): line 50 wants the text `--platform=` as written and finds no flag, so the pair is accepted when that is the last `FROM`. What Docker does with either is not known.
- **Not handled:** the `# escape=` directive, heredoc bodies, a line that ends in two or more backslashes, and a carriage return left after the backslash (CR CR LF). The guard drops the directive as a comment (line 42) and knows only the backslash (line 43), so a `FROM` continued with a backtick is kept without the platform of its next line, and is accepted when it is the last `FROM` (line 51). It takes a heredoc's body line that line 42 keeps for an instruction of its own when the kept line before it does not end in a backslash, with or without spaces or tabs after it, and for a `FROM` when its first word is `from` in any letter case (as in `from pathlib import Path` under `RUN python - <<EOF`); when that is the last `FROM` it reads, the pair is accepted if the line holds no `--platform=`, and the value is taken as the pin if it holds one. It removes one backslash and takes a line that ends in two or more as continued (lines 43 and 46). With CR CR LF, line 41 takes one CR with the LF and line 43 allows only spaces and tabs after the backslash, so the line is not continued: the `FROM` is kept without the platform of its next line, and is accepted when it is the last `FROM`. In each of these the guard may take another line for the last `FROM`, or another platform for it, than Docker does, and a mismatch can then be accepted and a matching pair refused: what Docker does with them was not measured, and with CR CR LF it is not known. `sim/Dockerfile` as it is uses none of the cases of this list: it has one `FROM`, on line 4, on one line, with the literal pin `linux/amd64`; it holds no `<<`, no `escape=`, no carriage return and no line that ends in two or more backslashes; no line of its continued instructions (lines 6 to 12, 17 to 20, 32 to 33) starts with `from`; and its only characters outside ASCII are three section signs, in comments.

**Files changed by ticket #40.**
- `infra/lib/constructs/platform.ts`: `checkImagePlatform`, next to `assetPlatform`.
- `infra/lib/compute-stack.ts`: its import, and one call inside the existing `if (fs.existsSync(...))` block.
- `infra/test/platform.test.ts`: new.
- Nothing under `infra/bin/`, no other lib file, no existing test, not `sim/Dockerfile`, not `infra/config/dev.json`.

**Tests added by ticket #40:** one suite, `infra/test/platform.test.ts`, with 26 tests: 14 expect a refusal and 12 expect none. No existing test is changed. On 11 Dec 2026 all 15 suites and 268 tests passed, and `tsc --noEmit` passed. These counts are #40's: ticket #73 added thirteen tests to the suite (see "Ticket #73 (29 Dec 2026)", below).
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
- **Before and after** (11 Dec 2026): against `main`'s `infra/lib/` as it was before #40, the 14 refusal tests failed with "nothing was thrown: the pair was accepted", and the other 12 passed. With the guard, all 26 passed.
- **Eleven changes to the guard, one at a time,** in a container's copy of it (11 Dec 2026): each of the eleven makes at least one of the 26 tests fail. The eleven do not break every reading rule. None of them changes only the white space that is allowed before `FROM`, before `#` or on an otherwise empty line. None changes which characters may follow the backslash (one removes them all). None compares only the architecture part of the value, and none takes the last `FROM` that carries a flag. The review of #40 changed the guard in such places, and the 26 tests stayed green (`kiro-reviewer`'s report of 11 Dec 2026, which is not in the repository). Ticket #73's own run shows the same for nine changes of its own, K1 to K9: under each, none of the 26 tests fails (see "Ticket #73 (29 Dec 2026)", below).

**What this does not do.**
- **No ARM64 support.** M1 OQ-11 is answered `X86_64`. Whether tasks ever run on ARM64 is Ahmad's decision.
- **Only the simulation image is guarded.** `assetPlatform(tasks.architecture)` also builds the smoke image and the two Lambda images. By the ticket's premise, which was not measured, the same mismatch can reach an image in two ways: a `--platform` on its `FROM`, which is the case this guard knows, or a base digest that names a single platform.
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
- the row stays as it is for the smoke and Lambda images, and for a simulation image whose platform comes from somewhere the guard does not read (a single-platform base digest, an earlier stage, a value that starts with `$`); that an image's platform comes from any of these three was not measured.

### Ticket #73 (29 Dec 2026)

Ticket #73, "fix(m1): the platform guard's tests must pin its stated rules, and three statements must be true", follows the review of ticket #40. For that review the guard was changed one piece at a time, as a trial, and the 26 tests of #40 stayed green; its points are in `docs/50-implementations/aiops-m1-fix.md`, sections 4 and 5. This ticket adds thirteen tests, rewords the refusal's reason, gives a `Dockerfile` that is a folder an error that names its path, removes one dead branch, corrects the two code comments, and corrects this section. It was done in the AIOps loop on the agent host on 29 Dec 2026, with no Dockerfile built and no AWS call; docs/60 says what shows that there was no AWS call, and what of it rests on reading the commands. The command output is in docs/60, in the section "Ticket #73: the platform guard's tests pin its stated rules (29 Dec 2026)", blocks 73-1 to 73-14.

In this part, line numbers are those of the files as they end with this ticket. "The head" is commit `e2571d8`, the branch's head. When block 73-1 ran, before any edit, it was also `origin/main`. `origin/main` has moved since, to `77dffde`, five commits on, and the head has not. Between the two commits nothing differs under `infra/`, in the two M1 documents or in `sim/Dockerfile` (block 73-14). Every run of this ticket was made on the head with the ticket's uncommitted change, and none on a tree that holds the newer `origin/main`. Bringing the branch up to `origin/main` is not this ticket's. "The 26 tests" are #40's, and T1 to T13 are this ticket's thirteen. T1 to T9 were written first, and T10 to T13 after the first pass of the review inside Kiro, so the numbers are not in the file's order.

**The guard's rule is unchanged.** Which pairs the guard accepts and which it refuses is as #40 built it.
- **How that is known:** from `git diff -- infra/lib/constructs/platform.ts`. Lines 41 to 48 and 51 to 53 are the head's lines 25 to 32 and 34 to 36, unchanged. Line 50 is the head's line 33 without its `^` branch, which could never match (see "The `^` branch").
- **What the runs show of it** is less: the 26 tests pass as they are (block 73-10), and the head's guard fails only T7 and T9 of the 39 tests, the two on the reason's words and on the folder (block 73-8, "head"). So the runs show it for the inputs of the 39 tests only.
- **The one exception** is a `Dockerfile` that is a folder (see below).

**Files changed.**
- `infra/lib/constructs/platform.ts` (61 lines, 41 at the head; 27 lines added and 7 removed): the comment (lines 11 to 33), the folder check (lines 36 to 38), line 50 with its comment on line 49, and the reason (lines 58 and 59) with its comment on lines 54 and 55.
- `infra/test/platform.test.ts` (402 lines, 264 at the head; 141 lines added and 3 removed): the header comment (lines 1 to 10), and thirteen tests after the `CRLF line endings` block (lines 268 to 401). The 26 tests, the helpers and the imports keep every line: the three removed lines are all of the header comment (block 73-13).
- This report and M1's docs/60.
- Not changed: `infra/lib/compute-stack.ts`, anything under `infra/bin/`, any other lib or test file, `sim/Dockerfile`, `infra/config/dev.json`. Block 73-6 lists the changed files: the two code files and the two documents.

**Tests added:** thirteen, in four `describe` blocks whose names start with "ticket #73" (lines 268, 289, 366 and 391). The suite has 39 tests. All 15 suites and 281 tests pass (block 73-10); before the first edit they were 15 suites and 268 tests (block 73-3). `tsc --noEmit` passes (block 73-9). Each new test reaches the guard through `ComputeStack` (the test file's `synth`), and no Dockerfile is built. The table has the tests in the file's order.

| Test | Line | What it pins | Fails under |
| --- | --- | --- | --- |
| T1 | 270 | The first two parts of the value are compared, not the architecture part alone: `windows/amd64` is refused with `X86_64`, and `windows/arm64` with `ARM64`. | K1 |
| T2 | 276 | The last `FROM` counts, also when it has no flag: a first stage on `linux/arm64` and a last `FROM debian` is accepted with either architecture. | K2 |
| T11 | 283 | The first two parts are compared whole: `linux/amd64x` is refused with `X86_64`, and `linux/arm64x` with `ARM64`. | R1 |
| T3 | 291 | Two blanks or a tab before `FROM`: the `FROM` is read, and `linux/arm64` is refused with `X86_64`. | K3 |
| T10 | 299 | `FROM` in mixed case (`From`): the `FROM` is read, and `linux/arm64` is refused with `X86_64`. | R2 |
| T12 | 305 | Tabs between the words of a `FROM`: a tab ends the word `FROM`, stands before `--platform=` and ends the value. `linux/arm64` is accepted with `ARM64` and refused with `X86_64`. | R8, W1, W2 |
| T13 | 312 | The first word is `FROM`, not only its first letters: a line that starts `FROMX`, after the real `FROM`, is not taken for the last `FROM`. Accepted with `X86_64`, and refused with `ARM64` naming `linux/amd64`. | R5 |
| T4 | 321 | An indented comment line (a blank and a tab before `#`) and a line of blanks only (a blank, a tab and a blank) do not end a continued `FROM`: refused with `X86_64`. | K4, K5, K10, R4 |
| T5 | 332 | Spaces and tabs after the backslash continue the `FROM`, in any number and mix. Its two endings are one tab, and a blank, a tab, a blank and a tab. Refused with `X86_64`. | K6, R3, R13 |
| T6 | 344 | A comment line that ends in a backslash, before the `FROM`, is dropped whole and does not take the `FROM` with it. Its two comment lines are one with `#` at the line's start, and one with a blank and a tab before `#`. Refused with `X86_64`. | K4, K10, R4, R14 |
| T8 | 357 | Only spaces and tabs may follow the backslash (line 349): a form feed (U+000C) after it does not continue the `FROM`. The guard reads no platform and accepts with either architecture. | K7 |
| T7 | 370 | The refusal's whole line, from `config/test.json: tasks.architecture:` to the reason's last word, for four pairs: `X86_64` with `linux/arm64`, with `linux/arm/v7` and with `windows/amd64`, and `ARM64` with `linux/amd64`. | K1, K8, K9, S1, head |
| T9 | 393 | A `Dockerfile` that is a folder ends synthesis with an error whose message holds its path, and that is no `ConfigError`. | head |

- **Which half of a test fails.** T2 under K2, T8 under K7 and T13 under R5 fail in their `X86_64` half: the test received a `ConfigError` that says `is X86_64 (linux/amd64)`. T12 under R8 fails in its `ARM64` half, which comes first in it: it received one that says `is ARM64 (linux/arm64)` (block 73-8).
- **T4 has two lines.** Its indented comment line is there for K4, K10 and R4, and its line of blanks only for K5. The run shows T4 failing under each. Which line causes which failure is read from what each change alters.
- **T5 has two endings.** One tab is there for K6, and the mixed ending for R3 and R13. Which ending causes which failure is read too.
- **T6 has two comment lines.** The one with `#` at the line's start is there for K10, and the indented one for K4, R4 and R14. Which line causes which failure is read too.
- **T7 is also the test of the reason's wording.** Its pair of `X86_64` with `windows/amd64` is there for S1: under S1 the two lines that jest compares name that value (block 73-8). Under K1 it fails with "nothing was thrown"; that K1 accepts that same pair is read from the change.
- **T8 stays inside the rule of line 349,** "with or without spaces or tabs after it": a form feed is neither. It says nothing of what Docker does with a form feed after a backslash, which was not measured.
- **T10 to T13 pin rules that this section states:** T11 the first two parts of line 330, T10 "in any letter case" and T13 "whose first word is `FROM`" of line 350, and T12 the blank that line 351 names as the value's end.
- **No new test pins a case of the list on lines 355 to 359.** "None of these has a test" is true of the 39 tests. `windows/amd64`, `windows/arm64`, `linux/amd64x` and `linux/arm64x` are literal values that are neither platform, and none is a spelling of line 356. A tab and a mixed-case `From` are no case of the list. `FROMX` in T13 is a first word that is not `FROM`, and it stands in no heredoc.

**What "blank" means in this section.** The reading rules say "blank" on lines 348, 351 and 353. The guard's lines 42, 48 and 50 use JavaScript's `\s`, which is any white space. Line 43 is narrower: after the backslash it allows spaces and tabs only, as line 349 says. The tests read "blank" on lines 348 and 351 as white space: T4 and T6 have a tab before `#`, T4 has a tab in its line of blanks only, and T12 has a tab at the value's end. T3 and T12 read the "first word" of line 350 in the same way: a tab may stand before `FROM` and after it.

**The changed copies of the guard, and what each fails** (block 73-8; the script is block 73-7). Each copy was made in a container's copy of the worktree, one piece at a time, and the worktree's file was never changed: the worktree is mounted read-only. The script shows the changed line as the file on disk held it just before jest started, and runs jest with `--no-cache`.
- **Two controls.** With no change, all 39 tests pass. With lines split on LF only, which is change 6 of #40's eleven, one of the 26 tests fails, so a changed copy does reach the tests.
- **K1 to K10 are the ticket's.** Their texts are this ticket's, written from the ticket's description of the review of #40's changes; the reviewer's own texts are not in the repository. K10 is change 2 of #40's eleven. K9 is written for the reason's new words, because the head's text is gone.
- **R1, R2, R3, R4, R5, R8, R13, R14 and S1 are changes of the review inside Kiro** (see "Review inside Kiro: what it found"). The script of block 73-7 holds each as this ticket wrote it; the reviewer's own runs are not in the repository. Two changes of the review inside Kiro are also changes of the ticket's body: it lists "the `(?:\s|$)` after `FROM` dropped" and "`startsWith('$')` changed to `includes('$')`" in its group of changes "in cases the report lists as not settled by the rule and without a test (lines 355 to 359)", and these are R5, and R10 of "Reported, not fixed" below, as the script holds them (docs/60, lines 4170 and 4206). The loop's first brief for this ticket, which is on the ticket as a comment of 29 Dec 2026 (04:20:27 UTC), said of that group: "They get no test (criterion 3), and you do not run them." R5 and R10 were run all the same, and T13 was written for R5; both depart from that brief. T13's own line that starts `FROMX` is no case of the list on lines 355 to 359: it stands at the top level and in no heredoc. T13 is among the choices for Ahmad under "SUMO options, other modules, decisions".
- **W1 and W2 were added with T12.** They make the change of R8, a tab no longer allowed, in two more places.
- **"head"** is the whole guard as it is at the head, shown by its hash (blocks 73-5 and 73-8).

| Change | Whose | What it changes | Guard line | New tests that fail | Tests of the 26 that fail |
| --- | --- | --- | --- | --- | --- |
| control: no change | | nothing | | none | none |
| LF only | change 6 of #40's eleven | lines are split on LF only | 41 | none | 1: the test on line 259 |
| K1 | the ticket | only the architecture part of the value is compared | 53 | T1, T7 | none |
| K2 | the ticket | the last `FROM` that carries a `--platform=` is taken | 48 | T2 | none |
| K3 | the ticket | blanks before `FROM` are no longer allowed | 48 | T3 | none |
| K4 | the ticket | blanks before `#` are no longer allowed | 42 | T4, T6 | none |
| K5 | the ticket | blanks on an otherwise empty line are no longer allowed | 42 | T4 | none |
| K6 | the ticket | after the backslash only spaces are allowed | 43 | T5 | none |
| K7 | the ticket | after the backslash any white space is allowed | 43 | T8 | none |
| K8 | the ticket | the `config/<stage>.json:` prefix of the refusal is changed | 57 | T7 | none |
| K9 | the ticket | the reason after "on its last FROM" is dropped | 58, 59 | T7 | none |
| K10 | the ticket; change 2 of #40's eleven | comment lines are kept | 42 | T4, T6 | 1: the test on line 238 |
| R1 | the review inside Kiro | the value only has to start with the wanted platform | 53 | T11 | none |
| R2 | the review inside Kiro | `FROM` is taken in upper case and in lower case only | 48 | T10 | none |
| R3 | the review inside Kiro | after the backslash at most one space or tab is allowed | 43 | T5 | none |
| R4 | the review inside Kiro | before `#` only spaces are allowed, no tab | 42 | T4, T6 | none |
| R13 | the review inside Kiro | after the backslash spaces or tabs are allowed, not a mix | 43 | T5 | none |
| S1 | the review inside Kiro | a value whose first part is not `linux` gets the head's words in the reason | 58 | T7 | none |
| R5 | the review inside Kiro | a line that starts with the letters `FROM` counts, not only the word | 48 | T13 | none |
| R8 | the review inside Kiro | the value runs to the next space only, so a tab no longer ends it | 50 | T12 | none |
| R14 | the review inside Kiro | an indented comment line or a line of blanks only is dropped only inside a continued instruction | 42 | T6 | none |
| W1 | added with T12 | after the word `FROM` only a space is allowed, no tab | 48 | T12 | none |
| W2 | added with T12 | before `--platform=` only a space is allowed, no tab | 50 | T12 | none |
| head | | the whole file is the head's guard | all | T7, T9 | none |

That is one control with no change and 23 changed copies. Each of the 23 makes at least one test fail, and each new test fails under at least one of them (block 73-8, its last five lines). Under K1 to K9 none of the 26 tests fails: that is the finding of the review of #40, shown here for these changes. Under R1 to R14, S1, W1 and W2 none of the 26 fails either.

**The two `not.toContain('\r')` checks** (test file, lines 251 and 264) stay as they are. No assertion was deleted: no line that block 73-13 shows as removed is an assertion. No case was added, because none can be written.
- **Why none can be written:** the only text of the Dockerfile that reaches the message is the value that `(\S*)` takes on line 50 of the guard, and JavaScript's `\S` matches no carriage return (block 73-8 prints `/\S/.test("\r") is false`). So no Dockerfile can put a carriage return into the message, whichever way the lines are split.
- **What the run shows:** with lines split on LF only, the test on line 259 fails with "nothing was thrown", before its check on line 264 is reached, and the test on line 247 passes with its check on line 251 (block 73-8, the run with lines split on LF only).

**The refusal's reason.** One reworded reason for every refused value. The other way would have been a second wording for values that are neither `linux/amd64` nor `linux/arm64`.
- **What was wrong.** The old reason said of every refused value "the image would be built for that platform, and the tasks would stop at start". That is not known to be true. For a spelling that Docker may read as the wanted platform (`"linux/amd64"` in quotes, a bare `amd64`, `linux/x86_64`) the pair might work, which was not measured. For the other platform as written it is #40's premise, which was not measured, and the one build of a pin on `FROM scratch` against the build's platform gave the build's platform and not the pin (docs/60, lines 3370 to 3393), while the guard refuses that Dockerfile with `X86_64`.
- **Why one wording.** A second wording would have left the old sentence in place for the other platform as written.
- **What the new reason says.** It has two clauses. The first says what the guard compared: "compared as written, the first two parts of that value are not" the wanted platform. That is the very condition under which line 53 lets the guard throw. The second is a condition with what follows from it: "if the image is then built for another CPU architecture than" the one in the config, "its tasks stop at start". What follows is the design's row: `.kiro/specs/m1-infra-baseline/design.md`, line 235, "Image built for the wrong CPU architecture | task start (`exec format error`)". The reason says nothing of what Docker builds from the value. No spelling is normalised, and no value changes side.
- **Why the second clause is a condition.** After the first round of this ticket the clause read "and an image built for the wrong CPU architecture stops its tasks at start". The review inside Kiro found that this is not untrue, but that it reads as if the pinned value had the wrong CPU architecture, which is not so for `windows/amd64` with `X86_64`. As a condition, the clause says that of no value.
- **Unchanged in the line:** everything up to and including "on its last FROM:". Line 57 is the head's line 38, and line 58 starts with those words as the head's line 39 does. It is still one line of a `ConfigError`.

The line as lines 57 to 59 build it:

```
config/<stage>.json: tasks.architecture: is <architecture> (<wanted platform>) but <image folder>/Dockerfile pins --platform=<value> on its last FROM: compared as written, the first two parts of that value are not <wanted platform>; if the image is then built for another CPU architecture than <architecture>, its tasks stop at start ("exec format error")
```

One real line, from block 73-8: the `ConfigError` that T2 received under K2, without the blanks before it. K2 changes line 48 only, so lines 57 to 59 built it:

```
ConfigError: config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-7NXRf2/Dockerfile pins --platform=linux/arm64 on its last FROM: compared as written, the first two parts of that value are not linux/amd64; if the image is then built for another CPU architecture than X86_64, its tasks stop at start ("exec format error")
```

- **T7 pins the whole line** for its four pairs, with `toEqual` on the error's `problems`.
- **The repository's own `sim/Dockerfile` with `ARM64`:** the line differs from the one printed on line 341 only in the words after "on its last FROM:". That is read from the code. `cdk synth` with `ARM64` was not run again. The only `cdk synth` of this ticket is the one inside `infra/scripts/ci-local.sh`, which runs with `X86_64` (blocks 73-3 and 73-10).

**A `Dockerfile` that is a folder.**
- **Before:** `fs.readFileSync` threw Node's own error, `EISDIR: illegal operation on a directory, read`, which names no path (block 73-8, "head").
- **After:** lines 36 to 38 check `fs.statSync(dockerfile).isDirectory()` before the read, and throw an error whose message starts with the path. T9 pins it.
- **A plain `Error`, not a `ConfigError`.** `infra/bin/sumo-sim.ts` prints "sumo-sim: the stage config is not valid:" before a `ConfigError`'s lines (lines 25 to 28), and that would be untrue here: the config is not at fault. Every other error it throws again (line 29). It prints nothing of its own for it, and the process ends on the uncaught error. This is read from the file, not run.
- **A missing `Dockerfile` is as before:** no error. `infra/lib/compute-stack.ts` checks `fs.existsSync` on line 168 before it calls the guard on line 169, and that file is unchanged. The test on line 154 of the test file still passes (block 73-10).

**The `^` branch** of line 50 is removed: `/\s--platform=(\S*)/`, where the head had `/(?:^|\s)--platform=(\S*)/`. Every instruction that the filter on line 48 keeps matches `/^\s*FROM(?:\s|$)/i`. It starts with white space or with the letters of `FROM`, never with `--platform=`, so the `^` alternative could never match. The comment on line 49 says so.

**The comments.**
- **`platform.ts`, lines 11 to 33.**
  - Lines 15 and 16 state #40's premise.
  - Lines 17 to 19 say that it is ticket #40's premise and was not measured, and what the two builds in M1's docs/60 gave.
  - Lines 21 to 25 say how the guard reads the file, and for which one case docs/60 shows that Docker reads it so. The words "Read as Docker reads it" are gone.
  - Lines 26 to 28 say that a value that starts with `$` is accepted and can itself be the mismatch (not measured).
  - Lines 30 and 31 name a line that ends in two or more backslashes among what the guard does not read.
  - Line 32 names the folder case.
- **`platform.ts`, lines 54 and 55,** above the reason: what the reason says, and that it does not say what Docker builds from the value.
- **`platform.test.ts`, lines 1 to 10:** the premise is marked as #40's and not measured, with the two builds, and the comment ends: the tests show what the guard does with a file, and nothing of what Docker does with it.
- **The `$` sentence goes beyond ticket #73's own words.** `docs/50-implementations/aiops-m1-fix.md`, line 173, lists that comment under "Carried by no ticket". The first writing of this part said, from its brief, that Claude Code noted on the ticket on 11 Dec 2026 that the comment is taken here. Neither the note nor that brief was read for this writing.

**Review inside Kiro: what it found.** `kiro-reviewer` reviewed this ticket's result in three passes on 29 Dec 2026, and made one short check after the third writing of this part. `kiro-reviewer` is a read-only agent (`.kiro/agents/kiro-reviewer.json`, its description), and by this writing's brief it changed no file. It reported findings, and the code, the tests and the two documents were then changed to answer them. What it found each time is the statement of this job's briefs, and no report of the reviewer was read for this part. For the first two passes it is the statement of the brief from which this part was written the second time, and for the last pass of the brief from which it was written the third time. Neither brief was read for this fourth writing, which keeps what the third writing says of the three passes. For the short check it is the statement of this writing's brief. Its own runs are scratch files outside the repository, and docs/60 shows none of them.

By the same briefs, this part and the section of docs/60 were written four times: first from a first round of runs, a second time after the changes that answered the first two passes, a third time after the change that answered the last pass, and a fourth time, this one, after the short check. Every run of blocks 73-5 to 73-13 was made again before the second and before the third writing, on the code as it then was. No run was made again for the fourth writing, and no code changed for it: it corrects words of the two documents and adds block 73-14 to docs/60. Of the three rounds of runs docs/60 shows the last only.

The first pass was of the code and the tests after a first round, when the ticket had T1 to T9 and the suite 35 tests. It found no bug. By its report it ran the head's guard and the changed guard on 600,000 random pairs of a Dockerfile text and an architecture and found the same result for each, the folder case apart; that run is not in the repository or in docs/60. It tried further changes to the guard, and the tests of the first round stayed green under them:

| Finding | Severity | What it found | What was done |
| --- | --- | --- | --- |
| 1 | gap | T7 pinned the reason only for values that start with `linux/`: change S1 left every test green. | T7 got its pair of `X86_64` with `windows/amd64`. |
| 2 | gap | Three stated rules had no test: the first two parts against a match of the value's start (R1), a mixed-case `From` (R2), and more than one blank, or a mix of spaces and tabs, after the backslash (R3, R13). | T11 for R1, T10 for R2, and the second ending of T5 for R3 and R13. |
| 3 | nit | Four more changes left every test green: a tab before `#` (R4), the word `FROM` (R5), a tab after the value (R8), and an indented comment line outside a continued instruction (R14). | A tab in T4's comment line for R4, T13 for R5, T12 for R8 with W1 and W2, and the second comment line of T6 for R14. |
| 4 | nit | The reason's second clause read as if the pinned value had the wrong CPU architecture. | The clause is now a condition (see "The refusal's reason"). |
| 5 | nit | T8's comment cites line 349 of this report by its number. | Checked: line 349 keeps the head's words. |
| | not findings | R10 and R12 leave every test green. | Reported, not fixed (see below). |

The second pass was of the two documents as they were first written. It found one gap and five nits, and the second writing answered each:

| Finding | Severity | Where | What it found | What was done |
| --- | --- | --- | --- | --- |
| F1 | gap | lines 324, 328, 334 and 402 | Statements that rest on #40's premise carried no "not measured" in their own sentence. On line 334 the mark was in the next sentence. | Each sentence now carries the mark itself. Line 359 got the same for "a mismatch can then be accepted". |
| F2 | nit | line 356 | "Each is refused with either architecture" was wrong for some values of two kinds as they were named: `linux/arm64/$VARIANT` and `linux/arm64/V8` are accepted with `ARM64`, because line 53 compares the first two parts only. | The two kinds are named more narrowly, and the line now says what the guard does with a variable or upper case after the first two parts. |
| F3 | nit | line 359 | The sentence on a heredoc's body line left out "with or without spaces or tabs after it" (guard line 43). | The words are added. |
| F4 | nit | docs/60, the section's lead and block 73-4 | "No AWS call was made" rested on reading for the containers that have the network on, and the command of block 73-9 prints no count of `AWS_` variables. Block 73-4 had no exit code of its own. | docs/60 now says what an output shows and what is read from the commands, which containers have the network on, and which exit code of block 73-4 is known. |
| F5 | nit | "Read, not run", below | It left out three statements that rest on reading. | Two are listed now: T8 and line 349, and the counts under "Other documents". The third, that the 26 tests keep every line, is now shown by block 73-13. |
| F6 | nit | the table of corrected lines, row 359 | A cell ran from the line's words straight into description. | The table has a column of its own for description. |

The third and last pass was of the four changed files as the second writing left them: the two code files and the two documents. It found no bug and no gap, and two nits, which this part names N1 and N2. It also found each of its earlier findings closed: 1 to 5 of the first pass, and F1 to F6 of the second.

| Finding | Severity | Where | What it found | What was done |
| --- | --- | --- | --- | --- |
| N1 | nit | "Read, not run", below | The list left out two things that rest on reading, or on checks that docs/60 does not show. The first: the tests read "blank" on lines 348 and 351 as any white space, which is what puts the tab before `#` in T4 and T6 and the tab before `FROM` in T3 inside the stated rules. The list had this kind of reading for T10 to T13 only. The second: the statements that every line of this file kept its number, that lines 1 to 321 are unchanged, that line 349 keeps its words, and that nothing above the new section of docs/60 changed. | Both are listed now, the second with the commands of the comparison. |
| N2 | nit | `infra/test/platform.test.ts`, line 336, in T5 | The check compared the Dockerfile's first line with the same expression that wrote it, so it could not fail. | Line 336 now compares that line with two literals, each written out apart from line 334: `'FROM \\\t'` for the first ending and `'FROM \\ \t \t'` for the second. By the third writing's brief, no other line of the test file changed and `platform.ts` did not change. Every run of blocks 73-5 to 73-13 was made again after it. |

- **What the runs show of N2:** with line 336 as it is, T5 passes (block 73-10 lists it among the 39 tests), and it still fails under K6, R3 and R13 (block 73-8). No run shows that the check on line 336 can fail now; that is read from the line.
- **What stayed as it was:** the test file still has 402 lines, with the thirteen new tests on the lines of the first table, and block 73-13 still gives 141 lines added and 3 removed.

**The short check** came after the third writing. It was of what had changed since the last pass: line 336 of the test file, the section of docs/60 as it was built again, and the changed lines of this part. It found N1 and N2 closed, no bug and no gap, and one nit. Two sentences of docs/60, in the paragraph on the section's writings and rounds, gave the reviewer an edit: of the code and the tests after the first writing, and of line 336 after the second. Both were corrected in this fourth writing. They now say that the code and the tests were changed to answer the findings of the first pass, and line 336 to answer N2. Three sentences of this part that could be read in the same way were reworded with them: the one on the review of #40 in this part's first paragraph, the one on the further changes to the guard in the first pass, and the one that follows here.

What docs/60 shows of the changes to the guard that the review tried is in blocks 73-8 and 73-12 only: each change as the script of block 73-7 holds it, with the tests that fail under it.

**Reported, not fixed.** Two more changes of the review inside Kiro leave all 39 tests green, and this ticket wrote no test for them. Block 73-12 shows it: `NO TEST FAILED` under each, and `2 of 2`.
- **R10:** line 51 accepts a value that holds a `$` anywhere, where the guard accepts only a value that starts with `$`. The two differ for a value with a variable after its start, such as `linux/$TARGETARCH`. Line 356 has that case among those the rule does not settle, and says what the guard does with it today. `docs/50-implementations/aiops-m1-fix.md`, line 123, quotes the ticket's third criterion: "No test pins what the guard does with a case that #40's report lists under "Cases the rule does not settle"". So no test was written.
- **R12:** line 36 asks `fs.lstatSync`, which does not follow a symbolic link, where the guard asks `fs.statSync`, which does. The two differ only for a `Dockerfile` that is a symbolic link to a folder. No rule of this report says what the guard does with such a link, so no test pins it. Read from line 36, and not run: the guard follows the link and throws the folder's error of line 37.

**How the numbers were counted.**
- **26 and 39 tests:** `grep -c "^ *test(" /tmp/aiops-73-r1/platform.test.ts.head` gives 26 and `grep -c "^ *test(" infra/test/platform.test.ts` gives 39. Jest's own count is `39 total` (block 73-8, the control). The script's line "tests in /m/platform.test.ts.head: 26; tests in test/platform.test.ts: 39, of them new: 13" (block 73-8, line 19) gives 39 as its own sum of 26 and 13.
- **Thirteen new tests:** the script finds 13 names in the test file that are not among the head's 26, and lists them (block 73-8, lines 19 and 232 to 258). `grep -n "^ *test(" infra/test/platform.test.ts` gives the line numbers of the first table as its last thirteen lines.
- **15 suites, 268 and 281 tests:** the `Test Suites:` and `Tests:` lines of blocks 73-3 and 73-10. 281 less 268 is thirteen.
- **23 changed copies and one control with no change:** the script's first list has 24 entries (block 73-7, lines 40 to 158), and block 73-8 counts `23 of 23`. By the table's second column they are 1 of #40's, 10 of the ticket, 9 of the review inside Kiro, 2 added with T12, and the head's guard: 1 + 10 + 9 + 2 + 1 = 23.
- **Two changes reported and not fixed:** the script's second list has the control and two entries (block 73-7, lines 161 to 173), and block 73-12 counts `2 of 2`.
- **Lines of the two code files:** `wc -l` gives 61 and 402, and 41 and 264 for the head's copies of block 73-4. Block 73-13 gives 27 added and 7 removed, and 141 added and 3 removed. Their sums, 34 and 144, are the two numbers of block 73-6.
- **Four pairs in T7, two endings in T5, two comment lines in T6:** read in the test file, on lines 372 to 375, 333 and 345.
- **14 refusal tests and 12 others,** and the 268 tests of 11 Dec 2026, on lines 328, 367 and 384: #40's counts (docs/60, lines 2537 and 3133). They were not counted again.
- **The review's own numbers** (the 35 tests of the first round, the 600,000 pairs, one gap and five nits in the second pass, two nits in the last, one nit in the short check) are the statements of this job's briefs. None was counted here.
- **20 corrected lines:** counted by a script that compares lines 322 to 402 of this file with the head's.

**Read, not run.** These statements of this part rest on reading the code, the tests or the documents, and no run shows them:
- the rule is unchanged for every input, not only for the inputs of the 39 tests;
- the new reason is true for every refused value;
- the `^` branch could never match;
- no Dockerfile can make the two `\r` checks fail, with lines split on LF only or otherwise;
- what `bin/sumo-sim.ts` prints for the folder's error, and how the process ends;
- what the other half of T2, T8, T12 and T13 does under K2, K7, R8 and R5: a test stops at its first failing check, so the run does not reach it;
- which line of T4, which ending of T5 and which comment line of T6 causes its failure under which change, and for which of its pairs T7 fails under K1;
- that T8 stays inside the rule of line 349: it is a reading of that line's words against the test. That `\s` holds a form feed is shown: T8 fails under K7 (block 73-8);
- what the guard does with each case of lines 355 to 359, and that `\s` does not hold U+0085;
- for which values R10 and R12 differ from the guard, and what the guard does with a symbolic link to a folder;
- the line that `cdk synth` would print for `sim/Dockerfile` with `ARM64`;
- that no new test pins a case of lines 355 to 359, which rules T10 to T13 pin, and that each new test reaches the guard through `ComputeStack`;
- that the tests read "blank" on lines 348 and 351, and the "first word" of line 350, as the paragraph 'What "blank" means in this section' says. That reading is what puts inside the stated rules the tab before `FROM` in T3, the tab before `#` in T4 and T6, the tab in T4's line of blanks only, and the tabs of T12;
- that the check on line 336 of the test file can fail now. No change of block 73-7 can make it fail: each of them changes the guard, and line 336 checks what the test itself wrote to the file;
- that `npm ci`, `tsc` and jest call no AWS service in the containers that have the network on (docs/60, the section's lead);
- under "Other documents", every count of `grep -c` and every line number: the commands were run for this report, and their output is not in docs/60;
- that every line of this file kept its number, that lines 1 to 321 are unchanged, that line 349 keeps its words, and that nothing above the new section of docs/60 changed. These rest on `kiro-doc-writer`'s own comparison of the two documents with the head's files, made for this writing, whose output docs/60 does not show:
  - for this file, `git show HEAD:docs/50-implementations/m1-infra-baseline.md | diff - docs/50-implementations/m1-infra-baseline.md | grep -v "^[<>-]"` prints the heads of the hunks only, 13 of them. Twelve are changes with the same line numbers on their two sides: `324c324`, `326,328c326,328`, `334c334`, `337c337`, `346c346`, `350c350`, `353c353`, `355,359c355,359`, `361c361`, `367c367`, `384,385c384,385` and `389c389`. They hold 19 lines. The last head starts with `402c402,`: it is line 402 with the lines of this part after it. No head holds a line before 324, and none holds line 349;
  - for docs/60, `git show HEAD:docs/60-evidence/m1-infra-baseline.md | diff - docs/60-evidence/m1-infra-baseline.md | grep -v "^>"` prints one line, `3463a3464,5341`: the head's 3463 lines are there unchanged, and the 1878 lines of the new section follow them;
- what the review inside Kiro found, and what its own runs gave.

**Lines of this section corrected in place:** 20 lines. Every line of this file kept its number, lines 1 to 321 are unchanged, and line 349 keeps its words, because T8's comment cites it by number. The table gives the changed words, not whole lines. Its second and third columns hold words of the line only, the head's and the new ones: where a cell holds " … ", the words on its two sides stand apart in the line, and an empty second cell means that no word was removed. Its fourth column says what else changed in the line. A1 to A6 are the points of `docs/50-implementations/aiops-m1-fix.md`, section 4. F1 to F3 are the findings of the review inside Kiro, above.

| Line | Old words | New words | What else changed in the line | Answers |
| --- | --- | --- | --- | --- |
| 324 | (ARM64 tasks with an amd64 image) at synthesis, instead of at task start. | (`tasks.architecture: ARM64` with a `sim/Dockerfile` that pins `linux/amd64`) at synthesis; that the pair would otherwise stop at task start is the ticket's premise, which was not measured. … Ticket #73 corrected lines of this section in place on 29 Dec 2026 and added the part "Ticket #73 (29 Dec 2026)" at its end; that part lists each corrected line with its old words. | The last sentence is added at the end of the line. | ticket #73's change; F1 |
| 326 | A `--platform` on `FROM` decides | By the ticket's statement, which was not measured, a `--platform` on `FROM` decides | | the rule of A5, on a line that A5 does not list |
| 327 | One build was tried: that `FROM`, built with `--platform linux/arm64`. Its image is `linux/amd64`. … (docs/60, "Extra: a build with a pinned `FROM`"). | Two builds were made there (docs/60). One is that `FROM`, built with `--platform linux/arm64`: its image is `linux/amd64`. … The other is a `FROM` that pins `linux/arm64` on `scratch`, built with `--platform linux/amd64`: its image is `linux/amd64` too, so there the image took the build's platform and not the pin … In the two builds the image is `linux/amd64`, once with the pin and once against it. | The two headings of docs/60 are each named with their build. | A1 |
| 328 | With `main`'s code, synthesis accepts it: the refusal tests below all fail there with "nothing was thrown". The first sign would have been at task start | With `main`'s code as it was before #40, synthesis accepted it: the 14 refusal tests of #40 all failed there with "nothing was thrown" (docs/60, "Before: the new tests against `main`'s `infra/lib/`"). By the ticket's premise, which was not measured, the first sign would have been at task start | | ticket #73's change; F1 |
| 334 | (a build variable, such as `$BUILDPLATFORM`): accepted, because it cannot be compared. | (written as a build variable, such as `$BUILDPLATFORM`): accepted, because it cannot be compared. Such a value can itself be the mismatch, when it stands for another platform than the tasks need: that was not measured, and neither was what Docker puts in its place. The Docker asset passes `platform` and no build argument (`infra/lib/constructs/sim-task-definition.ts`, line 50). | | A2; F1 |
| 337 | `cdk synth -c stage=dev` exits 1 and prints: | `cdk synth -c stage=dev` exited 1 on 11 Dec 2026 and printed the two lines below. They are #40's: ticket #73 changed the words after "on its last FROM:", and that run was not made again. The line as the code builds it now is under "Ticket #73 (29 Dec 2026)", below. | | A6 |
| 346 | The smallest reading that follows Docker's own: | The smallest reading with which the guard finds the last `FROM` and its platform. That Docker reads a file in the same way was not measured, except for the one case that ends the paragraph under this list: | | the rule of A5, on a line that A5 does not list |
| 350 | The last one counts, because the last stage is the image that is built; | The last one counts: the ticket takes the last stage for the image that is built, which was not measured; | | A5 |
| 353 | Every other step is how Docker itself delimits an instruction … The guard needs them to find the same `FROM` as Docker does. … The agent host's Docker reads | Every other step is how the guard delimits an instruction … That Docker delimits an instruction in the same way was not measured, except for one case. The guard needs these steps to find the last `FROM` and its platform when an instruction runs over several lines. … The one case measured: the agent host's Docker reads | | the rule of A5, on a line that A5 does not list |
| 355 | | The list is not complete: it holds the cases that #40's build and the review of #40 found. What the code does is read from the guard as it ends with ticket #73 (`infra/lib/constructs/platform.ts`, lines 41 to 53), and was not run. | The new words are added at the end of the line. No word is removed. | A3 |
| 356 | a quoted value; a value with a variable after its start (`linux/$TARGETARCH`); other spellings Docker accepts (`linux/x86_64`, `linux/aarch64`, upper case, a bare `amd64`); an empty value. | (line 53): a value wholly in quotes (`"linux/amd64"`); a value with a variable after its start and inside its first two parts (`linux/$TARGETARCH`); other spellings, which Docker may accept (not measured): `linux/x86_64`, `linux/aarch64`, upper case in the first two parts (`LINUX/AMD64`), a bare `amd64`; `linux` alone; an empty value. Each is refused with either architecture, because its first two parts are neither `linux/amd64` nor `linux/arm64`. A variable or upper case that stands after the first two parts (`linux/arm64/$VARIANT`, `linux/arm64/V8`) does not come into the comparison: such a value is accepted with `ARM64` and refused with `X86_64`, by its first two parts. | The colon after "so refused" now stands after "(line 53)". | A3, A5; F2 |
| 357 | (`FROM base`) inherits that stage's platform. The last `FROM` has no flag, so it is accepted. | (`FROM base`): the last `FROM` has no flag, so it is accepted (line 51). That such a stage inherits the earlier stage's platform was not measured. | The rest of the line is added: a flag on a `FROM` whose base is an earlier stage, and a flag on `FROM scratch`. | A3, A5 |
| 358 | nothing to compare, so accepted. The build itself fails. | nothing to compare, so accepted (line 51). That the build itself fails was not measured. | The rest of the line is added: a next-line character (U+0085) before `FROM`, and a quote or a backslash inside the flag's name. | A3, A5 |
| 359 | and a line that ends in two backslashes (read as continued). In each of the three the guard can take another line for the last `FROM` than Docker does. A mismatch can then be accepted, and a matching pair refused. `sim/Dockerfile` uses none of the three. | a line that ends in two or more backslashes, and a carriage return left after the backslash (CR CR LF). … when the kept line before it does not end in a backslash, with or without spaces or tabs after it, … In each of these the guard may take another line for the last `FROM`, or another platform for it, than Docker does, and a mismatch can then be accepted and a matching pair refused: what Docker does with them was not measured, and with CR CR LF it is not known. `sim/Dockerfile` as it is uses none of the cases of this list: | Added between the first and the third of the new words: what the guard does with each of the four forms. Added at the end: what `sim/Dockerfile` holds. | A3, A5; F1, F3 |
| 361 | **Files changed.** | **Files changed by ticket #40.** | | ticket #73's change |
| 367 | **Tests added:** … All 15 suites and 268 tests pass, and `tsc --noEmit` passes. | **Tests added by ticket #40:** … On 11 Dec 2026 all 15 suites and 268 tests passed, and `tsc --noEmit` passed. These counts are #40's: ticket #73 added thirteen tests to the suite (see "Ticket #73 (29 Dec 2026)", below). | | ticket #73's change |
| 384 | **Before and after:** against `main`'s `infra/lib/`, the 14 refusal tests fail with … and the other 12 pass. With the guard, all 26 pass. | **Before and after** (11 Dec 2026): against `main`'s `infra/lib/` as it was before #40, the 14 refusal tests failed with … and the other 12 passed. With the guard, all 26 passed. | | ticket #73's change |
| 385 | **Each reading rule broken in turn,** in a container's copy of the guard (eleven changes, one at a time): every change makes at least one of the 26 tests fail. | **Eleven changes to the guard, one at a time,** in a container's copy of it (11 Dec 2026): each of the eleven makes at least one of the 26 tests fail. The eleven do not break every reading rule. | The rest of the line is added: what the eleven leave out, the finding of the review of #40, and ticket #73's K1 to K9. | A4 |
| 389 | The same mismatch can reach an image in two ways | By the ticket's premise, which was not measured, the same mismatch can reach an image in two ways | | A5 |
| 402 | (a single-platform base digest, an earlier stage). | (a single-platform base digest, an earlier stage, a value that starts with `$`); that an image's platform comes from any of these three was not measured. | | A2; F1 |

Lines not changed:
- **Line 322, the heading.** M1's docs/60 holds #40's output under the same heading (its line 2171). Its words "the simulation image is not built for" rest on #40's premise, which was not measured, as line 326 says.
- **Lines written in the present tense:** line 344 (what `cdk.out` held after #40's run of 11 Dec 2026), and lines 362 to 365 and 368 to 383, which are #40's files and #40's tests under the corrected leads of lines 361 and 367.

**Other documents.**
- **`docs/50-implementations/aiops-m1-fix.md`** describes this section and M1's docs/60 as they were on 11 Dec 2026, and this ticket may not edit it. Where it quotes a line of this section that the table above lists, it quotes the old words. Lines 322 to 402 kept their numbers, so its line numbers of this section still point at the same lines.
- **Its line numbers of the two code files are the head's.** The guard's lines 25 to 36 are now lines 41 to 53. The test file's lines from 7 on are now 3 higher: the two `\r` checks that its line 150 cites on lines 248 and 261 are on lines 251 and 264.
- **Its line 143** says that the #40 section of M1's docs/60 "goes to the file's end", and that the file holds the string `sha256sum` on two lines only, 2205 and 2545. Both stopped being true when the new section was appended. The #40 section now ends on line 3463, and the new section starts on line 3465. `grep -c "sha256sum" docs/60-evidence/m1-infra-baseline.md` gives 16: the two lines it names and 14 lines of the new section.
- **Its line 128** says that M1's docs/60 holds `docker build` commands on four lines. That is still true: `grep -c "docker build" docs/60-evidence/m1-infra-baseline.md` gives 4, and the new section holds that string on no line.
- **M1's docs/60:** nothing above the new section changed.

**SUMO options, other modules, decisions.**
- **SUMO options added, removed or changed:** none.
- **Other modules:** no file of another module is changed. The three tests that read M2's `sim/Dockerfile` (test file, lines 103 to 114) are unchanged.
- **Choices made in this ticket, for Ahmad to confirm.** Each is set out above with its reason:
  - one reworded reason for every refused value, with its second clause as a condition;
  - a plain `Error`, not a `ConfigError`, for a `Dockerfile` that is a folder;
  - the `^` branch removed;
  - the two `\r` checks left as they are;
  - the `$` sentence of the guard's comment, which goes beyond the ticket's own words;
  - T13, a test for R5, although the ticket's body puts that change in cases that the report lists as not settled by the rule, and the loop's first brief for this ticket gave it no test (see "The changed copies of the guard, and what each fails"). T13 pins that a line whose first word is `FROMX` is not taken for a `FROM`: the guard reads the `FROM` before it. What Docker does with such a line was not measured, and whether the guard should refuse it is not decided here;
  - "blank" on lines 348 and 351, and the "first word" of line 350, read as white space, so that a tab counts (see 'What "blank" means in this section'). The tab before `FROM` in T3, the tabs of T4 and T6, and T12 rest on that reading;
  - no test for R10 and R12.
- **Open questions and defaults:** none new. M1 OQ-11 stays answered `X86_64`.

**Not in this ticket (Ahmad's).** Whether the guard should refuse what it cannot read: a heredoc body with a line that starts `from`, a `# escape=` directive, a `$` value, a last stage built on an earlier pinned stage, a line that ends in two or more backslashes. The list on lines 355 to 359 says what the guard does with each today, and line 334 says it for a `$` value. Whether a symbolic link to a folder needs a rule of its own (R12) is not decided either. Nothing is decided here.

**After the loop's review (29 Dec 2026).** After the fourth writing, Claude Code and `kiro-reviewer` (job `73-reviewer-20261229T120846Z-17613`) each reviewed the ticket's result in the AIOps loop, and edits to this part followed on points that the reviewer raised. That is the statement of the loop's briefs for those edits; neither review is in the repository. Before the edits the branch was brought up to `origin/main` at `77dffde`, and they were made on that head; in this part "the head" still means `e2571d8`. The edits changed this part only: lines 453, 624 and 627, the two bullets on lines 655 and 656, and this paragraph. Line 453 now says which two changes of the review inside Kiro the ticket's body also lists, and that running them and writing T13 departs from the loop's first brief for this ticket. Lines 624 and 627 each lost one " … " that stood between words that are next to each other in lines 356 and 359. The two bullets put T13 and the reading of "blank" among the choices for Ahmad. No code, no test and no line of docs/60 changed. These edits are not one of the four writings named under "Review inside Kiro: what it found": in the lines of this part that they did not change, "this writing", "this fourth writing" and "this one" mean the fourth writing.
