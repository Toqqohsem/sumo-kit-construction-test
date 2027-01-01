# aiops-fixes-20261231: evidence (stage 60)

`ops/aiops/evidence.sh` ran every command below and wrote its entry. Do not edit an entry: `jobs.sh commit` compares each one with its record.

- **Exit code:** the command's own. A pipeline's is that of the last part that failed.
- **Code:** a fingerprint of every file outside `docs/` and `kiro-runs/`, with uncommitted changes. Two entries with the same one ran on the same code.
- **Image:** the ID that a `simkit` tag in the command had after the run, since the fingerprint does not cover images. `built` means that the command built it.
- **Output:** whole up to 20 lines, else the last 20 (60 after a failure). Colour codes and blanks at line ends are left out, and a line over 400 characters is cut. The SHA-256 is of the full log, kept on the host that ran it.

<!-- evidence E1 -->
**E1: exit 0** · 2026-12-31 22:08:21 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 1 line · SHA-256 `a6dbba93cd84bd1fdf09714091b13f1f0ea4447ca01c64fb3c9d5b128131bda8`

```
$ git rev-parse HEAD
0ebc045fd7a928d547a96c9f90d7bfc469b84a2b
```
<!-- /evidence E1 -->

<!-- evidence E2 -->
**E2: exit 0** · 2026-12-31 22:08:25 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 1 line · SHA-256 `68254e2c45562f9c0f51ed932adb5e06d3eb16b2b2cb0c584840f695d6d24127`

```
$ git status --short --untracked-files=all
?? docs/60-evidence/aiops-fixes-20261231.md
```
<!-- /evidence E2 -->

<!-- evidence E3 -->
**E3: exit 0** · 2026-12-31 22:08:30 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 11 lines · SHA-256 `e3e92b77f1c768f3c4cb195297f0b589537fea08f373094748479b0788998b79`

```
$ git diff --name-only origin/main...HEAD -- .kiro docs
.kiro/specs/m3-network-build/design.md
.kiro/specs/m4b-world-layer/design.md
.kiro/specs/m4b-world-layer/requirements.md
.kiro/specs/m4b-world-layer/tasks.md
.kiro/specs/m5a-population/design.md
.kiro/specs/m5a-population/requirements.md
.kiro/specs/m5a-population/tasks.md
docs/50-implementations/m4-study-runner.md
docs/60-evidence/aiops-102.md
docs/60-evidence/aiops-107.md
docs/60-evidence/aiops-136.md
```
<!-- /evidence E3 -->

<!-- evidence E4 -->
**E4: exit 0** · 2026-12-31 22:08:34 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 14 lines · SHA-256 `41290431f11a4d35a778cb347bf926c995551e5c9adce8b904cbd135693f94b4`

```
$ git diff --name-only origin/main...HEAD -- sim lambdas workflows infra cli viewer scenarios
lambdas/summary/sumo_summary/kpi.py
lambdas/summary/tests/conftest.py
lambdas/summary/tests/test_kpi.py
lambdas/summary/tests/test_kpi_sql.py
sim/simkit/net/checks/graph.py
sim/simkit/pop/config.py
sim/simkit/pop/polygons.py
sim/simkit/pop/sources.py
sim/tests/unit/net/netfix.py
sim/tests/unit/net/test_checks_graph.py
sim/tests/unit/net/test_sites.py
sim/tests/unit/pop/test_pop_yaml_loader.py
sim/tests/unit/test_summary_model.py
workflows/sql/kpi.sql
```
<!-- /evidence E4 -->

<!-- evidence E5 -->
**E5: exit 0** · 2026-12-31 22:08:45 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 1 line · SHA-256 `64aeb9975f234becd55bb4635e6e2f2da7a6b7bf0a896f0c07763bdfbfb31420`

```
$ git diff --name-only origin/main...HEAD | wc -l
25
```
<!-- /evidence E5 -->

<!-- evidence E6 -->
**E6: exit 0** · 2026-12-31 22:08:49 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 6 lines · SHA-256 `8ba93fbe544ea2850d0f71edc40e7af090fd4f0d857e88bec3b2a65432af37dc`

```
$ git log --format="%h %p %s" origin/main..HEAD
0ebc045 2712619 fix(m5a): simkit pop refuses a value YAML cannot build and an input file it cannot read, where it ended with a traceback (#102)
2712619 6ec054d spec(m4b): Ahmad's six answers on task 1 and what task 1 measured (#135)
6ec054d 7f34ca8 fix(m3): reverse_of returns an edge's opposite direction or nothing (#136)
7f34ca8 22eac37 spec(m5a): a report-only cross-check against Nemotron-Personas-Malaysia, and the search for DOSM's state tables recorded (#76)
22eac37 19e28f5 fix(m4): the summary marks a delivery lower bound and gives a null worst case (task 15, #107)
19e28f5 4d87d2a spec(m5a): design section 7 gains the two gate rules of 28 Dec 2026 (#66)
```
<!-- /evidence E6 -->

<!-- evidence E7 -->
**E7: exit 0** · 2026-12-31 22:08:55 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 11 lines · SHA-256 `df68037527b09519b255d56e82f59cd590af5c9cd9a18f77669adf2721148dcd`

```
$ sha256sum .kiro/specs/m3-network-build/design.md .kiro/specs/m4b-world-layer/design.md .kiro/specs/m4b-world-layer/requirements.md .kiro/specs/m4b-world-layer/tasks.md .kiro/specs/m5a-population/design.md .kiro/specs/m5a-population/requirements.md .kiro/specs/m5a-population/tasks.md docs/50-implementations/m4-study-runner.md docs/60-evidence/aiops-102.md docs/60-evidence/aiops-107.md docs/60-evidence/aiops-136.md
5bcdedf6694cd3a4565bdab3c068d35ce7eb74c5fb61cfcf8f0be0ac8633d595  .kiro/specs/m3-network-build/design.md
94875472751e80c619ff6139be1cf9b5b6a28573c464f93138843379fb38f30b  .kiro/specs/m4b-world-layer/design.md
840a5290ed4cdf999fdf123f754acf6661abc167515c59c1d6940955f82cc024  .kiro/specs/m4b-world-layer/requirements.md
ceaee371db23bce937698728f504246105f55066c9fcdb6a5b79d58a909dfd56  .kiro/specs/m4b-world-layer/tasks.md
a1be309441d6464cb1a795839e032ebc4834d67c4673773128560f34f54e0512  .kiro/specs/m5a-population/design.md
651b265f938863bb7a63799e6a6ca56defaa58659902a1c3397775e00b0b05ab  .kiro/specs/m5a-population/requirements.md
1a3ce31cdde8cbf39e077581d77cb4c3c19e2d87750ff80bf4f2c4f3caf49940  .kiro/specs/m5a-population/tasks.md
65e9391efb5266e0278a212bf8d21d4ac0ffc5cc0c89c0af040e24d46ef1eff3  docs/50-implementations/m4-study-runner.md
4931cd9b5841b57a709827458b7776a36997979a030dcbfb655ed83454a77c54  docs/60-evidence/aiops-102.md
3e6184ae281d0e6da98ef105127f578d781eebc72c2168eeba4745b775d6a1c1  docs/60-evidence/aiops-107.md
8f29b4a043c9a7ed8a52355188af17095d4e746d9a8150a294e2bb76ef415d54  docs/60-evidence/aiops-136.md
```
<!-- /evidence E7 -->

<!-- evidence E8 -->
**E8: exit 0** · 2026-12-31 22:09:05 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 14 lines · SHA-256 `3c92aa3276bce2af2ed1f66609d6de2458a18107d84a69b5a15a175debe6def3`

```
$ sha256sum lambdas/summary/sumo_summary/kpi.py lambdas/summary/tests/conftest.py lambdas/summary/tests/test_kpi.py lambdas/summary/tests/test_kpi_sql.py sim/simkit/net/checks/graph.py sim/simkit/pop/config.py sim/simkit/pop/polygons.py sim/simkit/pop/sources.py sim/tests/unit/net/netfix.py sim/tests/unit/net/test_checks_graph.py sim/tests/unit/net/test_sites.py sim/tests/unit/pop/test_pop_yaml_loader.py sim/tests/unit/test_summary_model.py workflows/sql/kpi.sql
283360476632ece70cf27eeddb369992b055535041abe8c6e6011715c872bfdc  lambdas/summary/sumo_summary/kpi.py
af7b1bdc4902c2f147ed332d434026ee98646a92173372ce3a71f8157e822659  lambdas/summary/tests/conftest.py
08c4823ede58cd2cf986c604a7c909204bf70619266f792c43befe04aab23dc5  lambdas/summary/tests/test_kpi.py
d733daafdbe0240bc4d2ebcb77cbcff6c7ae17230b792c41906a072bebfa7a17  lambdas/summary/tests/test_kpi_sql.py
83af2f04d2dd3459cd4c2b32f4de011debd7af6a6894c4c92134673d2d22f562  sim/simkit/net/checks/graph.py
f934bfea359218d689a17333220f37d64e8f14200d234a9ea7b69753014d7df2  sim/simkit/pop/config.py
c975ca19ede22d01c04c9566f1a6fbeac92b4877f3cb26ba9df4d4e889daaf8a  sim/simkit/pop/polygons.py
37368b33a27df03e57fabddd93d00af97b3a3ec43ab816f09694baee5b574130  sim/simkit/pop/sources.py
fcead09c82e9e9feaf6b543d8143d33e6dc27b3d45c460765a6ebb5cca05a872  sim/tests/unit/net/netfix.py
f116f2c914048f9586672f07ce463697681e552ed912a53d00a9ef45c81059e0  sim/tests/unit/net/test_checks_graph.py
f9d12bd2619c89ea5d25f6dea20bf5b9f8f15338bbc3b16e9da8ff5f5e3850f3  sim/tests/unit/net/test_sites.py
48835d4432d13fcd0b4525e08411018da4f0037f1ad54e1953be73ed67adbf65  sim/tests/unit/pop/test_pop_yaml_loader.py
99e261239dcce3f6101a83e9444af9aca36a49ff3338567e29264c9067f33650  sim/tests/unit/test_summary_model.py
02139c7d200f90e9c608c45d8078f10b68d371e68e0ea0dbbcf5606134e9f466  workflows/sql/kpi.sql
```
<!-- /evidence E8 -->

<!-- evidence E9 -->
**E9: exit 0** · 2026-12-31 22:09:22 UTC · 73 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 22 lines, the last 20 shown · SHA-256 `f9f84d4bbdfaeaf9e79523b7e2d993c0ccd1f73df9968ad1ef5c2e090021e500`

```
$ bash sim/tools/host_checks.sh
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  5%]
........................................................................ [ 11%]
........................................................................ [ 17%]
........................................................................ [ 23%]
........................................................................ [ 29%]
........................................................................ [ 35%]
........................................................................ [ 41%]
........................................................................ [ 47%]
........................................................................ [ 52%]
........................................................................ [ 58%]
........................................................................ [ 64%]
........................................................................ [ 70%]
........................................................................ [ 76%]
........................................................................ [ 82%]
........................................................................ [ 88%]
........................................................................ [ 94%]
........................................................................ [100%]
1224 passed, 126 deselected in 64.37s (0:01:04)
```
<!-- /evidence E9 -->

<!-- evidence E10 -->
**E10: exit 0** · 2026-12-31 22:10:41 UTC · 16 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 22 lines, the last 20 shown · SHA-256 `d6d58d79f93136f5f40efdbbfa1a420c2ff3e2625c78b444295eb02bd4f9facf`

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
[notice] To update, run: pip install --upgrade pip
== lambdas/expand

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
..............................                                           [100%]
30 passed in 0.19s
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 64%]
.......................................                                  [100%]
111 passed in 0.54s
== cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.............................................                            [100%]
45 passed in 0.81s
```
<!-- /evidence E10 -->

<!-- evidence E11 -->
**E11: exit 0** · 2026-12-31 22:11:02 UTC · 32 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 437 lines, the last 20 shown · SHA-256 `45520a05b3dd3e3ef6f1a4adb534296eaa31113819745a33c4cf0c7d6ea2046c`

```
$ bash infra/scripts/ci-local.sh
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference- [line cut]
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /w/infra/cdk.out
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ node scripts/synth-summary.js cdk.out
sumo-sim-dev-network     aws://614817374855/ap-southeast-5     17 resources
    EC2::VPC x1, EC2::Subnet x2, EC2::RouteTable x2, EC2::SubnetRouteTableAssociation x2, Custom::VpcRestrictDefaultSG x1, EC2::VPCEndpoint x4, IAM::Role x1, Lambda::Function x1, EC2::SecurityGroup x2, EC2::SecurityGroupIngress x1
sumo-sim-dev-data        aws://614817374855/ap-southeast-5     10 resources
    S3::Bucket x1, S3::BucketPolicy x1, Glue::Database x1, Athena::WorkGroup x1, Glue::Table x6
sumo-sim-dev-compute     aws://614817374855/ap-southeast-5      6 resources
    ECS::Cluster x1, Logs::LogGroup x1, IAM::Role x2, ECS::TaskDefinition x2
sumo-sim-dev-capacity    aws://614817374855/ap-southeast-5      1 resources
    ECS::ClusterCapacityProviderAssociations x1
sumo-sim-dev-workflow    aws://614817374855/ap-southeast-5     15 resources
    Logs::LogGroup x3, IAM::Role x3, Lambda::Function x2, StepFunctions::StateMachine x1, SNS::Topic x1, SNS::Subscription x1, SNS::TopicPolicy x1, Events::Rule x3
sumo-sim-dev-cost        aws://614817374855/ap-southeast-1      2 resources
    Budgets::Budget x1, CDK::Metadata x1
```
<!-- /evidence E11 -->

<!-- evidence E12 -->
**E12: exit 0** · 2026-12-31 22:11:45 UTC · 254 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · image `simkit:dev d3b887b0bbd2` built · 154 lines, the last 20 shown · SHA-256 `7290deec2b21338158e8088d6854fe2389143c85f4339de9728f552ed7c61314`

```
$ docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v
PASSED                  [ 86%]
tests/golden/test_m5b.py::test_world_routes_are_sorted_and_hold_no_types PASSED [ 87%]
tests/golden/test_m5b.py::test_same_routes_in_both_worlds PASSED         [ 88%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_packaged_file_equals_the_image PASSED [ 88%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_regenerate_byte_identical PASSED [ 89%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_distribution_members_seed_and_shared_stream PASSED [ 90%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_types_defined_twice_or_not_at_all_exit_1 PASSED [ 91%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_fractional_departures_and_run_edges PASSED [ 92%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_variable_speed_signs PASSED [ 92%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_rerouter_needs_edges_and_soft_closing PASSED [ 93%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closings PASSED        [ 94%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closing_cuts_a_kerb_lane_turn PASSED [ 95%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_trips PASSED       [ 96%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-True-1-is not allowed on any lane of via edge] PASSED [ 96%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-False-1-has no valid route] PASSED [ 97%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--delivery-True-0-] PASSED [ 98%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[-delivery pedestrian bicycle-truck-False-1-is not allowed to depart] PASSED [ 99%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_traci_from_sumo_tools PASSED [100%]

=============== 126 passed, 1224 deselected in 142.90s (0:02:22) ===============
```
<!-- /evidence E12 -->

<!-- evidence E13 -->
**E13: exit 0** · 2026-12-31 22:16:06 UTC · 2 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · image `simkit:dev d3b887b0bbd2` · 9 lines · SHA-256 `34b95bab3a1fce628ba99664f832177b9be2a759d96a5723f3765c4814169ba9`

```
$ docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden
net: 2 file hashes match
w1: 1 file hashes match
w1: begin 79200.0 end 80100.0; loaded 113 inserted 113 running 8 waiting 0; teleports 0; collisions 0; warnings 0
w1-overload: 1 file hashes match
w1-overload: begin 79200.0 end 80100.0; loaded 722 inserted 128 running 124 waiting 594; teleports 4; collisions 0; warnings 8
w2-dry: 1 file hashes match
w2-dry: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
w2-storm: 1 file hashes match
w2-storm: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
```
<!-- /evidence E13 -->

<!-- evidence E14 -->
**E14: exit 0** · 2026-12-31 22:16:13 UTC · 21 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 123 lines, the last 20 shown · SHA-256 `9cbe79cc2ffa80e419c2d1bbda95db58cfe97abfd45f292df8caee8b54257e43`

```
$ bash sim/tools/check_golden_m4.sh
PASS  twin bf4ed23afb8a stats: byte-identical Parquet
twin bf4ed23afb8a: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin bf4ed23afb8a: records differ only in study_id, variant.study_id, tables.<t>.key and timing
PASS  twin e80119dedb04 tripinfo: byte-identical Parquet
PASS  twin e80119dedb04 edgedata: byte-identical Parquet
PASS  twin e80119dedb04 gate_queue: byte-identical Parquet
PASS  twin e80119dedb04 stats: byte-identical Parquet
twin e80119dedb04: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin e80119dedb04: records differ only in study_id, variant.study_id, tables.<t>.key and timing
golden-m4 seed 1 tripinfo: {'rows': 113, 'unfinished': 8, 'null_vtype': 0, 'null_depart_delay': 0, 'null_time_loss': 0}
PASS  golden-m4 seed 1 tripinfo: 113 rows, 8 unfinished, no null vtype, depart_delay or time_loss
golden-m4-overload seed 1 tripinfo: {'rows': 128, 'unfinished': 124, 'null_vtype': 0, 'null_depart_delay': 0, 'null_time_loss': 0}
PASS  golden-m4-overload seed 1 tripinfo: 128 rows, 124 unfinished
timeLoss case blocker: depart 0.00 departDelay 0.00 duration 137.00 timeLoss 6.32
timeLoss case late: depart 64.00 departDelay 63.00 duration 85.00 timeLoss 7.72
timeLoss case free: depart 300.00 departDelay 0.00 duration 78.00 timeLoss 6.16
PASS  the held vehicle's timeLoss is well below its departDelay: timeLoss leaves out departDelay
PASS  the held vehicle loses about as much time on the road as the free one

ALL PASS
```
<!-- /evidence E14 -->

<!-- evidence E15 -->
**E15: exit 0** · 2026-12-31 22:16:43 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · 1 line · SHA-256 `68254e2c45562f9c0f51ed932adb5e06d3eb16b2b2cb0c584840f695d6d24127`

```
$ git status --short --untracked-files=all
?? docs/60-evidence/aiops-fixes-20261231.md
```
<!-- /evidence E15 -->

<!-- evidence E16 -->
**E16: exit 0** · 2026-12-31 22:16:50 UTC · 0 s · commit `0ebc045fd7a9` · code `a219ce4e984d` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check origin/main...HEAD
```
<!-- /evidence E16 -->
