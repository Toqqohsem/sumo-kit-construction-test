# SUMO site-access simulator

Simulates traffic around one construction site in Kuala Lumpur with Eclipse SUMO, sweeps delivery plans across seeds on AWS, and replays the best and worst plans on a 3D web map. Built module by module by Kiro agents through pull requests; you approve every spec and merge every PR.

- Design (stage 20): `docs/20-specs/full-spec.md`
- Rules for every agent: `AGENTS.md`, `.kiro/steering/`
- Prompts: `docs/prompts.md`

This repository starts as module M0 (Foundation). M0 is done when an empty PR goes green.

## Kickoff

### 1. Repository
Done: this private repo, with `CODEOWNERS` set to `@Toqqohsem`. Claude Code reads `CLAUDE.md`, which pulls in `AGENTS.md` and both steering files.

### 2. Approve the design (stage 20 gate)
1. Answer the five open questions at the end of the [design doc](https://claude.ai/artifact/X2yiPbek5ejpFDWf8ricoQ).
2. If you pick Terraform over CDK (question 4), change `AGENTS.md` section 3 and `.kiro/steering/aws.md` first.
3. Export the doc as Markdown and replace `docs/20-specs/full-spec.md` (today it holds the unanswered draft). Committing the replacement is the approval; agents never edit it.

### 3. GitHub settings
- **Branch protection on `main`** (or a ruleset):
  - require a pull request with 1 approval and Code Owner review;
  - require the status check `ci`;
  - block force pushes and deletion.
  - Leave admin bypass on, so you can merge your own spec and rule changes.
- **Secret** `KIRO_API_KEY`: generate it in your Kiro account settings (API keys). Headless mode needs a Pro, Pro+ or Power plan.
- **Repository variable** `KIRO_REVIEW_MODEL`: a model id different from the one autonomous mode uses, so the reviewer is a second opinion. Leave it empty to use Kiro's default.

### 4. Kiro Web
Connect this repository to Kiro Web and turn on the autonomous agent. Issues labelled `kiro` start a task.

### 5. AWS (us-east-1, while nothing is confidential)
1. Create the member account `sumo-dev` in your organisation (open question 5 decides which one).
2. Request quota increases now, because they take time:
   - Service Quotas → AWS Fargate → **Fargate Spot vCPU resource count**, and **Fargate On-Demand vCPU resource count**.
   - Ask for 200 vCPU each. That matches about 200 runs in parallel.
3. From your machine, run `npx cdk bootstrap aws://<account-id>/us-east-1` once.

### 6. First wave: specs for M1, M2 and M3 in parallel
These three need only M0. For each one, run the spec prompt in `docs/prompts.md` in Kiro Web spec mode, then review and merge the spec PR. Then open a build issue from the **Kiro module build** template and add the `kiro` label.

| Wave | Modules | Needs |
| --- | --- | --- |
| 1 | M1 Infra baseline, M2 Simulation container, M3 Network build | M0 |
| 2 | M4 Study runner, M5 Personas and deliveries, M6 Viewer | M1 + M2 (M4); M2 (M5, M6) |
| 3 | M7 Render pipeline | M4, M6 |
| Gate | Phase 1 review; then M8 | M3, M5, M7 |

M3 ends with your `netedit` review of the network. Most of your review time goes there.

### 7. Turn on deploys (after M1's build PR merges)
1. From your machine, deploy the bootstrap stack that M1 creates (the OIDC deploy role). This is a one-time step.
2. Set repository variables `AWS_DEPLOY_ROLE_ARN` (from the stack output) and `AWS_REGION` = `us-east-1`. They must be repository-level: the deploy job checks them before it enters the environment.
3. Create the environment `dev`:
   - deployment branches: `main` only;
   - optional required reviewer, if you want to approve each deploy.
4. Every later merge to `main` deploys to `sumo-dev`.

### 8. After M2
Add one Kiro Web scheduled task: weekly, check for a new SUMO release, bump the pin on a branch, run the golden test, open a PR only if something changed.

## Review loop per PR
1. Read the Kiro adversarial review comment first. It is advisory and changes nothing.
2. Check `docs/60-evidence/<module>.md` holds real command output for every task.
3. Check every SUMO option change listed in the PR description.
4. Merge, or send fixes back with the fix-loop prompt in `docs/prompts.md`.
