import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { loadConfig, StageConfig } from '../lib/config';
import { BootstrapStack, githubSubject } from '../lib/bootstrap-stack';
import { projectStackProps } from '../lib/project-stack';
import { fixtureConfig } from './helpers';

function synth(config: StageConfig = fixtureConfig()): { stack: BootstrapStack; t: Template } {
  const app = new App();
  const stack = new BootstrapStack(app, 'Bootstrap', projectStackProps(config, 'bootstrap', 'bootstrap'));
  return { stack, t: Template.fromStack(stack) };
}

const deployRole = (t: Template) =>
  Object.values<any>(t.findResources('AWS::IAM::Role')).find((r) => r.Properties.RoleName === 'sumo-sim-test-github-deploy').Properties;

describe('bootstrap stack', () => {
  test('"create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3)', () => {
    const { t } = synth();
    t.resourceCountIs('AWS::IAM::OIDCProvider', 1);
    const [p] = Object.values<any>(t.findResources('AWS::IAM::OIDCProvider'));
    expect(p.Properties.Url).toBe('https://token.actions.githubusercontent.com');
    expect(p.Properties.ClientIdList).toEqual(['sts.amazonaws.com']);
    expect(p.Properties.ThumbprintList).toBeUndefined();
  });

  test('"import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3)', () => {
    const { t } = synth(fixtureConfig((r) => (r.github.oidcProvider = 'import')));
    t.resourceCountIs('AWS::IAM::OIDCProvider', 0);
    expect(deployRole(t).AssumeRolePolicyDocument.Statement[0].Principal).toEqual({
      Federated: {
        'Fn::Join': ['', ['arn:', { Ref: 'AWS::Partition' }, ':iam::', { Ref: 'AWS::AccountId' }, ':oidc-provider/token.actions.githubusercontent.com']],
      },
    });
  });

  test('the deploy role trusts exactly aud = sts.amazonaws.com and GitHub’s immutable sub, repo:<owner>@<id>/<repo>@<id>:environment:dev (R6.3)', () => {
    const { stack, t } = synth();
    const providerId = Object.keys(t.findResources('AWS::IAM::OIDCProvider'))[0];
    const r = deployRole(t);
    expect(r.MaxSessionDuration).toBe(3600);
    expect(r.AssumeRolePolicyDocument.Statement).toEqual([
      {
        Action: 'sts:AssumeRoleWithWebIdentity',
        Effect: 'Allow',
        Principal: { Federated: { 'Fn::GetAtt': [providerId, 'Arn'] } },
        Condition: {
          StringEquals: {
            'token.actions.githubusercontent.com:aud': 'sts.amazonaws.com',
            'token.actions.githubusercontent.com:sub': 'repo:example-owner@1000001/example-repo@2000002:environment:dev',
          },
        },
      },
    ]);
    expect(stack.stackName).toBe('sumo-sim-test-bootstrap');
  });

  test('the committed dev config gives the subject GitHub reports for this repository', () => {
    // `gh api repos/Toqqohsem/sumo-kit-construction-test/actions/oidc/customization/sub` on 9 Dec 2026:
    // {"use_default":true,"use_immutable_subject":true,"sub_claim_prefix":"repo:Toqqohsem@87747350/sumo-kit-construction-test@1481547847"}
    expect(githubSubject(loadConfig('dev').github)).toBe(
      'repo:Toqqohsem@87747350/sumo-kit-construction-test@1481547847:environment:dev',
    );
  });

  test('the deploy role may only assume this qualifier’s CDK roles in this account (R6.4)', () => {
    const r = deployRole(synth().t);
    expect(r.ManagedPolicyArns).toBeUndefined();
    expect(r.Policies).toHaveLength(1);
    expect(r.Policies[0].PolicyDocument.Statement).toEqual([
      {
        Sid: 'AssumeProjectCdkRoles',
        Effect: 'Allow',
        Action: 'sts:AssumeRole',
        Resource: { 'Fn::Join': ['', ['arn:', { Ref: 'AWS::Partition' }, ':iam::111111111111:role/cdk-testqual-*']] },
      },
    ]);
  });

  test('the stack holds only the provider and the role, and outputs the role ARN', () => {
    const { t } = synth();
    expect(Object.values<any>(t.toJSON().Resources).map((r) => r.Type).sort()).toEqual(['AWS::IAM::OIDCProvider', 'AWS::IAM::Role']);
    t.hasOutput('DeployRoleArn', {});
  });
});
