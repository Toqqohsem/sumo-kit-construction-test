# M1 Infra baseline: requirements

Stage 30 (scoped spec). Written from the approved full spec (doc rev 113, 3 Dec 2026), `AGENTS.md` and `.kiro/steering/aws.md`. "FS › X" cites a full-spec section by name; "aws.md › X" cites a steering section.

## Scope

M1 builds the AWS foundation every later module deploys onto: a CDK v2 app in TypeScript under `infra/`, in the shared testing-pmo POC account in `ap-southeast-5`. It covers the VPC and endpoints, the bucket, the ECS cluster and its task definitions, the Glue database and Athena workgroup, the IAM roles, the budget alarm and the GitHub OIDC deploy role (FS › Building it with Kiro agents, M1 row).

**Done when** (same row): CI deploys, and a test task writes to S3 with no internet route. Both happen after the merge, so the build PR proves everything it can without AWS, and Ahmad runs the post-merge checks in design §12.

## Depends on

- **M0.** `ci.yml` runs `npm test` and `npx cdk synth --quiet -c stage=dev` in `infra/` once `infra/package.json` exists. `deploy-dev.yml` runs `npx cdk deploy --all --require-approval never -c stage=dev` after each merge to `main`.
- **Ahmad's one-time steps** (README §5 and §7): Fargate quota requests, CDK bootstrap in `ap-southeast-5` and `us-east-1`, the bootstrap-stack deploy from his machine, and the repository variables.

## Used by

- **M2:** the task role's prefixes, the task log group, and the image digest the task reads from ECS task metadata.
- **M4:** the cluster, capacity providers, task definitions, roles, bucket, Glue database, Athena workgroup, and the quotas in config (which set `MaxConcurrency`).
- **M4b:** the world task definition and the `worlds/` prefix.
- **M6:** the bucket's `viewer/`, `viewer-data/` and `map/` prefixes. M6 owns CloudFront, the viewer's WAF stack in `us-east-1`, and the viewer IP allowlist.

## Not in this module

- Step Functions state machines, the Lambdas, the state machine role, the EventBridge failure rule, its SNS topic, and the zero-valid-runs alarm. These are M4's work: its row lists "alerts", and these roles scope to M4's own resources (D6).
- CloudFront, the WAF stack and viewer hosting (M6). M1 creates nothing in `us-east-1` (FS › Malaysia first).
- The simulation image itself (M2), and the Glue table definitions until M2's schema files exist (OQ-6).
- Running anything in AWS from an agent's machine. Ahmad runs the smoke test after the deploy.
- Anything AGENTS §3 rules out: NAT gateways, internet gateways, public subnets, Glue crawlers, EKS, AWS Batch.
- A customer-managed KMS key, which arrives with client data (FS › Security and guardrails), and Cognito (FS › Viewer).
- Proving Distributed Map in `ap-southeast-5`. That needs a state machine, so M4's first deploy proves it (FS › Malaysia first, step 3).

## Requirements

EARS keywords: **shall** (always), **When** (event), **While** (state), **Where** (optional feature), **If … then** (unwanted case).

### R1 Environment and config

- **R1.1** The infra app shall read the account, Region, Availability Zones, VPC CIDR, task sizes, quotas, budget limits and email addresses from `infra/config/<stage>.json`, selected by the CDK context value `stage`. (FS › Malaysia first, step 1; AGENTS §10; aws.md › CDK)
- **R1.2** Where the stage config omits the Region, the infra app shall use `ap-southeast-5`. (FS › Malaysia first, step 1; aws.md › CDK)
- **R1.3** The infra app shall hold no account id, ARN or Region literal outside `infra/config/` and test fixtures. (AGENTS §10, §12)
- **R1.4** If the stage config lacks a required field or holds a value of the wrong form, then synthesis shall fail with a message that names the field. (FS silent; AGENTS §11 rule 6)
- **R1.5** The infra app shall make no context lookup (no `fromLookup`, no Availability Zone lookup), so synthesis needs no AWS credentials. (CLAUDE.md, "No AWS from this machine"; FS › Architecture, Delivery row)
- **R1.6** The infra app shall create no M1 resource outside the configured Region. (FS › Malaysia first: only the viewer's WAF runs in `us-east-1`, and that is M6's)

### R2 Shared account: names, tags, reach

- **R2.1** Every resource name M1 sets shall start with `sumo-sim-<stage>`, or with `sumo_sim` where the service forbids hyphens. (FS › Architecture › Accounts; aws.md › CDK)
- **R2.2** Every taggable resource shall carry the tags `project=sumo-sim`, `stage=<stage>` and `owner=ahmad`. (aws.md › CDK)
- **R2.3** No M1 role shall reach a bucket, cluster, log group or role that belongs to another project in the account. (FS › Architecture › Accounts; FS › Security and guardrails)

### R3 Network

- **R3.1** The network stack shall create one VPC across two Availability Zones, taken from config, with private isolated subnets only. (FS › Architecture, Network row; aws.md › Network)
- **R3.2** The VPC shall have no internet gateway, no NAT gateway, no public subnet, and no route to `0.0.0.0/0` or `::/0`. (FS › Architecture; AGENTS §3, §11 rule 3)
- **R3.3** The network stack shall create an S3 gateway endpoint on every route table, plus interface endpoints with private DNS for `ecr.api`, `ecr.dkr` and `logs`. (FS › Architecture, Network row; aws.md › Network)
- **R3.4** The task security group shall allow no ingress. Its only egress shall be TCP 443 to the endpoint security group and to the S3 prefix list. (aws.md › Network)
- **R3.5** The endpoint security group shall allow ingress only on TCP 443, and only from the task security group. (FS silent: interface endpoints need it; see P2)

### R4 Data

- **R4.1** The data stack shall create one bucket per stage, named `sumo-sim-<account>-<region>`. It shall have versioning on, all four Block Public Access settings on, SSE-S3 encryption, a policy that denies non-TLS requests, and expiry of noncurrent versions after 30 days. (FS › Architecture › Storage layout; FS › Security and guardrails, Encryption; aws.md › Data)
- **R4.2** The bucket shall be kept when its stack is deleted. (FS › Architecture, Data row: runs never change; D3)
- **R4.3** The data stack shall define the Glue database `sumo_sim` and no crawler. (aws.md › Data; FS › Decisions, Catalog)
- **R4.4** The data stack shall create an Athena workgroup with its configuration enforced, a results location inside the bucket, and a per-query scan cutoff taken from config (10 GB in `dev`). (aws.md › Data; FS › Architecture, Data row)
- **R4.5** Where a table schema file from M2 exists, the data stack shall define that Glue table from the file: Parquet, with partition key `study_id`. (aws.md › Data; FS › Decisions, Catalog; OQ-6)

### R5 Compute

- **R5.1** The compute stack shall create one ECS cluster with Container Insights off, and one task log group with 14-day retention. (aws.md › Compute; FS › Architecture, Observability row)
- **R5.2** The capacity stack shall associate the `FARGATE` capacity provider with the cluster. It shall also associate `FARGATE_SPOT` only while the stage config's `fargateSpot` is `true`. (FS › Malaysia first: Spot not confirmed; aws.md › Compute)
- **R5.3** The capacity provider association shall live in a stack of its own. Then a failure to associate `FARGATE_SPOT` cannot roll back the network, data or compute stacks. (FS › Malaysia first, step 3; D4)
- **R5.4** The compute stack shall define the session task definition at the vCPU and memory set in config (1 vCPU and 4 GB in `dev`). (FS › Architecture, Compute row; aws.md › Compute)
- **R5.5** Where the stage config sets a world task size, the compute stack shall define a world task definition at that size. The task definition's name and its `launch=on-demand` tag shall mark it as on-demand only. (FS › Scale › Sizing a world task; aws.md › Compute; OQ-9)
- **R5.6** Where `sim/Dockerfile` exists, the session and world task definitions shall run the simulation image, built by CDK from `sim/` as a Docker asset. (FS › Architecture, Delivery row; aws.md › CDK; D5)
- **R5.7** The compute stack shall define a smoke-test task definition whose image CDK builds from `infra/smoke/`. (FS › Building it with Kiro agents, M1 done-when)
- **R5.8** Every task definition shall use the CPU architecture set in config, `X86_64` in `dev`. (FS silent; OQ-11)

### R6 IAM

- **R6.1** The task role shall have:
  - `s3:GetObject` on `inputs/*`, `studies/*` and `worlds/*`;
  - `s3:PutObject` on `results/*`, `runs/*`, `viewer-data/*` and `worlds/*`;
  - `s3:ListBucket` only for the `inputs/`, `studies/` and `worlds/` prefixes;
  - and nothing else. (FS › Security and guardrails; aws.md › IAM)
- **R6.2** The task execution role shall be able to pull images from this project's CDK asset repository and to write to the project's task log group, and nothing else. (FS silent; least privilege, R2.3)
- **R6.3** The bootstrap stack shall create the GitHub OIDC deploy role. Its trust policy shall require `aud` = `sts.amazonaws.com` and `sub` = `repo:<owner>/<repo>:environment:dev`, with owner and repo taken from config. (FS › Security and guardrails; aws.md › IAM)
- **R6.4** The deploy role shall be able only to assume this project's CDK bootstrap roles (its qualifier) in this account. (FS › Security and guardrails: it cannot touch any other account; OQ-2, OQ-4)
- **R6.5** The infra app shall include the bootstrap stack only when the context value `bootstrap` is `true`, so CI's `cdk deploy --all` never deploys or changes the deploy role. (FS › Architecture, Delivery row; README §7; D2)
- **R6.6** Where the stage config names an existing GitHub OIDC identity provider, the bootstrap stack shall use it instead of creating one. (FS › Architecture › Accounts: shared account; OQ-3)

### R7 Cost guards

- **R7.1** The cost stack shall create a monthly AWS Budgets cost budget, filtered on the tag `project=sumo-sim`. It shall alert the email in config when actual spend crosses the two limits in config (USD 100 and USD 200 in `dev`). (FS › Security and guardrails, Budgets; aws.md › Cost guards)
- **R7.2** The budget shall live in a stack of its own, so that if CloudFormation cannot create it in the Region, no other stack rolls back. (FS silent on Budgets in `ap-southeast-5`; D4; OQ-10)

### R8 Smoke test

- **R8.1** When the smoke task runs, it shall write one JSON object under `runs/study_id=smoke-m1/`. It shall then exit 0 only if that write succeeded and an outbound connection to a public address failed within the configured timeout. (FS › Building it with Kiro agents, M1 done-when; OQ-15)
- **R8.2** When the smoke container runs with `--self-test`, it shall run only the egress check, call no AWS API, and print the result as one JSON line. (AGENTS §7: no AWS calls in tests)
- **R8.3** The repository shall carry `infra/scripts/smoke-task.sh` for Ahmad to run after the deploy. Its header shall say that agents never run it. (CLAUDE.md, "No AWS from this machine")

### R9 Tests

- **R9.1** The CDK assertion tests shall fail if any of these appears:
  - a NAT gateway, internet gateway or public subnet;
  - a route to `0.0.0.0/0` or `::/0`;
  - a bucket that allows public access;
  - a task role that can write outside its prefixes;
  - any ingress on the task security group;
  - any endpoint security group ingress other than 443 from the task security group. (AGENTS §7)
- **R9.2** A test shall synthesize every stack of the `dev` stage, both with and without the `bootstrap` context. (AGENTS §7; `ci.yml`)
- **R9.3** No test shall call AWS or need AWS credentials. (AGENTS §7)

## Decisions (please confirm)

- **D1 Stacks.** Six stacks:
  - `network`, `data` and `compute` from aws.md;
  - `capacity` and `cost`, split out so a failure on an unconfirmed service stays contained (D4);
  - `bootstrap`, deployed only by Ahmad.

  The smoke test is not a stack: its task definition sits in `compute`.

  aws.md lists `network`, `data`, `compute`, `workflow`, `viewer`, the WAF stack and `bootstrap`; `capacity` and `cost` are additions (P3).
- **D2 Bootstrap stack outside CI.** `deploy-dev.yml` deploys `--all`. So the app adds the bootstrap stack only with `-c bootstrap=true`, and Ahmad deploys it from his machine (README §7, step 1). Otherwise every merge would redeploy the role CI itself runs as.
- **D3 Bucket retained.** `RemovalPolicy.RETAIN`, with no auto-delete. Deleting results is a decision for Ahmad, not a side effect of a stack change.
- **D4 Contain unconfirmed services.** Fargate Spot is unconfirmed in `ap-southeast-5` (FS › Malaysia first). So is CloudFormation support for `AWS::Budgets::Budget` there (FS silent). Each sits in a small stack of its own, behind a config switch (`fargateSpot`, `budget.enabled`). If the first deploy fails on either, Ahmad flips the switch and redeploys; nothing else rolls back. The on-demand path never depends on Spot: on-demand tasks need only the `FARGATE` provider.
- **D5 Simulation task definitions wait for `sim/Dockerfile`.** M1 needs only M0, but the session and world task definitions run M2's image. The compute stack defines them only once `sim/Dockerfile` exists, and the tests cover both states with a fixture Dockerfile. The alternative is that M4 owns them (see OQ-7).
- **D6 Roles live with what they scope to.** M1 creates the task role, the task execution role and the deploy role. M4 creates the state machine and Lambda roles next to the resources they are scoped to.
- **D7 Smoke object location.** The task role may write only under `results/`, `runs/`, `viewer-data/` and `worlds/`, and M1 adds no new prefix. So the smoke test writes `runs/study_id=smoke-m1/<task-id>.json`. No Glue partition is ever registered for `smoke-m1`, so Athena never sees it.

## Open questions

- **OQ-1 Account id in a public repo.** AGENTS §10 puts the account id in `infra/config/<stage>.json`, but the repository is public. Should the id be committed, or should the app read it at deploy time from the credentials' account (`CDK_DEFAULT_ACCOUNT`)? The design supports both: `account` may be `null`.
- **OQ-2 CDK bootstrap qualifier.** Other POCs share the account. With the default qualifier they would share the asset bucket, the image repository, and the deploy and execution roles. A project qualifier (for example `sumosim`) gives this project its own. It also changes the README §5 bootstrap commands (P4). Which qualifier?
- **OQ-3 GitHub OIDC provider.** An account holds one provider for `token.actions.githubusercontent.com`. Does testing-pmo already have one? If so, its ARN goes in config.
- **OQ-4 CloudFormation execution policy.** By default the bootstrap's CloudFormation execution role has AdministratorAccess, so every merge deploys with admin rights in a shared account. Should the bootstrap pass a narrower `--cloudformation-execution-policies`?
- **OQ-5 Athena results prefix.** The workgroup needs a results location in the bucket, but FS › Storage layout lists no such prefix and AGENTS §8 forbids writing outside the listed prefixes. Proposed: add `athena-results/` to the layout (P1). How long should results be kept? The spec gives no figure, so the design leaves the expiry in config with no default.
- **OQ-6 Glue tables.** The tables come from M2's schema files, which do not exist until M2's build merges. Two questions:
  - Does M1 add the tables in a follow-up PR once those files exist, or does M4 add them?
  - FS › Storage layout stores run records as JSON (`runs/…/<variant_id>.json`), but aws.md lists `runs` as a Parquet table. Which is it?
- **OQ-7 Owner of the simulation task definitions.** Should M1 own them behind `sim/Dockerfile` (D5), or M4?
- **OQ-8 Second stage.** aws.md names one Glue database, `sumo_sim`, but one bucket per stage. If a second stage ever arrives, should it get its own database (`sumo_sim_<stage>`)?
- **OQ-9 World task size.** The spec says the world task is sized by memory from config, and M4b measures the size. M1 ships `dev` with no world size, so no world task definition exists until M4b sets one. Agreed?
- **OQ-10 Budgets in `ap-southeast-5`.** If CloudFormation cannot create `AWS::Budgets::Budget` there, where should the budget live? `us-east-1` is reserved for the WAF stack (AGENTS §1).
- **OQ-11 CPU architecture.** Should tasks run `X86_64` or `ARM64`? This must match the platform M2 builds the image for.
- **OQ-12 VPC CIDR.** The VPC has no peering, so any private range works, unless the shared account has an IPAM or an address plan. Which CIDR?
- **OQ-13 ECR repository.** The module table lists ECR under M1. CDK Docker assets go to the bootstrap's image repository, which is project-specific under OQ-2. Is a separate project repository still wanted?
- **OQ-14 First value of `fargateSpot`.** Should the first deploy try Spot (`true`, and the smoke test confirms it), or start on-demand only (`false`) and flip the switch later?
- **OQ-15 Smoke test details.**
  - Is `runs/study_id=smoke-m1/` acceptable (D7)?
  - Which public address should the egress check try? The design uses `1.1.1.1:443` with a 5-second timeout, set in the smoke script.
- **OQ-16 Post-merge evidence.** The done-when checks run after the merge. Should their output go into `docs/60-evidence/m1-infra-baseline.md` through a follow-up PR?
- **OQ-17 S3 prefix list id.** The task security group's S3 egress rule needs the Region's S3 managed prefix list id, and CloudFormation cannot return it without a lookup (design §5). Can Ahmad read it once from the console into config?

## Proposed changes to the full spec or rules

- **P1** Add `athena-results/` to FS › Architecture › Storage layout and to AGENTS §8 (OQ-5).
- **P2** AGENTS §7 says a CDK test fails if "a security group allows ingress". Interface endpoints need ingress on 443 from the tasks. Proposed wording: "the task security group allows any ingress, or the endpoint security group allows more than 443 from the task security group".
- **P3** Add the `capacity` and `cost` stacks to the aws.md › CDK stack list (D1).
- **P4** README §5: bootstrap with the project qualifier, with the cost allocation tag activation step after it (design §12). Wording follows the answer to OQ-2.
