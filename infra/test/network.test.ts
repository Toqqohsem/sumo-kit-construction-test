import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { checkTemplate, defaultEgressKept, ingressIntoGroup, openEgress } from '../lib/guardrails';
import { NetworkStack } from '../lib/network-stack';
import { projectStackProps } from '../lib/project-stack';
import { fixtureConfig } from './helpers';

function synth(): { stack: NetworkStack; t: Template } {
  const app = new App();
  const stack = new NetworkStack(app, 'Network', projectStackProps(fixtureConfig(), 'network', 'network'));
  return { stack, t: Template.fromStack(stack) };
}

const { stack, t } = synth();
const resources = t.toJSON().Resources as Record<string, { Type: string; Properties?: any }>;
const ofType = (type: string) => Object.entries(resources).filter(([, r]) => r.Type === type);
const taskSgId = stack.getLogicalId(stack.taskSecurityGroup.node.defaultChild as any);
const endpointSgId = stack.getLogicalId(stack.endpointSecurityGroup.node.defaultChild as any);

describe('network stack', () => {
  test('every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1)', () => {
    expect(checkTemplate(t.toJSON())).toEqual([]);
    expect(ingressIntoGroup(t.toJSON(), taskSgId)).toEqual([]);
    expect(defaultEgressKept(t.toJSON())).toEqual([]);
    expect(openEgress(t.toJSON())).toEqual([]);
  });

  test('no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2)', () => {
    for (const type of [
      'AWS::EC2::NatGateway',
      'AWS::EC2::InternetGateway',
      'AWS::EC2::VPCGatewayAttachment',
      'AWS::EC2::EgressOnlyInternetGateway',
    ]) {
      t.resourceCountIs(type, 0);
    }
  });

  test('one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1)', () => {
    t.resourceCountIs('AWS::EC2::VPC', 1);
    t.hasResourceProperties('AWS::EC2::VPC', { CidrBlock: '10.0.0.0/16' });
    const subnets = ofType('AWS::EC2::Subnet');
    expect(subnets).toHaveLength(2);
    expect(subnets.map(([, s]) => s.Properties.AvailabilityZone).sort()).toEqual(['ap-southeast-5a', 'ap-southeast-5b']);
    for (const [, s] of subnets) expect(s.Properties.MapPublicIpOnLaunch).toBe(false);
  });

  test('no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)', () => {
    t.resourceCountIs('AWS::EC2::Route', 0);
  });

  test('the S3 gateway endpoint is on every route table (R3.3)', () => {
    const routeTables = ofType('AWS::EC2::RouteTable').map(([id]) => id).sort();
    expect(routeTables).toHaveLength(2);
    const s3 = ofType('AWS::EC2::VPCEndpoint').filter(([, e]) => e.Properties.VpcEndpointType === 'Gateway');
    expect(s3).toHaveLength(1);
    expect(JSON.stringify(s3[0][1].Properties.ServiceName)).toContain('.s3');
    expect(s3[0][1].Properties.RouteTableIds.map((r: any) => r.Ref).sort()).toEqual(routeTables);
  });

  test('three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3)', () => {
    const iface = ofType('AWS::EC2::VPCEndpoint').filter(([, e]) => e.Properties.VpcEndpointType === 'Interface');
    expect(iface.map(([, e]) => e.Properties.ServiceName).sort()).toEqual([
      'com.amazonaws.ap-southeast-5.ecr.api',
      'com.amazonaws.ap-southeast-5.ecr.dkr',
      'com.amazonaws.ap-southeast-5.logs',
    ]);
    for (const [, e] of iface) {
      expect(e.Properties.PrivateDnsEnabled).toBe(true);
      expect(e.Properties.SecurityGroupIds).toEqual([{ 'Fn::GetAtt': [endpointSgId, 'GroupId'] }]);
    }
  });

  test('the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4)', () => {
    const sg = resources[taskSgId].Properties;
    expect(sg.SecurityGroupIngress).toBeUndefined();
    expect(sg.SecurityGroupEgress).toEqual([
      {
        IpProtocol: 'tcp',
        FromPort: 443,
        ToPort: 443,
        DestinationSecurityGroupId: { 'Fn::GetAtt': [endpointSgId, 'GroupId'] },
        Description: 'HTTPS to the interface endpoints',
      },
      {
        IpProtocol: 'tcp',
        FromPort: 443,
        ToPort: 443,
        DestinationPrefixListId: 'pl-0123abcd',
        Description: 'HTTPS to S3 through the gateway endpoint',
      },
    ]);
    // No separate rule adds to it, and no ingress resource targets it.
    for (const [, r] of [...ofType('AWS::EC2::SecurityGroupEgress'), ...ofType('AWS::EC2::SecurityGroupIngress')]) {
      expect(r.Properties.GroupId).not.toEqual({ 'Fn::GetAtt': [taskSgId, 'GroupId'] });
    }
  });

  test('the endpoint security group allows only 443 from the task security group (R3.5)', () => {
    const sg = resources[endpointSgId].Properties;
    expect(sg.SecurityGroupIngress).toBeUndefined();
    const ingress = ofType('AWS::EC2::SecurityGroupIngress');
    expect(ingress).toHaveLength(1);
    expect(ingress[0][1].Properties).toEqual({
      GroupId: { 'Fn::GetAtt': [endpointSgId, 'GroupId'] },
      SourceSecurityGroupId: { 'Fn::GetAtt': [taskSgId, 'GroupId'] },
      IpProtocol: 'tcp',
      FromPort: 443,
      ToPort: 443,
      Description: 'HTTPS from sumo-sim tasks',
    });
    // Its only inline egress is CDK's placeholder that matches no traffic, so AWS's default allow-all is removed.
    expect(sg.SecurityGroupEgress).toEqual([
      { CidrIp: '255.255.255.255/32', Description: 'Disallow all traffic', IpProtocol: 'icmp', FromPort: 252, ToPort: 86 },
    ]);
  });

  test('the default security group loses its rules (restrictDefaultSecurityGroup)', () => {
    t.resourceCountIs('Custom::VpcRestrictDefaultSG', 1);
  });

  test('outputs give the subnet ids and the task security group for RunTask', () => {
    t.hasOutput('TaskSubnetIds', {});
    t.hasOutput('TaskSecurityGroupId', { Value: { 'Fn::GetAtt': [taskSgId, 'GroupId'] } });
  });

  test('nothing in the stack needs a context lookup (R1.5)', () => {
    const app = new App();
    new NetworkStack(app, 'Network', projectStackProps(fixtureConfig(), 'network', 'network'));
    expect(app.synth().manifest.missing ?? []).toEqual([]);
  });
});
