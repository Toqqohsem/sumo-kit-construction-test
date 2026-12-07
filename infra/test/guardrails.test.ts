/**
 * Each guard must catch a template broken on purpose (design §15). A guard that passes everything
 * would let the very thing it exists to stop through, so every guard is tested against a failure.
 */
import { App, Stack } from 'aws-cdk-lib';
import { buildApp } from '../lib/app';
import { loadConfig } from '../lib/config';
import {
  CfnTemplate,
  checkTemplate,
  defaultEgressKept,
  defaultRoutes,
  glueCrawlers,
  GUARDS,
  ingressIntoGroup,
  internetGateways,
  natGateways,
  nonTlsBuckets,
  openEgress,
  publicBuckets,
  publicSubnets,
  securityGroupIngress,
  taskRoleWritesOutsidePrefixes,
} from '../lib/guardrails';

const T = (resources: Record<string, any>): CfnTemplate => ({ Resources: resources });

const goodBucket = {
  Bucket: {
    Type: 'AWS::S3::Bucket',
    Properties: {
      PublicAccessBlockConfiguration: { BlockPublicAcls: true, BlockPublicPolicy: true, IgnorePublicAcls: true, RestrictPublicBuckets: true },
    },
  },
  BucketPolicy: {
    Type: 'AWS::S3::BucketPolicy',
    Properties: {
      Bucket: { Ref: 'Bucket' },
      PolicyDocument: {
        Statement: [{ Effect: 'Deny', Principal: { AWS: '*' }, Action: 's3:*', Condition: { Bool: { 'aws:SecureTransport': 'false' } } }],
      },
    },
  },
};

const taskRole = (statements: any[]) => ({
  TaskRole: {
    Type: 'AWS::IAM::Role',
    Properties: {
      AssumeRolePolicyDocument: { Statement: [{ Effect: 'Allow', Principal: { Service: 'ecs-tasks.amazonaws.com' }, Action: 'sts:AssumeRole' }] },
      Policies: [{ PolicyName: 'p', PolicyDocument: { Statement: statements } }],
    },
  },
});
const obj = (key: string) => ({ 'Fn::Join': ['', [{ 'Fn::GetAtt': ['Bucket', 'Arn'] }, `/${key}`]] });

const sg = (id: string, props: any) => ({ [id]: { Type: 'AWS::EC2::SecurityGroup', Properties: { GroupDescription: id, ...props } } });
const NO_TRAFFIC = [{ CidrIp: '255.255.255.255/32', IpProtocol: 'icmp', FromPort: 252, ToPort: 86 }];

describe('guardrails', () => {
  test('every template of the dev app passes every guard (with the bootstrap stack too)', () => {
    const app = new App();
    buildApp(app, loadConfig('dev'), { bootstrap: true });
    const asm = app.synth();
    const stacks = app.node.children.filter((c): c is Stack => Stack.isStack(c));
    expect(stacks).toHaveLength(7); // M1's six plus M4's workflow stack
    for (const s of stacks) expect(checkTemplate(asm.getStackByName(s.stackName).template)).toEqual([]);
  });

  test('a NAT gateway is caught', () => {
    expect(natGateways(T({ Nat: { Type: 'AWS::EC2::NatGateway', Properties: {} } }))).toEqual(['Nat: NAT gateway']);
  });

  test('an internet gateway, its attachment and an egress-only gateway are caught', () => {
    const t = T({
      Igw: { Type: 'AWS::EC2::InternetGateway' },
      Att: { Type: 'AWS::EC2::VPCGatewayAttachment', Properties: { InternetGatewayId: { Ref: 'Igw' } } },
      Eigw: { Type: 'AWS::EC2::EgressOnlyInternetGateway' },
    });
    expect(internetGateways(t)).toHaveLength(3);
  });

  test('a public subnet is caught', () => {
    expect(publicSubnets(T({ Pub: { Type: 'AWS::EC2::Subnet', Properties: { MapPublicIpOnLaunch: true } } }))).toEqual([
      'Pub: subnet assigns public addresses',
    ]);
    expect(publicSubnets(T({ Priv: { Type: 'AWS::EC2::Subnet', Properties: { MapPublicIpOnLaunch: false } } }))).toEqual([]);
  });

  test('a default route, IPv4 or IPv6, is caught', () => {
    const t = T({
      R4: { Type: 'AWS::EC2::Route', Properties: { DestinationCidrBlock: '0.0.0.0/0', GatewayId: { Ref: 'Igw' } } },
      R6: { Type: 'AWS::EC2::Route', Properties: { DestinationIpv6CidrBlock: '::/0' } },
    });
    expect(defaultRoutes(t)).toEqual(['R4: default route', 'R6: default route']);
  });

  test('a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught', () => {
    expect(publicBuckets(T(goodBucket))).toEqual([]);
    const flagOff = structuredClone(goodBucket);
    flagOff.Bucket.Properties.PublicAccessBlockConfiguration.RestrictPublicBuckets = false;
    expect(publicBuckets(T(flagOff))).toEqual(['Bucket: RestrictPublicBuckets is not true']);
    const acl = structuredClone(goodBucket) as any;
    acl.Bucket.Properties.AccessControl = 'PublicRead';
    expect(publicBuckets(T(acl))).toEqual(['Bucket: public ACL PublicRead']);
    const open = structuredClone(goodBucket) as any;
    open.BucketPolicy.Properties.PolicyDocument.Statement.push({ Effect: 'Allow', Principal: '*', Action: 's3:GetObject', Resource: '*' });
    expect(publicBuckets(T(open))).toEqual(['BucketPolicy: Allow to anyone with no condition']);
  });

  test('a bucket whose policy does not deny non-TLS requests is caught', () => {
    expect(nonTlsBuckets(T(goodBucket))).toEqual([]);
    expect(nonTlsBuckets(T({ Bucket: goodBucket.Bucket }))).toEqual(['Bucket: no bucket policy statement denies non-TLS requests']);
  });

  test('a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket', () => {
    const ok = [{ Effect: 'Allow', Action: 's3:PutObject', Resource: [obj('results/*'), obj('runs/*'), obj('viewer-data/*'), obj('worlds/*')] }];
    expect(taskRoleWritesOutsidePrefixes(T(taskRole(ok)))).toEqual([]);
    expect(taskRoleWritesOutsidePrefixes(T(taskRole([{ Effect: 'Allow', Action: 's3:PutObject', Resource: obj('inputs/*') }])))).toEqual([
      'TaskRole: s3:PutObject on ${Bucket.Arn}/inputs/*',
    ]);
    expect(taskRoleWritesOutsidePrefixes(T(taskRole([{ Effect: 'Allow', Action: 's3:*', Resource: obj('results/*') }])))).toEqual([]);
    expect(taskRoleWritesOutsidePrefixes(T(taskRole([{ Effect: 'Allow', Action: 's3:DeleteObject', Resource: obj('*') }])))).toEqual([
      'TaskRole: s3:DeleteObject on ${Bucket.Arn}/*',
    ]);
    expect(taskRoleWritesOutsidePrefixes(T(taskRole([{ Effect: 'Allow', Action: '*', Resource: '*' }])))).toEqual(['TaskRole: * on *']);
    // A grant attached as a separate policy is seen too.
    const attached = T({
      ...taskRole(ok),
      Extra: { Type: 'AWS::IAM::Policy', Properties: { Roles: [{ Ref: 'TaskRole' }], PolicyDocument: { Statement: [{ Effect: 'Allow', Action: 's3:PutObject', Resource: obj('studies/*') }] } } },
    });
    expect(taskRoleWritesOutsidePrefixes(attached)).toEqual(['TaskRole: s3:PutObject on ${Bucket.Arn}/studies/*']);
  });

  test('ingress into the task security group is caught, inline or as its own resource', () => {
    const inline = T(sg('TaskSg', { SecurityGroupIngress: [{ IpProtocol: 'tcp', FromPort: 22, ToPort: 22, CidrIp: '10.0.0.0/16' }], SecurityGroupEgress: NO_TRAFFIC }));
    expect(ingressIntoGroup(inline, 'TaskSg')).toEqual(['TaskSg (inline): ingress into TaskSg']);
    expect(securityGroupIngress(inline)).toEqual(['TaskSg (inline): ingress tcp 22-22 from 10.0.0.0/16']);
    const separate = T({
      ...sg('TaskSg', { SecurityGroupEgress: NO_TRAFFIC }),
      In: { Type: 'AWS::EC2::SecurityGroupIngress', Properties: { GroupId: { 'Fn::GetAtt': ['TaskSg', 'GroupId'] }, IpProtocol: 'tcp', FromPort: 443, ToPort: 443, SourceSecurityGroupId: 'sg-1' } },
    });
    expect(ingressIntoGroup(separate, 'TaskSg')).toEqual(['In: ingress into TaskSg']);
  });

  test('endpoint ingress other than 443 from a security group is caught', () => {
    const ok = T({ In: { Type: 'AWS::EC2::SecurityGroupIngress', Properties: { GroupId: 'sg-e', IpProtocol: 'tcp', FromPort: 443, ToPort: 443, SourceSecurityGroupId: 'sg-t' } } });
    expect(securityGroupIngress(ok)).toEqual([]);
    const fromCidr = T({ In: { Type: 'AWS::EC2::SecurityGroupIngress', Properties: { GroupId: 'sg-e', IpProtocol: 'tcp', FromPort: 443, ToPort: 443, CidrIp: '10.0.0.0/16' } } });
    expect(securityGroupIngress(fromCidr)).toEqual(['In: ingress tcp 443-443 from 10.0.0.0/16']);
    const allPorts = T({ In: { Type: 'AWS::EC2::SecurityGroupIngress', Properties: { GroupId: 'sg-e', IpProtocol: '-1', SourceSecurityGroupId: 'sg-t' } } });
    expect(securityGroupIngress(allPorts)).toHaveLength(1);
  });

  test('a security group with no inline egress (AWS default allow-all stays) is caught', () => {
    const t = T({
      ...sg('TaskSg', {}),
      Eg: { Type: 'AWS::EC2::SecurityGroupEgress', Properties: { GroupId: { 'Fn::GetAtt': ['TaskSg', 'GroupId'] }, IpProtocol: 'tcp', FromPort: 443, ToPort: 443, DestinationPrefixListId: 'pl-1' } },
    });
    expect(defaultEgressKept(t)).toEqual(["TaskSg: no inline egress, so AWS's default allow-all egress stays"]);
    expect(defaultEgressKept(T(sg('Ok', { SecurityGroupEgress: NO_TRAFFIC })))).toEqual([]);
  });

  test('egress to 0.0.0.0/0 or ::/0 is caught', () => {
    const t = T(sg('Sg', { SecurityGroupEgress: [{ IpProtocol: '-1', CidrIp: '0.0.0.0/0' }] }));
    expect(openEgress(t)).toEqual(['Sg: egress to 0.0.0.0/0']);
  });

  test('a Glue crawler is caught', () => {
    expect(glueCrawlers(T({ C: { Type: 'AWS::Glue::Crawler', Properties: {} } }))).toEqual(['C: Glue crawler']);
  });

  test('checkTemplate runs every guard and labels each violation', () => {
    expect(Object.keys(GUARDS)).toHaveLength(11);
    const broken = T({ Nat: { Type: 'AWS::EC2::NatGateway' }, C: { Type: 'AWS::Glue::Crawler' } });
    expect(checkTemplate(broken)).toEqual(['natGateways: Nat: NAT gateway', 'glueCrawlers: C: Glue crawler']);
  });
});
