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

## Not yet evidenced: the done-when checks (post-merge)

M1's done-when (CI deploys; a test task writes to S3 with no internet route) needs AWS, so it runs after the merge, by Ahmad, in README §5 steps 8–10. Their output goes into this file through a follow-up PR (OQ-16, default kept).
