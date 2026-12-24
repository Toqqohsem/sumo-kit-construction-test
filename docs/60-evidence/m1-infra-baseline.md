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
