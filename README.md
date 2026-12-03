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

### 5. AWS (ap-southeast-5, in the testing-pmo account)
You run these steps from your machine; agents never do.
1. The workload runs in the existing testing-pmo POC account, which other POCs share, so every resource carries the `sumo-sim` name prefix and the project tags. Before M1, check that the account's service control policies allow `ap-southeast-5` and the viewer's WAF stack in `us-east-1`.
2. Request quota increases in `ap-southeast-5` now, because they take time:
   - Service Quotas → AWS Fargate → **Fargate Spot vCPU resource count**, and **Fargate On-Demand vCPU resource count**.
   - Ask for 200 vCPU each. That matches about 200 runs in parallel.
   - Fargate Spot is not yet confirmed in `ap-southeast-5`. If its quota is not listed there, raise On-Demand only; the on-demand fallback runs everything.
3. Bootstrap CDK once in each Region:
   - `npx cdk bootstrap aws://<account-id>/ap-southeast-5` (everything else)
   - `npx cdk bootstrap aws://<account-id>/us-east-1` (the viewer's WAF stack only)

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
1. From your machine, deploy the bootstrap stack that M1 creates (the OIDC deploy role). This is a one-time step.
2. Set repository variables `AWS_DEPLOY_ROLE_ARN` (from the stack output) and `AWS_REGION` = `ap-southeast-5`. They must be repository-level: the deploy job checks them before it enters the environment.
3. Create the environment `dev`:
   - deployment branches: `main` only;
   - optional required reviewer, if you want to approve each deploy.
4. Every later merge to `main` deploys to the testing-pmo account.

### 8. After M2
Add one Kiro Web scheduled task: weekly, check for a new SUMO release, bump the pin on a branch, run the golden test, open a PR only if something changed.

## Review loop per PR
1. Read the Kiro adversarial review comment first. It is advisory and changes nothing.
2. Check `docs/60-evidence/<module>.md` holds real command output for every task.
3. Check every SUMO option change listed in the PR description.
4. Merge, or send fixes back with the fix-loop prompt in `docs/prompts.md`.
