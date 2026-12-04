# SUMO site-access simulator

Simulates construction deliveries to any site, point to point, with Eclipse SUMO, starting with the Klang Valley. It sweeps delivery plans across seeds and named conditions on AWS, and replays the best and worst plans on a 3D web map. Built module by module by Kiro agents through pull requests; you approve every spec and merge every PR.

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
- **Secret** `KIRO_API_KEY`: generate it in your Kiro account settings (API keys). Headless mode needs a Pro, Pro+ or Power plan.
- **Repository variable** `KIRO_REVIEW_MODEL`: a model id different from the one autonomous mode uses, so the reviewer is a second opinion. Leave it empty to use Kiro's default. For Claude Opus 5.5, use the id Kiro CLI shows for it; Kiro's docs list the model by display name only.
- **Repository variable** `KIRO_REVIEW_EFFORT` (optional): the reviewer's reasoning effort, one of `low`, `medium`, `high`, `xhigh`, `max`. Empty means `max`. Higher effort uses more Kiro credits.

### 4. Kiro Web
Connect this repository to Kiro Web and turn on the autonomous agent. Issues labelled `kiro` start a task.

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
5. **Bootstrap CDK** with this project's qualifier and its own toolkit stack, so nothing touches another POC's `CDKToolkit` stack:
   ```
   npx cdk bootstrap aws://614817374855/ap-southeast-5 aws://614817374855/ap-southeast-1 aws://614817374855/us-east-1 --qualifier sumosim --toolkit-stack-name CDKToolkit-sumosim
   ```
6. **Deploy the bootstrap stack** (the GitHub OIDC deploy role). CI never deploys it:
   ```
   npx cdk deploy -c stage=dev -c bootstrap=true --toolkit-stack-name CDKToolkit-sumosim sumo-sim-dev-bootstrap
   ```
   If it fails because the account already has the provider for `token.actions.githubusercontent.com`, set `"oidcProvider": "import"` under `github` in `infra/config/dev.json` and deploy again (commit that change through a PR).
   Note the `DeployRoleArn` output.
7. **GitHub settings.**
   - Create the environment `dev`: deployment branches `main` only; add yourself as a required reviewer if you want to approve each deploy.
   - Set the **repository** variables (not environment variables: the deploy job reads them before it enters the environment) `AWS_DEPLOY_ROLE_ARN` = the `DeployRoleArn` output, and `AWS_REGION` = `ap-southeast-5`.
8. **First deploy.** Actions → `deploy-dev` → Run workflow (or merge the next PR). It deploys `sumo-sim-dev-network`, `-data`, `-compute` and `-capacity` in `ap-southeast-5`, and `sumo-sim-dev-cost` in `ap-southeast-1`. **Done-when, part 1:** the run is green and the five stacks exist.
9. **Smoke task on Fargate** (no internet route, writes to S3):
   ```
   AWS_REGION=ap-southeast-5 infra/scripts/smoke-task.sh dev FARGATE
   ```
   **Done-when, part 2:** exit 0, `"egress_blocked": true` in the task log, and one object under `runs/study_id=smoke-m1/`.
10. **One Fargate Spot test task.** `fargateSpot` is `false` for the first deploy, and a Spot task can run only once `FARGATE_SPOT` is associated with the cluster. So: set `"fargateSpot": true` in `infra/config/dev.json` through a small PR, let `deploy-dev` deploy it, then run
    ```
    AWS_REGION=ap-southeast-5 infra/scripts/smoke-task.sh dev FARGATE_SPOT
    ```
    Exit 0 confirms Fargate Spot in `ap-southeast-5`. If `sumo-sim-dev-capacity` fails to deploy, or the task fails for lack of Spot capacity, set `fargateSpot` back to `false`: only the capacity stack is affected.
11. **Evidence.** Paste the output of steps 8–10 into `docs/60-evidence/m1-infra-baseline.md` through a follow-up PR.

### 6. First wave: specs for M1, M2 and M3 in parallel
These three need only M0. For each one, run the spec prompt in `docs/prompts.md` in Kiro Web spec mode, then review and merge the spec PR. Then open a build issue from the **Kiro module build** template and add the `kiro` label.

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
Add one Kiro Web scheduled task: weekly, check for a new SUMO release, bump the pin on a branch, run the golden test, open a PR only if something changed.

## Review loop per PR
1. Read the Kiro adversarial review comment first. It is advisory and changes nothing.
2. Check `docs/60-evidence/<module>.md` holds real command output for every task.
3. Check every SUMO option change listed in the PR description.
4. Merge, or send fixes back with the fix-loop prompt in `docs/prompts.md`.
