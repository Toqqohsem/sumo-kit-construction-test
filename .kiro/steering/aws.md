---
inclusion: fileMatch
fileMatchPattern: ["infra/**", "workflows/**", ".github/workflows/**"]
---

# AWS conventions

## CDK
- CDK v2, TypeScript. One stack per concern: `network`, `data`, `compute`, `workflow`, `viewer`, plus `bootstrap` (OIDC deploy role, deployed once by Ahmad from his machine).
- Account, Region, quotas, concurrency, budget and the viewer IP allowlist come from `infra/config/<stage>.json`.
- Tags on everything: `project=sumo-sim`, `stage=<stage>`, `owner=ahmad`.
- The simulation image is a CDK Docker asset built from `sim/`. Each run reads its image digest from ECS task metadata and writes it into the run record.

## Network
- One VPC, two AZs, private isolated subnets only. No internet gateway, no NAT gateway.
- Endpoints: S3 gateway (on every route table); interface endpoints for `ecr.api`, `ecr.dkr`, `logs`.
- Task security group: no ingress; egress 443 to the endpoint security group and the S3 prefix list only.

## Compute
- ECS cluster with capacity providers `FARGATE_SPOT` and `FARGATE`. Task definition default 1 vCPU, 4 GB (from config).
- Log group retention 14 days. Container Insights off.

## Workflows
- Step Functions Standard. Definitions live in `workflows/*.asl.json` with `DefinitionSubstitutions`; no inline definitions in TypeScript.
- Child workflows of the Distributed Map are `STANDARD` (ECS `.sync` needs it). Child: `ecs:runTask.sync` on `FARGATE_SPOT` with two retries, full jitter, 2-hour timeout; then one attempt on `FARGATE`.
- Partition registration is a direct SDK integration (`aws-sdk:glue:batchCreatePartition`), not a Lambda.
- Logging level `ERROR` to a `/aws/vendedlogs/states/` log group with retention.
- An account-level EventBridge rule on execution status FAILED, TIMED_OUT, ABORTED sends to an SNS topic with Ahmad's email (from config).

## Data
- One bucket per stage: versioning on, Block Public Access on, SSE-S3, `enforceSSL`, noncurrent versions expire after 30 days.
- Glue database `sumo_sim`; tables (`runs`, `tripinfo`, `edgedata`, `gate_queue`, `stats`) as Parquet, partition key `study_id`, defined in CDK.
- Athena workgroup with `EnforceWorkGroupConfiguration: true`, a results location in the bucket, and a 10 GB per-query scan cutoff.

## IAM
- Task role: read `inputs/*`, `studies/*`; write `results/*`, `runs/*`, `viewer-data/*`. Nothing else.
- State machine role: run the one task definition on the one cluster, `iam:PassRole` for its two roles only, invoke the two Lambdas, Athena on its workgroup, Glue partitions on its tables.
- Deploy role (OIDC): trust policy `sub` = `repo:<owner>/<repo>:environment:dev`. A job that names an environment gets that subject, not the branch ref, so a `ref:refs/heads/main` condition would never match. The `dev` environment's deployment branch rule allows `main` only; that is what keeps other branches out.

## Viewer
- CloudFront with Origin Access Control to the bucket's `viewer/`, `viewer-data/` and `map/` prefixes; WAF IP set from config.
- WAF for CloudFront must be created in `us-east-1`. Keep the viewer's WAF in its own stack so the rest can move to `ap-southeast-5`.

## Cost guards
- AWS Budgets: alerts at USD 100 and USD 200 a month (from config) to Ahmad's email.
- `MaxConcurrency` of every Map is derived from the Fargate vCPU quota in config, never a literal.
