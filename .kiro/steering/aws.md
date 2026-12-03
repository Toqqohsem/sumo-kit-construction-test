---
inclusion: fileMatch
fileMatchPattern: ["infra/**", "workflows/**", ".github/workflows/**"]
---

# AWS conventions

## CDK
- CDK v2, TypeScript. One stack per concern: `network`, `data`, `compute`, `workflow`, `viewer`, the viewer's WAF stack (see Viewer), plus `bootstrap` (OIDC deploy role, deployed once by Ahmad from his machine).
- Account, Region, quotas, concurrency, budget and the viewer IP allowlist come from `infra/config/<stage>.json`.
- Region from config, default `ap-southeast-5`. Only the viewer's WAF stack is pinned to `us-east-1`.
- The account is the testing-pmo POC account, shared with other POCs. Every resource name starts with the `sumo-sim` prefix, and everything carries the tags `project=sumo-sim`, `stage=<stage>`, `owner=ahmad`.
- The simulation image is a CDK Docker asset built from `sim/`. Each run reads its image digest from ECS task metadata and writes it into the run record.

## Network
- One VPC, two AZs, private isolated subnets only. No internet gateway, no NAT gateway.
- Endpoints: S3 gateway (on every route table); interface endpoints for `ecr.api`, `ecr.dkr`, `logs`.
- Task security group: no ingress; egress 443 to the endpoint security group and the S3 prefix list only.

## Compute
- ECS cluster with capacity providers `FARGATE_SPOT` and `FARGATE`. Session task definition default 1 vCPU, 4 GB (from config).
- Fargate Spot is not confirmed in `ap-southeast-5`; the first deploy tests it. The on-demand fallback must be able to run everything if Spot is missing.
- World task definition: on-demand `FARGATE` only, never Spot, sized by memory from config. SUMO uses one core, so take the smallest Fargate size whose memory fits.
- Log group retention 14 days. Container Insights off.

## Workflows
- Step Functions Standard. Definitions live in `workflows/*.asl.json` with `DefinitionSubstitutions`; no inline definitions in TypeScript.
- Child workflows of the Distributed Map are `STANDARD` (ECS `.sync` needs it). Child: `ecs:runTask.sync` on `FARGATE_SPOT` with two retries, full jitter, 2-hour timeout; then one attempt on `FARGATE`.
- Partition registration is a direct SDK integration (`aws-sdk:glue:batchCreatePartition`), not a Lambda.
- Logging level `ERROR` to a `/aws/vendedlogs/states/` log group with retention.
- Distributed Map is likely but not confirmed in `ap-southeast-5`; the first test run in the account confirms it.
- An EventBridge rule on execution status FAILED, TIMED_OUT, ABORTED sends to an SNS topic with Ahmad's email (from config). The account is shared, so the rule matches only this project's state machines.

## Data
- One bucket per stage, `sumo-sim-<account>-<region>`: versioning on, Block Public Access on, SSE-S3, `enforceSSL`, noncurrent versions expire after 30 days.
- Glue database `sumo_sim`; tables (`runs`, `tripinfo`, `edgedata`, `gate_queue`, `stats`) as Parquet, partition key `study_id`, defined in CDK.
- Athena workgroup with `EnforceWorkGroupConfiguration: true`, a results location in the bucket, and a 10 GB per-query scan cutoff.

## IAM
- Task role: read `inputs/*`, `studies/*`, `worlds/*`; write `results/*`, `runs/*`, `viewer-data/*`, `worlds/*`. Only this project's bucket; nothing else.
- State machine role: run this project's task definitions (session and world) on its one cluster, `iam:PassRole` for their roles only, invoke the two Lambdas, Athena on its workgroup, Glue partitions on its tables.
- Deploy role (OIDC): trust policy `sub` = `repo:<owner>/<repo>:environment:dev`. A job that names an environment gets that subject, not the branch ref, so a `ref:refs/heads/main` condition would never match. The `dev` environment's deployment branch rule allows `main` only; that is what keeps other branches out.

## Viewer
- CloudFront with Origin Access Control to the bucket's `viewer/`, `viewer-data/` and `map/` prefixes; WAF IP set from config.
- WAF for CloudFront must be created in `us-east-1`, so the viewer's WAF lives in its own small stack pinned there. It holds no project data. Everything else stays in `ap-southeast-5`.

## Cost guards
- AWS Budgets: alerts at USD 100 and USD 200 a month (from config) to Ahmad's email, filtered on the project tag (`project=sumo-sim`), because the account is shared.
- `MaxConcurrency` of every Map is derived from the Fargate vCPU quota in config, never a literal.
