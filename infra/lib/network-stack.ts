/**
 * Network stack (design §5; R3.1–R3.5, R1.5).
 *
 * One VPC across the two configured zones with private isolated subnets only: no internet gateway,
 * no NAT gateway, no public subnet, no default route. Tasks reach S3 through a gateway endpoint and
 * ECR and CloudWatch Logs through interface endpoints with private DNS.
 */
import { CfnOutput, Fn, Validations } from 'aws-cdk-lib';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import { Construct } from 'constructs';
import { ProjectStack, ProjectStackProps } from './project-stack';

export const HTTPS = 443;

export class NetworkStack extends ProjectStack {
  readonly vpc: ec2.Vpc;
  readonly taskSecurityGroup: ec2.SecurityGroup;
  readonly endpointSecurityGroup: ec2.SecurityGroup;
  readonly taskSubnets: ec2.SubnetSelection = { subnetType: ec2.SubnetType.PRIVATE_ISOLATED };

  constructor(scope: Construct, id: string, props: ProjectStackProps) {
    super(scope, id, props);
    const { config } = props;

    this.vpc = new ec2.Vpc(this, 'Vpc', {
      ipAddresses: ec2.IpAddresses.cidr(config.vpcCidr),
      availabilityZones: [...config.availabilityZones],
      natGateways: 0,
      subnetConfiguration: [{ name: 'isolated', subnetType: ec2.SubnetType.PRIVATE_ISOLATED, cidrMask: 20 }],
      restrictDefaultSecurityGroup: true,
    });
    // The zones come from config on purpose: a lookup would need AWS credentials (R1.5, design §3).
    Validations.of(this.vpc).acknowledge({
      id: 'CloudFormation-Validate::W3010',
      reason: 'Availability Zones come from config/<stage>.json so that synthesis never looks them up (R1.5)',
    });

    // S3 gateway endpoint on every isolated subnet's route table (R3.3).
    this.vpc.addGatewayEndpoint('S3', {
      service: ec2.GatewayVpcEndpointAwsService.S3,
      subnets: [this.taskSubnets],
    });

    this.taskSecurityGroup = new ec2.SecurityGroup(this, 'TaskSecurityGroup', {
      vpc: this.vpc,
      allowAllOutbound: false,
      description: 'sumo-sim tasks: no ingress; egress 443 to the endpoints and to S3 only',
    });
    this.endpointSecurityGroup = new ec2.SecurityGroup(this, 'EndpointSecurityGroup', {
      vpc: this.vpc,
      allowAllOutbound: false,
      description: 'sumo-sim interface endpoints: ingress 443 from the task security group only',
    });

    // Task egress: 443 to the interface endpoints and to S3's managed prefix list (R3.4, OQ-17).
    // Written inline on purpose. CDK cannot inline a rule whose peer is a security group or a prefix list,
    // so addEgressRule() would create separate AWS::EC2::SecurityGroupEgress resources and drop the
    // group's "no traffic" placeholder. A group with no inline egress keeps AWS's default allow-all
    // egress rule, which the separate rules would only add to. Inline rules replace that default.
    const taskSg = this.taskSecurityGroup.node.defaultChild as ec2.CfnSecurityGroup;
    taskSg.addPropertyOverride('SecurityGroupEgress', [
      {
        IpProtocol: 'tcp',
        FromPort: HTTPS,
        ToPort: HTTPS,
        DestinationSecurityGroupId: this.endpointSecurityGroup.securityGroupId,
        Description: 'HTTPS to the interface endpoints',
      },
      {
        IpProtocol: 'tcp',
        FromPort: HTTPS,
        ToPort: HTTPS,
        DestinationPrefixListId: config.network.s3PrefixListId,
        Description: 'HTTPS to S3 through the gateway endpoint',
      },
    ]);
    // Endpoint ingress: 443 from the tasks only (R3.5). No rule ever opens the task group to ingress.
    this.endpointSecurityGroup.addIngressRule(this.taskSecurityGroup, ec2.Port.tcp(HTTPS), 'HTTPS from sumo-sim tasks');

    const interfaceEndpoints: Array<[string, ec2.InterfaceVpcEndpointAwsService]> = [
      ['EcrApi', ec2.InterfaceVpcEndpointAwsService.ECR],
      ['EcrDocker', ec2.InterfaceVpcEndpointAwsService.ECR_DOCKER],
      ['Logs', ec2.InterfaceVpcEndpointAwsService.CLOUDWATCH_LOGS],
    ];
    for (const [id, service] of interfaceEndpoints) {
      this.vpc.addInterfaceEndpoint(id, {
        service,
        privateDnsEnabled: true,
        subnets: this.taskSubnets,
        securityGroups: [this.endpointSecurityGroup],
        // `open: true` (the default) would add ingress from the whole VPC CIDR.
        open: false,
      });
    }

    new CfnOutput(this, 'TaskSubnetIds', {
      value: Fn.join(',', this.vpc.selectSubnets(this.taskSubnets).subnetIds),
      description: 'Comma-separated isolated subnet ids for RunTask (smoke-task.sh, M4)',
    });
    new CfnOutput(this, 'TaskSecurityGroupId', {
      value: this.taskSecurityGroup.securityGroupId,
      description: 'Security group for RunTask (smoke-task.sh, M4)',
    });
  }
}
