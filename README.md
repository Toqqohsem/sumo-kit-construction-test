# SUMO site-access simulator

Simulates construction deliveries to any site, point to point, with Eclipse SUMO, starting with the Klang Valley. It sweeps delivery plans across seeds and named conditions on AWS, and replays the best and worst plans on a 3D web map. Built module by module by Claude Code through pull requests, with Kiro running data and simulation tasks; you approve every spec and merge every PR.

- Design (stage 20): `docs/20-specs/full-spec.md`
- Rules for every agent: `AGENTS.md`, `.kiro/steering/`
- Prompts: `docs/prompts.md`

This repository starts as module M0 (Foundation). M0 is done when an empty PR goes green.

## Kickoff

### 1. Repository
Done: this private repo, with `CODEOWNERS` set to `@Toqqohsem`. Claude Code reads `CLAUDE.md`, which pulls in `AGENTS.md` and both steering files.

### 2. Approve the design (stage 20 gate)
Merging the PR that commits `docs/20-specs/full-spec.md` is the approval. That file is the [design doc](https://claude.ai/artifact/X2yiPbek5ejpFDWf8ricoQ) exported on 3 Dec 2026 (doc rev 113), with all twelve open questions answered. One item is still open: the golden site in the Klang Valley and its delivery origin. To change the design later, edit the doc, export it as Markdown and commit the export; agents never edit it.

### 3. GitHub settings
- **Branch protection on `main`** (or a ruleset):
  - require a pull request with 1 approval and Code Owner review;
  - require the status check `ci`;
  - block force pushes and deletion.
  - Leave admin bypass on, so you can merge your own spec and rule changes.
- The Kiro review in CI was removed on 6 Dec 2026. The secret `KIRO_API_KEY` and the variables `KIRO_REVIEW_MODEL` and `KIRO_REVIEW_EFFORT` are no longer used; you can delete them.

### 4. Kiro Web
Connect this repository to Kiro Web and turn on the autonomous agent. Issues labelled `kiro` start a worker task: data collection, a simulation run or a scenario run, written by Claude Code from the **Kiro worker task** template. Kiro decides nothing (AGENTS §6).

### 5. AWS: first deploy (testing-pmo account 614817374855)
You run every step here from your own machine, with your own AWS credentials; agents never do. Run the `npx cdk` commands from `infra/` after `npm ci`. M1's build (`docs/50-implementations/m1-infra-baseline.md`) explains each choice.

1. **Service control policies.** The account is shared with other POCs. Check that its SCPs allow the three Regions this project uses: `ap-southeast-5` (everything), `ap-southeast-1` (the budget only: CloudFormation has no `AWS::Budgets::Budget` in `ap-southeast-5`) and `us-east-1` (the viewer's WAF stack, from M6).
2. **S3 prefix list id.** The task security group's S3 rule needs it, and synthesis stops without it. `infra/config/dev.json` holds `pl-8fa045e6`; confirm it once:
   ```
   aws ec2 describe-managed-prefix-lists --region ap-southeast-5 --filters Name=prefix-list-name,Values=com.amazonaws.ap-southeast-5.s3 --query "PrefixLists[0].PrefixListId" --output text
   ```
   If it prints another id, put that id in `network.s3PrefixListId` through a small PR.
3. **Fargate quotas** in `ap-southeast-5` (they take time): Service Quotas → AWS Fargate → **Fargate On-Demand vCPU resource count** and **Fargate Spot vCPU resource count**, 200 each (about 200 runs in parallel). If the Spot quota is not listed, raise On-Demand only; the on-demand path runs everything. Put the granted figures in `quotas` in `infra/config/dev.json`.
4. **Cost allocation tag.** In the payer account's Billing console → Cost allocation tags, activate `project`. Until then the budget (filtered on `project=sumo-sim`) sees no spend.
5. **Bootstrap CDK** with this project's qualifier and its own toolkit stack, so nothing touches another POC's `CDKToolkit` stack. Run from `infra/`, `cdk bootstrap` runs the app first, so it needs the stage too:
   ```
   npx cdk bootstrap -c stage=dev aws://614817374855/ap-southeast-5 aws://614817374855/ap-southeast-1 aws://614817374855/us-east-1 --qualifier sumosim --toolkit-stack-name CDKToolkit-sumosim
   ```
6. **Deploy the bootstrap stack** (the GitHub OIDC deploy role). CI never deploys it. The CDK CLI selects a stack by its construct id, `Bootstrap`; its CloudFormation name is `sumo-sim-dev-bootstrap` (`npx cdk ls -c stage=dev -c bootstrap=true` lists both):
   ```
   npx cdk deploy -c stage=dev -c bootstrap=true --toolkit-stack-name CDKToolkit-sumosim Bootstrap
   ```
   If it fails because the account already has the provider for `token.actions.githubusercontent.com`, set `"oidcProvider": "import"` under `github` in `infra/config/dev.json` and deploy again (commit that change through a PR).
   The role trusts GitHub's immutable subject, `repo:<owner>@<ownerId>/<repo>@<repoId>:environment:dev`, with the ids from `github` in `infra/config/dev.json`. `gh api repos/<owner>/<repo>/actions/oidc/customization/sub` shows the prefix GitHub sends; if it differs (a renamed owner or repository changes the names, not the ids), correct `owner`, `repo` or the ids under `github` through a PR and run this step again. The same command updates the stack.
   Note the `DeployRoleArn` output.
7. **GitHub settings.**
   - Create the environment `dev`: deployment branches `main` only; add yourself as a required reviewer if you want to approve each deploy.
   - Set the **repository** variables (not environment variables: the deploy job reads them before it enters the environment) `AWS_DEPLOY_ROLE_ARN` = the `DeployRoleArn` output, and `AWS_REGION` = `ap-southeast-5`.
8. **First deploy.** Actions → `deploy-dev` → Run workflow (or merge the next PR). It deploys `sumo-sim-dev-network`, `-data`, `-compute`, `-capacity` and `-workflow` (M4's study runner) in `ap-southeast-5`, and `sumo-sim-dev-cost` in `ap-southeast-1`. **Done-when, part 1:** the run is green and the six stacks exist.
9. **Smoke task on Fargate** (no internet route, writes to S3):
   ```
   AWS_REGION=ap-southeast-5 infra/scripts/smoke-task.sh dev FARGATE
   ```
   **Done-when, part 2:** exit 0, `"egress_blocked": true` in the task log, and one object under `runs/study_id=smoke-m1/`.
10. **One Fargate Spot test task.** `fargateSpot` is `false` for the first deploy (the committed `dev.json` has had it on since this step, so set it to `false` before building a stage from scratch), and a Spot task can run only once `FARGATE_SPOT` is associated with the cluster. So: set `"fargateSpot": true` in `infra/config/dev.json` through a small PR, let `deploy-dev` deploy it, then run
    ```
    AWS_REGION=ap-southeast-5 infra/scripts/smoke-task.sh dev FARGATE_SPOT
    ```
    Exit 0 confirms Fargate Spot in `ap-southeast-5`.

    The switch changes two stacks: the capacity stack associates `FARGATE_SPOT`, and the workflow stack's study runner tries Spot first. A run that Spot interrupts tries Spot again, at most twice; after that, or after any other Spot failure, it runs on-demand. A Spot task that is accepted but never gets capacity can hold its run for up to 2 hours first (`workflow.childTimeoutSeconds`).

    **If the script ends with exit 255 after about 10 minutes,** the task has not stopped, probably because it is waiting for capacity. The script leaves it there. Look at it, then stop it, with the ARN from the script's `task=` line:
    ```
    aws ecs describe-tasks --region ap-southeast-5 --cluster sumo-sim-dev-cluster --tasks <task ARN>
    aws ecs stop-task --region ap-southeast-5 --cluster sumo-sim-dev-cluster --task <task ARN>
    ```
    **If Spot is not available** (`sumo-sim-dev-capacity` fails to deploy, or the task gets no capacity), set `fargateSpot` back to `false` through a PR, soon: while the capacity stack fails, `deploy-dev` stops there and does not update the workflow stack. Stop any Spot task first, because ECS does not remove a capacity provider that a task is using.
11. **Evidence.** Paste the output of steps 8–10 into `docs/60-evidence/m1-infra-baseline.md` through a follow-up PR.

### 6. First wave: specs for M1, M2 and M3 in parallel
These three need only M0. For each one, Claude Code writes the spec with the spec prompt in `docs/prompts.md`; you review and merge the spec PR. Then Claude Code builds the module from its `tasks.md`.

| Wave | Modules | Needs |
| --- | --- | --- |
| 1 | M1 Infra baseline, M2 Simulation container, M3 Network build | M0 |
| 2 | M4 Study runner, M5a Population generator, M6 Viewer | M1 + M2 (M4); M2's output schema (M5a, M6) |
| 3 | M4b World layer, M5b Personas and deliveries, M7 Render pipeline | M3 + M4 + M5a (M4b); M2's output schema + M5a (M5b); M4 + M6 (M7) |
| Gate | Phase 1 review; then M8 | M3, M4b, M5a, M5b, M7 |

The waves follow the dependencies in `.kiro/specs/README.md`. M3 ends with your `netedit` review of the golden site's gate area, which waits until the site is named. You review a site's gate area only before its results go to a user.

### 7. Turn on deploys (after M1's build PR merges)
Follow §5, steps 5 to 9: bootstrap, the bootstrap stack, the `dev` environment and the two repository variables, then the first deploy. After that, every merge to `main` deploys to the testing-pmo account.

### 8. After M2
Add one Kiro Web scheduled task: weekly, check for a new SUMO release and, if there is one, report it on an issue. Kiro changes nothing: AGENTS §3 pins SUMO 1.28.0 exactly, and Claude Code makes any version change through a PR.

## Review loop per PR
1. Read the PR description first: it says what Claude's reviewers checked before the PR, and what they found. On a Kiro worker task PR, Claude Code's review is a PR comment, and the evidence is `docs/60-evidence/kiro-<issue-number>.md`.
2. Check `docs/60-evidence/<module>.md` holds real command output for every task.
3. Check every SUMO option change listed in the PR description.
4. Merge, or comment the fixes you want on the PR; Claude Code makes them.
