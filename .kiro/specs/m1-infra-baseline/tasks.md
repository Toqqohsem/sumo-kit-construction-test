# M1 Infra baseline: tasks

Stage 40 (plan, part 2). Execute in order; run each task's verification before starting the next. No task calls AWS. On Ahmad's laptop, verify with `npm test` only (design §16). **Flagged** tasks are ones the spec author is not confident about: stop and ask (Needs attention) if reality differs.

Before task 1, read the merged spec PR's review comments. Any open question Ahmad answered there changes `dev.json` in task 2.

---

### 1. Scaffold the CDK app
- **Action:** Create `infra/` with exact-pinned `aws-cdk-lib`, `constructs`, `aws-cdk` (CLI), `typescript`, `ts-node`, `jest`, `ts-jest`, `@types/jest`, `@types/node` (latest releases on the build date; record the versions in `docs/50`). Add `tsconfig.json`, `jest.config.js`, a `cdk.json` with only the `app` entry, `"build": "tsc --noEmit"` and `"test": "jest"` scripts, and add `infra/cdk.out/` and `infra/node_modules/` to `.gitignore`. Node 24.
- **Files:** `infra/package.json`, `infra/package-lock.json`, `infra/tsconfig.json`, `infra/jest.config.js`, `infra/cdk.json`, `.gitignore`
- **Depends on:** none
- **Verify:** `npm --prefix infra ci && npm --prefix infra run build`
- **Requirements:** R1.5

### 2. Stage config and validation (irreversible values; flagged)
- **Action:** `lib/config.ts` (type, loader, `validate()` with named-field errors) and `config/dev.json` exactly as design §3, using Ahmad's answers to OQ-1, OQ-2, OQ-3, OQ-12, OQ-14 and OQ-17 where he gave them. `vpcCidr`, the bucket name pattern and `cdkQualifier` are hard to change after the first deploy, which is why they come first. Add `test/fixtures/config.json` with the fake account `111111111111`.
- **Files:** `infra/lib/config.ts`, `infra/config/dev.json`, `infra/test/config.test.ts`, `infra/test/fixtures/config.json`
- **Depends on:** 1
- **Verify:** `npm --prefix infra test -- config.test.ts`
- **Requirements:** R1.1–R1.4, R1.6
- **Flag:** if an answer contradicts design §3 (for example a qualifier longer than 10 characters), stop and ask.

### 3. Names and tags
- **Action:** `lib/naming.ts` with `resourceName`, the Glue name, and `applyTags` (design §4).
- **Files:** `infra/lib/naming.ts`, `infra/test/naming.test.ts`
- **Depends on:** 2
- **Verify:** `npm --prefix infra test -- naming.test.ts`
- **Requirements:** R2.1, R2.2

### 4. Network stack (flagged)
- **Action:** VPC, isolated subnets, S3 gateway endpoint on every route table, three interface endpoints, task and endpoint security groups, outputs (design §5). Use `network.s3PrefixListId` from config. While it is `null`, omit the S3 egress rule and print the warning.
- **Files:** `infra/lib/network-stack.ts`, `infra/test/network.test.ts`
- **Depends on:** 3
- **Verify:** `npm --prefix infra test -- network.test.ts`
- **Requirements:** R3.1–R3.5, R1.5
- **Flag:** CDK may add resources not shown in design §5. `restrictDefaultSecurityGroup` adds a custom-resource Lambda; a gateway endpoint may add route-table associations. If anything adds a route to `0.0.0.0/0`, or needs an AZ or prefix-list lookup, stop and ask.

### 5. Data stack: bucket, Glue database, Athena workgroup
- **Action:** As design §6, without tables.
- **Files:** `infra/lib/data-stack.ts`, `infra/test/data.test.ts`
- **Depends on:** 3
- **Verify:** `npm --prefix infra test -- data.test.ts`
- **Requirements:** R4.1–R4.4, R2.1

### 6. Glue table construct
- **Action:** `GlueTable` reads `scenarios/schema/tables/*.json` (contract and type map in design §6). Add one fixture schema. The data stack builds a table per file found; `dev` has none until M2's build merges.
- **Files:** `infra/lib/constructs/glue-table.ts`, `infra/lib/data-stack.ts`, `infra/test/glue-table.test.ts`, `infra/test/fixtures/schema/tables/example.json`
- **Depends on:** 5
- **Verify:** `npm --prefix infra test -- glue-table.test.ts`
- **Requirements:** R4.5

### 7. Smoke container
- **Action:** `infra/smoke/` per design §11: `python:3.12-slim` pinned by digest, non-root user, `boto3` pinned with hashes (`pip install --require-hashes`), `smoke.py` with `--self-test`.
- **Files:** `infra/smoke/Dockerfile`, `infra/smoke/requirements.txt`, `infra/smoke/smoke.py`
- **Depends on:** 1
- **Verify:** `docker build -t sumo-sim-smoke infra/smoke && docker run --rm --network none sumo-sim-smoke --self-test` (prints one JSON line with `"egress_blocked": true` and exits 0)
- **Requirements:** R8.1, R8.2

### 8. Compute stack
- **Action:** Cluster, task log group, task role and execution role (statements exactly as design §7), the smoke task definition, and `SimTaskDefinition` for session and world. Session and world are created only when `sim/Dockerfile` exists (D5); world only when `tasks.world` is set. The tests point the construct at `test/fixtures/sim/`.
- **Files:** `infra/lib/compute-stack.ts`, `infra/lib/constructs/sim-task-definition.ts`, `infra/test/compute.test.ts`, `infra/test/fixtures/sim/Dockerfile`
- **Depends on:** 4, 5, 7
- **Verify:** `npm --prefix infra test -- compute.test.ts`
- **Requirements:** R5.1, R5.4–R5.8, R6.1, R6.2, R2.3

### 9. Capacity stack (flagged)
- **Action:** The association, with `FARGATE` always and `FARGATE_SPOT` when `fargateSpot` is `true`, and an empty default strategy (design §8).
- **Files:** `infra/lib/capacity-stack.ts`, `infra/test/capacity.test.ts`
- **Depends on:** 8
- **Verify:** `npm --prefix infra test -- capacity.test.ts`
- **Requirements:** R5.2, R5.3
- **Flag:** how CloudFormation behaves when `FARGATE_SPOT` is unavailable in `ap-southeast-5` is unknown. This task only isolates the risk; the post-merge smoke test (design §12, step 7) settles it.

### 10. Cost stack (flagged)
- **Action:** The budget per design §9, created only when enabled and an email is set.
- **Files:** `infra/lib/cost-stack.ts`, `infra/test/cost.test.ts`
- **Depends on:** 3
- **Verify:** `npm --prefix infra test -- cost.test.ts`
- **Requirements:** R7.1, R7.2
- **Flag:** two things are unconfirmed: whether CloudFormation offers `AWS::Budgets::Budget` in `ap-southeast-5` (OQ-10), and which tag-filter property the pinned `aws-cdk-lib` supports. Record which property was used in `docs/50`.

### 11. Bootstrap stack (flagged)
- **Action:** The OIDC provider (created, or referenced from config) and the deploy role per design §10, added to the app only with `-c bootstrap=true`.
- **Files:** `infra/lib/bootstrap-stack.ts`, `infra/test/bootstrap.test.ts`
- **Depends on:** 3
- **Verify:** `npm --prefix infra test -- bootstrap.test.ts`
- **Requirements:** R6.3–R6.6
- **Flag:** if `CfnOIDCProvider` in the pinned CDK version requires a thumbprint list, stop and ask rather than hard-coding one.

### 12. App wiring
- **Action:** `bin/sumo-sim.ts`: require `-c stage`, load and validate the config, build the stacks with their props and dependencies (design §1), apply tags, and add `bootstrap` only with `-c bootstrap=true`. `app.test.ts` covers every check in design §15.
- **Files:** `infra/bin/sumo-sim.ts`, `infra/test/app.test.ts`
- **Depends on:** 6, 8, 9, 10, 11
- **Verify:** `npm --prefix infra test -- app.test.ts`
- **Requirements:** R1.1, R1.3, R1.5, R1.6, R2.2, R6.5, R9.2

### 13. Guardrail checks
- **Action:** `lib/guardrails.ts` holds pure functions over a template, one per R9.1 item plus "no Glue crawler". `guardrails.test.ts` proves each one catches a template broken on purpose. The stack tests call the same functions.
- **Files:** `infra/lib/guardrails.ts`, `infra/test/guardrails.test.ts`, and the stack tests that use it
- **Depends on:** 12
- **Verify:** `npm --prefix infra test -- guardrails.test.ts`
- **Requirements:** R9.1, R9.3

### 14. Smoke-task script for Ahmad (flagged: never run it)
- **Action:** `infra/scripts/smoke-task.sh` per design §11. The header says agents never run it, because it calls AWS. Use `set -euo pipefail`, take the Region from `AWS_REGION`, and use no hard-coded account or ARN.
- **Files:** `infra/scripts/smoke-task.sh`
- **Depends on:** 8
- **Verify:** `bash -n infra/scripts/smoke-task.sh` (syntax check only)
- **Requirements:** R8.3

### 15. CI-equivalent run, completion report, evidence, build PR
- **Action:** Run the whole suite from a clean install. Write:
  - `docs/50-implementations/m1-infra-baseline.md`: pinned versions, deviations, the tag-filter property used, and design §12 copied as the post-merge checklist;
  - `docs/60-evidence/m1-infra-baseline.md`: the real output of every task's verification.

  Open the build PR. Its description lists:
  - the proposed AGENTS §9 additions (design §14);
  - P1–P4;
  - that the done-when checks run after the merge (design §12).
- **Files:** `docs/50-implementations/m1-infra-baseline.md`, `docs/60-evidence/m1-infra-baseline.md`
- **Depends on:** 1–14
- **Verify:** `npm --prefix infra ci && npm --prefix infra test`
- **Requirements:** all; AGENTS §12
