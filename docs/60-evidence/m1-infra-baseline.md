# M1 Infra baseline: evidence (stage 60)

Real output of every task verification, in task order, then the CI-equivalent run. Commands ran from the repository root in Git Bash on Ahmad's Windows 11 laptop, with Docker Desktop. Each block starts with the exact command that produced it (`$ …`); "extra" blocks are additional checks beyond the task's own verification.

## Build host

```
$ node --version && npm --version && docker version --format "client {{.Client.Version}}, server {{.Server.Version}} {{.Server.Os}}/{{.Server.Arch}}" && git rev-parse --short HEAD
v26.13.1
11.20.0
client 29.9.3, server 29.9.3 linux/amd64
626c1a8
exit 0
```

- **No AWS calls.** The verification commands are `npm test` (CDK assertion tests synthesize in-process and make no network call, R9.3), `docker` against local images, `bash -n` and `pip-compile`/`npm view` against the public package registries. `cdk synth` ran only in the CI-equivalent container (Task 15), which has no network and no credentials. The laptop holds AWS credentials, and nothing in a host-side test run blocks a call, so this rests on what the commands are, not on an enforced barrier.
- **Final runs.** The task blocks were re-run against the code in this PR after all tasks were done, with `NO_COLOR=1`. The "extra" blocks were added after the Kiro review of this PR, at commit `626c1a8` plus the three scripts in `infra/scripts/`.
- **Test names.** Jest 30 picks an "agent" reporter, which prints only failures, when it sees one of several environment variables; `CLAUDECODE` and `AI_AGENT` are set in this shell. `jest.config.js` therefore sets `reporters: ['default']` and `verbose: true`. Evidence from Jest's own code:

```
$ grep -o "const AGENT_ENV_VARS = \[[^]]*\]" infra/node_modules/@jest/core/build/index.js
const AGENT_ENV_VARS = ['AI_AGENT', 'AUGMENT_AGENT', 'CLAUDE_CODE', 'CLAUDECODE', 'CODEX_SANDBOX', 'CODEX_THREAD_ID', 'CURSOR_AGENT', 'GEMINI_CLI', 'GOOSE_PROVIDER', 'OPENCODE', 'REPL_ID']
$ grep -o "this._globalConfig.reporters || \[\[[^]]*\]\]" infra/node_modules/@jest/core/build/index.js
this._globalConfig.reporters || [[detectAgent() ? 'agent' : 'default', {}]]
$ for v in CLAUDECODE AI_AGENT; do printenv $v >/dev/null && echo "$v is set in this shell"; done
CLAUDECODE is set in this shell
AI_AGENT is set in this shell
$ cd infra && npx jest --reporters=agent -- naming.test.ts   # the reporter Jest would pick here without reporters: [default]
Test Suites: 1 passed, 1 total
Tests:       6 passed, 6 total
Snapshots:   0 total
Time:        0.992 s, estimated 1 s
Ran all test suites matching naming.test.ts.
exit 0
```
## Task 1: scaffold the CDK app

Clean install from `package-lock.json`, then a type-check of the whole project.

```
$ npm --prefix infra ci && npm --prefix infra run build
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 312 packages, and audited 335 packages in 27s

51 packages are looking for funding
  run `npm fund` for details

18 moderate severity vulnerabilities

To address all issues (including breaking changes), run:
  npm audit fix --force

Run `npm audit` for details.
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.

> sumo-sim-infra@0.1.0 build
> tsc --noEmit

exit 0
```

### Task 1, extra: why these versions, and what the audit finds

`npm view` on the build day: the latest release of each package, `ts-jest`'s TypeScript range (why TypeScript is 6.0.3, deviation 1), and the newest Node 24 typings. `npm audit --omit=dev` covers the packages that ship (`aws-cdk-lib`, `constructs` and their dependencies); the full `npm audit` shows the 18 findings sit in Jest's tree.

```
$ for p in aws-cdk-lib constructs aws-cdk typescript ts-node jest ts-jest @types/jest @types/node; do echo "$p latest=$(npm view $p version)"; done
aws-cdk-lib latest=2.278.0
constructs latest=10.8.1
aws-cdk latest=2.1149.0
typescript latest=7.0.2
ts-node latest=10.9.2
jest latest=30.5.2
ts-jest latest=29.4.15
@types/jest latest=30.0.0
@types/node latest=26.6.11
$ npm view ts-jest@29.4.15 peerDependencies.typescript; npm view typescript@6 version | tail -1; npm view @types/node@24 version | tail -1
>=4.3 <7
typescript@6.0.3 '6.0.3'
@types/node@24.19.4 '24.19.4'
exit 0
$ npm audit --omit=dev
found 0 vulnerabilities
exit 0
$ npm audit
# npm audit report

glob  9.0.0 - 14.0.5
Severity: moderate
Glob: AbortSignal cancellation bypass allows post-timeout filesystem traversal - https://github.com/advisories/GHSA-3g3m-2fjr-6pw4
Glob : `ignore` patterns lack the braceExpandMax limit applied to `pattern` - https://github.com/advisories/GHSA-qxr8-q827-836c
Depends on vulnerable versions of minimatch
fix available via `npm audit fix --force`
Will install jest@30.4.2, which is a breaking change
node_modules/glob
node_modules/test-exclude/node_modules/glob
  @jest/reporters  >=30.5.0
  Depends on vulnerable versions of @jest/transform
  Depends on vulnerable versions of glob
  node_modules/@jest/reporters
    @jest/core  >=30.5.0
    Depends on vulnerable versions of @jest/reporters
    Depends on vulnerable versions of @jest/transform
    Depends on vulnerable versions of jest-config
    Depends on vulnerable versions of jest-resolve-dependencies
    Depends on vulnerable versions of jest-runner
    Depends on vulnerable versions of jest-runtime
    Depends on vulnerable versions of jest-snapshot
    node_modules/@jest/core
      jest  >=30.5.0
      Depends on vulnerable versions of @jest/core
      Depends on vulnerable versions of jest-cli
      node_modules/jest
      jest-cli  >=30.5.0
      Depends on vulnerable versions of @jest/core
      Depends on vulnerable versions of jest-config
      node_modules/jest-cli
  jest-config  >=30.5.0
  Depends on vulnerable versions of babel-jest
  Depends on vulnerable versions of glob
  Depends on vulnerable versions of jest-circus
  Depends on vulnerable versions of jest-runner
  node_modules/jest-config
  jest-runtime  >=30.5.0
  Depends on vulnerable versions of @jest/globals
  Depends on vulnerable versions of @jest/transform
  Depends on vulnerable versions of glob
  Depends on vulnerable versions of jest-snapshot
  node_modules/jest-runtime
    jest-circus  >=30.5.0
    Depends on vulnerable versions of @jest/expect
    Depends on vulnerable versions of jest-runtime
    Depends on vulnerable versions of jest-snapshot
    node_modules/jest-circus
    jest-runner  >=30.5.0
    Depends on vulnerable versions of @jest/transform
    Depends on vulnerable versions of jest-runtime
    node_modules/jest-runner
  test-exclude  >=7.0.0
  Depends on vulnerable versions of glob
  Depends on vulnerable versions of minimatch
  node_modules/test-exclude
    babel-plugin-istanbul  >=8.0.0
    Depends on vulnerable versions of test-exclude
    node_modules/babel-plugin-istanbul
      @jest/transform  >=30.5.0
      Depends on vulnerable versions of babel-plugin-istanbul
      node_modules/@jest/transform
        babel-jest  >=30.5.0
        Depends on vulnerable versions of @jest/transform
        Depends on vulnerable versions of babel-plugin-istanbul
        node_modules/babel-jest
        jest-snapshot  >=30.5.0
        Depends on vulnerable versions of @jest/transform
        node_modules/jest-snapshot
          @jest/expect  >=30.5.0
          Depends on vulnerable versions of jest-snapshot
          node_modules/@jest/expect
            @jest/globals  >=30.5.0
            Depends on vulnerable versions of @jest/expect
            node_modules/@jest/globals
          jest-resolve-dependencies  >=30.5.0
          Depends on vulnerable versions of jest-snapshot
          node_modules/jest-resolve-dependencies

minimatch  7.0.0 - 11.0.7
Severity: moderate
minimatch has potential denial of service via globparts amplification - https://github.com/advisories/GHSA-g3hv-75wg-m249
minimatch: minimatch.escape() output matches more or less than the literal input - https://github.com/advisories/GHSA-c859-jr93-m5j4
fix available via `npm audit fix --force`
Will install jest@30.4.2, which is a breaking change
node_modules/minimatch
node_modules/test-exclude/node_modules/glob/node_modules/minimatch

18 moderate severity vulnerabilities

To address all issues (including breaking changes), run:
  npm audit fix --force
exit 1
$ npm ls --omit=dev --all --parseable | wc -l   # packages that ship (dependencies only)
28
```
## Task 2: stage config and validation

```
$ npm --prefix infra test -- config.test.ts

> sumo-sim-infra@0.1.0 test
> jest config.test.ts

PASS test/config.test.ts
  stage config
    √ the fixture validates (2 ms)
    √ the committed dev config validates and carries the answers from the spec review (1 ms)
    √ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    √ Region defaults to ap-southeast-5 when omitted (R1.2)
    √ us-east-1 is refused (R1.6) (1 ms)
    √ account: a wrong or missing value fails with the field named (case 0)
    √ account: a wrong or missing value fails with the field named (case 1)
    √ availabilityZones: a wrong or missing value fails with the field named (case 2) (1 ms)
    √ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    √ vpcCidr: a wrong or missing value fails with the field named (case 4)
    √ vpcCidr: a wrong or missing value fails with the field named (case 5) (1 ms)
    √ vpcCidr: a wrong or missing value fails with the field named (case 6)
    √ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    √ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    √ tags.owner: a wrong or missing value fails with the field named (case 9) (1 ms)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    √ fargateSpot: a wrong or missing value fails with the field named (case 12)
    √ tasks.architecture: a wrong or missing value fails with the field named (case 13)
    √ tasks.session: a wrong or missing value fails with the field named (case 14)
    √ tasks.session.cpu: a wrong or missing value fails with the field named (case 15)
    √ tasks.world: a wrong or missing value fails with the field named (case 16) (1 ms)
    √ tasks.smoke: a wrong or missing value fails with the field named (case 17)
    √ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18)
    √ logs.retentionDays: a wrong or missing value fails with the field named (case 19)
    √ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    √ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    √ budget.limitsUsd: a wrong or missing value fails with the field named (case 22)
    √ budget.email: a wrong or missing value fails with the field named (case 23)
    √ smoke.egressPort: a wrong or missing value fails with the field named (case 24) (1 ms)
    √ an unknown field: a wrong or missing value fails with the field named (case 25)
    √ an unknown nested field: a wrong or missing value fails with the field named (case 26)
    √ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    √ null is allowed for account, world size, budget email and Athena expiry
    √ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    √ every problem is reported at once, not only the first
    √ loadConfig refuses a file whose stage field differs from its name (13 ms)

Test Suites: 1 passed, 1 total
Tests:       37 passed, 37 total
Snapshots:   0 total
Time:        0.327 s, estimated 1 s
Ran all test suites matching config.test.ts.
exit 0
```
## Task 3: names and tags

```
$ npm --prefix infra test -- naming.test.ts

> sumo-sim-infra@0.1.0 test
> jest naming.test.ts

PASS test/naming.test.ts
  names and tags
    √ prefixes follow sumo-sim-<stage> (1 ms)
    √ a name part with upper case, spaces or underscores is refused (9 ms)
    √ the Glue database uses an underscore, because Glue forbids hyphens
    √ the bucket name is sumo-sim-<account>-<region> (1 ms)
    √ project tags carry project, stage and owner from config (1 ms)
    √ applyTags reaches a resource deep in the tree (733 ms)

Test Suites: 1 passed, 1 total
Tests:       6 passed, 6 total
Snapshots:   0 total
Time:        1.032 s, estimated 3 s
Ran all test suites matching naming.test.ts.
exit 0
```
## Task 4: network stack

```
$ npm --prefix infra test -- network.test.ts

> sumo-sim-infra@0.1.0 test
> jest network.test.ts

PASS test/network.test.ts
  network stack
    √ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (5 ms)
    √ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    √ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (5 ms)
    √ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    √ the S3 gateway endpoint is on every route table (R3.3)
    √ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (1 ms)
    √ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4)
    √ the endpoint security group allows only 443 from the task security group (R3.5)
    √ the default security group loses its rules (restrictDefaultSecurityGroup)
    √ outputs give the subnet ids and the task security group for RunTask (1 ms)
    √ nothing in the stack needs a context lookup (R1.5) (32 ms)

Test Suites: 1 passed, 1 total
Tests:       11 passed, 11 total
Snapshots:   0 total
Time:        1.164 s, estimated 2 s
Ran all test suites matching network.test.ts.
exit 0
```

### Task 4, extra: the egress guard catches CDK's default behaviour

A mutation, applied as a patch and then reverted with `git checkout`. With `addEgressRule()`, as CDK does by default, the task group gets separate `AWS::EC2::SecurityGroupEgress` resources and loses its "no traffic" placeholder, so AWS's default allow-all egress would stay. Two network tests fail, one of them the `defaultEgressKept` guard. The file's blob hash equals the committed one before and after, and `git diff --exit-code` shows the restore.

```
$ git hash-object infra/lib/network-stack.ts; git rev-parse HEAD:infra/lib/network-stack.ts   # working file = committed blob
575b3ef004e8930adfa554c56e5f31667311754f
575b3ef004e8930adfa554c56e5f31667311754f
$ cat mutation-egress.patch
diff --git a/infra/lib/network-stack.ts b/infra/lib/network-stack.ts
index 575b3ef..0aa211c 100644
--- a/infra/lib/network-stack.ts
+++ b/infra/lib/network-stack.ts
@@ -57,23 +57,9 @@ export class NetworkStack extends ProjectStack {
     // so addEgressRule() would create separate AWS::EC2::SecurityGroupEgress resources and drop the
     // group's "no traffic" placeholder. A group with no inline egress keeps AWS's default allow-all
     // egress rule, which the separate rules would only add to. Inline rules replace that default.
-    const taskSg = this.taskSecurityGroup.node.defaultChild as ec2.CfnSecurityGroup;
-    taskSg.addPropertyOverride('SecurityGroupEgress', [
-      {
-        IpProtocol: 'tcp',
-        FromPort: HTTPS,
-        ToPort: HTTPS,
-        DestinationSecurityGroupId: this.endpointSecurityGroup.securityGroupId,
-        Description: 'HTTPS to the interface endpoints',
-      },
-      {
-        IpProtocol: 'tcp',
-        FromPort: HTTPS,
-        ToPort: HTTPS,
-        DestinationPrefixListId: config.network.s3PrefixListId,
-        Description: 'HTTPS to S3 through the gateway endpoint',
-      },
-    ]);
+    // MUTATION (evidence only): CDK's own egress rules, which leave AWS's default allow-all egress in place.
+    this.taskSecurityGroup.addEgressRule(this.endpointSecurityGroup, ec2.Port.tcp(HTTPS), 'HTTPS to the interface endpoints');
+    this.taskSecurityGroup.addEgressRule(ec2.Peer.prefixList(config.network.s3PrefixListId), ec2.Port.tcp(HTTPS), 'HTTPS to S3 through the gateway endpoint');
     // Endpoint ingress: 443 from the tasks only (R3.5). No rule ever opens the task group to ingress.
     this.endpointSecurityGroup.addIngressRule(this.taskSecurityGroup, ec2.Port.tcp(HTTPS), 'HTTPS from sumo-sim tasks');

$ git apply mutation-egress.patch && npm --prefix infra test -- network.test.ts

> sumo-sim-infra@0.1.0 test
> jest network.test.ts

FAIL test/network.test.ts
  network stack
    × every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (4 ms)
    √ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (112 ms)
    √ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (30 ms)
    √ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    √ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    √ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3)
    × the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (1 ms)
    √ the endpoint security group allows only 443 from the task security group (R3.5)
    √ the default security group loses its rules (restrictDefaultSecurityGroup)
    √ outputs give the subnet ids and the task security group for RunTask (1 ms)
    √ nothing in the stack needs a context lookup (R1.5) (31 ms)

  ● network stack › every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1)

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 3

    - Array []
    + Array [
    +   "defaultEgressKept: TaskSecurityGroup2D2EA438: no inline egress, so AWS's default allow-all egress stays",
    + ]

      20 | describe('network stack', () => {
      21 |   test('every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1)', () => {
    > 22 |     expect(checkTemplate(t.toJSON())).toEqual([]);
         |                                       ^
      23 |     expect(ingressIntoGroup(t.toJSON(), taskSgId)).toEqual([]);
      24 |     expect(defaultEgressKept(t.toJSON())).toEqual([]);
      25 |     expect(openEgress(t.toJSON())).toEqual([]);

      at Object.<anonymous> (test/network.test.ts:22:39)

  ● network stack › the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4)

    expect(received).toEqual(expected) // deep equality

    Expected: [{"Description": "HTTPS to the interface endpoints", "DestinationSecurityGroupId": {"Fn::GetAtt": ["EndpointSecurityGroupF840B798", "GroupId"]}, "FromPort": 443, "IpProtocol": "tcp", "ToPort": 443}, {"Description": "HTTPS to S3 through the gateway endpoint", "DestinationPrefixListId": "pl-0123abcd", "FromPort": 443, "IpProtocol": "tcp", "ToPort": 443}]
    Received: undefined

      75 |     const sg = resources[taskSgId].Properties;
      76 |     expect(sg.SecurityGroupIngress).toBeUndefined();
    > 77 |     expect(sg.SecurityGroupEgress).toEqual([
         |                                    ^
      78 |       {
      79 |         IpProtocol: 'tcp',
      80 |         FromPort: 443,

      at Object.<anonymous> (test/network.test.ts:77:36)

Test Suites: 1 failed, 1 total
Tests:       2 failed, 9 passed, 11 total
Snapshots:   0 total
Time:        3.168 s
Ran all test suites matching network.test.ts.
exit 1
$ git checkout -- infra/lib/network-stack.ts && git diff --exit-code infra/lib/network-stack.ts && git hash-object infra/lib/network-stack.ts
575b3ef004e8930adfa554c56e5f31667311754f
exit 0
$ npm --prefix infra test -- network.test.ts   # restored: green again
Test Suites: 1 passed, 1 total
Tests:       11 passed, 11 total
exit 0
```

### Task 4, extra: the W3010 warning the acknowledgement answers (deviation 8)

Without `Validations.of(vpc).acknowledge(...)`, CDK 2.278's CloudFormation validator warns about Availability Zones set in the template. They come from config on purpose (R1.5). Same patch-and-restore procedure.

```
$ cat mutation-w3010.patch
diff --git a/infra/lib/network-stack.ts b/infra/lib/network-stack.ts
index 575b3ef..bc0590d 100644
--- a/infra/lib/network-stack.ts
+++ b/infra/lib/network-stack.ts
@@ -29,12 +29,6 @@ export class NetworkStack extends ProjectStack {
       subnetConfiguration: [{ name: 'isolated', subnetType: ec2.SubnetType.PRIVATE_ISOLATED, cidrMask: 20 }],
       restrictDefaultSecurityGroup: true,
     });
-    // The zones come from config on purpose: a lookup would need AWS credentials (R1.5, design §3).
-    Validations.of(this.vpc).acknowledge({
-      id: 'CloudFormation-Validate::W3010',
-      reason: 'Availability Zones come from config/<stage>.json so that synthesis never looks them up (R1.5)',
-    });
-
     // S3 gateway endpoint on every isolated subnet's route table (R3.3).
     this.vpc.addGatewayEndpoint('S3', {
       service: ec2.GatewayVpcEndpointAwsService.S3,
$ git apply mutation-w3010.patch && npm --prefix infra test -- network.test.ts 2>&1 | grep -B1 -A3 "W3010"
       Network/Vpc/isolatedSubnet1/Subnet (VpcisolatedSubnet1SubnetE62B1B9B) aws-cdk-lib.aws_ec2.CfnSubnet
       Acknowledge with 'CloudFormation-Validate::W3010'

    WARNING AvailabilityZone: Avoid hardcoding availability zones 'ap-southeast-5b' (CloudFormation Validate)
       Network/Vpc/isolatedSubnet2/Subnet (VpcisolatedSubnet2Subnet39217055) aws-cdk-lib.aws_ec2.CfnSubnet
       Acknowledge with 'CloudFormation-Validate::W3010'

    A copy of this report can be found in: C:\Users\toqq\AppData\Local\Temp\cdk.outn25L9p\validation-report.json

--
       Network/Vpc/isolatedSubnet1/Subnet (VpcisolatedSubnet1SubnetE62B1B9B) aws-cdk-lib.aws_ec2.CfnSubnet
       Acknowledge with 'CloudFormation-Validate::W3010'

    WARNING AvailabilityZone: Avoid hardcoding availability zones 'ap-southeast-5b' (CloudFormation Validate)
       Network/Vpc/isolatedSubnet2/Subnet (VpcisolatedSubnet2Subnet39217055) aws-cdk-lib.aws_ec2.CfnSubnet
       Acknowledge with 'CloudFormation-Validate::W3010'

    A copy of this report can be found in: C:\Users\toqq\AppData\Local\Temp\cdk.outZWjAyc\validation-report.json

$ git checkout -- infra/lib/network-stack.ts && git diff --exit-code infra/lib/network-stack.ts && git hash-object infra/lib/network-stack.ts
575b3ef004e8930adfa554c56e5f31667311754f
exit 0
```
## Task 5: data stack

```
$ npm --prefix infra test -- data.test.ts

> sumo-sim-infra@0.1.0 test
> jest data.test.ts

PASS test/data.test.ts
  data stack
    √ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (3 ms)
    √ the bucket is named sumo-sim-<account>-<region> (R4.1) (6 ms)
    √ with no account in config, the bucket name takes the deploying account (59 ms)
    √ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    √ the bucket policy denies every request that is not TLS (R4.1) (1 ms)
    √ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (50 ms)
    √ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    √ the Glue database is sumo_sim, and there is no crawler (R4.3)
    √ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4) (1 ms)
    √ outputs name the bucket, database and workgroup (1 ms)

Test Suites: 1 passed, 1 total
Tests:       10 passed, 10 total
Snapshots:   0 total
Time:        1.172 s, estimated 2 s
Ran all test suites matching data.test.ts.
exit 0
```
## Task 6: Glue table construct

The `console.log` block is the full `runs` column mapping generated from `scenarios/schema/run-record.schema.json`, printed by the last test so it can be reviewed.

```
$ npm --prefix infra test -- glue-table.test.ts

> sumo-sim-infra@0.1.0 test
> jest glue-table.test.ts

  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>

      at Object.<anonymous> (test/glue-table.test.ts:162:13)

PASS test/glue-table.test.ts
  Glue tables from schema files
    √ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (692 ms)
    √ an unknown type fails synthesis with the file and the column named (4 ms)
    √ a table file must be partitioned by study_id only, and may not carry study_id as a column (4 ms)
    √ no schema files and no run-record schema → no tables (19 ms)
    √ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (21 ms)
    √ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    √ a schema construct with no obvious Glue type fails with its path named: a free-form object
    √ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types
    √ a schema construct with no obvious Glue type fails with its path named: an array without items
    √ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    √ a schema construct with no obvious Glue type fails with its path named: allOf
    √ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    √ a recursive $ref fails instead of looping
    √ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (7 ms)
    √ every runs column type in the real run record, printed for review (8 ms)

Test Suites: 1 passed, 1 total
Tests:       15 passed, 15 total
Snapshots:   0 total
Time:        1.014 s, estimated 4 s
Ran all test suites matching glue-table.test.ts.
exit 0
```
## Task 7: smoke container

The exact command from `tasks.md`. Docker reused cached layers; the no-cache build below shows the hashed install.

```
$ docker build -t sumo-sim-smoke infra/smoke && docker run --rm --network none sumo-sim-smoke --self-test
#0 building with "desktop-linux" instance using docker driver

#1 [internal] load build definition from Dockerfile
#1 transferring dockerfile: 759B 0.1s done
#1 DONE 0.3s

#2 [internal] load metadata for docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#2 DONE 2.3s

#3 [internal] load .dockerignore
#3 transferring context: 82B 0.1s done
#3 DONE 0.3s

#4 [1/5] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#4 resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#4 ...

#5 [internal] load build context
#5 transferring context: 66B 0.1s done
#5 DONE 0.6s

#4 [1/5] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#4 resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 0.9s done
#4 DONE 1.1s

#6 [2/5] WORKDIR /app
#6 CACHED

#7 [3/5] COPY requirements.txt .
#7 CACHED

#8 [4/5] RUN pip install --root-user-action=ignore --require-hashes --no-deps -r requirements.txt  && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin smoke
#8 CACHED

#9 [5/5] COPY smoke.py .
#9 CACHED

#10 exporting to image
#10 exporting layers done
#10 exporting manifest sha256:e09be9abb717ddc822d2f24900a9e7dd41a5b7bc17063646a28943ac58b7b2c0 0.1s done
#10 exporting config sha256:32c39ee0ec8ebbcf3644b112f1c24d236987057af562a338558a2c6db9ec3d31
#10 exporting config sha256:32c39ee0ec8ebbcf3644b112f1c24d236987057af562a338558a2c6db9ec3d31 0.2s done
#10 exporting attestation manifest sha256:bef56782e0e6365baca86f98dce92a09cde689121be4edbc8f4a25ba69d30aec
#10 exporting attestation manifest sha256:bef56782e0e6365baca86f98dce92a09cde689121be4edbc8f4a25ba69d30aec 0.5s done
#10 exporting manifest list sha256:bf1d4e907d7c8c786616fddb994c2aedb9436832b25b97bfed8d95b2d05aa48c
#10 exporting manifest list sha256:bf1d4e907d7c8c786616fddb994c2aedb9436832b25b97bfed8d95b2d05aa48c 0.4s done
#10 naming to docker.io/library/sumo-sim-smoke:latest
#10 naming to docker.io/library/sumo-sim-smoke:latest 0.1s done
#10 unpacking to docker.io/library/sumo-sim-smoke:latest
#10 unpacking to docker.io/library/sumo-sim-smoke:latest 2.5s done
#10 DONE 4.2s

View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/fbzl0gikslozrd7qbkrdzejrb
{"egress_blocked": true, "egress_target": "1.1.1.1:443", "self_test": true, "utc": "2026-12-04T01:45:17+00:00"}
exit 0
```

### Task 7, extra: the hashed install, without the build cache

```
$ docker build --no-cache --progress=plain -t sumo-sim-smoke infra/smoke   # forces the hashed pip install to run, so its output shows
#0 building with "desktop-linux" instance using docker driver

#1 [internal] load build definition from Dockerfile
#1 transferring dockerfile: 759B done
#1 DONE 0.3s

#2 [internal] load metadata for docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#2 DONE 0.5s

#3 [internal] load .dockerignore
#3 transferring context: 82B done
#3 DONE 0.3s

#4 [1/5] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#4 resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#4 ...

#5 [internal] load build context
#5 transferring context: 66B done
#5 DONE 0.5s

#4 [1/5] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#4 resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 0.9s done
#4 DONE 1.0s

#6 [2/5] WORKDIR /app
#6 CACHED

#7 [3/5] COPY requirements.txt .
#7 DONE 2.3s

#8 [4/5] RUN pip install --root-user-action=ignore --require-hashes --no-deps -r requirements.txt  && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin smoke
#8 9.065 Collecting boto3==1.44.18 (from -r requirements.txt (line 4))
#8 9.196   Downloading boto3-1.44.18-py3-none-any.whl (140 kB)
#8 9.530 Collecting botocore==1.44.18 (from -r requirements.txt (line 8))
#8 9.550   Downloading botocore-1.44.18-py3-none-any.whl (17.5 MB)
#8 10.59      ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 17.5/17.5 MB 17.0 MB/s eta 0:00:00
#8 10.63 Collecting jmespath==1.1.0 (from -r requirements.txt (line 14))
#8 10.65   Downloading jmespath-1.1.0-py3-none-any.whl (20 kB)
#8 10.67 Collecting python-dateutil==2.9.0.post0 (from -r requirements.txt (line 20))
#8 10.69   Downloading python_dateutil-2.9.0.post0-py2.py3-none-any.whl (229 kB)
#8 10.73 Collecting s3transfer==0.19.3 (from -r requirements.txt (line 24))
#8 10.75   Downloading s3transfer-0.19.3-py3-none-any.whl (90 kB)
#8 10.78 Collecting six==1.17.0 (from -r requirements.txt (line 28))
#8 10.80   Downloading six-1.17.0-py2.py3-none-any.whl (11 kB)
#8 10.83 Collecting urllib3==2.8.0 (from -r requirements.txt (line 32))
#8 10.85   Downloading urllib3-2.8.0-py3-none-any.whl (135 kB)
#8 10.86 Installing collected packages: urllib3, six, s3transfer, python-dateutil, jmespath, botocore, boto3
#8 12.90 Successfully installed boto3-1.44.18 botocore-1.44.18 jmespath-1.1.0 python-dateutil-2.9.0.post0 s3transfer-0.19.3 six-1.17.0 urllib3-2.8.0
#8 DONE 16.1s

#9 [5/5] COPY smoke.py .
#9 DONE 1.4s

#10 exporting to image
#10 exporting layers
#10 exporting layers 4.8s done
#10 exporting manifest sha256:eebc2c6a5a8dc3033a0152156ec29d9b5586eae83694f4725761dcd3198bb66c
#10 exporting manifest sha256:eebc2c6a5a8dc3033a0152156ec29d9b5586eae83694f4725761dcd3198bb66c 0.4s done
#10 exporting config sha256:325733a20d2c730116e03ab01be857684187396fd77275648749dc09235d819d
#10 exporting config sha256:325733a20d2c730116e03ab01be857684187396fd77275648749dc09235d819d 0.4s done
#10 exporting attestation manifest sha256:dc8cb02780ef7c0a5e854dd12a92acf524eb4b1413099afb2505ffa9d5e8f906
#10 exporting attestation manifest sha256:dc8cb02780ef7c0a5e854dd12a92acf524eb4b1413099afb2505ffa9d5e8f906 0.4s done
#10 exporting manifest list sha256:f3bc6d12cb22a31519b1b7987bd94d289cb933f85e7f469b8a9f16ee0b792a34
#10 exporting manifest list sha256:f3bc6d12cb22a31519b1b7987bd94d289cb933f85e7f469b8a9f16ee0b792a34 0.3s done
#10 naming to docker.io/library/sumo-sim-smoke:latest
#10 naming to docker.io/library/sumo-sim-smoke:latest 0.1s done
#10 unpacking to docker.io/library/sumo-sim-smoke:latest
#10 unpacking to docker.io/library/sumo-sim-smoke:latest 2.2s done
#10 DONE 9.2s

View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/izhbs5dtmni7m75nmot0phgzj
exit 0
```

### Task 7, extra: the lock file reproduces

A fresh `pip-compile --generate-hashes` of `boto3==1.44.18` in the pinned base image, compared with the committed `infra/smoke/requirements.txt` without its three header comment lines. `$SRC` is the repository root.

```
$ docker run --rm -v "$SRC/infra/smoke:/smoke:ro" python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -ec 'pip install -q --root-user-action=ignore pip-tools==7.7.0 2>/dev/null; cd /tmp; echo "boto3==1.44.18" > requirements.in; pip-compile --quiet --generate-hashes --strip-extras --no-header -o requirements.txt requirements.in; grep -v "^#" /smoke/requirements.txt > committed.txt; if diff -u committed.txt requirements.txt; then echo "IDENTICAL: the committed lock (comment header aside) matches a fresh pip-compile of boto3==1.44.18"; fi'
IDENTICAL: the committed lock (comment header aside) matches a fresh pip-compile of boto3==1.44.18
exit 0
```

### Task 7, extra: the other exit paths and the user

With the default Docker network the egress check connects to `1.1.1.1:443`, so the self-test must report `"egress_blocked": false` and exit 1. Without `--self-test` and outside ECS there is no task metadata, so the run must exit 2 before any AWS call. The container runs as uid 10001.

```
$ docker run --rm sumo-sim-smoke --self-test   # default bridge network: egress open, must exit 1
{"egress_blocked": false, "egress_target": "1.1.1.1:443", "self_test": true, "utc": "2026-12-04T00:34:35+00:00"}
exit 1

$ docker run --rm --network none sumo-sim-smoke   # no --self-test, no ECS metadata: must exit 2 without any AWS call
{"egress_blocked": true, "egress_target": "1.1.1.1:443", "error": "KeyError: 'ECS_CONTAINER_METADATA_URI_V4'", "s3_key": null, "s3_write_ok": false, "self_test": false, "utc": "2026-12-04T00:34:40+00:00"}
exit 2

$ docker run --rm --entrypoint id sumo-sim-smoke
uid=10001(smoke) gid=10001(smoke) groups=10001(smoke)
exit 0
```
## Task 8: compute stack

```
$ npm --prefix infra test -- compute.test.ts

> sumo-sim-infra@0.1.0 test
> jest compute.test.ts

PASS test/compute.test.ts
  compute stack
    √ every guardrail passes: the task role writes only under its four prefixes (R9.1) (3 ms)
    √ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (6 ms)
    √ the task log group keeps 14 days (R5.1)
    √ only this account’s ECS tasks may assume the task and execution roles (1 ms)
    √ the task role has exactly the three statements of design §7, and nothing else (R6.1)
    √ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    √ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    √ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    √ session and world are absent while sim/Dockerfile does not exist (D5) (100 ms)
    √ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    √ the world task is absent while tasks.world is null (R5.5, OQ-9)
    √ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (107 ms)
    √ ARM64 in config makes every task definition ARM64 (R5.8) (95 ms)
    √ outputs give the cluster, log group and task definitions (2 ms)

Test Suites: 1 passed, 1 total
Tests:       14 passed, 14 total
Snapshots:   0 total
Time:        1.61 s, estimated 2 s
Ran all test suites matching compute.test.ts.
exit 0
```
## Task 9: capacity stack

```
$ npm --prefix infra test -- capacity.test.ts

> sumo-sim-infra@0.1.0 test
> jest capacity.test.ts

PASS test/capacity.test.ts
  capacity stack
    √ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (1042 ms)
    √ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (112 ms)
    √ the default strategy is empty, so every RunTask must name its capacity (design §8) (115 ms)
    √ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (107 ms)

Test Suites: 1 passed, 1 total
Tests:       4 passed, 4 total
Snapshots:   0 total
Time:        1.631 s, estimated 2 s
Ran all test suites matching capacity.test.ts.
exit 0
```
## Task 10: cost stack

```
$ npm --prefix infra test -- cost.test.ts

> sumo-sim-infra@0.1.0 test
> jest cost.test.ts

PASS test/cost.test.ts
  cost stack
    √ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (4 ms)
    √ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (5 ms)
    √ the budget is filtered on the project tag (R7.1)
    √ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (1 ms)
    √ the budget is the only resource in its stack (R7.2, D4) (1 ms)
    √ no cost stack is wanted when the email is null or the budget is disabled (design §9) (3 ms)

Test Suites: 1 passed, 1 total
Tests:       6 passed, 6 total
Snapshots:   0 total
Time:        0.97 s, estimated 1 s
Ran all test suites matching cost.test.ts.
exit 0
```

### Task 10, extra: where CloudFormation offers `AWS::Budgets::Budget` (OQ-10)

CDK 2.278 validates every template at synthesis against registry data bundled in `@aws/cloudformation-validate`. This build's first cost-stack run warned that `AWS::Budgets::Budget` does not exist in `ap-southeast-5`. The committed probe `infra/scripts/budget-regions.ts` asks the same offline validator about nearby Regions. It is offline data, not an AWS answer: the first deploy confirms it (docs/50, Needs attention 6).

```
$ npx ts-node --prefer-ts-exts scripts/budget-regions.ts   # in infra/
aws-cdk-lib 2.278.0, @aws/cloudformation-validate 1.17.1
ap-southeast-5  not offered: Resource type 'AWS::Budgets::Budget' does not exist in 'ap-southeast-5'
ap-southeast-1  offered
ap-southeast-3  not offered: Resource type 'AWS::Budgets::Budget' does not exist in 'ap-southeast-3'
ap-southeast-7  not offered: Resource type 'AWS::Budgets::Budget' does not exist in 'ap-southeast-7'
ap-east-1       not offered: Resource type 'AWS::Budgets::Budget' does not exist in 'ap-east-1'
us-east-1       offered
exit 0
```
## Task 11: bootstrap stack

```
$ npm --prefix infra test -- bootstrap.test.ts

> sumo-sim-infra@0.1.0 test
> jest bootstrap.test.ts

PASS test/bootstrap.test.ts
  bootstrap stack
    √ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (684 ms)
    √ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (13 ms)
    √ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (13 ms)
    √ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (12 ms)
    √ the stack holds only the provider and the role, and outputs the role ARN (13 ms)

Test Suites: 1 passed, 1 total
Tests:       5 passed, 5 total
Snapshots:   0 total
Time:        1.043 s
Ran all test suites matching bootstrap.test.ts.
exit 0
```
## Task 12: app wiring

```
$ npm --prefix infra test -- app.test.ts

> sumo-sim-infra@0.1.0 test
> jest app.test.ts

PASS test/app.test.ts
  the dev app
    √ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (101 ms)
    √ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    √ every stack passes every guardrail (R9.1) (7 ms)
    √ no stack needs a context lookup (R1.5)
    √ every stack uses the project qualifier sumosim (OQ-2)
    √ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10)
    √ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    √ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    √ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    √ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (2 ms)
    √ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (1752 ms)

Test Suites: 1 passed, 1 total
Tests:       11 passed, 11 total
Snapshots:   0 total
Time:        3.434 s, estimated 4 s
Ran all test suites matching app.test.ts.
exit 0
```
## Task 13: guardrail checks

```
$ npm --prefix infra test -- guardrails.test.ts

> sumo-sim-infra@0.1.0 test
> jest guardrails.test.ts

PASS test/guardrails.test.ts
  guardrails
    √ every template of the dev app passes every guard (with the bootstrap stack too) (1064 ms)
    √ a NAT gateway is caught (1 ms)
    √ an internet gateway, its attachment and an egress-only gateway are caught
    √ a public subnet is caught
    √ a default route, IPv4 or IPv6, is caught
    √ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught
    √ a bucket whose policy does not deny non-TLS requests is caught
    √ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket
    √ ingress into the task security group is caught, inline or as its own resource
    √ endpoint ingress other than 443 from a security group is caught (1 ms)
    √ a security group with no inline egress (AWS default allow-all stays) is caught
    √ egress to 0.0.0.0/0 or ::/0 is caught
    √ a Glue crawler is caught
    √ checkTemplate runs every guard and labels each violation

Test Suites: 1 passed, 1 total
Tests:       14 passed, 14 total
Snapshots:   0 total
Time:        1.32 s, estimated 2 s
Ran all test suites matching guardrails.test.ts.
exit 0
```
## Task 14: smoke-task script

Syntax check only. The script calls AWS, so it was never run.

```
$ bash -n infra/scripts/smoke-task.sh
exit 0
```
## Task 15: CI-equivalent run on Node 24, with no network and no AWS credentials

`infra/scripts/ci-local.sh` (committed) runs `ci.yml`'s "CDK assertion tests and synth" step: a first container with network but no credentials copies the repository into a Docker volume and runs `npm ci`; a second container with `--network none` and no credentials runs `npm test`, `cdk synth --quiet -c stage=dev` and `infra/scripts/synth-summary.js` (stack, environment and resource count, read from `cdk.out`). Each command is echoed before it runs (`$ …` from the script, `+ …` from `sh -x`).

```
$ infra/scripts/ci-local.sh
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:f3690d9da7fcdea20facb2f14f08cbd0f6e442164d8b4bae44f11e850597b48f
$ docker run --rm -v F:\Testing-construction\sumo-sim-kit:/src:ro -v sumo-sim-ci-local-48:/w node:24-bookworm-slim sh -ec
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 312 packages in 14s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-48:/w -w /w/infra node:24-bookworm-slim sh -exc
  node --version
  npm --version
  env | grep -c "^AWS_" || true
  ls -d ~/.aws || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
+ node --version
v24.23.0
+ npm --version
11.21.3
+ env
+ grep -c ^AWS_
+ true
+ ls -d /root/.aws
0
ls: cannot access '/root/.aws': No such file or directory
+ true
+ npm test

> sumo-sim-infra@0.1.0 test
> jest

  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>

      at Object.<anonymous> (test/glue-table.test.ts:162:13)

PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (1149 ms)
    ✓ an unknown type fails synthesis with the file and the column named (44 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (1 ms)
    ✓ no schema files and no run-record schema → no tables (43 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (53 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (8 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf (2 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    ✓ a recursive $ref fails instead of looping
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (5 ms)
    ✓ every runs column type in the real run record, printed for review (39 ms)

PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1946 ms)
    ✓ a NAT gateway is caught
    ✓ an internet gateway, its attachment and an egress-only gateway are caught
    ✓ a public subnet is caught
    ✓ a default route, IPv4 or IPv6, is caught
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (1 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught (3 ms)
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket
    ✓ ingress into the task security group is caught, inline or as its own resource (1 ms)
    ✓ endpoint ingress other than 443 from a security group is caught (1 ms)
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation

PASS test/config.test.ts
  stage config
    ✓ the fixture validates (3 ms)
    ✓ the committed dev config validates and carries the answers from the spec review (1 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2)
    ✓ us-east-1 is refused (R1.6) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 0) (6 ms)
    ✓ account: a wrong or missing value fails with the field named (case 1)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8) (1 ms)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 12)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 13) (1 ms)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 14)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 15)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 16)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 17) (4 ms)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 19)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 22) (1 ms)
    ✓ budget.email: a wrong or missing value fails with the field named (case 23)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 24)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 25)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 26) (1 ms)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    ✓ every problem is reported at once, not only the first (4 ms)
    ✓ loadConfig refuses a file whose stage field differs from its name (6 ms)

PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (12 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (10 ms)
    ✓ the task log group keeps 14 days (R5.1)
    ✓ only this account’s ECS tasks may assume the task and execution roles
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (12 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant) (1 ms)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (164 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9) (1 ms)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (196 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (257 ms)
    ✓ outputs give the cluster, log group and task definitions (1 ms)

PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (3 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (3 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (1 ms)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (1 ms)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5) (1 ms)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (77 ms)

PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (854 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (20 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (7 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (7 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (8 ms)

PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (2 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (3 ms)
    ✓ with no account in config, the bucket name takes the deploying account (85 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (3 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (48 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4)
    ✓ outputs name the bucket, database and workgroup (1 ms)

PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (1 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (3 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (1 ms)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (4 ms)

PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (2 ms)
    ✓ a name part with upper case, spaces or underscores is refused (2 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens (1 ms)
    ✓ the bucket name is sumo-sim-<account>-<region>
    ✓ project tags carry project, stage and owner from config (1 ms)
    ✓ applyTags reaches a resource deep in the tree (1002 ms)

PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (1444 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (219 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (123 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (193 ms)

PASS test/app.test.ts
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (179 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    ✓ every stack passes every guardrail (R9.1) (2 ms)
    ✓ no stack needs a context lookup (R1.5) (1 ms)
    ✓ every stack uses the project qualifier sumosim (OQ-2)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (4 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database (3 ms)
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (1 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (2970 ms)

Test Suites: 11 passed, 11 total
Tests:       133 passed, 133 total
Snapshots:   0 total
Time:        7.079 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /w/infra/cdk.out
Supply a stack id (Network, Data, Compute, Capacity, Cost) to display its template.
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
sumo-sim-dev-cost        aws://614817374855/ap-southeast-1      2 resources
    Budgets::Budget x1, CDK::Metadata x1
exit 0
```

## The done-when checks (post-merge)

M1's done-when (CI deploys; a test task writes to S3 with no internet route) needs AWS, so it runs after the merge, by Ahmad, in README §5 steps 8–10. Their output goes into this file through a follow-up PR (OQ-16, default kept). Steps 8 and 9 ran on 9 Dec 2026: see "Done-when checks: the first deploy and the smoke task" below. Step 10 (Fargate Spot) ran on 10 Dec 2026: see "Fargate Spot confirmed", the last section.

## Post-merge fix: the deploy role's subject and README §5 (9 Dec 2026)

Docs/50, "Post-merge fix: the first deploy", explains the change. Every block below ran on Ahmad's laptop (Windows 11, Git Bash) on branch `fix/m1-oidc-immutable-subject`, except the agent host's lines, which Ahmad pasted. No AWS call ran from the laptop: `gh` reads GitHub only, `grep` reads the CDK CLI's installed code, and the tests and the synth run with no AWS credentials.

**What GitHub sends.** This repository's subject settings and its ids:

```
$ gh api repos/Toqqohsem/sumo-kit-construction-test/actions/oidc/customization/sub
{"use_default":true,"use_immutable_subject":true,"sub_claim_prefix":"repo:Toqqohsem@87747350/sumo-kit-construction-test@1481547847"}
exit 0
$ gh api repos/Toqqohsem/sumo-kit-construction-test --jq '.full_name, .owner.id, .id'
Toqqohsem/sumo-kit-construction-test
87747350
1481547847
exit 0
```

**The failed first deploy** (run 48246808982, `workflow_dispatch` on `main` at 1eb3e26), its last log lines:

```
$ gh run view 48246808982 --repo Toqqohsem/sumo-kit-construction-test --log-failed | grep -E 'role-to-assume|attempt 12 of 12|##\[error\]' | cut -f3-
2026-12-09T06:49:39.1783605Z   role-to-assume: arn:aws:iam::614817374855:role/sumo-sim-dev-github-deploy
2026-12-09T06:51:07.5797032Z Retry AssumeRole: attempt 12 of 12 failed: Could not assume role with OIDC: Not authorized to perform sts:AssumeRoleWithWebIdentity. Retrying after 49311ms.
2026-12-09T06:51:07.5819023Z ##[error]Could not assume role with OIDC: Not authorized to perform sts:AssumeRoleWithWebIdentity
exit 0
```

**README §5 steps 5 and 6 on the agent host** (Ahmad's terminal as user `sumo-deploy`, pasted in chat; excerpts, verbatim). As written, after `npm ci`:

```
sumo-deploy@ip-172-31-12-177:~$ cd ~/sumo-sim-kit/infra && npm ci
npx cdk bootstrap aws://614817374855/ap-southeast-5 aws://614817374855/ap-southeast-1 aws://614817374855/us-east-1 --qualifier sumosim --toolkit-stack-name CDKToolkit-sumosim
npx cdk deploy -c stage=dev -c bootstrap=true --toolkit-stack-name CDKToolkit-sumosim sumo-sim-dev-bootstrap
[npm ci output omitted]
sumo-sim: pass the stage, for example: npx cdk synth -c stage=dev
npx ts-node --prefer-ts-exts bin/sumo-sim.ts: Subprocess exited with error 1
No stacks match the name(s) sumo-sim-dev-bootstrap
```

With the corrected commands (`-c stage=dev` on the bootstrap, `Bootstrap` as the selector), the deploy's last lines:

```
Stack Bootstrap (sumo-sim-dev-bootstrap)
[IAM statement table omitted: sts:AssumeRoleWithWebIdentity for the OIDC provider, aud sts.amazonaws.com,
 sub repo:Toqqohsem/sumo-kit-construction-test:environment:dev; sts:AssumeRole on role/cdk-sumosim-*]
Do you wish to deploy these changes? (y/n) y
Bootstrap (sumo-sim-dev-bootstrap): deploying... [1/1]

✅  Bootstrap (sumo-sim-dev-bootstrap)

Outputs:
Bootstrap.DeployRoleArn = arn:aws:iam::614817374855:role/sumo-sim-dev-github-deploy
```

**Why, from the CDK CLI's own code** (the version `infra/package-lock.json` installs): `cdk bootstrap` runs the app whenever there is one, even with explicit environments; selectors match `hierarchicalId` (the construct id), not the stack name; `cdk ls` prints the id with the stack name in brackets.

```
$ node -p "require('./infra/node_modules/aws-cdk/package.json').version"
2.1149.0
exit 0
$ grep -n 'cloudExecutable.hasApp' infra/node_modules/aws-cdk/lib/index.js | cut -c1-160
324279:        if (globSpecs.length > 0 && !this.props.cloudExecutable.hasApp) {
324293:        if (this.props.cloudExecutable.hasApp) {
exit 0
$ grep -n 'selects(stack.hierarchicalId)' infra/node_modules/aws-cdk/lib/index.js | cut -c1-160
306250:        const matchedStacks = stacks.filter((stack) => selects(stack.hierarchicalId));
exit 0
$ grep -n 'this.displayName = this.stackName === artifactId' infra/node_modules/aws-cdk/lib/index.js | cut -c1-160
7056:        this.displayName = this.stackName === artifactId ? this.hierarchicalId : `${this.hierarchicalId} (${this.stackName})`;
117878:        this.displayName = this.stackName === artifactId ? this.hierarchicalId : `${this.hierarchicalId} (${this.stackName})`;
exit 0
```

**Type check and the three changed test files**, from `infra/` (host Node):

```
$ node --version
v26.13.1
exit 0
$ npx tsc --noEmit
exit 0
$ npx jest test/bootstrap.test.ts test/config.test.ts test/app.test.ts
PASS test/config.test.ts
  stage config
    √ the fixture validates (4 ms)
    √ the committed dev config validates and carries the answers from the spec review
    √ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1)
    √ Region defaults to ap-southeast-5 when omitted (R1.2) (1 ms)
    √ us-east-1 is refused (R1.6)
    √ account: a wrong or missing value fails with the field named (case 0) (1 ms)
    √ account: a wrong or missing value fails with the field named (case 1)
    √ availabilityZones: a wrong or missing value fails with the field named (case 2)
    √ availabilityZones[1]: a wrong or missing value fails with the field named (case 3) (1 ms)
    √ vpcCidr: a wrong or missing value fails with the field named (case 4)
    √ vpcCidr: a wrong or missing value fails with the field named (case 5)
    √ vpcCidr: a wrong or missing value fails with the field named (case 6) (1 ms)
    √ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    √ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    √ tags.owner: a wrong or missing value fails with the field named (case 9) (1 ms)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    √ github.ownerId: a wrong or missing value fails with the field named (case 12)
    √ github.ownerId: a wrong or missing value fails with the field named (case 13) (2 ms)
    √ github.repoId: a wrong or missing value fails with the field named (case 14)
    √ github.repoId: a wrong or missing value fails with the field named (case 15)
    √ github.repoId: a wrong or missing value fails with the field named (case 16)
    √ github.repoId: a wrong or missing value fails with the field named (case 17)
    √ github.ownerId: a wrong or missing value fails with the field named (case 18)
    √ fargateSpot: a wrong or missing value fails with the field named (case 19)
    √ tasks.architecture: a wrong or missing value fails with the field named (case 20)
    √ tasks.session: a wrong or missing value fails with the field named (case 21) (1 ms)
    √ tasks.session.cpu: a wrong or missing value fails with the field named (case 22)
    √ tasks.world: a wrong or missing value fails with the field named (case 23)
    √ tasks.smoke: a wrong or missing value fails with the field named (case 24)
    √ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 25)
    √ logs.retentionDays: a wrong or missing value fails with the field named (case 26) (1 ms)
    √ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 27)
    √ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 28)
    √ budget.limitsUsd: a wrong or missing value fails with the field named (case 29)
    √ budget.email: a wrong or missing value fails with the field named (case 30) (1 ms)
    √ smoke.egressPort: a wrong or missing value fails with the field named (case 31)
    √ an unknown field: a wrong or missing value fails with the field named (case 32)
    √ an unknown nested field: a wrong or missing value fails with the field named (case 33)
    √ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    √ null is allowed for account, world size, budget email and Athena expiry
    √ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    √ every problem is reported at once, not only the first
    √ loadConfig refuses a file whose stage field differs from its name (12 ms)
  the study runner config (M4 design §8)
    √ dev carries the workflow defaults and no separate alert address
    √ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60 (1 ms)
    √ refuses a margin under 60 s
    √ refuses a margin over half the timeout
    √ refuses a tolerance over 100
    √ refuses six Spot retries (1 ms)
    √ refuses a retention CloudWatch lacks
    √ refuses a zero cap
    √ refuses an unknown workflow field
    √ refuses no workflow block
    √ refuses a bad alert address
    √ alerts.email and budget.email both null are refused: no one would get the alerts
    √ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)

PASS test/bootstrap.test.ts
  bootstrap stack
    √ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (659 ms)
    √ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (14 ms)
    √ the deploy role trusts exactly aud = sts.amazonaws.com and GitHub’s immutable sub, repo:<owner>@<id>/<repo>@<id>:environment:dev (R6.3) (15 ms)
    √ the committed dev config gives the subject GitHub reports for this repository (1 ms)
    √ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (16 ms)
    √ the stack holds only the provider and the role, and outputs the role ARN (12 ms)

PASS test/app.test.ts
  the dev app
    √ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (121 ms)
    √ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    √ every stack passes every guardrail (R9.1) (4 ms)
    √ no stack needs a context lookup (R1.5)
    √ every stack uses the project qualifier sumosim (OQ-2)
    √ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10)
    √ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    √ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    √ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    √ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    √ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (2 ms)
    √ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (2235 ms)

Test Suites: 3 passed, 3 total
Tests:       75 passed, 75 total
Snapshots:   0 total
Time:        4.638 s, estimated 5 s
Ran all test suites matching test/bootstrap.test.ts|test/config.test.ts|test/app.test.ts.
exit 0
```

**CI-equivalent run on Node 24** (ci.yml's "CDK assertion tests and synth" step). Docker Desktop is down on this laptop, so `infra/scripts/ci-local.sh` could not run; the same two steps ran in WSL Ubuntu 22.04 instead. Step 1 copies the repository (no `.git`, `node_modules` or `cdk.out`) and runs `npm ci` with network. Step 2 runs in a new network namespace with no network (`unshare -rn`), an empty `HOME` and a cleared environment. The script (not committed):

```
#!/usr/bin/env bash
# infra/scripts/ci-local.sh's two steps without Docker (Docker Desktop is down on this laptop):
# WSL Ubuntu 22.04, Node 24 from nvm. Step 1 copies the repository (no .git, node_modules or cdk.out)
# and runs npm ci with network. Step 2 runs npm test, cdk synth and the stack summary in a new network
# namespace with no network (unshare -rn), an empty HOME and a clean environment, so no AWS credentials
# and no route to AWS exist.
# Usage (from Git Bash): MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-22.04 -- bash <this script> <repo path in WSL>
set -euo pipefail
src="$1"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export NVM_DIR="$HOME/.nvm"
. "$NVM_DIR/nvm.sh" >/dev/null
nvm use 24 >/dev/null
nodebin="$(dirname "$(command -v node)")"
show() { printf '$'; printf ' %q' "$@"; printf '\n'; "$@"; }

echo "== step 1: copy the repository and npm ci (network; no AWS variables, empty HOME)"
(cd "$src" && tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .) | (cd "$work" && tar -xf -)
mkdir "$work/home"
cd "$work/infra"
show env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" npm ci --no-audit --no-fund

echo "== step 2: no network (unshare -rn), empty HOME, clean environment"
show unshare -rn env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" CDK_DISABLE_CLI_TELEMETRY=true NO_COLOR=1 sh -exc '
  node --version
  npm --version
  env | grep -c "^AWS_" || true
  ls -d ~/.aws || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out'
echo "exit $?"
```

Its output:

```
$ MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-22.04 -- bash ci-local-wsl.sh /mnt/f/Testing-construction/sumo-sim-kit
== step 1: copy the repository and npm ci (network; no AWS variables, empty HOME)
$ env -i HOME=/tmp/tmp.x6EQaeqMva/home PATH=/home/toqq/.nvm/versions/node/v24.22.2/bin:/usr/bin:/bin npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 313 packages in 11s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.19.1 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
== step 2: no network (unshare -rn), empty HOME, clean environment
$ unshare -rn env -i HOME=/tmp/tmp.x6EQaeqMva/home PATH=/home/toqq/.nvm/versions/node/v24.22.2/bin:/usr/bin:/bin CDK_DISABLE_CLI_TELEMETRY=true NO_COLOR=1 sh -exc $'\n  node --version\n  npm --version\n  env | grep -c "^AWS_" || true\n  ls -d ~/.aws || true\n  npm test\n  npx cdk synth --quiet -c stage=dev\n  node scripts/synth-summary.js cdk.out'
+ node --version
v24.22.2
+ npm --version
11.19.1
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /tmp/tmp.x6EQaeqMva/home/.aws
ls: cannot access '/tmp/tmp.x6EQaeqMva/home/.aws': No such file or directory
+ true
+ npm test

> sumo-sim-infra@0.1.0 test
> jest

PASS test/config.test.ts
  stage config
    ✓ the fixture validates (4 ms)
    ✓ the committed dev config validates and carries the answers from the spec review (1 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (2 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2) (1 ms)
    ✓ us-east-1 is refused (R1.6) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 0) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 1) (1 ms)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2) (3 ms)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6) (2 ms)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8) (1 ms)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11) (1 ms)
    ✓ github.ownerId: a wrong or missing value fails with the field named (case 12)
    ✓ github.ownerId: a wrong or missing value fails with the field named (case 13) (1 ms)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 14)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 15)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 16) (1 ms)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 17)
    ✓ github.ownerId: a wrong or missing value fails with the field named (case 18) (1 ms)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 19) (1 ms)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 20)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 21) (1 ms)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 22)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 23) (1 ms)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 24) (1 ms)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 25)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 26) (1 ms)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 27)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 28)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 29) (1 ms)
    ✓ budget.email: a wrong or missing value fails with the field named (case 30)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 31)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 32) (1 ms)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 33)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    ✓ null is allowed for account, world size, budget email and Athena expiry (1 ms)
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    ✓ every problem is reported at once, not only the first
    ✓ loadConfig refuses a file whose stage field differs from its name (12 ms)
  the study runner config (M4 design §8)
    ✓ dev carries the workflow defaults and no separate alert address (1 ms)
    ✓ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60 (2 ms)
    ✓ refuses a margin under 60 s (1 ms)
    ✓ refuses a margin over half the timeout
    ✓ refuses a tolerance over 100
    ✓ refuses six Spot retries
    ✓ refuses a retention CloudWatch lacks (1 ms)
    ✓ refuses a zero cap
    ✓ refuses an unknown workflow field
    ✓ refuses no workflow block
    ✓ refuses a bad alert address
    ✓ alerts.email and budget.email both null are refused: no one would get the alerts
    ✓ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)

PASS test/jsonata.test.ts
  the Spot path (P12)
    ✓ Catch output: StopCode SpotInterruption (5 ms)
    ✓ Catch output: stopCode SpotInterruption (1 ms)
    ✓ Catch output: EssentialContainerExited (exit 7) (1 ms)
    ✓ Catch output: States.Timeout (1 ms)
    ✓ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    ✓ Catch output: a Cause that is not JSON (1 ms)
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (485 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (472 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (1 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (2 ms)
    ✓ the first child state follows SpotEnabled (1 ms)
  Mode (D8, R1.3, R7.7)
    ✓ start (28 ms)
    ✓ rerun -a2 (3 ms)
    ✓ rerun -a12 (2 ms)
    ✓ publish -a3 (11 ms)
    ✓ publish -a10 (2 ms)
    ✓ id ending in -a with no digits (2 ms)
    ✓ 64-character id (1 ms)
    ✓ missing id (1 ms)
    ✓ null id
    ✓ numeric id
    ✓ id ending in -a2
    ✓ id with a quote
    ✓ upper-case id (1 ms)
    ✓ 65-character id
    ✓ another name (1 ms)
    ✓ name <id>-a
    ✓ name <id>-a2x (1 ms)
    ✓ name of a longer id (1 ms)
    ✓ name shorter than the id
    ✓ name <id>-a0
    ✓ name <id>-a1 (1 ms)
    ✓ name <id>-a01 (1 ms)
    ✓ publish_only "true"
    ✓ publish_only false
    ✓ publish_only with variants_key (1 ms)
    ✓ bare name with variants_key (1 ms)
    ✓ bare name with publish_only (1 ms)
    ✓ -a7 with a start input (1 ms)
    ✓ -a2 with the -a3 list (2 ms)
    ✓ -a2 with the full list (1 ms)
    ✓ -a2 with another study's list (1 ms)
    ✓ -a2 with a null variants_key (2 ms)
    ✓ -a2 with a numeric variants_key (2 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (1 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results (1 ms)
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4) (1 ms)
    ✓ PartitionErrors?: no Errors
    ✓ PartitionErrors?: empty Errors
    ✓ PartitionErrors?: AlreadyExists only
    ✓ PartitionErrors?: another code
    ✓ PartitionErrors?: both (1 ms)
    ✓ Announce turns $summary into the event detail with numeric counts and the right status (1 ms)
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs

PASS test/compute.test.ts (24.321 s)
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (2 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (3 ms)
    ✓ the task log group keeps 14 days (R5.1)
    ✓ only this account’s ECS tasks may assume the task and execution roles (1 ms)
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (1 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (1551 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (10358 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (2917 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (6121 ms)
    ✓ outputs give the cluster, log group and task definitions (42 ms)

  console.log
    lambdas/expand/Dockerfile: 124 files, 691954 bytes staged

      at Object.<anonymous> (test/workflow.test.ts:292:17)

  console.log
    lambdas/summary/Dockerfile: 124 files, 691954 bytes staged

      at Object.<anonymous> (test/workflow.test.ts:292:17)

PASS test/workflow.test.ts (28.29 s)
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (4 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (2 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (9130 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (11214 ms)
    ✓ names start with the project prefix (R8.6) (1 ms)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (1 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (13 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (9 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (8 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (8 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9) (2 ms)
    ✓ the topic emails the alert address, and only the three rules may publish to it (1 ms)
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (3 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (846 ms)
    ✓ the outputs the sim command reads

  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>
    scenario: struct<libraries:map<string,string>,generated:map<string,string>,calibrated:boolean,condition_window_s:array<bigint>,deliveries_planned:bigint,deliveries_due:bigint,closed_edge_crossings:bigint,closed_lanes:array<string>,sublane_params_active:boolean,fleet_mass_unknown:array<string>>

      at Object.<anonymous> (test/glue-table.test.ts:162:13)

PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (3574 ms)
    ✓ an unknown type fails synthesis with the file and the column named (22 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (2 ms)
    ✓ no schema files and no run-record schema → no tables (43 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (39 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object (3 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types (4 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    ✓ a recursive $ref fails instead of looping (1 ms)
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (8 ms)
    ✓ every runs column type in the real run record, printed for review (29 ms)

PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (3 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (11 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (4 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7) (1 ms)
    ✓ no top-level state after Mode reads $states.input.study_id
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (1 ms)
    ✓ both Announce states write the counts the alert rules read (R6.6)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8) (1 ms)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12) (1 ms)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data
    ✓ the file holds no account id, Region or account-bearing ARN (3 ms)

PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (15 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (3 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2) (1 ms)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (1 ms)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5) (1 ms)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (148 ms)

PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (2650 ms)
    ✓ a NAT gateway is caught (1 ms)
    ✓ an internet gateway, its attachment and an egress-only gateway are caught
    ✓ a public subnet is caught
    ✓ a default route, IPv4 or IPv6, is caught
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (5 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket
    ✓ ingress into the task security group is caught, inline or as its own resource
    ✓ endpoint ingress other than 443 from a security group is caught (1 ms)
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation (1 ms)

PASS test/bootstrap.test.ts (12.832 s)
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (9423 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (50 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and GitHub’s immutable sub, repo:<owner>@<id>/<repo>@<id>:environment:dev (R6.3) (16 ms)
    ✓ the committed dev config gives the subject GitHub reports for this repository (1 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (20 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (32 ms)

PASS test/data.test.ts (15.359 s)
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (2 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (41 ms)
    ✓ with no account in config, the bucket name takes the deploying account (204 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (20 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (127 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3) (1 ms)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4) (3 ms)
    ✓ outputs name the bucket, database and workgroup (2 ms)

PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (4 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (22 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1)
    ✓ the budget is the only resource in its stack (R7.2, D4) (1 ms)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (5 ms)

PASS test/app.test.ts (45.228 s)
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (394 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    ✓ every stack passes every guardrail (R9.1) (6 ms)
    ✓ no stack needs a context lookup (R1.5) (1 ms)
    ✓ every stack uses the project qualifier sumosim (OQ-2)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (5 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (8 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (17957 ms)

PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (1 ms)
    ✓ a name part with upper case, spaces or underscores is refused (3 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens (2 ms)
    ✓ the bucket name is sumo-sim-<account>-<region>
    ✓ project tags carry project, stage and owner from config (2 ms)
    ✓ applyTags reaches a resource deep in the tree (1087 ms)

PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (1877 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (114 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (90 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (100 ms)

Test Suites: 14 passed, 14 total
Tests:       241 passed, 241 total
Snapshots:   0 total
Time:        48.727 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /tmp/tmp.x6EQaeqMva/infra/cdk.out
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
exit 0
```

## Done-when checks: the first deploy and the smoke task (9 Dec 2026)

README §5 steps 8 and 9. The first successful `deploy-dev`, run 48268291077, ran after two steps: PR #52 merged (the deploy role's subject, above), and Ahmad re-deployed `Bootstrap` from the agent host. Two earlier runs failed at sign-in:
- 48246808982, the manual run before the fix (its log is above);
- 48251145803, started by the merge of #52 while AWS still held the old trust, as expected.

Read from GitHub on Ahmad's laptop:

```
$ gh run list --repo Toqqohsem/sumo-kit-construction-test --workflow deploy-dev.yml --limit 5 --json databaseId,event,createdAt,conclusion --jq '.[] | "\(.databaseId) \(.event) \(.createdAt) \(.conclusion)"'
48268291077 workflow_dispatch 2026-12-09T09:12:05Z success
48251145803 push 2026-12-09T07:20:18Z failure
48246808982 workflow_dispatch 2026-12-09T06:49:30Z failure
48212285302 push 2026-12-09T02:20:35Z skipped
48212254784 push 2026-12-09T02:20:23Z skipped
exit 0
$ gh run view 48251145803 --repo Toqqohsem/sumo-kit-construction-test --log-failed | grep -m2 'Could not assume role'
deploy	UNKNOWN STEP	2026-12-09T07:20:28.5784453Z Retry AssumeRole: attempt 1 of 12 failed: Could not assume role with OIDC: Not authorized to perform sts:AssumeRoleWithWebIdentity. Retrying after 31ms.
deploy	UNKNOWN STEP	2026-12-09T07:20:28.8038971Z Retry AssumeRole: attempt 2 of 12 failed: Could not assume role with OIDC: Not authorized to perform sts:AssumeRoleWithWebIdentity. Retrying after 98ms.
exit 0
```

**Step 8, the first deploy** (done-when, part 1). Read from GitHub on Ahmad's laptop; no AWS call. The run is green and the six stacks deployed. `Cost` deploys to `ap-southeast-1` (M1 open-question answers); the others to `ap-southeast-5`.

```
$ gh run view 48268291077 --repo Toqqohsem/sumo-kit-construction-test --json event,headSha,conclusion,createdAt,updatedAt
{"conclusion":"success","createdAt":"2026-12-09T09:12:05Z","event":"workflow_dispatch","headSha":"a4818eedabbdf492bcce69499426deb6b98967eb","updatedAt":"2026-12-09T09:19:59Z"}
exit 0

$ gh run view 48268291077 --repo Toqqohsem/sumo-kit-construction-test --log | (strip the job/step/timestamp prefix) | grep -E '✅|Deployment time|Total time|^(Network|Data|Compute|Workflow)\.[A-Za-z]+ = ' | grep -v ExportsOutput
✅  Network (sumo-sim-dev-network)
✨  Deployment time: 100.9s
Network.TaskSecurityGroupId = sg-07103d8ee0bc60aaa
Network.TaskSubnetIds = subnet-09d2fc2482039cb49,subnet-029922935fa62b1e3
✅  Data (sumo-sim-dev-data)
✨  Deployment time: 33.15s
Data.AthenaWorkGroupName = sumo-sim-dev
Data.BucketName = sumo-sim-614817374855-ap-southeast-5
Data.GlueDatabaseName = sumo_sim
✅  Cost (sumo-sim-dev-cost)
✨  Deployment time: 9.91s
✅  Compute (sumo-sim-dev-compute)
✨  Deployment time: 44.58s
Compute.ClusterName = sumo-sim-dev-cluster
Compute.SessionTaskDefinitionArn = arn:aws:ecs:ap-southeast-5:614817374855:task-definition/sumo-sim-dev-session:1
Compute.SmokeTaskDefinitionArn = arn:aws:ecs:ap-southeast-5:614817374855:task-definition/sumo-sim-dev-smoke:1
Compute.TaskLogGroupName = /sumo-sim/dev/tasks
✅  Capacity (sumo-sim-dev-capacity)
✨  Deployment time: 26.76s
✅  Workflow (sumo-sim-dev-workflow)
✨  Deployment time: 163.26s
Workflow.AlertsTopicArn = arn:aws:sns:ap-southeast-5:614817374855:sumo-sim-dev-alerts
Workflow.StudyRunnerArn = arn:aws:states:ap-southeast-5:614817374855:stateMachine:sumo-sim-dev-study-runner
✨  Total time: 453.68s
exit 0
```

**Step 9, the smoke task on Fargate** (done-when, part 2). Run by Ahmad on the agent host as `sumo-deploy`, with his own sign-in; pasted output:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ cd ~/sumo-sim-kit && git pull
AWS_REGION=ap-southeast-5 infra/scripts/smoke-task.sh dev FARGATE
Already up to date.
cluster=sumo-sim-dev-cluster capacity=FARGATE region=ap-southeast-5
task=arn:aws:ecs:ap-southeast-5:614817374855:task/sumo-sim-dev-cluster/c44e3a6f841d4e2fa26dfcd2cc3eafc0
-------------------------------------------------------------------------------------------------------------------------------------
|                                                           DescribeTasks                                                           |
+------------------+------------------+-----------+-------------+---------------------------+---------------------------------------+
| capacityProvider | containerReason  | exitCode  | lastStatus  |         stopCode          |             stoppedReason             |
+------------------+------------------+-----------+-------------+---------------------------+---------------------------------------+
|  FARGATE         |  None            |  0        |  STOPPED    |  EssentialContainerExited |  Essential container in task exited   |
+------------------+------------------+-----------+-------------+---------------------------+---------------------------------------+
objects under s3://sumo-sim-614817374855-ap-southeast-5/runs/study_id=smoke-m1/:
2026-12-09 09:23:30        293 c44e3a6f841d4e2fa26dfcd2cc3eafc0.json
smoke container exit code: 0
```

The container exited 0 and one object is under `runs/study_id=smoke-m1/`. In `infra/smoke/smoke.py` the exit code is 0 only when `egress_blocked` is true (a connection to `1.1.1.1:443` failed) and the record was written; otherwise it is 1 or 2. The script prints neither the task log nor the record, so Ahmad read the 293-byte record from the bucket (agent host, `sumo-deploy`; pasted output):

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ aws s3 cp s3://sumo-sim-614817374855-ap-southeast-5/runs/study_id=smoke-m1/c44e3a6f841d4e2fa26dfcd2cc3eafc0.json -
{"egress_blocked": true, "egress_target": "1.1.1.1:443", "image_id": "sha256:3404b40a61f194a5be94129aa20acda07a5923499bf0d37bd07022db49593a99", "task_arn": "arn:aws:ecs:ap-southeast-5:614817374855:task/sumo-sim-dev-cluster/c44e3a6f841d4e2fa26dfcd2cc3eafc0", "utc": "2026-12-09T09:23:22+00:00"}
```

`"egress_blocked": true` is in the record the task wrote; the README asks for it in the task log, and the record carries the same field from the same run (`smoke.py` writes the record from the result it logs). Done-when, part 2, is met.

**Step 10, Fargate Spot:** not run on 9 Dec, when `fargateSpot` was `false` in `infra/config/dev.json`. It ran on 10 Dec: see "Fargate Spot confirmed", the last section.

## Fargate Spot turned on for the Spot test (10 Dec 2026)

Run on Ahmad's laptop on branch `config/m1-fargate-spot`, with no AWS call. Docker Desktop is down, so this is `ci-local.sh`'s work in WSL. After the tests and the synth, the script sets `fargateSpot` back to `false` in its own copy, synthesises again and compares the templates (`<` is `false`, `>` is `true`).

The script:

```
#!/usr/bin/env bash
# infra/scripts/ci-local.sh's steps without Docker (Docker Desktop is down on this laptop), in WSL Ubuntu 22.04 with
# Node 24 from nvm, plus a second synth with fargateSpot false, to show what the switch changes in the templates.
# Step 2 has no network (unshare -rn), an empty HOME and a clean environment: no AWS credentials, no route to AWS.
set -euo pipefail
src="$1"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export NVM_DIR="$HOME/.nvm"
. "$NVM_DIR/nvm.sh" >/dev/null
nvm use 24 >/dev/null
nodebin="$(dirname "$(command -v node)")"
echo "== step 1: copy the repository and npm ci (network; no AWS variables, empty HOME)"
(cd "$src" && tar --exclude=./.git --exclude=./.claude --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .) | (cd "$work" && tar -xf -)
mkdir "$work/home"
cd "$work/infra"
env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" npm ci --no-audit --no-fund 2>&1 | tail -3
echo "== step 2: no network (unshare -rn), empty HOME, clean environment"
unshare -rn env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" CDK_DISABLE_CLI_TELEMETRY=true NO_COLOR=1 sh -exc '
  node --version
  env | grep -c "^AWS_" || true
  grep fargateSpot\" config/dev.json
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
  sed -i "s/\"fargateSpot\": true/\"fargateSpot\": false/" config/dev.json
  grep fargateSpot\" config/dev.json
  npx cdk synth --quiet -c stage=dev -o cdk.off
  for t in cdk.off/*.template.json; do n=$(basename $t); cmp -s $t cdk.out/$n && echo "same: $n" || { echo "differs: $n"; diff $t cdk.out/$n || true; }; done'
echo "exit $?"
```

Its output:

```
$ MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-22.04 -- bash <the script> /mnt/f/Testing-construction/sumo-sim-kit
== step 1: copy the repository and npm ci (network; no AWS variables, empty HOME)
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
== step 2: no network (unshare -rn), empty HOME, clean environment
+ node --version
v24.22.2
+ env
+ grep -c ^AWS_
0
+ true
+ grep fargateSpot" config/dev.json
  "fargateSpot": true,
+ npm test

> sumo-sim-infra@0.1.0 test
> jest
[315 lines left out: each test file and test name, all passing, and the tests' console output]
Test Suites: 14 passed, 14 total
Tests:       241 passed, 241 total
Snapshots:   0 total
Time:        11.776 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /tmp/tmp.174cU0ZTL6/infra/cdk.out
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
+ sed -i s/"fargateSpot": true/"fargateSpot": false/ config/dev.json
+ grep fargateSpot" config/dev.json
  "fargateSpot": false,
+ npx cdk synth --quiet -c stage=dev -o cdk.off
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /tmp/tmp.174cU0ZTL6/infra/cdk.off
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ basename cdk.off/Capacity.template.json
+ n=Capacity.template.json
+ cmp -s cdk.off/Capacity.template.json cdk.out/Capacity.template.json
+ echo differs: Capacity.template.json
differs: Capacity.template.json
+ diff cdk.off/Capacity.template.json cdk.out/Capacity.template.json
8c8,9
<      "FARGATE"
---
>      "FARGATE",
>      "FARGATE_SPOT"
+ true
+ basename cdk.off/Compute.template.json
+ n=Compute.template.json
+ cmp -s cdk.off/Compute.template.json cdk.out/Compute.template.json
same: Compute.template.json
+ echo same: Compute.template.json
+ basename cdk.off/Cost.template.json
+ n=Cost.template.json
+ cmp -s cdk.off/Cost.template.json cdk.out/Cost.template.json
+ echo same: Cost.template.json
same: Cost.template.json
+ basename cdk.off/Data.template.json
+ n=Data.template.json
+ cmp -s cdk.off/Data.template.json cdk.out/Data.template.json
same: Data.template.json
+ echo same: Data.template.json
+ basename cdk.off/Network.template.json
+ n=Network.template.json
+ cmp -s cdk.off/Network.template.json cdk.out/Network.template.json
+ echo same: Network.template.json
same: Network.template.json
+ basename cdk.off/Workflow.template.json
+ n=Workflow.template.json
+ cmp -s cdk.off/Workflow.template.json cdk.out/Workflow.template.json
differs: Workflow.template.json
+ echo differs: Workflow.template.json
+ diff cdk.off/Workflow.template.json cdk.out/Workflow.template.json
1032c1032
<      "SpotEnabled": "false",
---
>      "SpotEnabled": "true",
+ true
exit 0
```

Only `Capacity` and `Workflow` differ, by one value each. The Spot smoke task had not run at this point, because it needed this change deployed. Its result is in the next section.

## Fargate Spot confirmed in `ap-southeast-5` (README §5 step 10, 10 Dec 2026)

**The deploy.** PR #60 merged, and `deploy-dev` run 48458245017 updated the capacity association and the state machine. The other four stacks had no changes. Read from GitHub on Ahmad's laptop:

```
$ gh run view 48458245017 --repo Toqqohsem/sumo-kit-construction-test --json headSha,conclusion,createdAt,updatedAt
{"conclusion":"success","createdAt":"2026-12-10T02:39:34Z","headSha":"6d3f96d8c89b3a802299fa90c4770b9a59d5a58e","updatedAt":"2026-12-10T02:41:41Z"}
$ gh run view 48458245017 --repo Toqqohsem/sumo-kit-construction-test --log | (strip the job/step/timestamp prefix) | grep -E '✅|UPDATE_COMPLETE.*(Capacity|StudyRunner)|Total time'
✅  Network (sumo-sim-dev-network) (no changes)
✅  Data (sumo-sim-dev-data) (no changes)
✅  Cost (sumo-sim-dev-cost) (no changes)
✅  Compute (sumo-sim-dev-compute) (no changes)
sumo-sim-dev-capacity | 1/3 | 2:40:55 AM | UPDATE_COMPLETE         | AWS::ECS::ClusterCapacityProviderAssociations | Capacity/CapacityProviders (CapacityProviders) 
✅  Capacity (sumo-sim-dev-capacity)
sumo-sim-dev-workflow | 1/5 | 2:41:35 AM | UPDATE_COMPLETE         | AWS::StepFunctions::StateMachine | Workflow/StudyRunner (StudyRunner725440DA) 
✅  Workflow (sumo-sim-dev-workflow)
✨  Total time: 109.44s
```

**The Spot smoke task.** Run by Ahmad on the agent host as `sumo-deploy`, with his own sign-in; pasted output:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ cd ~/sumo-sim-kit && git pull
AWS_REGION=ap-southeast-5 infra/scripts/smoke-task.sh dev FARGATE_SPOT
Already up to date.
cluster=sumo-sim-dev-cluster capacity=FARGATE_SPOT region=ap-southeast-5
task=arn:aws:ecs:ap-southeast-5:614817374855:task/sumo-sim-dev-cluster/6f43422b91bf4201a664c406d6d40888
-------------------------------------------------------------------------------------------------------------------------------------
|                                                           DescribeTasks                                                           |
+------------------+------------------+-----------+-------------+---------------------------+---------------------------------------+
| capacityProvider | containerReason  | exitCode  | lastStatus  |         stopCode          |             stoppedReason             |
+------------------+------------------+-----------+-------------+---------------------------+---------------------------------------+
|  FARGATE_SPOT    |  None            |  0        |  STOPPED    |  EssentialContainerExited |  Essential container in task exited   |
+------------------+------------------+-----------+-------------+---------------------------+---------------------------------------+
objects under s3://sumo-sim-614817374855-ap-southeast-5/runs/study_id=smoke-m1/:
2026-12-10 02:45:07        293 6f43422b91bf4201a664c406d6d40888.json
2026-12-09 09:23:30        293 c44e3a6f841d4e2fa26dfcd2cc3eafc0.json
smoke container exit code: 0
```

- The task ran on `FARGATE_SPOT` and exited 0, which confirms Fargate Spot in `ap-southeast-5`.
- `infra/smoke/smoke.py` exits 0 only when egress is blocked and the S3 write worked. The new record is there (293 bytes); its content was not pasted.
- This is one task at one moment. It says nothing about how much Spot capacity there is, or how often it is interrupted.

## Fargate quotas set to the granted 512 (11 Dec 2026)

**The granted quotas.** Ahmad ran this on the agent host as `sumo-deploy`, with his own sign-in; pasted output, which ends before the table's bottom border:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ aws service-quotas list-service-quotas --service-code fargate --region ap-southeast-5 --query "Quotas[?contains(QuotaName,'vCPU')].[QuotaName,Value]" --output table
----------------------------------------------------
|                 ListServiceQuotas                |
+-----------------------------------------+--------+
|  Fargate On-Demand vCPU resource count  |  512.0 |
|  Fargate Spot vCPU resource count       |  512.0 |
```

**What the change does.** This ran on Ahmad's laptop on branch `config/m1-fargate-quotas`, with no AWS call: `ci-local.sh`'s work in WSL, because Docker Desktop is down. After the tests and the synth, the script sets both quotas back to 200 in its own copy, synthesises again and compares the templates (`<` is 200, `>` is 512).

A first run of the script stopped at the second synth: its `sed` had also changed `tasks.smoke`'s `512` MiB, and config validation refused it (output not kept). The `sed` now touches only the `quotas` line. The run below is the second.

The script:

```
#!/usr/bin/env bash
# infra/scripts/ci-local.sh's steps without Docker (Docker Desktop is down on this laptop), in WSL Ubuntu 22.04 with
# Node 24 from nvm, plus a second synth with both quotas back at 200, to show what the change does to the templates.
# Step 2 has no network (unshare -rn), an empty HOME and a clean environment: no AWS credentials, no route to AWS.
set -euo pipefail
src="$1"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export NVM_DIR="$HOME/.nvm"
. "$NVM_DIR/nvm.sh" >/dev/null
nvm use 24 >/dev/null
nodebin="$(dirname "$(command -v node)")"
echo "== step 1: copy the repository and npm ci (network; no AWS variables, empty HOME)"
(cd "$src" && tar --exclude=./.git --exclude=./.claude --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .) | (cd "$work" && tar -xf -)
mkdir "$work/home"
cd "$work/infra"
env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" npm ci --no-audit --no-fund 2>&1 | tail -3
echo "== step 2: no network (unshare -rn), empty HOME, clean environment"
unshare -rn env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" CDK_DISABLE_CLI_TELEMETRY=true NO_COLOR=1 sh -exc '
  node --version
  env | grep -c "^AWS_" || true
  grep quotas config/dev.json
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
  sed -i "/\"quotas\"/ s/512/200/g" config/dev.json
  grep quotas config/dev.json
  npx cdk synth --quiet -c stage=dev -o cdk.off
  for t in cdk.off/*.template.json; do n=$(basename $t); cmp -s $t cdk.out/$n && echo "same: $n" || { echo "differs: $n"; diff $t cdk.out/$n || true; }; done'
echo "exit $?"
```

Its output:

```
$ MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-22.04 -- bash <the script> /mnt/f/Testing-construction/sumo-sim-kit
== step 1: copy the repository and npm ci (network; no AWS variables, empty HOME)
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
== step 2: no network (unshare -rn), empty HOME, clean environment
+ node --version
v24.22.2
+ + grep -c ^AWS_
env
0
+ true
+ grep quotas config/dev.json
  "quotas": { "fargateSpotVcpu": 512, "fargateOnDemandVcpu": 512 },
+ npm test

> sumo-sim-infra@0.1.0 test
> jest
[315 lines left out: each test file and test name, all passing, and the tests' console output]
Test Suites: 14 passed, 14 total
Tests:       241 passed, 241 total
Snapshots:   0 total
Time:        12.635 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /tmp/tmp.Ojg1EgBgTT/infra/cdk.out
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
+ sed -i /"quotas"/ s/512/200/g config/dev.json
+ grep quotas config/dev.json
  "quotas": { "fargateSpotVcpu": 200, "fargateOnDemandVcpu": 200 },
+ npx cdk synth --quiet -c stage=dev -o cdk.off
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /tmp/tmp.Ojg1EgBgTT/infra/cdk.off
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ basename cdk.off/Capacity.template.json
+ n=Capacity.template.json
+ cmp -s cdk.off/Capacity.template.json cdk.out/Capacity.template.json
+ echo same: Capacity.template.json
same: Capacity.template.json
+ basename cdk.off/Compute.template.json
+ n=Compute.template.json
+ cmp -s cdk.off/Compute.template.json cdk.out/Compute.template.json
same: Compute.template.json
+ echo same: Compute.template.json
+ basename cdk.off/Cost.template.json
+ n=Cost.template.json
+ cmp -s cdk.off/Cost.template.json cdk.out/Cost.template.json
same: Cost.template.json
+ echo same: Cost.template.json
+ basename cdk.off/Data.template.json
+ n=Data.template.json
+ cmp -s cdk.off/Data.template.json cdk.out/Data.template.json
same: Data.template.json
+ echo same: Data.template.json
+ basename cdk.off/Network.template.json
+ n=Network.template.json
+ cmp -s cdk.off/Network.template.json cdk.out/Network.template.json
same: Network.template.json
+ echo same: Network.template.json
+ basename cdk.off/Workflow.template.json
+ n=Workflow.template.json
+ cmp -s cdk.off/Workflow.template.json cdk.out/Workflow.template.json
differs: Workflow.template.json
+ echo differs: Workflow.template.json
+ diff cdk.off/Workflow.template.json cdk.out/Workflow.template.json
1033c1033
<      "MaxConcurrency": "200",
---
>      "MaxConcurrency": "512",
+ true
exit 0
```

Only `Workflow` differs: `MaxConcurrency` goes from 200 to 512.

## Ticket #40: synthesis refuses a task architecture the simulation image is not built for (11 Dec 2026)

Run on the agent host, in the AIOps loop, in the batch's worktree (branch `aiops/m1-fix`) at head `a0b265b`, with the changes uncommitted. No AWS call was made. Node runs only in the `node:24-bookworm-slim` container (Node v24.24.0), which holds no `AWS_*` variable and no `~/.aws` folder, as the output shows. Every command ran from the worktree's root with its output redirected to a file in `/tmp/aiops-40/`. Each output block below is one such file, whole, put here by a script.

The head commit is also `origin/main`:

```
git rev-parse HEAD origin/main > /tmp/aiops-40/head.txt 2>&1
```

Exit code: 0.

Output (`/tmp/aiops-40/head.txt`, whole; line ends trimmed: 0):

```
a0b265b20735ea1c3cb138ff13c0e571d1d2a799
a0b265b20735ea1c3cb138ff13c0e571d1d2a799
```

**Two runs.** The "Before" and "After" blocks, the output just above and "After the two Docker builds" are from a second run, made after the review. It repeated the before-and-after with the worktree's state recorded each time. The other blocks are from the first run. The two lib files are the same in both runs: the first run saved them as `*.fixed`, and the "After" block shows their hashes.

**What the script changes in the output:**
- spaces and tabs at line ends are removed, on 12 lines in all (each block gives its own count), because `git diff --check` must print nothing;
- in one block only, "Extra: how Docker reads a continued `FROM`", 4 ANSI colour codes are removed;
- in both Docker build outputs, the line `Sending build context to Docker daemon` ends in two carriage returns before its line end (4 in all). Each is shown as a line end, so an empty line follows that line in the block.

Nothing else is changed. Where a shell trace (`+ ...`) and a command's output went to the same file at once, their lines are in the order the file has them.

### Before: the new tests against `main`'s `infra/lib/`

`infra/lib/constructs/platform.ts` and `infra/lib/compute-stack.ts` were first replaced with `origin/main`'s versions, kept as `/tmp/aiops-40/platform.ts.main` and `/tmp/aiops-40/compute-stack.ts.main` (`cp`). The worktree's state with them in place:

```
git status --short --untracked-files=all > /tmp/aiops-40/swap.txt 2>&1
sha256sum infra/lib/constructs/platform.ts /tmp/aiops-40/platform.ts.main infra/lib/compute-stack.ts /tmp/aiops-40/compute-stack.ts.main >> /tmp/aiops-40/swap.txt 2>&1
```

Exit codes: 0, 0.

Output (`/tmp/aiops-40/swap.txt`, whole; line ends trimmed: 0):

```
 M docs/50-implementations/m1-infra-baseline.md
 M docs/60-evidence/m1-infra-baseline.md
?? infra/test/platform.test.ts
87fa0326f15d748141a07f8574bf6c5e018acf6754df12b2e9f635c623075d2a  infra/lib/constructs/platform.ts
87fa0326f15d748141a07f8574bf6c5e018acf6754df12b2e9f635c623075d2a  /tmp/aiops-40/platform.ts.main
4919ea67dc543e082e38a7ac79233ddb6eb344cf6b39f33d968b4fca8ca13efc  infra/lib/compute-stack.ts
4919ea67dc543e082e38a7ac79233ddb6eb344cf6b39f33d968b4fca8ca13efc  /tmp/aiops-40/compute-stack.ts.main
```

- **The first three lines** are `git status`. It lists no file under `infra/lib/`, so both files are the head commit's, which is `origin/main`. `infra/test/platform.test.ts` is the new file, as it is in this change.
- **The four hash lines:** each of the two files has the hash of its `.main` copy.

The test command:

```
docker run --rm -e NO_COLOR=1 -e CDK_DISABLE_CLI_TELEMETRY=true -v "$PWD:/src:ro" node:24-bookworm-slim sh -exc 'node --version; env | grep -c "^AWS_" || true; ls -d ~/.aws || true; mkdir /w; cd /src; tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | tar -xf - -C /w; cd /w/infra; npm ci --no-audit --no-fund; set +e; npm test -- test/platform.test.ts; rc=$?; echo "npm test exit code: $rc"; exit $rc' > /tmp/aiops-40/v1-before.txt 2>&1
```

Exit code: 1.

Output (`/tmp/aiops-40/v1-before.txt`, whole; line ends trimmed: 0):

```
+ node --version
v24.24.0
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /root/.aws
ls: cannot access '/root/.aws': No such file or directory
+ true
+ mkdir /w
+ cd /src
+ tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .
+ tar -xf - -C /w
+ cd /w/infra
+ npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 313 packages in 4s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
+ set +e
+ npm test -- test/platform.test.ts

> sumo-sim-infra@0.1.0 test
> jest test/platform.test.ts

FAIL test/platform.test.ts
  the simulation image platform and tasks.architecture (ticket #40)
    the repository’s sim/Dockerfile
      ✕ with ARM64 it is refused: it pins --platform=linux/amd64 (814 ms)
      ✓ with X86_64 it is accepted (135 ms)
      ✕ buildApp refuses it with ARM64, with a ConfigError that names the architecture, the file and the pin (136 ms)
    a platform pinned on the only FROM
      ✕ linux/arm64 with X86_64 is refused (87 ms)
      ✓ linux/amd64 with X86_64 is accepted (89 ms)
      ✓ linux/arm64 with ARM64 is accepted (92 ms)
      ✕ a lower-case from is read too: linux/arm64 with X86_64 is refused (80 ms)
    nothing to compare
      ✓ a Dockerfile with no platform is accepted with either architecture (168 ms)
      ✓ a build variable as the platform is accepted with either architecture (311 ms)
      ✓ a folder with no Dockerfile gives no error and no session task definition, as before (74 ms)
    only the last FROM counts
      ✓ a first stage on linux/arm64 and a last stage on linux/amd64 is accepted with X86_64 (75 ms)
      ✕ a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64 (76 ms)
      ✓ a commented-out FROM after the real one is ignored: accepted with X86_64 (74 ms)
      ✕ a commented-out FROM after the real one is ignored: refused with ARM64, naming linux/amd64 (74 ms)
    the platform is compared as written, by its first two parts
      ✓ linux/arm64/v8 with ARM64 is accepted (75 ms)
      ✕ linux/arm64/v8 with X86_64 is refused, naming linux/arm64/v8 in full (74 ms)
      ✕ linux/arm/v7 is refused with X86_64 (74 ms)
      ✕ linux/arm/v7 is refused with ARM64 (76 ms)
    continued lines
      ✓ a continued RUN whose next line starts with "from" is not a FROM: accepted with X86_64 (73 ms)
      ✕ a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64 (75 ms)
      ✕ a platform on the continuation line of a FROM is read: refused with X86_64 (75 ms)
      ✓ a platform on the continuation line of a FROM is read: accepted with ARM64 (73 ms)
      ✕ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64 (73 ms)
    CRLF line endings
      ✕ a pinned FROM is refused with X86_64, and the named platform holds no carriage return (76 ms)
      ✓ a pinned FROM is accepted with ARM64 (73 ms)
      ✕ a platform on the continuation line of a FROM is still read: refused with X86_64 (73 ms)

  ● the simulation image platform and tasks.architecture (ticket #40) › the repository’s sim/Dockerfile › with ARM64 it is refused: it pins --platform=linux/amd64

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:101:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › the repository’s sim/Dockerfile › buildApp refuses it with ARM64, with a ConfigError that names the architecture, the file and the pin

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at Object.<anonymous> (test/platform.test.ts:109:21)

  ● the simulation image platform and tasks.architecture (ticket #40) › a platform pinned on the only FROM › linux/arm64 with X86_64 is refused

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:117:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › a platform pinned on the only FROM › a lower-case from is read too: linux/arm64 with X86_64 is refused

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:132:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › only the last FROM counts › a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:174:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › only the last FROM counts › a commented-out FROM after the real one is ignored: refused with ARM64, naming linux/amd64

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:184:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › the platform is compared as written, by its first two parts › linux/arm64/v8 with X86_64 is refused, naming linux/arm64/v8 in full

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:196:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › the platform is compared as written, by its first two parts › linux/arm/v7 is refused with X86_64

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:201:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › the platform is compared as written, by its first two parts › linux/arm/v7 is refused with ARM64

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:206:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › continued lines › a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:220:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › continued lines › a platform on the continuation line of a FROM is read: refused with X86_64

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:226:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › continued lines › a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at expectRefused (test/platform.test.ts:87:5)
      at Object.<anonymous> (test/platform.test.ts:239:7)

  ● the simulation image platform and tasks.architecture (ticket #40) › CRLF line endings › a pinned FROM is refused with X86_64, and the named platform holds no carriage return

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at Object.<anonymous> (test/platform.test.ts:246:21)

  ● the simulation image platform and tasks.architecture (ticket #40) › CRLF line endings › a platform on the continuation line of a FROM is still read: refused with X86_64

    nothing was thrown: the pair was accepted

      70 |     return e;
      71 |   }
    > 72 |   throw new Error('nothing was thrown: the pair was accepted');
         |         ^
      73 | }
      74 |
      75 | /** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */

      at thrownBy (test/platform.test.ts:72:9)
      at Object.<anonymous> (test/platform.test.ts:259:21)

Test Suites: 1 failed, 1 total
Tests:       14 failed, 12 passed, 26 total
Snapshots:   0 total
Time:        3.688 s
Ran all test suites matching test/platform.test.ts.
npm test exit code: 1
+ rc=1
+ echo npm test exit code: 1
+ exit 1
```

The 14 tests that fail are the 14 that expect a refusal, each with "nothing was thrown: the pair was accepted". The other 12 pass.

### After: the new tests with the guard

The two files were then copied back from their saved versions, `/tmp/aiops-40/platform.ts.fixed` and `/tmp/aiops-40/compute-stack.ts.fixed` (`cp`). The worktree's state with them back:

```
git status --short --untracked-files=all > /tmp/aiops-40/restore.txt 2>&1
sha256sum infra/lib/constructs/platform.ts /tmp/aiops-40/platform.ts.fixed infra/lib/compute-stack.ts /tmp/aiops-40/compute-stack.ts.fixed >> /tmp/aiops-40/restore.txt 2>&1
```

Exit codes: 0, 0.

Output (`/tmp/aiops-40/restore.txt`, whole; line ends trimmed: 0):

```
 M docs/50-implementations/m1-infra-baseline.md
 M docs/60-evidence/m1-infra-baseline.md
 M infra/lib/compute-stack.ts
 M infra/lib/constructs/platform.ts
?? infra/test/platform.test.ts
5c80522c8c30a840ea28ca10ce56a93c93cd53f78d719c64e416ada6fd616a5e  infra/lib/constructs/platform.ts
5c80522c8c30a840ea28ca10ce56a93c93cd53f78d719c64e416ada6fd616a5e  /tmp/aiops-40/platform.ts.fixed
38ad7e203c2439d9d2b0d003c13d9a8c46b2d2248d8fbb3717fa250a20b99093  infra/lib/compute-stack.ts
38ad7e203c2439d9d2b0d003c13d9a8c46b2d2248d8fbb3717fa250a20b99093  /tmp/aiops-40/compute-stack.ts.fixed
```

- **The first five lines** are `git status`: the two files are listed as changed again, beside the two reports and the new test file.
- **The four hash lines:** each of the two files has the hash of its `.fixed` copy.

The same test command, with the guard in place:

```
docker run --rm -e NO_COLOR=1 -e CDK_DISABLE_CLI_TELEMETRY=true -v "$PWD:/src:ro" node:24-bookworm-slim sh -exc 'node --version; env | grep -c "^AWS_" || true; ls -d ~/.aws || true; mkdir /w; cd /src; tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | tar -xf - -C /w; cd /w/infra; npm ci --no-audit --no-fund; set +e; npm test -- test/platform.test.ts; rc=$?; echo "npm test exit code: $rc"; exit $rc' > /tmp/aiops-40/v1-after.txt 2>&1
```

Exit code: 0.

Output (`/tmp/aiops-40/v1-after.txt`, whole; line ends trimmed: 0):

```
+ node --version
v24.24.0
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /root/.aws
ls: cannot access '/root/.aws': No such file or directory
+ true
+ mkdir /w
+ cd /src
+ tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .
+ tar -xf - -C /w
+ cd /w/infra
+ npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 313 packages in 4s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
+ set +e
+ npm test -- test/platform.test.ts

> sumo-sim-infra@0.1.0 test
> jest test/platform.test.ts

PASS test/platform.test.ts
  the simulation image platform and tasks.architecture (ticket #40)
    the repository’s sim/Dockerfile
      ✓ with ARM64 it is refused: it pins --platform=linux/amd64 (255 ms)
      ✓ with X86_64 it is accepted (574 ms)
      ✓ buildApp refuses it with ARM64, with a ConfigError that names the architecture, the file and the pin (33 ms)
    a platform pinned on the only FROM
      ✓ linux/arm64 with X86_64 is refused (16 ms)
      ✓ linux/amd64 with X86_64 is accepted (101 ms)
      ✓ linux/arm64 with ARM64 is accepted (91 ms)
      ✓ a lower-case from is read too: linux/arm64 with X86_64 is refused (25 ms)
    nothing to compare
      ✓ a Dockerfile with no platform is accepted with either architecture (181 ms)
      ✓ a build variable as the platform is accepted with either architecture (317 ms)
      ✓ a folder with no Dockerfile gives no error and no session task definition, as before (78 ms)
    only the last FROM counts
      ✓ a first stage on linux/arm64 and a last stage on linux/amd64 is accepted with X86_64 (75 ms)
      ✓ a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64 (13 ms)
      ✓ a commented-out FROM after the real one is ignored: accepted with X86_64 (75 ms)
      ✓ a commented-out FROM after the real one is ignored: refused with ARM64, naming linux/amd64 (15 ms)
    the platform is compared as written, by its first two parts
      ✓ linux/arm64/v8 with ARM64 is accepted (75 ms)
      ✓ linux/arm64/v8 with X86_64 is refused, naming linux/arm64/v8 in full (13 ms)
      ✓ linux/arm/v7 is refused with X86_64 (13 ms)
      ✓ linux/arm/v7 is refused with ARM64 (14 ms)
    continued lines
      ✓ a continued RUN whose next line starts with "from" is not a FROM: accepted with X86_64 (77 ms)
      ✓ a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64 (13 ms)
      ✓ a platform on the continuation line of a FROM is read: refused with X86_64 (13 ms)
      ✓ a platform on the continuation line of a FROM is read: accepted with ARM64 (77 ms)
      ✓ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64 (13 ms)
    CRLF line endings
      ✓ a pinned FROM is refused with X86_64, and the named platform holds no carriage return (13 ms)
      ✓ a pinned FROM is accepted with ARM64 (74 ms)
      ✓ a platform on the continuation line of a FROM is still read: refused with X86_64 (13 ms)

Test Suites: 1 passed, 1 total
Tests:       26 passed, 26 total
Snapshots:   0 total
Time:        2.756 s
Ran all test suites matching test/platform.test.ts.
+ rc=0
+ echo npm test exit code: 0
+ exit 0
npm test exit code: 0
```

### Type-check

Command (`npm run build` is `tsc --noEmit`):

```
docker run --rm -e NO_COLOR=1 -v "$PWD:/src:ro" node:24-bookworm-slim sh -exc 'node --version; mkdir /w; cd /src; tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | tar -xf - -C /w; cd /w/infra; npm ci --no-audit --no-fund; npm run build' > /tmp/aiops-40/typecheck.txt 2>&1
```

Exit code: 0.

Output (`/tmp/aiops-40/typecheck.txt`, whole; line ends trimmed: 0):

```
+ node --version
v24.24.0
+ mkdir /w
+ cd /src
+ tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .
+ tar -xf - -C /w
+ cd /w/infra
+ npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 313 packages in 4s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
+ npm run build

> sumo-sim-infra@0.1.0 build
> tsc --noEmit

```

### All suites and `cdk synth` (`infra/scripts/ci-local.sh`)

Command:

```
bash infra/scripts/ci-local.sh > /tmp/aiops-40/v2.txt 2>&1
```

Exit code: 0.

Output (`/tmp/aiops-40/v2.txt`, whole; line ends trimmed: 2):

```
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:115c0283a4266dd3efe6c0cd3841738842d8fd66fb8b4fd2eebbaee2ff7d27b8
$ docker run --rm -v /home/ubuntu/.aiops/worktrees/m1-fix:/src:ro -v sumo-sim-ci-local-3783721:/w node:24-bookworm-slim sh -ec
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 313 packages in 13s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-3783721:/w -w /w/infra node:24-bookworm-slim sh -exc
  node --version
  npm --version
  env | grep -c "^AWS_" || true
  ls -d ~/.aws || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
+ node --version
v24.24.0
+ npm --version
11.21.3
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /root/.aws
ls: cannot access '/root/.aws': No such file or directory
+ true
+ npm test

> sumo-sim-infra@0.1.0 test
> jest

PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (5 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (4 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1) (1 ms)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (2 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7) (1 ms)
    ✓ no top-level state after Mode reads $states.input.study_id (1 ms)
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (1 ms)
    ✓ both Announce states write the counts the alert rules read (R6.6) (2 ms)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed (2 ms)
    ✓ both RunTask states retry the RunTask call errors, ECS throttling included (R8.2; design §6)
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12) (1 ms)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data (1 ms)
    ✓ the file holds no account id, Region or account-bearing ARN (1 ms)

PASS test/config.test.ts
  stage config
    ✓ the fixture validates (6 ms)
    ✓ the committed dev config validates and carries the answers from the spec review (5 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2) (1 ms)
    ✓ us-east-1 is refused (R1.6)
    ✓ account: a wrong or missing value fails with the field named (case 0) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 1)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9) (1 ms)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    ✓ github.ownerId: a wrong or missing value fails with the field named (case 12) (1 ms)
    ✓ github.ownerId: a wrong or missing value fails with the field named (case 13)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 14)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 15) (1 ms)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 16)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 17)
    ✓ github.ownerId: a wrong or missing value fails with the field named (case 18) (1 ms)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 19)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 20)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 21)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 22) (1 ms)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 23)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 24)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 25) (1 ms)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 26)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 27)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 28)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 29)
    ✓ budget.email: a wrong or missing value fails with the field named (case 30)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 31)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 32) (1 ms)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 33)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    ✓ every problem is reported at once, not only the first
    ✓ loadConfig refuses a file whose stage field differs from its name (10 ms)
  the study runner config (M4 design §8)
    ✓ dev carries the workflow defaults and no separate alert address (1 ms)
    ✓ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60
    ✓ refuses a margin under 60 s (1 ms)
    ✓ refuses a margin over half the timeout
    ✓ refuses a tolerance over 100
    ✓ refuses six Spot retries (1 ms)
    ✓ refuses a retention CloudWatch lacks
    ✓ refuses a zero cap
    ✓ refuses an unknown workflow field
    ✓ refuses no workflow block (1 ms)
    ✓ refuses a bad alert address
    ✓ alerts.email and budget.email both null are refused: no one would get the alerts
    ✓ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)

PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (497 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (21 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and GitHub’s immutable sub, repo:<owner>@<id>/<repo>@<id>:environment:dev (R6.3) (11 ms)
    ✓ the committed dev config gives the subject GitHub reports for this repository
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (12 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (14 ms)

PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (3 ms)
    ✓ a name part with upper case, spaces or underscores is refused (8 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens
    ✓ the bucket name is sumo-sim-<account>-<region>
    ✓ project tags carry project, stage and owner from config (2 ms)
    ✓ applyTags reaches a resource deep in the tree (575 ms)

PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (5 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (4 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (2 ms)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (8 ms)

  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>
    scenario: struct<libraries:map<string,string>,generated:map<string,string>,calibrated:boolean,condition_window_s:array<bigint>,deliveries_planned:bigint,deliveries_due:bigint,closed_edge_crossings:bigint,closed_lanes:array<string>,sublane_params_active:boolean,fleet_mass_unknown:array<string>>

      at Object.<anonymous> (test/glue-table.test.ts:162:13)

PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (617 ms)
    ✓ an unknown type fails synthesis with the file and the column named (13 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (2 ms)
    ✓ no schema files and no run-record schema → no tables (32 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (27 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    ✓ a recursive $ref fails instead of looping
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (3 ms)
    ✓ every runs column type in the real run record, printed for review (16 ms)

PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (7 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (5 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (1 ms)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (1 ms)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (61 ms)

PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (6 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (4 ms)
    ✓ with no account in config, the bucket name takes the deploying account (93 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (2 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (84 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3) (1 ms)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4)
    ✓ outputs name the bucket, database and workgroup (1 ms)

PASS test/jsonata.test.ts
  the Spot path (P12)
    ✓ Catch output: StopCode SpotInterruption (5 ms)
    ✓ Catch output: stopCode SpotInterruption (1 ms)
    ✓ Catch output: EssentialContainerExited (exit 7) (1 ms)
    ✓ Catch output: States.Timeout
    ✓ Catch output: AmazonECS.Unknown with no Cause
    ✓ Catch output: a Cause that is not JSON (1 ms)
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (386 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (506 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (1 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (2 ms)
    ✓ the first child state follows SpotEnabled (1 ms)
  Mode (D8, R1.3, R7.7)
    ✓ start (2 ms)
    ✓ rerun -a2 (2 ms)
    ✓ rerun -a12 (1 ms)
    ✓ publish -a3 (2 ms)
    ✓ publish -a10 (1 ms)
    ✓ id ending in -a with no digits (1 ms)
    ✓ 64-character id (1 ms)
    ✓ missing id (1 ms)
    ✓ null id
    ✓ numeric id
    ✓ id ending in -a2
    ✓ id with a quote (1 ms)
    ✓ upper-case id
    ✓ 65-character id
    ✓ another name (1 ms)
    ✓ name <id>-a
    ✓ name <id>-a2x (1 ms)
    ✓ name of a longer id
    ✓ name shorter than the id (1 ms)
    ✓ name <id>-a0 (1 ms)
    ✓ name <id>-a1
    ✓ name <id>-a01 (1 ms)
    ✓ publish_only "true"
    ✓ publish_only false (1 ms)
    ✓ publish_only with variants_key (1 ms)
    ✓ bare name with variants_key (1 ms)
    ✓ bare name with publish_only
    ✓ -a7 with a start input (1 ms)
    ✓ -a2 with the -a3 list (2 ms)
    ✓ -a2 with the full list (1 ms)
    ✓ -a2 with another study's list (1 ms)
    ✓ -a2 with a null variants_key (1 ms)
    ✓ -a2 with a numeric variants_key (1 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (2 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4) (1 ms)
    ✓ PartitionErrors?: no Errors
    ✓ PartitionErrors?: empty Errors (1 ms)
    ✓ PartitionErrors?: AlreadyExists only
    ✓ PartitionErrors?: another code
    ✓ PartitionErrors?: both (1 ms)
    ✓ Announce turns $summary into the event detail with numeric counts and the right status
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs (1 ms)

PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (923 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (128 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (102 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (99 ms)

PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1237 ms)
    ✓ a NAT gateway is caught (1 ms)
    ✓ an internet gateway, its attachment and an egress-only gateway are caught (6 ms)
    ✓ a public subnet is caught (1 ms)
    ✓ a default route, IPv4 or IPv6, is caught
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (1 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (1 ms)
    ✓ ingress into the task security group is caught, inline or as its own resource
    ✓ endpoint ingress other than 443 from a security group is caught
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught (1 ms)
    ✓ egress to 0.0.0.0/0 or ::/0 is caught
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation

PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (6 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (4 ms)
    ✓ the task log group keeps 14 days (R5.1) (1 ms)
    ✓ only this account’s ECS tasks may assume the task and execution roles (1 ms)
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (2 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (132 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (124 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (109 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (94 ms)
    ✓ outputs give the cluster, log group and task definitions (1 ms)

  console.log
    lambdas/expand/Dockerfile: 124 files, 688449 bytes staged

      at Object.<anonymous> (test/workflow.test.ts:292:17)

  console.log
    lambdas/summary/Dockerfile: 124 files, 688449 bytes staged

      at Object.<anonymous> (test/workflow.test.ts:292:17)

PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (4 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (1 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (225 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (526 ms)
    ✓ names start with the project prefix (R8.6) (1 ms)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (1 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (1 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (5 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (3 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9)
    ✓ the topic emails the alert address, and only the three rules may publish to it (1 ms)
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (1 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (181 ms)
    ✓ the outputs the sim command reads (1 ms)

PASS test/platform.test.ts
  the simulation image platform and tasks.architecture (ticket #40)
    the repository’s sim/Dockerfile
      ✓ with ARM64 it is refused: it pins --platform=linux/amd64 (359 ms)
      ✓ with X86_64 it is accepted (791 ms)
      ✓ buildApp refuses it with ARM64, with a ConfigError that names the architecture, the file and the pin (36 ms)
    a platform pinned on the only FROM
      ✓ linux/arm64 with X86_64 is refused (18 ms)
      ✓ linux/amd64 with X86_64 is accepted (105 ms)
      ✓ linux/arm64 with ARM64 is accepted (108 ms)
      ✓ a lower-case from is read too: linux/arm64 with X86_64 is refused (18 ms)
    nothing to compare
      ✓ a Dockerfile with no platform is accepted with either architecture (183 ms)
      ✓ a build variable as the platform is accepted with either architecture (325 ms)
      ✓ a folder with no Dockerfile gives no error and no session task definition, as before (80 ms)
    only the last FROM counts
      ✓ a first stage on linux/arm64 and a last stage on linux/amd64 is accepted with X86_64 (77 ms)
      ✓ a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64 (13 ms)
      ✓ a commented-out FROM after the real one is ignored: accepted with X86_64 (78 ms)
      ✓ a commented-out FROM after the real one is ignored: refused with ARM64, naming linux/amd64 (14 ms)
    the platform is compared as written, by its first two parts
      ✓ linux/arm64/v8 with ARM64 is accepted (75 ms)
      ✓ linux/arm64/v8 with X86_64 is refused, naming linux/arm64/v8 in full (13 ms)
      ✓ linux/arm/v7 is refused with X86_64 (13 ms)
      ✓ linux/arm/v7 is refused with ARM64 (16 ms)
    continued lines
      ✓ a continued RUN whose next line starts with "from" is not a FROM: accepted with X86_64 (76 ms)
      ✓ a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64 (15 ms)
      ✓ a platform on the continuation line of a FROM is read: refused with X86_64 (13 ms)
      ✓ a platform on the continuation line of a FROM is read: accepted with ARM64 (78 ms)
      ✓ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64 (14 ms)
    CRLF line endings
      ✓ a pinned FROM is refused with X86_64, and the named platform holds no carriage return (13 ms)
      ✓ a pinned FROM is accepted with ARM64 (75 ms)
      ✓ a platform on the continuation line of a FROM is still read: refused with X86_64 (17 ms)

PASS test/app.test.ts
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (147 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    ✓ every stack passes every guardrail (R9.1) (3 ms)
    ✓ no stack needs a context lookup (R1.5) (1 ms)
    ✓ every stack uses the project qualifier sumosim (OQ-2)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (1920 ms)

Test Suites: 15 passed, 15 total
Tests:       268 passed, 268 total
Snapshots:   0 total
Time:        4.203 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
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

15 suites and 268 tests pass. One suite and 26 tests are new (`test/platform.test.ts`); no existing test file is changed. `cdk synth -c stage=dev` succeeds: `dev.json` has `X86_64`, and `sim/Dockerfile` pins `linux/amd64`.

### The smoke and Lambda base images

Commands, on the agent host, with no network use:

```
docker image inspect python:3.12-slim --format '{{json .RepoDigests}} {{.Os}}/{{.Architecture}} {{json .Descriptor}}' > /tmp/aiops-40/images.txt 2>&1
docker image ls --tree python:3.12-slim >> /tmp/aiops-40/images.txt 2>&1
docker image ls --format '{{.Repository}}:{{.Tag}} {{.ID}}' >> /tmp/aiops-40/images.txt 2>&1
```

Exit codes: 0, 0, 0.

Output (`/tmp/aiops-40/images.txt`, whole; line ends trimmed: 9):

```
["python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"] linux/amd64 {"mediaType":"application/vnd.oci.image.index.v1+json","digest":"sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016","size":10373}
WARNING: This output is designed for human readability. For machine-readable output, please use --format.
IMAGE                   ID             DISK USAGE   CONTENT SIZE   EXTRA
python:3.12-slim        5b5fe805d367        179MB         45.4MB
├─ linux/amd64          4a68d3169325        177MB         43.3MB
├─ linux/arm/v5         3f059b963e35           0B             0B
├─ linux/arm/v7         396d12c50697           0B             0B
├─ linux/arm64/v8       d85015f061f0           0B             0B
├─ linux/386            e135dd05bcfc           0B             0B
├─ linux/ppc64le        916d9f5fca00           0B             0B
├─ linux/riscv64        7f4e4d01586c           0B             0B
└─ linux/s390x          77346265aa7a           0B             0B

simkit:ci 5acf6b9e69b0
simkit:dev 5acf6b9e69b0
node:24-bookworm-slim 115c0283a426
python:3.12-slim 5b5fe805d367
```

- **Line 1** is the first command: the digest that `infra/smoke/Dockerfile` and `sim/Dockerfile` pin is an OCI image index (`application/vnd.oci.image.index.v1+json`).
- **The tree** is the second command: that index lists eight platforms, among them `linux/amd64` and `linux/arm64/v8`. Only `linux/amd64` has content in the store.
- **The last four lines** are the third command: every image in the store. The Lambda Python base image is not among them, so its digest could not be inspected here.

### Extra: `cdk synth` with `ARM64`, in a copy of `dev.json`

`sed` changes `tasks.architecture` in the container's copy only. The worktree's `infra/config/dev.json` is untouched.

Command:

```
docker run --rm -e NO_COLOR=1 -e CDK_DISABLE_CLI_TELEMETRY=true -v "$PWD:/src:ro" node:24-bookworm-slim sh -exc 'node --version; env | grep -c "^AWS_" || true; ls -d ~/.aws || true; mkdir /w; cd /src; tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | tar -xf - -C /w; cd /w/infra; npm ci --no-audit --no-fund; grep architecture config/dev.json; sed -i "s/\"architecture\": \"X86_64\"/\"architecture\": \"ARM64\"/" config/dev.json; grep architecture config/dev.json; set +e; npx cdk synth --quiet -c stage=dev; echo "cdk synth exit code: $?"; ls -A cdk.out; echo "ls exit code: $?"' > /tmp/aiops-40/synth-arm64.txt 2>&1
```

Exit code: 0 (the container's last command is an `echo`). `cdk synth` itself exits 1, as the output shows.

Output (`/tmp/aiops-40/synth-arm64.txt`, whole; line ends trimmed: 0):

```
+ node --version
v24.24.0
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /root/.aws
ls: cannot access '/root/.aws': No such file or directory
+ true
+ mkdir /w
+ cd /src
+ + tar -xf - -C /w
tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .
+ cd /w/infra
+ npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 313 packages in 4s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
+ grep architecture config/dev.json
+ sed -i s/"architecture": "X86_64"/"architecture": "ARM64"/ config/dev.json
    "architecture": "X86_64",
+ grep architecture config/dev.json
+ set +e
+ npx cdk synth --quiet -c stage=dev
    "architecture": "ARM64",
sumo-sim: the stage config is not valid:
config/dev.json: tasks.architecture: is ARM64 (linux/arm64) but /w/sim/Dockerfile pins --platform=linux/amd64 on its last FROM: the image would be built for that platform, and the tasks would stop at start ("exec format error")
npx ts-node --prefer-ts-exts bin/sumo-sim.ts: Subprocess exited with error 1
cdk synth exit code: 1
+ echo cdk synth exit code: 1
+ ls -A cdk.out
+ echo ls exit code: 0
asset.d156937d91cdebd9326cec55a8297ec9d4d559e207a5ea22f3e32f527906c91a
asset.f178182c7c3aac6ad18bdaae53a2d38f72b2cf690d17b9efa635c7ce37f77d71
ls exit code: 0
```

`cdk.out` holds two staged `asset.*` folders and no template.

### Extra: each reading rule broken in turn

The script below changes one piece of `infra/lib/constructs/platform.ts` at a time, in the container's copy only, runs `test/platform.test.ts`, and lists the tests that fail.

The script (`/tmp/aiops-40/mutate.js`):

```
// Throwaway (ticket #40): breaks one reading rule of the guard at a time, in the container's copy only,
// and lists the tests in test/platform.test.ts that then fail. Run from /w/infra.
const fs = require('node:fs');
const { spawnSync } = require('node:child_process');

const file = 'lib/constructs/platform.ts';
const original = fs.readFileSync(file, 'utf8');
const mutations = [
  ['comment and blank lines are kept', "if (/^\\s*(?:#|$)/.test(line)) continue;", ''],
  ['comment lines are kept (blank lines still dropped)', "/^\\s*(?:#|$)/", '/^\\s*$/'],
  ['blank lines are kept (comment lines still dropped)', "/^\\s*(?:#|$)/", '/^\\s*#/'],
  ['continuations are not joined', "continued = text !== line;", 'continued = false;'],
  ['a blank after the backslash ends the continuation', "/\\\\[ \\t]*$/", '/\\\\$/'],
  ['lines are split on LF only', "split(/\\r?\\n/)", "split('\\n')"],
  ['FROM is matched in upper case only', "/^\\s*FROM(?:\\s|$)/i", '/^\\s*FROM(?:\\s|$)/'],
  ['the first FROM is taken, not the last', ').pop();', ').shift();'],
  ['a build variable is compared like a literal', " || pinned.startsWith('$')", ''],
  ['the whole value is compared, not its first two parts', ".split('/').slice(0, 2).join('/')", ''],
  ['every literal pin is accepted', '=== wanted) return;', '!== undefined) return;'],
];

let bad = 0;
for (const [name, from, to] of mutations) {
  if (!original.includes(from)) {
    console.log(`MUTATION NOT APPLIED (text not found): ${name}`);
    bad += 1;
    continue;
  }
  fs.writeFileSync(file, original.replace(from, () => to));
  const run = spawnSync('npx', ['jest', 'test/platform.test.ts'], { encoding: 'utf8', env: { ...process.env, NO_COLOR: '1' } });
  const out = `${run.stdout}\n${run.stderr}`;
  const failed = out.split('\n').filter((l) => /^\s+✕ /.test(l)).map((l) => l.trim().replace(/ \(\d+ ms\)$/, ''));
  const totals = out.split('\n').find((l) => l.startsWith('Tests:')) ?? '(no totals line)';
  console.log(`\n== ${name}: jest exit ${run.status}; ${totals.trim()}`);
  for (const f of failed) console.log(`   ${f}`);
  if (failed.length === 0) {
    console.log('   NO TEST FAILED');
    bad += 1;
  }
}
fs.writeFileSync(file, original);
console.log(`\nmutations with no failing test, or not applied: ${bad}`);
```

Command:

```
docker run --rm -e NO_COLOR=1 -e CDK_DISABLE_CLI_TELEMETRY=true -v "$PWD:/src:ro" -v /tmp/aiops-40/mutate.js:/m/mutate.js:ro node:24-bookworm-slim sh -ec 'mkdir /w; cd /src; tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | tar -xf - -C /w; cd /w/infra; npm ci --no-audit --no-fund >/dev/null 2>&1; node /m/mutate.js' > /tmp/aiops-40/mutations.txt 2>&1
```

Exit code: 0.

Output (`/tmp/aiops-40/mutations.txt`, whole; line ends trimmed: 0):

```

== comment and blank lines are kept: jest exit 1; Tests:       1 failed, 25 passed, 26 total
   ✕ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64

== comment lines are kept (blank lines still dropped): jest exit 1; Tests:       1 failed, 25 passed, 26 total
   ✕ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64

== blank lines are kept (comment lines still dropped): jest exit 1; Tests:       1 failed, 25 passed, 26 total
   ✕ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64

== continuations are not joined: jest exit 1; Tests:       5 failed, 21 passed, 26 total
   ✕ a continued RUN whose next line starts with "from" is not a FROM: accepted with X86_64
   ✕ a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64
   ✕ a platform on the continuation line of a FROM is read: refused with X86_64
   ✕ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64
   ✕ a platform on the continuation line of a FROM is still read: refused with X86_64

== a blank after the backslash ends the continuation: jest exit 1; Tests:       1 failed, 25 passed, 26 total
   ✕ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64

== lines are split on LF only: jest exit 1; Tests:       1 failed, 25 passed, 26 total
   ✕ a platform on the continuation line of a FROM is still read: refused with X86_64

== FROM is matched in upper case only: jest exit 1; Tests:       1 failed, 25 passed, 26 total
   ✕ a lower-case from is read too: linux/arm64 with X86_64 is refused

== the first FROM is taken, not the last: jest exit 1; Tests:       2 failed, 24 passed, 26 total
   ✕ a first stage on linux/arm64 and a last stage on linux/amd64 is accepted with X86_64
   ✕ a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64

== a build variable is compared like a literal: jest exit 1; Tests:       1 failed, 25 passed, 26 total
   ✕ a build variable as the platform is accepted with either architecture

== the whole value is compared, not its first two parts: jest exit 1; Tests:       1 failed, 25 passed, 26 total
   ✕ linux/arm64/v8 with ARM64 is accepted

== every literal pin is accepted: jest exit 1; Tests:       14 failed, 12 passed, 26 total
   ✕ with ARM64 it is refused: it pins --platform=linux/amd64
   ✕ buildApp refuses it with ARM64, with a ConfigError that names the architecture, the file and the pin
   ✕ linux/arm64 with X86_64 is refused
   ✕ a lower-case from is read too: linux/arm64 with X86_64 is refused
   ✕ a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64
   ✕ a commented-out FROM after the real one is ignored: refused with ARM64, naming linux/amd64
   ✕ linux/arm64/v8 with X86_64 is refused, naming linux/arm64/v8 in full
   ✕ linux/arm/v7 is refused with X86_64
   ✕ linux/arm/v7 is refused with ARM64
   ✕ a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64
   ✕ a platform on the continuation line of a FROM is read: refused with X86_64
   ✕ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64
   ✕ a pinned FROM is refused with X86_64, and the named platform holds no carriage return
   ✕ a platform on the continuation line of a FROM is still read: refused with X86_64

mutations with no failing test, or not applied: 0
```

Every one of the eleven changes makes at least one test fail.

### Extra: how Docker reads a continued `FROM`

The Dockerfile (`/tmp/aiops-40/dockerread/Dockerfile`), shown with `cat -A`, which marks each line end with `$`. Line 1 ends in a backslash and a space; a comment line and an empty line follow:

```
FROM \ $
# a comment line inside the continued FROM$
$
  --platform=linux/arm64 scratch$
COPY Dockerfile /Dockerfile$
```

Commands:

```
docker build --network none --platform linux/amd64 -t aiops-40-dockerread:tmp /tmp/aiops-40/dockerread > /tmp/aiops-40/dockerread.txt 2>&1
docker image inspect aiops-40-dockerread:tmp --format '{{.Os}}/{{.Architecture}}' >> /tmp/aiops-40/dockerread.txt 2>&1
```

Exit codes: 0, 0.

Output (`/tmp/aiops-40/dockerread.txt`, whole; line ends trimmed: 1; carriage returns shown as line ends: 2):

```
DEPRECATED: The legacy builder is deprecated and will be removed in a future release.
            Install the buildx component to build images with BuildKit:
            https://docs.docker.com/go/buildx/

Sending build context to Docker daemon  2.048kB

[WARNING]: Empty continuation line found in: FROM   --platform=linux/arm64 scratch
[WARNING]: Empty continuation lines will become errors in a future release.
Step 1/2 : FROM   --platform=linux/arm64 scratch
 --->
Step 2/2 : COPY Dockerfile /Dockerfile
 ---> 15f10c7e515c
Successfully built 15f10c7e515c
Successfully tagged aiops-40-dockerread:tmp
linux/amd64
```

- **`Step 1/2`** shows the reading: Docker joined line 1 with line 4, across the blank after the backslash, the comment line and the empty line. It warns about the empty line, and says a future release will refuse it.
- **The last line** is the built image's platform. It is `linux/amd64`, although this `FROM` pins `linux/arm64`. Here the base is the empty `scratch` image and the builder is the legacy one; why the pin did not take was not looked into. This run is evidence for how the lines are read, and for nothing else: it does not show what a pin does to a build.

### Extra: a build with a pinned `FROM`

The first run of this ticket tried one more build, to see what a `--platform` on `FROM` does to the image. It was left out of this section at first.

The Dockerfile (`/tmp/aiops-40/dockerpin/Dockerfile`; `/tmp/aiops-40/dockerpin-dockerfile.txt` is a copy with the same bytes). Its `FROM` is the one on line 4 of `sim/Dockerfile`, which pins `linux/amd64`:

```
FROM --platform=linux/amd64 python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
COPY Dockerfile /Dockerfile
```

Commands. The build asks for `linux/arm64`:

```
docker build --network none --platform linux/arm64 -t aiops-40-dockerpin:tmp /tmp/aiops-40/dockerpin > /tmp/aiops-40/dockerpin.txt 2>&1
docker image inspect aiops-40-dockerpin:tmp --format '{{.Os}}/{{.Architecture}}' >> /tmp/aiops-40/dockerpin.txt 2>&1
```

The exit codes were not kept. The output shows that both commands succeeded: the build ends with `Successfully tagged`, and the second command printed the image's platform.

Output (`/tmp/aiops-40/dockerpin.txt`, whole; line ends trimmed: 0; carriage returns shown as line ends: 2):

```
DEPRECATED: The legacy builder is deprecated and will be removed in a future release.
            Install the buildx component to build images with BuildKit:
            https://docs.docker.com/go/buildx/

Sending build context to Docker daemon  2.048kB

Step 1/2 : FROM --platform=linux/amd64 python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
 ---> 5b5fe805d367
Step 2/2 : COPY Dockerfile /Dockerfile
 ---> 9b8a0dcdd0b6
Successfully built 9b8a0dcdd0b6
Successfully tagged aiops-40-dockerpin:tmp
linux/amd64
```

- **`Step 1/2`** takes the base from the store: `5b5fe805d367` is the `python:3.12-slim` listed under "The smoke and Lambda base images".
- **The last line** is the built image's platform. It is `linux/amd64`, although the build asked for `linux/arm64`.

**What this shows, and what it does not.** The result agrees with the ticket's statement, that a `--platform` on `FROM` decides the stage's platform whatever the build asks for. It does not prove it.
- **Nothing to compare it with.** The same build without the pin could not be compared on this host: the builder is the legacy one (the `DEPRECATED` lines), and the store holds only the `linux/amd64` content of this base (the tree under "The smoke and Lambda base images"). So this build may give `linux/amd64` on this host with or without the pin.
- **The build in the block above does not settle it either.** There the `FROM` pins `linux/arm64`, the build asks for `linux/amd64`, and the image is `linux/amd64` too. In the two builds the image is `linux/amd64`, once with the pin and once against it.

### After the two Docker builds

The images the two builds tagged, `aiops-40-dockerread:tmp` and `aiops-40-dockerpin:tmp`, were removed afterwards. The store, listed again after the review:

```
docker image ls --format '{{.Repository}}:{{.Tag}} {{.ID}}' > /tmp/aiops-40/images-after.txt 2>&1
```

Exit code: 0.

Output (`/tmp/aiops-40/images-after.txt`, whole; line ends trimmed: 0):

```
simkit:ci 5acf6b9e69b0
simkit:dev 5acf6b9e69b0
node:24-bookworm-slim 115c0283a426
python:3.12-slim 5b5fe805d367
```

Neither image is in it. These are the four images, with the same ids, that end the output under "The smoke and Lambda base images".

## Ticket #73: the platform guard's tests pin its stated rules (29 Dec 2026)

Run on the agent host, in the AIOps loop, on 29 Dec 2026 (UTC), in the batch's worktree `/home/ubuntu/.aiops/worktrees/m1-fix-2` (branch `aiops/m1-fix-2`) at head `e2571d8`. When block 73-1 ran, before any edit, the head was also `origin/main`. `origin/main` has moved since, and the head has not (block 73-14). The ticket's change was uncommitted. Its code is in two files, `infra/lib/constructs/platform.ts` and `infra/test/platform.test.ts` (blocks 73-6 and 73-13). No Dockerfile was built. Node runs only in the `node:24-bookworm-slim` container, as Node v24.24.0 (line 2 of the outputs of blocks 73-8, 73-9 and 73-12, and line 30 of block 73-10's). Every command ran from the worktree's root with its output redirected to a file under `/tmp/aiops-73-r1/`, a folder made for this job. Each output block below is one such file, whole, put here by a script. One file is not shown whole, and block 73-3 says which parts of it are shown.

**No AWS call was made.** What shows it, and what rests on reading the commands:
- **Read from the commands:** no command of this section is an `aws` or a `sim` command, and none passes a container an `AWS_` variable.
- **Shown by an output:** the containers of blocks 73-8 and 73-12 print the count of `AWS_` variables, which is 0 (line 5 of each output). The test container inside block 73-10 prints it too, and it is 0 (line 35 of its output); that container has no `~/.aws` folder (line 38).
- **Not shown:** the command of block 73-9 prints no such count. It passes the container one variable, `NO_COLOR`. The first container of `infra/scripts/ci-local.sh`, which runs `npm ci` in blocks 73-3 and 73-10, prints no count either.
- **The network.** A container that runs `npm ci` itself runs with the network on: those of blocks 73-8, 73-9 and 73-12, and the first container of `infra/scripts/ci-local.sh` (lines 4 to 8 of block 73-10's output). The second container of `infra/scripts/ci-local.sh`, which runs the tests and `cdk synth`, runs with `--network none` (line 21 of block 73-10's output). In blocks 73-8 and 73-12 jest runs in a container that has the network on. That `npm ci`, `tsc` and jest call no AWS service there is read from what they are, and no output shows it.

**Who ran what, and when.** Who ran a command is the statement of this job's briefs: `kiro-orchestrator` ran blocks 73-1 to 73-4, 73-6, 73-11, 73-13 and 73-14 and wrote the script of block 73-7, and `kiro-fix-lead` ran blocks 73-5, 73-8 to 73-10 and 73-12 as they are shown here. For block 73-14 it is the statement of this writing's brief. For every other block and for the script it is the statement of the briefs from which this section was written before. Those briefs were not read for this writing, which keeps what the third writing says of them. The times are the files' own, listed under "The files' times" at this section's end. The order was:
- blocks 73-1, 73-2 and 73-3 before any edit (block 73-2 shows the worktree unchanged at 04:31:40, and block 73-3 ran from 04:31:49 to 04:32:21);
- block 73-4, at 04:37:30;
- the edits. The two code files were last written at 06:04:07 (`platform.ts`) and 07:18:14 (`platform.test.ts`), and the script of block 73-7 at 06:27:26. The two commands under block 73-3 that show parts of its file ran at 05:16:33;
- the runs that are shown here: block 73-8 (its output was last written at 07:20:12), block 73-12 (07:20:43), block 73-9 (07:20:57) and block 73-10 (07:21:38);
- block 73-5 (07:21:46), and blocks 73-6, 73-11 and 73-13 (07:22:52);
- block 73-14 (07:47:03), after every run above and after this section's third writing.

**This section was written four times, after three rounds of runs.** What happened in each round, and after it, is the statement of this job's briefs. `kiro-reviewer` is a read-only agent (`.kiro/agents/kiro-reviewer.json`, its description), and by this writing's brief it changed no file. It reported findings, and the code, the tests and the documents were then changed to answer them.
- **The first round** was made on the code as it was before a review inside Kiro, and this section was first written from it.
- **The second round.** After the first writing the code and the tests were changed to answer the findings of the review's first pass. Every run of blocks 73-5 to 73-13 was made again, on the code as it then was, and this section was written a second time.
- **The third round.** After the second writing one line of the test file, line 336, was changed to answer nit N2 of the review's last pass (M1's report has N2 under "Ticket #73 (29 Dec 2026)", "Review inside Kiro: what it found"). Every run of blocks 73-5 to 73-13 was made again, on the code as it ends, and this section was written a third time.
- **The fourth writing, this one, follows no round of runs.** No run of blocks 73-1 to 73-13 was made again for it. By this writing's brief no code changed since the third writing, and the list of times agrees: the two code files were last written before the third round's first output (see "The files' times"). This writing corrects words of this section and adds block 73-14, whose three files were made after the third writing.
- **Of the three rounds this section shows the third only,** and block 73-14 after it. No output of the first or of the second round is shown here.
- **Not made again in the second or the third round:** blocks 73-1 to 73-4 and the two parts of block 73-3's file. Blocks 73-1 to 73-3 are of before any edit, and block 73-4 holds the head's two files.
- **Not written again for the third round:** the script of block 73-7. It was last written at 06:27:26, and its hash is line 2 of block 73-5.
- **Made again by `kiro-doc-writer` for this fourth writing:** the comparison under block 73-4, and the list under "The files' times". Both were made after block 73-14's files were.
- **The two documents during the third round.** M1's report and this file held their second writing while blocks 73-5 to 73-13 ran, and block 73-6 lists both as changed. By the third writing of this section, `kiro-doc-writer` read their times before that writing, with `ls -la --time-style=full-iso`: both were last written at 06:57, before the third round's first run. That output is not shown here, and it was not read for this writing.

**What the script changes in the output:** spaces and tabs at line ends are removed, on 2 lines in all (each block gives its own count), because `git diff --check` must print nothing. Nothing else is changed. None of the files holds a carriage return or an ANSI colour code. Where a shell trace (`+ ...`) and a command's output went to the same file at once, their lines are in the order the file has them.

### Before any edit: the head, the worktree, and all suites

**Block 73-1.** The head commit and `origin/main`:

```
git rev-parse HEAD origin/main > /tmp/aiops-73-r1/00-head-before.txt 2>&1; echo "exit $?" >> /tmp/aiops-73-r1/00-head-before.txt
```

Exit code: 0 (the file's last line).

Output (`/tmp/aiops-73-r1/00-head-before.txt`, whole; line ends trimmed: 0):

```
e2571d8862373c1509198e50334893a950bc950f
e2571d8862373c1509198e50334893a950bc950f
exit 0
```

The two names gave the same commit when this ran, at 04:31:40, before any edit. `origin/main` has moved since: block 73-14 shows where the two names stand after the last run.

**Block 73-2.** The worktree's state:

```
git status --short --untracked-files=all > /tmp/aiops-73-r1/00-status-before.txt 2>&1; echo "exit $?" >> /tmp/aiops-73-r1/00-status-before.txt
```

Exit code: 0 (the file's only line).

Output (`/tmp/aiops-73-r1/00-status-before.txt`, whole; line ends trimmed: 0):

```
exit 0
```

`git status` printed nothing: no file was changed and none was untracked.

**Block 73-3.** All suites and `cdk synth`, on the head's files:

```
date -u > /tmp/aiops-73-r1/01-ci-before.date; bash infra/scripts/ci-local.sh > /tmp/aiops-73-r1/01-ci-before.txt 2>&1; echo $? > /tmp/aiops-73-r1/01-ci-before.exit; date -u >> /tmp/aiops-73-r1/01-ci-before.date
```

Exit code: 0 (`/tmp/aiops-73-r1/01-ci-before.exit` holds `0`).

The two `date -u` lines (`/tmp/aiops-73-r1/01-ci-before.date`, whole; line ends trimmed: 0):

```
Tue Dec 29 04:31:49 UTC 2026
Tue Dec 29 04:32:21 UTC 2026
```

`/tmp/aiops-73-r1/01-ci-before.txt` has 420 lines and is not shown whole. Two parts of it are shown, 37 of its lines, each part taken from it by a command of its own. Its other 383 lines are not in this file; among them are the two lines that end in a blank, 4 and 21. Block 73-10 shows the same command's output whole, as it was after the change.

The first part is every line that starts with `PASS`, `FAIL`, `Test Suites:` or `Tests:`, with its line number:

```
grep -n -e "^PASS" -e "^FAIL" -e "^Test Suites:" -e "^Tests:" /tmp/aiops-73-r1/01-ci-before.txt > /tmp/aiops-73-r1/08-before-lines.txt 2>&1; echo $? > /tmp/aiops-73-r1/08-before-lines.exit
```

Exit code: 0 (`/tmp/aiops-73-r1/08-before-lines.exit` holds `0`).

Output (`/tmp/aiops-73-r1/08-before-lines.txt`, whole; line ends trimmed: 0):

```
45:PASS test/config.test.ts
106:PASS test/asl.test.ts
123:PASS test/naming.test.ts
132:PASS test/cost.test.ts
141:PASS test/bootstrap.test.ts
168:PASS test/glue-table.test.ts
186:PASS test/network.test.ts
200:PASS test/data.test.ts
213:PASS test/jsonata.test.ts
274:PASS test/guardrails.test.ts
291:PASS test/capacity.test.ts
298:PASS test/compute.test.ts
326:PASS test/workflow.test.ts
345:PASS test/platform.test.ts
381:PASS test/app.test.ts
396:Test Suites: 15 passed, 15 total
397:Tests:       268 passed, 268 total
```

Before any edit, 15 suites and 268 tests passed. No line starts with `FAIL`.

The second part is the file's last 20 lines, 401 to 420:

```
tail -n 20 /tmp/aiops-73-r1/01-ci-before.txt > /tmp/aiops-73-r1/07-before.tail; echo $? > /tmp/aiops-73-r1/07-before.exit
```

Exit code: 0 (`/tmp/aiops-73-r1/07-before.exit` holds `0`).

Output (`/tmp/aiops-73-r1/07-before.tail`, whole; line ends trimmed: 0):

```
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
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

`cdk synth -c stage=dev` succeeded, and `scripts/synth-summary.js` lists the six stacks with their resources.

### The files of this change

**Block 73-4.** The guard and its tests as they are at the head, kept as files. Blocks 73-8 and 73-12 use both:

```
git show HEAD:infra/lib/constructs/platform.ts > /tmp/aiops-73-r1/platform.ts.head && git show HEAD:infra/test/platform.test.ts > /tmp/aiops-73-r1/platform.test.ts.head
```

No exit code of this command was kept in a file.
- **Known:** the first `git show` exited 0. The second file exists, and the shell makes it only when the command before `&&` has exited 0.
- **Not known:** the exit code of the second `git show`.
- **What `kiro-doc-writer`'s own check shows,** under the two files below: each file is the head's file, byte for byte.

Output (`/tmp/aiops-73-r1/platform.ts.head`, whole; line ends trimmed: 0):

```
/** The Docker build platform that matches a task's CPU architecture (R5.8, design §13 "exec format error"). */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { Platform } from 'aws-cdk-lib/aws-ecr-assets';
import { Architecture, ConfigError } from '../config';

export function assetPlatform(architecture: Architecture): Platform {
  return architecture === 'ARM64' ? Platform.LINUX_ARM64 : Platform.LINUX_AMD64;
}

/**
 * Refuses, at synthesis, a task architecture the image is not built for (ticket #40).
 *
 * A `--platform=` on a Dockerfile's last `FROM` decides the image's platform whatever the build asks for, so a
 * pin that differs from `tasks.architecture` gives an image the tasks cannot start ("exec format error").
 * Read as Docker reads it: comment and blank lines dropped, backslash continuations joined, `FROM` in any
 * letter case. No `FROM`, no pin, or a build variable (`$BUILDPLATFORM`) is accepted: nothing to compare.
 * A literal pin is compared as written, by its first two parts (`linux/arm64/v8` is `linux/arm64`).
 * A guard only: it reads no `# escape=` directive and no heredoc, and follows no `FROM <earlier stage>`.
 */
export function checkImagePlatform(stage: string, architecture: Architecture, imageDirectory: string): void {
  const dockerfile = path.join(imageDirectory, 'Dockerfile');
  const instructions: string[] = [];
  let continued = false;
  for (const line of fs.readFileSync(dockerfile, 'utf8').split(/\r?\n/)) {
    if (/^\s*(?:#|$)/.test(line)) continue;
    const text = line.replace(/\\[ \t]*$/, '');
    if (continued) instructions[instructions.length - 1] += text;
    else instructions.push(text);
    continued = text !== line;
  }
  const lastFrom = instructions.filter((instruction) => /^\s*FROM(?:\s|$)/i.test(instruction)).pop();
  const pinned = lastFrom?.match(/(?:^|\s)--platform=(\S*)/)?.[1];
  if (pinned === undefined || pinned.startsWith('$')) return;
  const wanted = assetPlatform(architecture).platform;
  if (pinned.split('/').slice(0, 2).join('/') === wanted) return;
  throw new ConfigError([
    `config/${stage}.json: tasks.architecture: is ${architecture} (${wanted}) but ${dockerfile} pins --platform=${pinned} ` +
      'on its last FROM: the image would be built for that platform, and the tasks would stop at start ("exec format error")',
  ]);
}
```

Output (`/tmp/aiops-73-r1/platform.test.ts.head`, whole; line ends trimmed: 0):

```
/**
 * The simulation image's platform against `tasks.architecture` (ticket #40).
 *
 * A `--platform=` on a Dockerfile's last `FROM` decides the image's platform whatever the build asks for, so the
 * app refuses a pin that differs from the task architecture. Every test reaches that check through the compute
 * stack or through `buildApp`, as a synthesis does. No Dockerfile here is ever built.
 */
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { buildApp } from '../lib/app';
import { ComputeStack } from '../lib/compute-stack';
import { Architecture, ConfigError, StageConfig } from '../lib/config';
import { DataStack, REPO_ROOT } from '../lib/data-stack';
import { NetworkStack } from '../lib/network-stack';
import { projectStackProps } from '../lib/project-stack';
import { FIXTURES, fixtureConfig } from './helpers';

const REAL_SIM = path.join(REPO_ROOT, 'sim');
const FIXTURE_SIM = path.join(FIXTURES, 'sim');
const NO_SIM = path.join(FIXTURES, 'no-sim-here');
/** The Docker platform each task architecture needs, written out here so the tests do not lean on the code. */
const WANTED: Record<Architecture, string> = { X86_64: 'linux/amd64', ARM64: 'linux/arm64' };

const temporaryFolders: string[] = [];

/** Writes the text as `Dockerfile` into a fresh temporary folder and returns the folder. */
function folderWith(dockerfile: string): string {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sumo-sim-platform-'));
  temporaryFolders.push(dir);
  fs.writeFileSync(path.join(dir, 'Dockerfile'), dockerfile);
  return dir;
}

/** How many backslashes the folder's Dockerfile really holds: an escape too many or too few would change the case. */
function backslashes(dir: string): number {
  return fs.readFileSync(path.join(dir, 'Dockerfile'), 'utf8').split(String.fromCharCode(92)).length - 1;
}

function configFor(architecture: Architecture): StageConfig {
  return fixtureConfig((r) => (r.tasks.architecture = architecture));
}

function synth(architecture: Architecture, simDirectory: string): Template {
  const config = configFor(architecture);
  const app = new App();
  const network = new NetworkStack(app, 'Network', projectStackProps(config, 'network', 'network'));
  const data = new DataStack(app, 'Data', projectStackProps(config, 'data', 'data'));
  const stack = new ComputeStack(app, 'Compute', { ...projectStackProps(config, 'compute', 'compute'), network, data, simDirectory });
  return Template.fromStack(stack);
}

const sessionTaskDefinition = (t: Template) =>
  Object.values<any>(t.toJSON().Resources).find((r) => r.Type === 'AWS::ECS::TaskDefinition' && r.Properties.Family === 'sumo-sim-test-session');

/** Accepted: the session task definition is there, with the architecture asked for. */
function expectAccepted(architecture: Architecture, simDirectory: string): void {
  const session = sessionTaskDefinition(synth(architecture, simDirectory));
  expect(session).toBeDefined();
  expect(session.Properties.RuntimePlatform.CpuArchitecture).toBe(architecture);
}

/** Runs the build and returns what it throws. */
function thrownBy(build: () => unknown): unknown {
  try {
    build();
  } catch (e) {
    return e;
  }
  throw new Error('nothing was thrown: the pair was accepted');
}

/** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */
function expectRefusal(error: unknown, architecture: Architecture, simDirectory: string, pinned: string): void {
  expect(error).toBeInstanceOf(ConfigError);
  const refusal = error as ConfigError;
  expect(refusal.problems).toHaveLength(1);
  expect(refusal.message).toContain(`tasks.architecture: is ${architecture} (${WANTED[architecture]})`);
  expect(refusal.message).toContain(path.join(simDirectory, 'Dockerfile'));
  expect(refusal.message).toContain(`--platform=${pinned} on its last FROM`);
}

function expectRefused(architecture: Architecture, simDirectory: string, pinned: string): void {
  expectRefusal(
    thrownBy(() => synth(architecture, simDirectory)),
    architecture,
    simDirectory,
    pinned,
  );
}

afterAll(() => {
  for (const dir of temporaryFolders) fs.rmSync(dir, { recursive: true, force: true });
});

describe('the simulation image platform and tasks.architecture (ticket #40)', () => {
  describe('the repository’s sim/Dockerfile', () => {
    test('with ARM64 it is refused: it pins --platform=linux/amd64', () => {
      expectRefused('ARM64', REAL_SIM, 'linux/amd64');
    });

    test('with X86_64 it is accepted', () => {
      expectAccepted('X86_64', REAL_SIM);
    });

    test('buildApp refuses it with ARM64, with a ConfigError that names the architecture, the file and the pin', () => {
      const error = thrownBy(() => buildApp(new App(), configFor('ARM64'), { bootstrap: false, simDirectory: REAL_SIM }));
      expectRefusal(error, 'ARM64', REAL_SIM, 'linux/amd64');
    });
  });

  describe('a platform pinned on the only FROM', () => {
    test('linux/arm64 with X86_64 is refused', () => {
      const dir = folderWith('FROM --platform=linux/arm64 debian\nRUN true\n');
      expectRefused('X86_64', dir, 'linux/arm64');
    });

    test('linux/amd64 with X86_64 is accepted', () => {
      const dir = folderWith('FROM --platform=linux/amd64 debian\nRUN true\n');
      expectAccepted('X86_64', dir);
    });

    test('linux/arm64 with ARM64 is accepted', () => {
      const dir = folderWith('FROM --platform=linux/arm64 debian\nRUN true\n');
      expectAccepted('ARM64', dir);
    });

    test('a lower-case from is read too: linux/arm64 with X86_64 is refused', () => {
      const dir = folderWith('from --platform=linux/arm64 debian\nrun true\n');
      expectRefused('X86_64', dir, 'linux/arm64');
    });
  });

  describe('nothing to compare', () => {
    test('a Dockerfile with no platform is accepted with either architecture', () => {
      // infra/test/fixtures/sim/Dockerfile: a comment line, then `FROM scratch`.
      expectAccepted('X86_64', FIXTURE_SIM);
      expectAccepted('ARM64', FIXTURE_SIM);
    });

    test('a build variable as the platform is accepted with either architecture', () => {
      for (const dockerfile of ['FROM --platform=$BUILDPLATFORM debian\nRUN true\n', 'FROM --platform=${TARGETPLATFORM} debian\nRUN true\n']) {
        const dir = folderWith(dockerfile);
        expectAccepted('X86_64', dir);
        expectAccepted('ARM64', dir);
      }
    });

    test('a folder with no Dockerfile gives no error and no session task definition, as before', () => {
      expect(fs.existsSync(NO_SIM)).toBe(false);
      const t = synth('ARM64', NO_SIM);
      expect(sessionTaskDefinition(t)).toBeUndefined();
      // The smoke task definition is still there, so the stack really was built.
      const others = Object.values<any>(t.findResources('AWS::ECS::TaskDefinition'));
      expect(others.map((td) => td.Properties.Family)).toEqual(['sumo-sim-test-smoke']);
      expect(others[0].Properties.RuntimePlatform.CpuArchitecture).toBe('ARM64');
    });
  });

  describe('only the last FROM counts', () => {
    test('a first stage on linux/arm64 and a last stage on linux/amd64 is accepted with X86_64', () => {
      const dir = folderWith(
        ['FROM --platform=linux/arm64 alpine AS tools', 'RUN true', 'FROM --platform=linux/amd64 debian', 'RUN true', ''].join('\n'),
      );
      expectAccepted('X86_64', dir);
    });

    test('a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64', () => {
      const dir = folderWith(
        ['FROM --platform=linux/arm64 alpine AS tools', 'RUN true', 'FROM --platform=linux/amd64 debian', 'RUN true', ''].join('\n'),
      );
      expectRefused('ARM64', dir, 'linux/amd64');
    });

    test('a commented-out FROM after the real one is ignored: accepted with X86_64', () => {
      const dir = folderWith(['FROM --platform=linux/amd64 debian', '# FROM --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expectAccepted('X86_64', dir);
    });

    test('a commented-out FROM after the real one is ignored: refused with ARM64, naming linux/amd64', () => {
      const dir = folderWith(['FROM --platform=linux/amd64 debian', '# FROM --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expectRefused('ARM64', dir, 'linux/amd64');
    });
  });

  describe('the platform is compared as written, by its first two parts', () => {
    test('linux/arm64/v8 with ARM64 is accepted', () => {
      const dir = folderWith('FROM --platform=linux/arm64/v8 debian\nRUN true\n');
      expectAccepted('ARM64', dir);
    });

    test('linux/arm64/v8 with X86_64 is refused, naming linux/arm64/v8 in full', () => {
      const dir = folderWith('FROM --platform=linux/arm64/v8 debian\nRUN true\n');
      expectRefused('X86_64', dir, 'linux/arm64/v8');
    });

    test('linux/arm/v7 is refused with X86_64', () => {
      const dir = folderWith('FROM --platform=linux/arm/v7 debian\nRUN true\n');
      expectRefused('X86_64', dir, 'linux/arm/v7');
    });

    test('linux/arm/v7 is refused with ARM64', () => {
      const dir = folderWith('FROM --platform=linux/arm/v7 debian\nRUN true\n');
      expectRefused('ARM64', dir, 'linux/arm/v7');
    });
  });

  describe('continued lines', () => {
    test('a continued RUN whose next line starts with "from" is not a FROM: accepted with X86_64', () => {
      const dir = folderWith(['FROM --platform=linux/amd64 debian', 'RUN echo copied \\', 'from --platform=linux/arm64 somewhere', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expectAccepted('X86_64', dir);
    });

    test('a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64', () => {
      const dir = folderWith(['FROM --platform=linux/amd64 debian', 'RUN echo copied \\', 'from --platform=linux/arm64 somewhere', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expectRefused('ARM64', dir, 'linux/amd64');
    });

    test('a platform on the continuation line of a FROM is read: refused with X86_64', () => {
      const dir = folderWith(['FROM \\', '  --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expectRefused('X86_64', dir, 'linux/arm64');
    });

    test('a platform on the continuation line of a FROM is read: accepted with ARM64', () => {
      const dir = folderWith(['FROM \\', '  --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expectAccepted('ARM64', dir);
    });

    test('a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64', () => {
      const dir = folderWith(['FROM \\ ', '# the base image', '', '  --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expect(fs.readFileSync(path.join(dir, 'Dockerfile'), 'utf8').split('\n')[0].endsWith(' ')).toBe(true);
      expectRefused('X86_64', dir, 'linux/arm64');
    });
  });

  describe('CRLF line endings', () => {
    test('a pinned FROM is refused with X86_64, and the named platform holds no carriage return', () => {
      const dir = folderWith('FROM --platform=linux/arm64 debian\r\nRUN true\r\n');
      const error = thrownBy(() => synth('X86_64', dir));
      expectRefusal(error, 'X86_64', dir, 'linux/arm64');
      expect((error as ConfigError).message).not.toContain('\r');
    });

    test('a pinned FROM is accepted with ARM64', () => {
      const dir = folderWith('FROM --platform=linux/arm64 debian\r\nRUN true\r\n');
      expectAccepted('ARM64', dir);
    });

    test('a platform on the continuation line of a FROM is still read: refused with X86_64', () => {
      const dir = folderWith('FROM \\\r\n  --platform=linux/arm64 debian\r\nRUN true\r\n');
      expect(backslashes(dir)).toBe(1);
      const error = thrownBy(() => synth('X86_64', dir));
      expectRefusal(error, 'X86_64', dir, 'linux/arm64');
      expect((error as ConfigError).message).not.toContain('\r');
    });
  });
});
```

`kiro-doc-writer` compared each of the two files with what `git show` gives, with the head still at `e2571d8` (block 73-14), and wrote the time after it:

```
git show HEAD:infra/lib/constructs/platform.ts | diff - /tmp/aiops-73-r1/platform.ts.head > /tmp/aiops-73-r1/docs/10-head-copies.txt 2>&1; echo $? > /tmp/aiops-73-r1/docs/10-head-copies.exit; git show HEAD:infra/test/platform.test.ts | diff - /tmp/aiops-73-r1/platform.test.ts.head >> /tmp/aiops-73-r1/docs/10-head-copies.txt 2>&1; echo $? >> /tmp/aiops-73-r1/docs/10-head-copies.exit; date -u > /tmp/aiops-73-r1/docs/10-head-copies.date
```

Exit codes: 0, 0 (the two lines of `/tmp/aiops-73-r1/docs/10-head-copies.exit`). Each is the exit code of `diff`, the last command of its pipe. `/tmp/aiops-73-r1/docs/10-head-copies.txt` is empty: neither `diff` printed a line, so each file is the head's.

The `date -u` line (`/tmp/aiops-73-r1/docs/10-head-copies.date`, whole; line ends trimmed: 0):

```
Tue Dec 29 07:51:17 UTC 2026
```

**Block 73-5.** Hashes, taken after the runs of blocks 73-8 to 73-10 and 73-12:

```
sha256sum /tmp/aiops-73-r1/platform.ts.head /tmp/aiops-73-r1/changes.js infra/lib/constructs/platform.ts infra/test/platform.test.ts > /tmp/aiops-73-r1/06-hashes.txt 2>&1; echo $? > /tmp/aiops-73-r1/06-hashes.exit
```

Exit code: 0 (`/tmp/aiops-73-r1/06-hashes.exit` holds `0`).

Output (`/tmp/aiops-73-r1/06-hashes.txt`, whole; line ends trimmed: 0):

```
5c80522c8c30a840ea28ca10ce56a93c93cd53f78d719c64e416ada6fd616a5e  /tmp/aiops-73-r1/platform.ts.head
a5cddd9a309cd43352c60759d5a6b4edca663193a48e096ce58c50b3b7fca573  /tmp/aiops-73-r1/changes.js
691ae39ae1d6c1ace52dcd0d536f35da8c8e3f02161b90ff56c46b3333c24f66  infra/lib/constructs/platform.ts
4dcf0f452a0dd3f78b58818aa7f77691f0aaf64e7cfaf99713c1251bde5af412  infra/test/platform.test.ts
```

- **Lines 3 and 4** are the worktree's two code files. Their hashes are the two that blocks 73-8 and 73-12 print for the container's copies before any change (lines 17 and 18 of each output).
- **Line 1** is the head's guard. Its hash is the one that block 73-8 prints for the "head" run (its lines 212 and 213).
- **Line 2** is the script of block 73-7.

**Block 73-6.** The worktree's state after the runs:

```
git status --short --untracked-files=all > /tmp/aiops-73-r1/06-status.txt 2>&1; echo $? > /tmp/aiops-73-r1/06-status.exit; git diff --stat -- infra >> /tmp/aiops-73-r1/06-status.txt 2>&1; echo $? >> /tmp/aiops-73-r1/06-status.exit
```

Exit codes: 0, 0 (the two lines of `/tmp/aiops-73-r1/06-status.exit`).

Output (`/tmp/aiops-73-r1/06-status.txt`, whole; line ends trimmed: 0):

```
 M docs/50-implementations/m1-infra-baseline.md
 M docs/60-evidence/m1-infra-baseline.md
 M infra/lib/constructs/platform.ts
 M infra/test/platform.test.ts
 infra/lib/constructs/platform.ts |  34 +++++++--
 infra/test/platform.test.ts      | 144 ++++++++++++++++++++++++++++++++++++++-
 2 files changed, 168 insertions(+), 10 deletions(-)
```

- **The first four lines** are `git status`: M1's report, this file and the two code files are changed, and nothing else is changed or untracked. M1's report and this file then held their second writing for this ticket.
- **The last three lines** are `git diff --stat -- infra`: under `infra/`, the two code files are the only ones changed.

**Block 73-13.** What `git diff` removes from the test file, and how many lines the change adds to and removes from each code file:

```
git diff -- infra/test/platform.test.ts | grep "^-" > /tmp/aiops-73-r1/10-removed-lines.txt 2>&1; echo $? > /tmp/aiops-73-r1/10-removed-lines.exit
git diff --numstat -- infra > /tmp/aiops-73-r1/10-numstat.txt 2>&1; echo $? > /tmp/aiops-73-r1/10-numstat.exit
```

Exit codes: 0, 0 (`/tmp/aiops-73-r1/10-removed-lines.exit` and `/tmp/aiops-73-r1/10-numstat.exit` each hold `0`). The first is the exit code of `grep`, the last command of its pipe.

Output (`/tmp/aiops-73-r1/10-removed-lines.txt`, whole; line ends trimmed: 0):

```
--- a/infra/test/platform.test.ts
- * The simulation image's platform against `tasks.architecture` (ticket #40).
- * app refuses a pin that differs from the task architecture. Every test reaches that check through the compute
- * stack or through `buildApp`, as a synthesis does. No Dockerfile here is ever built.
```

- **Line 1** is the diff's own `---` line, which names the file.
- **Lines 2 to 4** are the three lines that the change removes from the test file. They are lines 2, 5 and 6 of the head's file in block 73-4, all three in its header comment. No line of a test, of a helper or of an import is removed: the 26 tests of #40 keep every line.

Output (`/tmp/aiops-73-r1/10-numstat.txt`, whole; line ends trimmed: 0):

```
27	7	infra/lib/constructs/platform.ts
141	3	infra/test/platform.test.ts
```

- **`platform.ts`:** 27 lines added and 7 removed. The head's file has 41 lines (block 73-4), and 41 + 27 - 7 = 61.
- **`platform.test.ts`:** 141 lines added and 3 removed. The head's file has 264 lines (block 73-4), and 264 + 141 - 3 = 402.
- **The sums** 27 + 7 = 34 and 141 + 3 = 144 are the two numbers of block 73-6.

### Each change to the guard, one at a time

**Block 73-7.** The script (`/tmp/aiops-73-r1/changes.js`). It changes one piece of `infra/lib/constructs/platform.ts` at a time, in the container's copy only, runs `test/platform.test.ts` on each changed copy with jest's cache off, and lists the tests that fail. It has two lists of changes: the 23 changes that the tests must catch (block 73-8), and two more that are reported and not fixed (block 73-12):

The script (`/tmp/aiops-73-r1/changes.js`, whole; line ends trimmed: 0):

```
// Throwaway (ticket #73). Changes one piece of the platform guard at a time, in the container's copy only, runs
// test/platform.test.ts on each changed copy, and lists the tests that fail. Run from /w/infra, the container's
// copy of the worktree's infra folder:  node /m/changes.js
// /m is the scratch folder /tmp/aiops-73-r1, mounted read-only. Beside this script it holds two files made with
// `git show`:
//   platform.ts.head       HEAD:infra/lib/constructs/platform.ts   the guard as it is at the branch's head
//   platform.test.ts.head  HEAD:infra/test/platform.test.ts        its tests as they are at the branch's head
// The worktree's own files are never changed: /src is mounted read-only, and every write goes to /w.
//
// For each change it prints: the change's name; the changed line as the file on disk holds it just before jest
// starts (for the head's guard, the file's sha256sum instead), or that the change's text was not found; jest's exit
// code and its "Tests:" line; and the name of every test that fails, with the lines of jest's failure message.
// A failing test is marked [older] when its name is in platform.test.ts.head, and [new] otherwise.
// K1 to K10 are the ticket's changes. R1 to R5, R8, R13, R14 and S1 are changes that the review inside Kiro made.
// W1 and W2 were added with the test that answers R8: the same change, a tab no longer allowed, in two more places.
//
// Two ways to run it:
//   node /m/changes.js            the changes that the tests must catch; exits 0 only when the control is green,
//                                 every change was applied, each change makes a test fail, and each new test fails
//                                 under a change
//   node /m/changes.js survivors  two more changes of the review inside Kiro, reported and not fixed; says for each
//                                 whether a test fails; exits 0 when the control is green and every change was applied
const fs = require('node:fs');
const { spawnSync } = require('node:child_process');

const guard = 'lib/constructs/platform.ts';
const tests = 'test/platform.test.ts';
const headGuard = '/m/platform.ts.head';
const headTests = '/m/platform.test.ts.head';
const original = fs.readFileSync(guard, 'utf8');

const sha256sum = (...files) => spawnSync('sha256sum', files, { encoding: 'utf8' }).stdout.trimEnd();
// The names of a test file's tests: every `test('...'` call. No name in the file holds a single quote.
const names = (file) => [...fs.readFileSync(file, 'utf8').matchAll(/^\s*test\('([^']*)'/gm)].map((m) => m[1]);
const older = new Set(names(headTests));
const newer = names(tests).filter((name) => !older.has(name));

// A change is a list of [from, to] pairs: `from` is replaced by `to`, once, in the guard's text. A `from` that the
// text does not hold is reported, and jest is not run. `head` replaces the whole file by the head's guard.
const changes = [
  { label: 'no change', name: 'control: no change', pairs: [] },
  {
    label: 'LF only',
    name: "control, and criterion 2: lines are split on LF only (change 6 of #40's eleven)",
    pairs: [["split(/\\r?\\n/)", "split('\\n')"]],
  },
  {
    label: 'K1',
    name: 'K1: only the architecture part of the value is compared',
    pairs: [["pinned.split('/').slice(0, 2).join('/') === wanted", "pinned.split('/')[1] === wanted.split('/')[1]"]],
  },
  {
    label: 'K2',
    name: 'K2: the last FROM that carries a --platform= is taken',
    pairs: [
      [
        "/^\\s*FROM(?:\\s|$)/i.test(instruction)).pop();",
        "/^\\s*FROM(?:\\s|$)/i.test(instruction) && /\\s--platform=/.test(instruction)).pop();",
      ],
    ],
  },
  { label: 'K3', name: 'K3: blanks before FROM are no longer allowed', pairs: [["/^\\s*FROM(?:\\s|$)/i", "/^FROM(?:\\s|$)/i"]] },
  { label: 'K4', name: 'K4: blanks before # are no longer allowed', pairs: [["/^\\s*(?:#|$)/", "/^(?:#|\\s*$)/"]] },
  {
    label: 'K5',
    name: 'K5: blanks on an otherwise empty line are no longer allowed',
    pairs: [["/^\\s*(?:#|$)/", "/^(?:\\s*#|$)/"]],
  },
  { label: 'K6', name: 'K6: after the backslash only spaces are allowed', pairs: [["/\\\\[ \\t]*$/", "/\\\\ *$/"]] },
  { label: 'K7', name: 'K7: after the backslash any white space is allowed', pairs: [["/\\\\[ \\t]*$/", "/\\\\\\s*$/"]] },
  {
    label: 'K8',
    name: 'K8: the config/<stage>.json: prefix of the refusal is changed',
    pairs: [["`config/${stage}.json: tasks.architecture: ", "`infra/config/${stage}.json: tasks.architecture: "]],
  },
  {
    label: 'K9',
    name: 'K9: the reason after "on its last FROM" is dropped (written again for the new words of the reason)',
    pairs: [
      [
        "`on its last FROM: compared as written, the first two parts of that value are not ${wanted}; ` +",
        "'on its last FROM' +",
      ],
      [
        "`if the image is then built for another CPU architecture than ${architecture}, its tasks stop at start (\"exec format error\")`,",
        "'',",
      ],
    ],
  },
  { label: 'K10', name: "K10: comment lines are kept (change 2 of #40's eleven)", pairs: [["/^\\s*(?:#|$)/", "/^\\s*$/"]] },
  // Changes that the review inside Kiro made (29 Dec 2026). Each left the tests green that the suite held then.
  {
    label: 'R1',
    name: 'R1 (review inside Kiro): the value only has to start with the wanted platform',
    pairs: [["pinned.split('/').slice(0, 2).join('/') === wanted", 'pinned.startsWith(wanted)']],
  },
  {
    label: 'R2',
    name: 'R2 (review inside Kiro): FROM is taken in upper case and in lower case only, not in mixed case',
    pairs: [["/^\\s*FROM(?:\\s|$)/i", "/^\\s*(?:FROM|from)(?:\\s|$)/"]],
  },
  {
    label: 'R3',
    name: 'R3 (review inside Kiro): after the backslash at most one space or tab is allowed',
    pairs: [["/\\\\[ \\t]*$/", "/\\\\[ \\t]?$/"]],
  },
  {
    label: 'R4',
    name: 'R4 (review inside Kiro): before # only spaces are allowed, no tab',
    pairs: [["/^\\s*(?:#|$)/", "/^(?: *#|\\s*$)/"]],
  },
  {
    label: 'R13',
    name: 'R13 (review inside Kiro): after the backslash spaces or tabs are allowed, not a mix of them',
    pairs: [["/\\\\[ \\t]*$/", "/\\\\(?: *|\\t*)$/"]],
  },
  {
    label: 'S1',
    name: "S1 (review inside Kiro): a value whose first part is not linux gets the head's words in the reason",
    pairs: [
      [
        "`on its last FROM: compared as written, the first two parts of that value are not ${wanted}; ` +",
        "(pinned.startsWith('linux/') ? `on its last FROM: compared as written, the first two parts of that value are not ${wanted}; ` : 'on its last FROM: the image would be built for that platform; ') +",
      ],
    ],
  },
  {
    label: 'R5',
    name: 'R5 (review inside Kiro): a line that starts with the letters FROM counts, not only the word FROM',
    pairs: [["/^\\s*FROM(?:\\s|$)/i", "/^\\s*FROM/i"]],
  },
  {
    label: 'R8',
    name: 'R8 (review inside Kiro): the value runs to the next space only, so a tab no longer ends it',
    pairs: [["/\\s--platform=(\\S*)/", "/\\s--platform=([^ ]*)/"]],
  },
  {
    label: 'R14',
    name: 'R14 (review inside Kiro): an indented comment line or a line of blanks only is dropped only inside a continued instruction',
    pairs: [
      [
        "if (/^\\s*(?:#|$)/.test(line)) continue;",
        "if (/^(?:#|$)/.test(line) || (continued && /^\\s*(?:#|$)/.test(line))) continue;",
      ],
    ],
  },
  {
    label: 'W1',
    name: 'W1 (added with T12): after the word FROM only a space is allowed, no tab',
    pairs: [["/^\\s*FROM(?:\\s|$)/i", "/^\\s*FROM(?: |$)/i"]],
  },
  {
    label: 'W2',
    name: 'W2 (added with T12): before --platform= only a space is allowed, no tab',
    pairs: [["/\\s--platform=(\\S*)/", "/ --platform=(\\S*)/"]],
  },
  { label: 'head', name: "head: the guard as it is at the branch's head", head: true },
];

// More changes that the review inside Kiro made. No test was written for them in this ticket.
const survivors = [
  { label: 'no change', name: 'control: no change', pairs: [] },
  {
    label: 'R10',
    name: 'R10 (review inside Kiro): a value that holds a $ anywhere is accepted',
    pairs: [["pinned.startsWith('$')", "pinned.includes('$')"]],
  },
  {
    label: 'R12',
    name: 'R12 (review inside Kiro): the folder check does not follow a symbolic link (lstat)',
    pairs: [['fs.statSync(dockerfile).isDirectory()', 'fs.lstatSync(dockerfile).isDirectory()']],
  },
];
const survivorsMode = process.argv[2] === 'survivors';
const list = survivorsMode ? survivors : changes;

/** The lines of `after` that `before` does not hold at the same place, each with its line number. */
function changedLines(before, after) {
  const a = before.split('\n');
  const b = after.split('\n');
  let start = 0;
  while (start < a.length && start < b.length && a[start] === b[start]) start += 1;
  let endA = a.length - 1;
  let endB = b.length - 1;
  while (endA >= start && endB >= start && a[endA] === b[endB]) {
    endA -= 1;
    endB -= 1;
  }
  return b.slice(start, endB + 1).map((line, k) => `   line ${start + k + 1} on disk: ${line}`);
}

/**
 * Runs the suite on the guard as it is on disk. `failed`: the name of every failing test, from jest's own `✕` lines.
 * `why`: for each failing test, the lines of jest's failure message (from --json), without empty lines, stack lines
 * and blanks at line ends.
 */
function runJest() {
  const run = spawnSync('npx', ['jest', '--no-cache', '--json', tests], {
    encoding: 'utf8',
    maxBuffer: 256 * 1024 * 1024,
    env: { ...process.env, NO_COLOR: '1' },
  });
  const out = run.stderr.split('\n');
  const failed = out.filter((l) => /^\s+✕ /.test(l)).map((l) => l.trim().replace(/^✕ /, '').replace(/ \(\d+ ms\)$/, ''));
  const totals = out.find((l) => l.startsWith('Tests:')) ?? '(no "Tests:" line)';
  const why = new Map();
  let note = null;
  try {
    for (const suite of JSON.parse(run.stdout).testResults) {
      for (const t of suite.assertionResults) {
        if (t.status !== 'failed') continue;
        const lines = t.failureMessages.join('\n').replace(/\u001b\[[0-9;]*m/g, '').split('\n');
        why.set(t.title, lines.map((l) => l.trimEnd()).filter((l) => l.trim() !== '' && !/^\s+at /.test(l)));
      }
    }
    const same = why.size === failed.length && failed.every((name) => why.has(name));
    if (!same) note = `jest's --json output names other failing tests: ${[...why.keys()].join(' | ')}`;
  } catch (e) {
    note = `jest's --json output could not be read: ${e.message}`;
  }
  return { status: run.status, failed, totals: totals.trim(), why, note };
}

console.log(`node ${process.version}; jest runs as: npx jest --no-cache --json ${tests}`);
console.log(`the list of changes: ${survivorsMode ? 'survivors (reported, not fixed)' : 'the changes that the tests must catch'}`);
console.log('the guard and its tests in the container, before any change (sha256sum):');
console.log(sha256sum(guard, tests).replace(/^/gm, '   '));
console.log(`tests in ${headTests}: ${older.size}; tests in ${tests}: ${older.size + newer.length}, of them new: ${newer.length}`);
console.log(`JavaScript's \\S and a carriage return: /\\S/.test("\\r") is ${/\S/.test('\r')}`);

const notApplied = [];
const noFailure = [];
const failedUnder = new Map();
let counted = 0;
let controlFailed = false;
for (const change of list) {
  console.log(`\n== ${change.name}`);
  let shown = false;
  if (change.head) {
    fs.copyFileSync(headGuard, guard);
    console.log('   the whole file is replaced; sha256sum inside the container, just before jest starts:');
    console.log(sha256sum(guard, headGuard).replace(/^/gm, '   '));
    shown = true;
  } else {
    let text = original;
    let missing = null;
    for (const [from, to] of change.pairs) {
      if (!text.includes(from)) {
        missing = from;
        break;
      }
      text = text.replace(from, () => to);
    }
    if (missing !== null) {
      console.log(`   CHANGE NOT APPLIED, its text was not found: ${missing}`);
      notApplied.push(change.name);
      continue;
    }
    fs.writeFileSync(guard, text);
    const lines = changedLines(original, fs.readFileSync(guard, 'utf8'));
    for (const line of lines) console.log(line);
    if (lines.length === 0) console.log('   no line is changed');
    shown = lines.length > 0;
  }
  const { status, failed, totals, why, note } = runJest();
  console.log(`   jest exit code ${status}; ${totals}`);
  if (note !== null) console.log(`   (${note})`);
  for (const name of failed) {
    console.log(`   ✕ [${older.has(name) ? 'older' : 'new'}] ${name}`);
    for (const line of why.get(name) ?? ['(no failure message)']) console.log(`        ${line}`);
    failedUnder.set(name, [...(failedUnder.get(name) ?? []), change.label]);
  }
  const olderFailed = failed.filter((name) => older.has(name)).length;
  console.log(`   failing: ${failed.length} (older: ${olderFailed} of ${older.size}; new: ${failed.length - olderFailed})`);
  if (change.pairs && change.pairs.length === 0) {
    if (failed.length > 0 || status !== 0) controlFailed = true;
  } else if (failed.length === 0) {
    console.log('   NO TEST FAILED');
    noFailure.push(change.name);
  } else if (shown) {
    counted += 1;
  }
}

fs.writeFileSync(guard, original);
console.log('\nthe guard put back as it was (sha256sum):');
console.log(sha256sum(guard).replace(/^/gm, '   '));

if (survivorsMode) {
  console.log(`\nthe control with no change: ${controlFailed ? 'A TEST FAILS, OR JEST DID NOT EXIT 0' : 'no test fails, and jest exits 0'}`);
  console.log(`changes not applied: ${notApplied.length}${notApplied.map((n) => `\n   ${n}`).join('')}`);
  console.log(`changes under which no test fails: ${noFailure.length} of ${list.length - 1}${noFailure.map((n) => `\n   ${n}`).join('')}`);
  process.exit(controlFailed || notApplied.length > 0 ? 1 : 0);
}

console.log('\neach new test, and the changes under which it fails:');
let unpinned = 0;
for (const name of newer) {
  const under = failedUnder.get(name) ?? [];
  console.log(`   ${name}`);
  console.log(`      ${under.length > 0 ? under.join(', ') : 'UNDER NO CHANGE'}`);
  if (under.length === 0) unpinned += 1;
}

console.log(`\nthe control with no change: ${controlFailed ? 'A TEST FAILS, OR JEST DID NOT EXIT 0' : 'no test fails, and jest exits 0'}`);
console.log(`runs that count (the changed line or the hash is shown, and at least one test fails): ${counted} of ${changes.length - 1}`);
console.log(`changes not applied: ${notApplied.length}${notApplied.map((n) => `\n   ${n}`).join('')}`);
console.log(`changes with no failing test: ${noFailure.length}${noFailure.map((n) => `\n   ${n}`).join('')}`);
console.log(`new tests that fail under no change: ${unpinned} of ${newer.length}`);
process.exit(controlFailed || notApplied.length > 0 || noFailure.length > 0 || unpinned > 0 ? 1 : 0);
```

**Block 73-8.** The run of the changes that the tests must catch. The worktree is mounted read-only as `/src` and copied to `/w`; `/tmp/aiops-73-r1` is mounted read-only as `/m`:

```
docker run --memory 8g --rm -e NO_COLOR=1 -e CDK_DISABLE_CLI_TELEMETRY=true -v "$PWD:/src:ro" -v /tmp/aiops-73-r1:/m:ro node:24-bookworm-slim sh -exc 'node --version; env | grep -c "^AWS_" || true; mkdir /w; cd /src; tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | tar -xf - -C /w; cd /w/infra; npm ci --no-audit --no-fund >/dev/null 2>&1; node /m/changes.js' > /tmp/aiops-73-r1/03-changes.txt 2>&1; echo $? > /tmp/aiops-73-r1/03-changes.exit
```

Exit code: 0 (`/tmp/aiops-73-r1/03-changes.exit` holds `0`). The script exits 0 only when the control passes, every change was applied, every change makes a test fail, and every new test fails under some change (line 310 of the script).

Output (`/tmp/aiops-73-r1/03-changes.txt`, whole; line ends trimmed: 0):

```
+ node --version
v24.24.0
+ env
+ grep -c ^AWS_
0
+ true
+ mkdir /w
+ cd /src
+ tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .
+ tar -xf - -C /w
+ cd /w/infra
+ npm ci --no-audit --no-fund
+ node /m/changes.js
node v24.24.0; jest runs as: npx jest --no-cache --json test/platform.test.ts
the list of changes: the changes that the tests must catch
the guard and its tests in the container, before any change (sha256sum):
   691ae39ae1d6c1ace52dcd0d536f35da8c8e3f02161b90ff56c46b3333c24f66  lib/constructs/platform.ts
   4dcf0f452a0dd3f78b58818aa7f77691f0aaf64e7cfaf99713c1251bde5af412  test/platform.test.ts
tests in /m/platform.test.ts.head: 26; tests in test/platform.test.ts: 39, of them new: 13
JavaScript's \S and a carriage return: /\S/.test("\r") is false

== control: no change
   no line is changed
   jest exit code 0; Tests:       39 passed, 39 total
   failing: 0 (older: 0 of 26; new: 0)

== control, and criterion 2: lines are split on LF only (change 6 of #40's eleven)
   line 41 on disk:   for (const line of fs.readFileSync(dockerfile, 'utf8').split('\n')) {
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [older] a platform on the continuation line of a FROM is still read: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 1 of 26; new: 0)

== K1: only the architecture part of the value is compared
   line 53 on disk:   if (pinned.split('/')[1] === wanted.split('/')[1]) return;
   jest exit code 1; Tests:       2 failed, 37 passed, 39 total
   ✕ [new] a first part that differs is refused though the architecture matches: windows/amd64 with X86_64, windows/arm64 with ARM64
        Error: nothing was thrown: the pair was accepted
   ✕ [new] the line starts with config/test.json: tasks.architecture: and ends with the reason, for the other platform and for values that are neither
        Error: nothing was thrown: the pair was accepted
   failing: 2 (older: 0 of 26; new: 2)

== K2: the last FROM that carries a --platform= is taken
   line 48 on disk:   const lastFrom = instructions.filter((instruction) => /^\s*FROM(?:\s|$)/i.test(instruction) && /\s--platform=/.test(instruction)).pop();
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] a first stage on linux/arm64 and a last FROM with no flag, on another image, is accepted with either architecture
        ConfigError: config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-7NXRf2/Dockerfile pins --platform=linux/arm64 on its last FROM: compared as written, the first two parts of that value are not linux/amd64; if the image is then built for another CPU architecture than X86_64, its tasks stop at start ("exec format error")
   failing: 1 (older: 0 of 26; new: 1)

== K3: blanks before FROM are no longer allowed
   line 48 on disk:   const lastFrom = instructions.filter((instruction) => /^FROM(?:\s|$)/i.test(instruction)).pop();
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] blanks or a tab before FROM: the FROM is read, and linux/arm64 with X86_64 is refused
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== K4: blanks before # are no longer allowed
   line 42 on disk:     if (/^(?:#|\s*$)/.test(line)) continue;
   jest exit code 1; Tests:       2 failed, 37 passed, 39 total
   ✕ [new] an indented comment line and a line of blanks only do not end a continued FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   ✕ [new] a comment line that ends in a backslash, before the FROM, does not swallow the FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 2 (older: 0 of 26; new: 2)

== K5: blanks on an otherwise empty line are no longer allowed
   line 42 on disk:     if (/^(?:\s*#|$)/.test(line)) continue;
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] an indented comment line and a line of blanks only do not end a continued FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== K6: after the backslash only spaces are allowed
   line 43 on disk:     const text = line.replace(/\\ *$/, '');
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] a tab, or spaces and tabs mixed, after the backslash continue the FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== K7: after the backslash any white space is allowed
   line 43 on disk:     const text = line.replace(/\\\s*$/, '');
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] a form feed (U+000C) after the backslash does not continue the FROM: no platform is read, accepted with either architecture
        ConfigError: config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-3g2tX9/Dockerfile pins --platform=linux/arm64 on its last FROM: compared as written, the first two parts of that value are not linux/amd64; if the image is then built for another CPU architecture than X86_64, its tasks stop at start ("exec format error")
   failing: 1 (older: 0 of 26; new: 1)

== K8: the config/<stage>.json: prefix of the refusal is changed
   line 57 on disk:     `infra/config/${stage}.json: tasks.architecture: is ${architecture} (${wanted}) but ${dockerfile} pins --platform=${pinned} ` +
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] the line starts with config/test.json: tasks.architecture: and ends with the reason, for the other platform and for values that are neither
        Error: expect(received).toEqual(expected) // deep equality
        - Expected  - 1
        + Received  + 1
          Array [
        -   "config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-zEZK5W/Dockerfile pins --platform=linux/arm64 on its last FROM: compared as written, the first two parts of that value are not linux/amd64; if the image is then built for another CPU architecture than X86_64, its tasks stop at start (\"exec format error\")",
        +   "infra/config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-zEZK5W/Dockerfile pins --platform=linux/arm64 on its last FROM: compared as written, the first two parts of that value are not linux/amd64; if the image is then built for another CPU architecture than X86_64, its tasks stop at start (\"exec format error\")",
          ]
   failing: 1 (older: 0 of 26; new: 1)

== K9: the reason after "on its last FROM" is dropped (written again for the new words of the reason)
   line 58 on disk:       'on its last FROM' +
   line 59 on disk:       '',
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] the line starts with config/test.json: tasks.architecture: and ends with the reason, for the other platform and for values that are neither
        Error: expect(received).toEqual(expected) // deep equality
        - Expected  - 1
        + Received  + 1
          Array [
        -   "config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-b64CoW/Dockerfile pins --platform=linux/arm64 on its last FROM: compared as written, the first two parts of that value are not linux/amd64; if the image is then built for another CPU architecture than X86_64, its tasks stop at start (\"exec format error\")",
        +   "config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-b64CoW/Dockerfile pins --platform=linux/arm64 on its last FROM",
          ]
   failing: 1 (older: 0 of 26; new: 1)

== K10: comment lines are kept (change 2 of #40's eleven)
   line 42 on disk:     if (/^\s*$/.test(line)) continue;
   jest exit code 1; Tests:       3 failed, 36 passed, 39 total
   ✕ [older] a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   ✕ [new] an indented comment line and a line of blanks only do not end a continued FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   ✕ [new] a comment line that ends in a backslash, before the FROM, does not swallow the FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 3 (older: 1 of 26; new: 2)

== R1 (review inside Kiro): the value only has to start with the wanted platform
   line 53 on disk:   if (pinned.startsWith(wanted)) return;
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] a second part that only starts with the wanted architecture is refused: linux/amd64x with X86_64, linux/arm64x with ARM64
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== R2 (review inside Kiro): FROM is taken in upper case and in lower case only, not in mixed case
   line 48 on disk:   const lastFrom = instructions.filter((instruction) => /^\s*(?:FROM|from)(?:\s|$)/.test(instruction)).pop();
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] a mixed-case From is read too: linux/arm64 with X86_64 is refused
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== R3 (review inside Kiro): after the backslash at most one space or tab is allowed
   line 43 on disk:     const text = line.replace(/\\[ \t]?$/, '');
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] a tab, or spaces and tabs mixed, after the backslash continue the FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== R4 (review inside Kiro): before # only spaces are allowed, no tab
   line 42 on disk:     if (/^(?: *#|\s*$)/.test(line)) continue;
   jest exit code 1; Tests:       2 failed, 37 passed, 39 total
   ✕ [new] an indented comment line and a line of blanks only do not end a continued FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   ✕ [new] a comment line that ends in a backslash, before the FROM, does not swallow the FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 2 (older: 0 of 26; new: 2)

== R13 (review inside Kiro): after the backslash spaces or tabs are allowed, not a mix of them
   line 43 on disk:     const text = line.replace(/\\(?: *|\t*)$/, '');
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] a tab, or spaces and tabs mixed, after the backslash continue the FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== S1 (review inside Kiro): a value whose first part is not linux gets the head's words in the reason
   line 58 on disk:       (pinned.startsWith('linux/') ? `on its last FROM: compared as written, the first two parts of that value are not ${wanted}; ` : 'on its last FROM: the image would be built for that platform; ') +
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] the line starts with config/test.json: tasks.architecture: and ends with the reason, for the other platform and for values that are neither
        Error: expect(received).toEqual(expected) // deep equality
        - Expected  - 1
        + Received  + 1
          Array [
        -   "config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-LPEodA/Dockerfile pins --platform=windows/amd64 on its last FROM: compared as written, the first two parts of that value are not linux/amd64; if the image is then built for another CPU architecture than X86_64, its tasks stop at start (\"exec format error\")",
        +   "config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-LPEodA/Dockerfile pins --platform=windows/amd64 on its last FROM: the image would be built for that platform; if the image is then built for another CPU architecture than X86_64, its tasks stop at start (\"exec format error\")",
          ]
   failing: 1 (older: 0 of 26; new: 1)

== R5 (review inside Kiro): a line that starts with the letters FROM counts, not only the word FROM
   line 48 on disk:   const lastFrom = instructions.filter((instruction) => /^\s*FROM/i.test(instruction)).pop();
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] a line whose first word only starts with FROM is not a FROM: accepted with X86_64, refused with ARM64 naming linux/amd64
        ConfigError: config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-4GiuaV/Dockerfile pins --platform=linux/arm64 on its last FROM: compared as written, the first two parts of that value are not linux/amd64; if the image is then built for another CPU architecture than X86_64, its tasks stop at start ("exec format error")
   failing: 1 (older: 0 of 26; new: 1)

== R8 (review inside Kiro): the value runs to the next space only, so a tab no longer ends it
   line 50 on disk:   const pinned = lastFrom?.match(/\s--platform=([^ ]*)/)?.[1];
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] tabs between the words of a FROM: linux/arm64 is read, accepted with ARM64 and refused with X86_64
        ConfigError: config/test.json: tasks.architecture: is ARM64 (linux/arm64) but /tmp/sumo-sim-platform-jGyXNP/Dockerfile pins --platform=linux/arm64	debian on its last FROM: compared as written, the first two parts of that value are not linux/arm64; if the image is then built for another CPU architecture than ARM64, its tasks stop at start ("exec format error")
   failing: 1 (older: 0 of 26; new: 1)

== R14 (review inside Kiro): an indented comment line or a line of blanks only is dropped only inside a continued instruction
   line 42 on disk:     if (/^(?:#|$)/.test(line) || (continued && /^\s*(?:#|$)/.test(line))) continue;
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] a comment line that ends in a backslash, before the FROM, does not swallow the FROM: refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== W1 (added with T12): after the word FROM only a space is allowed, no tab
   line 48 on disk:   const lastFrom = instructions.filter((instruction) => /^\s*FROM(?: |$)/i.test(instruction)).pop();
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] tabs between the words of a FROM: linux/arm64 is read, accepted with ARM64 and refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== W2 (added with T12): before --platform= only a space is allowed, no tab
   line 50 on disk:   const pinned = lastFrom?.match(/ --platform=(\S*)/)?.[1];
   jest exit code 1; Tests:       1 failed, 38 passed, 39 total
   ✕ [new] tabs between the words of a FROM: linux/arm64 is read, accepted with ARM64 and refused with X86_64
        Error: nothing was thrown: the pair was accepted
   failing: 1 (older: 0 of 26; new: 1)

== head: the guard as it is at the branch's head
   the whole file is replaced; sha256sum inside the container, just before jest starts:
   5c80522c8c30a840ea28ca10ce56a93c93cd53f78d719c64e416ada6fd616a5e  lib/constructs/platform.ts
   5c80522c8c30a840ea28ca10ce56a93c93cd53f78d719c64e416ada6fd616a5e  /m/platform.ts.head
   jest exit code 1; Tests:       2 failed, 37 passed, 39 total
   ✕ [new] the line starts with config/test.json: tasks.architecture: and ends with the reason, for the other platform and for values that are neither
        Error: expect(received).toEqual(expected) // deep equality
        - Expected  - 1
        + Received  + 1
          Array [
        -   "config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-wI6LrX/Dockerfile pins --platform=linux/arm64 on its last FROM: compared as written, the first two parts of that value are not linux/amd64; if the image is then built for another CPU architecture than X86_64, its tasks stop at start (\"exec format error\")",
        +   "config/test.json: tasks.architecture: is X86_64 (linux/amd64) but /tmp/sumo-sim-platform-wI6LrX/Dockerfile pins --platform=linux/arm64 on its last FROM: the image would be built for that platform, and the tasks would stop at start (\"exec format error\")",
          ]
   ✕ [new] a Dockerfile that is a folder ends synthesis with an error that names its path, and that is no ConfigError
        Error: expect(received).toContain(expected) // indexOf
        Expected substring: "/tmp/sumo-sim-platform-AC1LLv/Dockerfile"
        Received string:    "EISDIR: illegal operation on a directory, read"
   failing: 2 (older: 0 of 26; new: 2)

the guard put back as it was (sha256sum):
   691ae39ae1d6c1ace52dcd0d536f35da8c8e3f02161b90ff56c46b3333c24f66  lib/constructs/platform.ts

each new test, and the changes under which it fails:
   a first part that differs is refused though the architecture matches: windows/amd64 with X86_64, windows/arm64 with ARM64
      K1
   a first stage on linux/arm64 and a last FROM with no flag, on another image, is accepted with either architecture
      K2
   a second part that only starts with the wanted architecture is refused: linux/amd64x with X86_64, linux/arm64x with ARM64
      R1
   blanks or a tab before FROM: the FROM is read, and linux/arm64 with X86_64 is refused
      K3
   a mixed-case From is read too: linux/arm64 with X86_64 is refused
      R2
   tabs between the words of a FROM: linux/arm64 is read, accepted with ARM64 and refused with X86_64
      R8, W1, W2
   a line whose first word only starts with FROM is not a FROM: accepted with X86_64, refused with ARM64 naming linux/amd64
      R5
   an indented comment line and a line of blanks only do not end a continued FROM: refused with X86_64
      K4, K5, K10, R4
   a tab, or spaces and tabs mixed, after the backslash continue the FROM: refused with X86_64
      K6, R3, R13
   a comment line that ends in a backslash, before the FROM, does not swallow the FROM: refused with X86_64
      K4, K10, R4, R14
   a form feed (U+000C) after the backslash does not continue the FROM: no platform is read, accepted with either architecture
      K7
   the line starts with config/test.json: tasks.architecture: and ends with the reason, for the other platform and for values that are neither
      K1, K8, K9, S1, head
   a Dockerfile that is a folder ends synthesis with an error that names its path, and that is no ConfigError
      head

the control with no change: no test fails, and jest exits 0
runs that count (the changed line or the hash is shown, and at least one test fails): 23 of 23
changes not applied: 0
changes with no failing test: 0
new tests that fail under no change: 0 of 13
```

- **Lines 1 to 13** are the shell's trace. The `0` on line 5 is the count of `AWS_` variables in the container. `npm ci`'s own output was sent to `/dev/null`.
- **Lines 17 and 18** are the hashes of the guard and of its tests in the container before any change. They are the hashes of the worktree's two files in block 73-5.
- **Line 19:** the script finds 26 test names in the head's test file, and 13 names in the test file that are not among them. Its 39 is the sum of the two. Jest's own count of the file's tests, in the control on line 24, is 39 too.
- **Line 20:** JavaScript's `\S` does not match a carriage return.
- **Each part that starts with `==`** is one copy of the guard. It shows the changed line as the file on disk held it just before jest started, jest's exit code and its `Tests:` line, and each failing test with the lines of jest's message. `[older]` marks a test whose name is in the head's test file, and `[new]` any other.
- **The control** (lines 22 to 25): with no change all 39 tests pass and jest exits 0.
- **Lines split on LF only** (lines 27 to 32): one older test fails, with "nothing was thrown" (its `test(` is on line 259 of the test file), and no new one.
- **K1 to K10** (lines 34 to 123) are the ticket's changes. Under each of K1 to K9, no older test fails: two new tests fail under K1 and under K4, and one under each of the other seven. Under K10 one older test fails (line 238 of the test file) and two new ones.
- **R1, R2, R3, R4, R13, S1, R5, R8 and R14** (lines 125 to 194) are the changes of the review inside Kiro, in the script's order. Under each, no older test fails: two new tests fail under R4, and one under each of the other eight.
- **W1 and W2** (lines 196 to 208) make the change of R8, a tab no longer allowed, in two more places. Under each, the new test that fails under R8 fails, and no older one.
- **Which half of a test failed.** Under K2, K7 and R5 the failing test received a `ConfigError` that says `is X86_64 (linux/amd64)` (lines 47, 84 and 179): it failed in its `X86_64` half. Under R8 the failing test received one that says `is ARM64 (linux/arm64)` (line 186): it failed in its `ARM64` half. The value in that line is `linux/arm64`, a tab and `debian`, and the tab is in the line as the file has it. The run does not show what the other half of each test would do, because a test stops at its first failing check.
- **The test of the refusal's line** fails under K1, K8, K9, S1 and "head". Under S1 the two lines that jest compares name `windows/amd64` (lines 170 and 171). Under K1 it fails with "nothing was thrown" (line 40), and the output does not say for which of its pairs.
- **Under K4, K5, K10 and R4** the new test with an indented comment line and a line of blanks only fails. The run does not show which of its two lines makes it fail under which change.
- **"head"** (lines 210 to 227) is the guard as it is at the head, put under the 39 tests: the file in the container has the hash of `/m/platform.ts.head`, which is line 1 of block 73-5. Two new tests fail and none of the 26. One received the head's reason, "the image would be built for that platform, and the tasks would stop at start", where it expects the new one (lines 220 and 221). The other, for a `Dockerfile` that is a folder, received Node's `EISDIR: illegal operation on a directory, read`, which names no path (line 226).
- **Line 230:** the guard was put back, and its hash is again that of line 17.
- **Lines 232 to 258** list each of the thirteen new tests with the changes under which it fails.
- **Lines 260 to 264:** the control is green; each of the 23 changed copies shows its changed line or its hash and makes at least one test fail; no change was left unapplied; and each of the 13 new tests fails under at least one change.
- **A folder name such as `/tmp/sumo-sim-platform-7NXRf2`** (line 47) is a temporary folder that a test made in the container. The names differ from run to run.

**Block 73-12.** The run of the two changes that are reported and not fixed. It is the command of block 73-8 with `survivors` after the script's name, and with other names for its two files:

```
docker run --memory 8g --rm -e NO_COLOR=1 -e CDK_DISABLE_CLI_TELEMETRY=true -v "$PWD:/src:ro" -v /tmp/aiops-73-r1:/m:ro node:24-bookworm-slim sh -exc 'node --version; env | grep -c "^AWS_" || true; mkdir /w; cd /src; tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | tar -xf - -C /w; cd /w/infra; npm ci --no-audit --no-fund >/dev/null 2>&1; node /m/changes.js survivors' > /tmp/aiops-73-r1/09-survivors.txt 2>&1; echo $? > /tmp/aiops-73-r1/09-survivors.exit
```

Exit code: 0 (`/tmp/aiops-73-r1/09-survivors.exit` holds `0`). In this mode the script exits 0 when the control passes and every change was applied (line 293 of the script). A change under which no test fails does not make it exit 1.

Output (`/tmp/aiops-73-r1/09-survivors.txt`, whole; line ends trimmed: 0):

```
+ node --version
v24.24.0
+ env
+ grep -c ^AWS_
0
+ true
+ mkdir /w
+ cd /src
+ tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .
+ tar -xf - -C /w
+ cd /w/infra
+ npm ci --no-audit --no-fund
+ node /m/changes.js survivors
node v24.24.0; jest runs as: npx jest --no-cache --json test/platform.test.ts
the list of changes: survivors (reported, not fixed)
the guard and its tests in the container, before any change (sha256sum):
   691ae39ae1d6c1ace52dcd0d536f35da8c8e3f02161b90ff56c46b3333c24f66  lib/constructs/platform.ts
   4dcf0f452a0dd3f78b58818aa7f77691f0aaf64e7cfaf99713c1251bde5af412  test/platform.test.ts
tests in /m/platform.test.ts.head: 26; tests in test/platform.test.ts: 39, of them new: 13
JavaScript's \S and a carriage return: /\S/.test("\r") is false

== control: no change
   no line is changed
   jest exit code 0; Tests:       39 passed, 39 total
   failing: 0 (older: 0 of 26; new: 0)

== R10 (review inside Kiro): a value that holds a $ anywhere is accepted
   line 51 on disk:   if (pinned === undefined || pinned.includes('$')) return;
   jest exit code 0; Tests:       39 passed, 39 total
   failing: 0 (older: 0 of 26; new: 0)
   NO TEST FAILED

== R12 (review inside Kiro): the folder check does not follow a symbolic link (lstat)
   line 36 on disk:   if (fs.lstatSync(dockerfile).isDirectory()) {
   jest exit code 0; Tests:       39 passed, 39 total
   failing: 0 (older: 0 of 26; new: 0)
   NO TEST FAILED

the guard put back as it was (sha256sum):
   691ae39ae1d6c1ace52dcd0d536f35da8c8e3f02161b90ff56c46b3333c24f66  lib/constructs/platform.ts

the control with no change: no test fails, and jest exits 0
changes not applied: 0
changes under which no test fails: 2 of 2
   R10 (review inside Kiro): a value that holds a $ anywhere is accepted
   R12 (review inside Kiro): the folder check does not follow a symbolic link (lstat)
```

- **Lines 1 to 13** are the shell's trace. The `0` on line 5 is the count of `AWS_` variables in the container.
- **Lines 17 and 18** are the hashes of the guard and of its tests in the container. They are those of block 73-8, and of the worktree's two files in block 73-5.
- **The control** (lines 22 to 25): all 39 tests pass.
- **R10** (lines 27 to 31): line 51 of the guard accepts a value that holds a `$` anywhere, where the guard accepts one that starts with `$`. All 39 tests pass: `NO TEST FAILED`.
- **R12** (lines 33 to 37): line 36 of the guard asks `lstatSync`, which does not follow a symbolic link, where the guard asks `statSync`. All 39 tests pass: `NO TEST FAILED`.
- **Line 44:** under 2 of the 2 changes no test fails. That is the result to expect of two changes for which this ticket wrote no test. M1's report says why none was written, under "Ticket #73 (29 Dec 2026)", "Reported, not fixed".

### The type check

**Block 73-9.**

```
docker run --memory 8g --rm -e NO_COLOR=1 -v "$PWD:/src:ro" node:24-bookworm-slim sh -exc 'node --version; mkdir /w; cd /src; tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | tar -xf - -C /w; cd /w/infra; npm ci --no-audit --no-fund; npm run build' > /tmp/aiops-73-r1/04-typecheck.txt 2>&1; echo $? > /tmp/aiops-73-r1/04-typecheck.exit
```

Exit code: 0 (`/tmp/aiops-73-r1/04-typecheck.exit` holds `0`).

Output (`/tmp/aiops-73-r1/04-typecheck.txt`, whole; line ends trimmed: 0):

```
+ node --version
v24.24.0
+ mkdir /w
+ cd /src
+ tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .
+ tar -xf - -C /w
+ cd /w/infra
+ npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 313 packages in 4s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
+ npm run build

> sumo-sim-infra@0.1.0 build
> tsc --noEmit

```

`npm run build` is `tsc --noEmit` (lines 23 and 24). It printed nothing and the command exited 0, with the two changed files in the copy. Lines 9 to 20 are `npm ci`'s own output.

### All suites and `cdk synth`, after the change

**Block 73-10.**

```
bash infra/scripts/ci-local.sh > /tmp/aiops-73-r1/05-ci-after.txt 2>&1; echo $? > /tmp/aiops-73-r1/05-ci-after.exit
```

Exit code: 0 (`/tmp/aiops-73-r1/05-ci-after.exit` holds `0`).

Output (`/tmp/aiops-73-r1/05-ci-after.txt`, whole; line ends trimmed: 2):

```
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202
$ docker run --rm -v /home/ubuntu/.aiops/worktrees/m1-fix-2:/src:ro -v sumo-sim-ci-local-1716577:/w node:24-bookworm-slim sh -ec
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 313 packages in 10s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-1716577:/w -w /w/infra node:24-bookworm-slim sh -exc
  node --version
  npm --version
  env | grep -c "^AWS_" || true
  ls -d ~/.aws || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
+ node --version
v24.24.0
+ npm --version
11.21.3
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /root/.aws
ls: cannot access '/root/.aws': No such file or directory
+ true
+ npm test

> sumo-sim-infra@0.1.0 test
> jest

PASS test/config.test.ts
  stage config
    ✓ the fixture validates (7 ms)
    ✓ the committed dev config validates and carries the answers from the spec review (2 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2) (1 ms)
    ✓ us-east-1 is refused (R1.6) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 0)
    ✓ account: a wrong or missing value fails with the field named (case 1) (1 ms)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2) (1 ms)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7) (1 ms)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11) (1 ms)
    ✓ github.ownerId: a wrong or missing value fails with the field named (case 12)
    ✓ github.ownerId: a wrong or missing value fails with the field named (case 13)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 14) (1 ms)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 15)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 16) (1 ms)
    ✓ github.repoId: a wrong or missing value fails with the field named (case 17)
    ✓ github.ownerId: a wrong or missing value fails with the field named (case 18)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 19) (1 ms)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 20)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 21)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 22)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 23) (1 ms)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 24)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 25)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 26)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 27)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 28)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 29)
    ✓ budget.email: a wrong or missing value fails with the field named (case 30) (1 ms)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 31)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 32)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 33) (1 ms)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    ✓ every problem is reported at once, not only the first (1 ms)
    ✓ loadConfig refuses a file whose stage field differs from its name (12 ms)
  the study runner config (M4 design §8)
    ✓ dev carries the workflow defaults and no separate alert address (1 ms)
    ✓ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60
    ✓ refuses a margin under 60 s (1 ms)
    ✓ refuses a margin over half the timeout
    ✓ refuses a tolerance over 100
    ✓ refuses six Spot retries (1 ms)
    ✓ refuses a retention CloudWatch lacks
    ✓ refuses a zero cap
    ✓ refuses an unknown workflow field (1 ms)
    ✓ refuses no workflow block
    ✓ refuses a bad alert address (1 ms)
    ✓ alerts.email and budget.email both null are refused: no one would get the alerts
    ✓ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)

PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (4 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (2 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1) (1 ms)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (1 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7)
    ✓ no top-level state after Mode reads $states.input.study_id (1 ms)
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (1 ms)
    ✓ both Announce states write the counts the alert rules read (R6.6) (1 ms)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed
    ✓ both RunTask states retry the RunTask call errors, ECS throttling included (R8.2; design §6) (1 ms)
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12) (1 ms)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data
    ✓ the file holds no account id, Region or account-bearing ARN (1 ms)

PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (5 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (4 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (2 ms)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (8 ms)

PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (619 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (32 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and GitHub’s immutable sub, repo:<owner>@<id>/<repo>@<id>:environment:dev (R6.3) (17 ms)
    ✓ the committed dev config gives the subject GitHub reports for this repository (1 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (17 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (16 ms)

PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (3 ms)
    ✓ a name part with upper case, spaces or underscores is refused (8 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens
    ✓ the bucket name is sumo-sim-<account>-<region>
    ✓ project tags carry project, stage and owner from config (2 ms)
    ✓ applyTags reaches a resource deep in the tree (673 ms)

  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>
    scenario: struct<libraries:map<string,string>,generated:map<string,string>,calibrated:boolean,condition_window_s:array<bigint>,deliveries_planned:bigint,deliveries_due:bigint,closed_edge_crossings:bigint,closed_lanes:array<string>,sublane_params_active:boolean,fleet_mass_unknown:array<string>>

      at Object.<anonymous> (test/glue-table.test.ts:162:13)

PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (692 ms)
    ✓ an unknown type fails synthesis with the file and the column named (18 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (2 ms)
    ✓ no schema files and no run-record schema → no tables (38 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (35 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (2 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object (2 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (2 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    ✓ a recursive $ref fails instead of looping (1 ms)
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (5 ms)
    ✓ every runs column type in the real run record, printed for review (31 ms)

PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (5 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (3 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (1 ms)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (65 ms)

PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (5 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (4 ms)
    ✓ with no account in config, the bucket name takes the deploying account (120 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (1 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (109 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3) (1 ms)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4)
    ✓ outputs name the bucket, database and workgroup (1 ms)

PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1234 ms)
    ✓ a NAT gateway is caught
    ✓ an internet gateway, its attachment and an egress-only gateway are caught (1 ms)
    ✓ a public subnet is caught
    ✓ a default route, IPv4 or IPv6, is caught (1 ms)
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (1 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught (1 ms)
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (1 ms)
    ✓ ingress into the task security group is caught, inline or as its own resource
    ✓ endpoint ingress other than 443 from a security group is caught
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation

PASS test/jsonata.test.ts
  the Spot path (P12)
    ✓ Catch output: StopCode SpotInterruption (7 ms)
    ✓ Catch output: stopCode SpotInterruption (1 ms)
    ✓ Catch output: EssentialContainerExited (exit 7) (1 ms)
    ✓ Catch output: States.Timeout (1 ms)
    ✓ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    ✓ Catch output: a Cause that is not JSON
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (606 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (740 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (2 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (3 ms)
    ✓ the first child state follows SpotEnabled (1 ms)
  Mode (D8, R1.3, R7.7)
    ✓ start (3 ms)
    ✓ rerun -a2 (4 ms)
    ✓ rerun -a12 (3 ms)
    ✓ publish -a3 (3 ms)
    ✓ publish -a10 (3 ms)
    ✓ id ending in -a with no digits (2 ms)
    ✓ 64-character id (3 ms)
    ✓ missing id (1 ms)
    ✓ null id
    ✓ numeric id
    ✓ id ending in -a2 (1 ms)
    ✓ id with a quote (1 ms)
    ✓ upper-case id
    ✓ 65-character id (1 ms)
    ✓ another name (1 ms)
    ✓ name <id>-a (1 ms)
    ✓ name <id>-a2x (1 ms)
    ✓ name of a longer id (1 ms)
    ✓ name shorter than the id (1 ms)
    ✓ name <id>-a0 (2 ms)
    ✓ name <id>-a1 (1 ms)
    ✓ name <id>-a01 (1 ms)
    ✓ publish_only "true" (2 ms)
    ✓ publish_only false (1 ms)
    ✓ publish_only with variants_key (2 ms)
    ✓ bare name with variants_key (2 ms)
    ✓ bare name with publish_only (1 ms)
    ✓ -a7 with a start input (2 ms)
    ✓ -a2 with the -a3 list (2 ms)
    ✓ -a2 with the full list (3 ms)
    ✓ -a2 with another study's list (2 ms)
    ✓ -a2 with a null variants_key (3 ms)
    ✓ -a2 with a numeric variants_key (2 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (2 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4) (1 ms)
    ✓ PartitionErrors?: no Errors (1 ms)
    ✓ PartitionErrors?: empty Errors
    ✓ PartitionErrors?: AlreadyExists only
    ✓ PartitionErrors?: another code (1 ms)
    ✓ PartitionErrors?: both
    ✓ Announce turns $summary into the event detail with numeric counts and the right status (1 ms)
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs (1 ms)

PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (1068 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (199 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (119 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (110 ms)

PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (5 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (3 ms)
    ✓ the task log group keeps 14 days (R5.1) (1 ms)
    ✓ only this account’s ECS tasks may assume the task and execution roles
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (1 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (137 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (116 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (115 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (95 ms)
    ✓ outputs give the cluster, log group and task definitions (1 ms)

  console.log
    lambdas/expand/Dockerfile: 124 files, 705745 bytes staged

      at Object.<anonymous> (test/workflow.test.ts:292:17)

  console.log
    lambdas/summary/Dockerfile: 124 files, 705745 bytes staged

      at Object.<anonymous> (test/workflow.test.ts:292:17)

PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (4 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (1 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (258 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (557 ms)
    ✓ names start with the project prefix (R8.6) (1 ms)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (1 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (1 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (4 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (3 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (1 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9) (1 ms)
    ✓ the topic emails the alert address, and only the three rules may publish to it
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (1 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (182 ms)
    ✓ the outputs the sim command reads

PASS test/app.test.ts
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (160 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2) (1 ms)
    ✓ every stack passes every guardrail (R9.1) (3 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2) (1 ms)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8) (1 ms)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (1955 ms)

PASS test/platform.test.ts
  the simulation image platform and tasks.architecture (ticket #40)
    the repository’s sim/Dockerfile
      ✓ with ARM64 it is refused: it pins --platform=linux/amd64 (349 ms)
      ✓ with X86_64 it is accepted (913 ms)
      ✓ buildApp refuses it with ARM64, with a ConfigError that names the architecture, the file and the pin (39 ms)
    a platform pinned on the only FROM
      ✓ linux/arm64 with X86_64 is refused (19 ms)
      ✓ linux/amd64 with X86_64 is accepted (118 ms)
      ✓ linux/arm64 with ARM64 is accepted (119 ms)
      ✓ a lower-case from is read too: linux/arm64 with X86_64 is refused (19 ms)
    nothing to compare
      ✓ a Dockerfile with no platform is accepted with either architecture (191 ms)
      ✓ a build variable as the platform is accepted with either architecture (345 ms)
      ✓ a folder with no Dockerfile gives no error and no session task definition, as before (82 ms)
    only the last FROM counts
      ✓ a first stage on linux/arm64 and a last stage on linux/amd64 is accepted with X86_64 (79 ms)
      ✓ a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64 (14 ms)
      ✓ a commented-out FROM after the real one is ignored: accepted with X86_64 (80 ms)
      ✓ a commented-out FROM after the real one is ignored: refused with ARM64, naming linux/amd64 (15 ms)
    the platform is compared as written, by its first two parts
      ✓ linux/arm64/v8 with ARM64 is accepted (77 ms)
      ✓ linux/arm64/v8 with X86_64 is refused, naming linux/arm64/v8 in full (14 ms)
      ✓ linux/arm/v7 is refused with X86_64 (14 ms)
      ✓ linux/arm/v7 is refused with ARM64 (16 ms)
    continued lines
      ✓ a continued RUN whose next line starts with "from" is not a FROM: accepted with X86_64 (79 ms)
      ✓ a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64 (16 ms)
      ✓ a platform on the continuation line of a FROM is read: refused with X86_64 (14 ms)
      ✓ a platform on the continuation line of a FROM is read: accepted with ARM64 (82 ms)
      ✓ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64 (15 ms)
    CRLF line endings
      ✓ a pinned FROM is refused with X86_64, and the named platform holds no carriage return (14 ms)
      ✓ a pinned FROM is accepted with ARM64 (78 ms)
      ✓ a platform on the continuation line of a FROM is still read: refused with X86_64 (17 ms)
    ticket #73: the first two parts of the value, and the last FROM
      ✓ a first part that differs is refused though the architecture matches: windows/amd64 with X86_64, windows/arm64 with ARM64 (28 ms)
      ✓ a first stage on linux/arm64 and a last FROM with no flag, on another image, is accepted with either architecture (159 ms)
      ✓ a second part that only starts with the wanted architecture is refused: linux/amd64x with X86_64, linux/arm64x with ARM64 (30 ms)
    ticket #73: how the lines are read
      ✓ blanks or a tab before FROM: the FROM is read, and linux/arm64 with X86_64 is refused (27 ms)
      ✓ a mixed-case From is read too: linux/arm64 with X86_64 is refused (16 ms)
      ✓ tabs between the words of a FROM: linux/arm64 is read, accepted with ARM64 and refused with X86_64 (92 ms)
      ✓ a line whose first word only starts with FROM is not a FROM: accepted with X86_64, refused with ARM64 naming linux/amd64 (93 ms)
      ✓ an indented comment line and a line of blanks only do not end a continued FROM: refused with X86_64 (14 ms)
      ✓ a tab, or spaces and tabs mixed, after the backslash continue the FROM: refused with X86_64 (27 ms)
      ✓ a comment line that ends in a backslash, before the FROM, does not swallow the FROM: refused with X86_64 (29 ms)
      ✓ a form feed (U+000C) after the backslash does not continue the FROM: no platform is read, accepted with either architecture (153 ms)
    ticket #73: the refusal’s line
      ✓ the line starts with config/test.json: tasks.architecture: and ends with the reason, for the other platform and for values that are neither (71 ms)
    ticket #73: a Dockerfile that is a folder
      ✓ a Dockerfile that is a folder ends synthesis with an error that names its path, and that is no ConfigError (13 ms)

Test Suites: 15 passed, 15 total
Tests:       281 passed, 281 total
Snapshots:   0 total
Time:        4.502 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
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

- **15 suites and 281 tests pass** (lines 413 and 414): thirteen more tests than in block 73-3, in the same 15 suites.
- **Under `PASS test/platform.test.ts`** (line 360) the output lists 39 tests: the 26 under the names they had (lines 363 to 394), and thirteen under the four names that start with "ticket #73" (lines 395 to 411).
- **The `0`** on line 35 is the count of `AWS_` variables. The traces of `env` and of `grep` are mixed on lines 33 and 34: the two sides of a pipe start at once. The container has no `~/.aws` folder (line 38) and runs with `--network none` (line 21).
- **`cdk synth -c stage=dev`** succeeded (line 422): `dev.json` has `X86_64`, and `sim/Dockerfile` pins `linux/amd64`.
- **Lines 4 and 21** are the two lines that end in a blank in the file.

**Block 73-11.** The last 20 lines after the change, against the last 20 lines before any edit (block 73-3):

```
tail -n 20 /tmp/aiops-73-r1/05-ci-after.txt > /tmp/aiops-73-r1/07-after.tail; echo $? > /tmp/aiops-73-r1/07-after.exit
diff /tmp/aiops-73-r1/07-before.tail /tmp/aiops-73-r1/07-after.tail > /tmp/aiops-73-r1/07-diff.txt 2>&1; echo $? > /tmp/aiops-73-r1/07-diff.exit
```

Exit codes: 0, 0 (`/tmp/aiops-73-r1/07-after.exit` and `/tmp/aiops-73-r1/07-diff.exit` each hold `0`).

`/tmp/aiops-73-r1/07-diff.txt` is empty: `diff` printed nothing. `/tmp/aiops-73-r1/07-after.tail` is not shown: it is the last 20 lines of the block above, lines 418 to 437, and they are the 20 lines shown under block 73-3. From `+ npx cdk synth` on, the output is the same before and after: the same six stacks with the same resources.

### After the last run: the head and `origin/main`

**Block 73-14.** Where the head and `origin/main` stand after the third round, which commits `origin/main` holds that the head does not, and whether those commits touch a file of this ticket. The three commands ran at 07:47:03:

```
git rev-parse HEAD origin/main > /tmp/aiops-73-r1/11-head-after.txt 2>&1; echo "exit $?" >> /tmp/aiops-73-r1/11-head-after.txt
git log --oneline HEAD..origin/main > /tmp/aiops-73-r1/11-main-log.txt 2>&1; echo $? > /tmp/aiops-73-r1/11-main-log.exit
git diff --stat HEAD origin/main -- infra docs/50-implementations/m1-infra-baseline.md docs/60-evidence/m1-infra-baseline.md sim/Dockerfile > /tmp/aiops-73-r1/11-main-diff.txt 2>&1; echo $? > /tmp/aiops-73-r1/11-main-diff.exit
```

Exit codes: 0, 0, 0. The first is the last line of `/tmp/aiops-73-r1/11-head-after.txt`; `/tmp/aiops-73-r1/11-main-log.exit` and `/tmp/aiops-73-r1/11-main-diff.exit` each hold `0`.

The first command's output (`/tmp/aiops-73-r1/11-head-after.txt`, whole; line ends trimmed: 0):

```
e2571d8862373c1509198e50334893a950bc950f
77dffded5f682c60cf4453e20f64bd92be7acada
exit 0
```

- **Line 1** is the head, `e2571d8862373c1509198e50334893a950bc950f`. It is the commit of block 73-1: the branch's head has not moved.
- **Line 2** is `origin/main`, `77dffded5f682c60cf4453e20f64bd92be7acada`. In block 73-1 it was the head's commit, and now it is another.

The second command's output (`/tmp/aiops-73-r1/11-main-log.txt`, whole; line ends trimmed: 0):

```
77dffde Merge pull request #95 from Toqqohsem/fix/m3-gombak-level
29f6c22 Merge pull request #94 from Toqqohsem/aiops/m2-fix
0b2a8bb fix(m3): Gombak is the level-6 relation in the region file (#43)
9b370d6 docs(m2): batch report and evidence for aiops/m2-fix
11e9ec5 fix(m2): measure how SUMO expands flows against bundles.flow_times (#39)
```

`origin/main` holds five commits that the head does not: two merges of pull requests, #95 and #94 (lines 1 and 2), one commit of module M3 (line 3) and two of module M2 (lines 4 and 5).

`/tmp/aiops-73-r1/11-main-diff.txt` is empty: `git diff --stat` printed nothing. Between the two commits no file differs under `infra/`, and M1's report, this file and `sim/Dockerfile` do not differ. The command compares the two commits, so the ticket's uncommitted change is no part of it.

- **Every run of this section was made on the head `e2571d8` with the ticket's uncommitted change.** No run was made on a tree that holds the newer `origin/main`, so no output shows what the suites give there.
- **When `origin/main` moved** is known only as between 04:31:40 (block 73-1) and 07:47:03 (this block). By this writing's brief it was fetched again in this repository during this job. No output shows when.
- **Bringing the branch up to `origin/main` is not this ticket's.** In the AIOps loop the orchestrator merges `main` into a batch, with `jobs.sh merge-main` (`ops/aiops/README.md`, "Safety" 3). That is Claude Code: `ops/aiops/jobs.sh` is the only way any agent writes to git, and a Kiro agent never merges (`ops/aiops/RULES.md`, "Roles" and "Every Kiro agent").

### The files' times

`kiro-doc-writer` listed the folder and the two code files for this fourth writing, after every run of the third round and after the files of block 73-14 were made, and wrote the time after it. This is where the times in this section come from. The list replaces the one of the third writing, which was made at 07:26:57, before block 73-14's files were:

```
ls -la --time-style=full-iso /tmp/aiops-73-r1/ infra/lib/constructs/platform.ts infra/test/platform.test.ts > /tmp/aiops-73-r1/docs/09-times.txt 2>&1; echo $? > /tmp/aiops-73-r1/docs/09-times.exit; date -u > /tmp/aiops-73-r1/docs/09-times.date
```

Exit code: 0 (`/tmp/aiops-73-r1/docs/09-times.exit` holds `0`).

Output (`/tmp/aiops-73-r1/docs/09-times.txt`, whole; line ends trimmed: 0):

```
-rw-rw-r-- 1 ubuntu ubuntu  4143 2026-12-29 06:04:07.522210024 +0000 infra/lib/constructs/platform.ts
-rw-rw-r-- 1 ubuntu ubuntu 20953 2026-12-29 07:18:14.928858555 +0000 infra/test/platform.test.ts

/tmp/aiops-73-r1/:
total 488
drwxrwxr-x    7 ubuntu ubuntu   4096 2026-12-29 07:47:03.040921351 +0000 .
drwxrwxrwt 5583 root   root   233472 2026-12-29 07:47:30.760825321 +0000 ..
-rw-rw-r--    1 ubuntu ubuntu     89 2026-12-29 04:31:40.213146167 +0000 00-head-before.txt
-rw-rw-r--    1 ubuntu ubuntu      7 2026-12-29 04:31:40.216242259 +0000 00-status-before.txt
-rw-rw-r--    1 ubuntu ubuntu     58 2026-12-29 04:32:21.336101030 +0000 01-ci-before.date
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 04:32:21.335826155 +0000 01-ci-before.exit
-rw-rw-r--    1 ubuntu ubuntu  28715 2026-12-29 04:32:20.895102409 +0000 01-ci-before.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:20:13.671238453 +0000 03-changes.exit
-rw-rw-r--    1 ubuntu ubuntu  19024 2026-12-29 07:20:12.821454713 +0000 03-changes.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:21:01.699296588 +0000 04-typecheck.exit
-rw-rw-r--    1 ubuntu ubuntu   1092 2026-12-29 07:20:57.445300535 +0000 04-typecheck.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:21:39.140362226 +0000 05-ci-after.exit
-rw-rw-r--    1 ubuntu ubuntu  30560 2026-12-29 07:21:38.692158270 +0000 05-ci-after.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:21:46.769770361 +0000 06-hashes.exit
-rw-rw-r--    1 ubuntu ubuntu    387 2026-12-29 07:21:46.769130512 +0000 06-hashes.txt
-rw-rw-r--    1 ubuntu ubuntu      4 2026-12-29 07:22:52.831902668 +0000 06-status.exit
-rw-rw-r--    1 ubuntu ubuntu    339 2026-12-29 07:22:52.830902671 +0000 06-status.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:22:52.832902664 +0000 07-after.exit
-rw-rw-r--    1 ubuntu ubuntu   1941 2026-12-29 07:22:52.832902664 +0000 07-after.tail
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 05:16:33.482731884 +0000 07-before.exit
-rw-rw-r--    1 ubuntu ubuntu   1941 2026-12-29 05:16:33.482344442 +0000 07-before.tail
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:22:52.833902661 +0000 07-diff.exit
-rw-rw-r--    1 ubuntu ubuntu      0 2026-12-29 07:22:52.832902664 +0000 07-diff.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 05:16:33.486260550 +0000 08-before-lines.exit
-rw-rw-r--    1 ubuntu ubuntu    520 2026-12-29 05:16:33.486260550 +0000 08-before-lines.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:20:44.872038586 +0000 09-survivors.exit
-rw-rw-r--    1 ubuntu ubuntu   1898 2026-12-29 07:20:43.448348855 +0000 09-survivors.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:22:52.837902647 +0000 10-numstat.exit
-rw-rw-r--    1 ubuntu ubuntu     72 2026-12-29 07:22:52.837902647 +0000 10-numstat.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:22:52.835902654 +0000 10-removed-lines.exit
-rw-rw-r--    1 ubuntu ubuntu    314 2026-12-29 07:22:52.835902654 +0000 10-removed-lines.txt
-rw-rw-r--    1 ubuntu ubuntu     89 2026-12-29 07:47:03.037921361 +0000 11-head-after.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:47:03.040921351 +0000 11-main-diff.exit
-rw-rw-r--    1 ubuntu ubuntu      0 2026-12-29 07:47:03.039921354 +0000 11-main-diff.txt
-rw-rw-r--    1 ubuntu ubuntu      2 2026-12-29 07:47:03.039921354 +0000 11-main-log.exit
-rw-rw-r--    1 ubuntu ubuntu    340 2026-12-29 07:47:03.038921358 +0000 11-main-log.txt
-rw-rw-r--    1 ubuntu ubuntu  14853 2026-12-29 06:27:26.934008099 +0000 changes.js
drwxrwxr-x    4 ubuntu ubuntu   4096 2026-12-29 07:48:29.386622175 +0000 docs
-rw-rw-r--    1 ubuntu ubuntu  12227 2026-12-29 04:37:30.996011350 +0000 platform.test.ts.head
-rw-rw-r--    1 ubuntu ubuntu   2357 2026-12-29 04:37:30.994011357 +0000 platform.ts.head
drwxrwxr-x    4 ubuntu ubuntu   4096 2026-12-29 07:39:51.023448364 +0000 review
drwxrwxr-x    2 ubuntu ubuntu   4096 2026-12-29 07:05:06.807589502 +0000 verify
drwxrwxr-x    2 ubuntu ubuntu   4096 2026-12-29 07:37:04.762980309 +0000 verify2
drwxrwxr-x    3 ubuntu ubuntu   4096 2026-12-29 06:27:26.915366227 +0000 work
```

The `date -u` line (`/tmp/aiops-73-r1/docs/09-times.date`, whole; line ends trimmed: 0):

```
Tue Dec 29 07:51:10 UTC 2026
```

- **The first two lines** are the two code files. Each was last written before the first output of blocks 73-8 to 73-12 was (07:20:12), and not since: the list was made at 07:51:10. So neither of the two code files was written again between the third round and this writing.
- **The five files whose names start with `11-`** are block 73-14's: its two outputs that are shown, its empty third output, and two exit codes. All five were written at 07:47:03.
- **The folders `work`, `review`, `verify` and `verify2`** hold working files of this job. Nothing in this section comes from them.
- **The folder `docs`** holds the script that placed these blocks, and the checks that `kiro-doc-writer` made.
- **A file's time** is when it was last written: for a run's output, about when the run ended.
