/**
 * Bootstrap stack (design §10; R6.3–R6.6, D2, OQ-3).
 *
 * The GitHub OIDC deploy role that deploy-dev.yml assumes. Only in the app with `-c bootstrap=true`,
 * so CI's `cdk deploy --all` never deploys or changes the role it runs as. Ahmad deploys it once.
 *
 * OIDC provider (OQ-3): `github.oidcProvider` "create" makes it; "import" uses the one already in the
 * deploying account, by the ARN built from that account. An account holds one provider per URL, so if
 * the create fails because it exists, set "import" and deploy again (README §5).
 */
import { Aws, CfnOutput, Duration, Stack } from 'aws-cdk-lib';
import * as iam from 'aws-cdk-lib/aws-iam';
import { Construct } from 'constructs';
import { resourceName } from './naming';
import { ProjectStack, ProjectStackProps } from './project-stack';

export const GITHUB_OIDC_HOST = 'token.actions.githubusercontent.com';
export const STS_AUDIENCE = 'sts.amazonaws.com';

export class BootstrapStack extends ProjectStack {
  readonly providerArn: string;
  readonly deployRole: iam.Role;

  constructor(scope: Construct, id: string, props: ProjectStackProps) {
    super(scope, id, props);
    const { config } = props;
    const stack = Stack.of(this);

    if (config.github.oidcProvider === 'create') {
      const provider = new iam.CfnOIDCProvider(this, 'GitHubOidcProvider', {
        url: `https://${GITHUB_OIDC_HOST}`,
        clientIdList: [STS_AUDIENCE],
      });
      this.providerArn = provider.attrArn;
    } else {
      this.providerArn = stack.formatArn({
        service: 'iam',
        region: '',
        account: Aws.ACCOUNT_ID,
        resource: 'oidc-provider',
        resourceName: GITHUB_OIDC_HOST,
      });
    }

    const { owner, repo, environment } = config.github;
    this.deployRole = new iam.Role(this, 'DeployRole', {
      roleName: resourceName(config.stage, 'github-deploy'),
      description: `GitHub Actions deploy role for ${owner}/${repo}, environment ${environment} only`,
      maxSessionDuration: Duration.hours(1),
      assumedBy: new iam.FederatedPrincipal(
        this.providerArn,
        {
          StringEquals: {
            [`${GITHUB_OIDC_HOST}:aud`]: STS_AUDIENCE,
            // A job that names an environment gets this subject, not the branch ref (aws.md › IAM).
            [`${GITHUB_OIDC_HOST}:sub`]: `repo:${owner}/${repo}:environment:${environment}`,
          },
        },
        'sts:AssumeRoleWithWebIdentity',
      ),
      inlinePolicies: {
        [resourceName(config.stage, 'github-deploy')]: new iam.PolicyDocument({
          statements: [
            // Only this project's CDK bootstrap roles (its qualifier), in any bootstrapped Region (R6.4).
            new iam.PolicyStatement({
              sid: 'AssumeProjectCdkRoles',
              actions: ['sts:AssumeRole'],
              resources: [stack.formatArn({ service: 'iam', region: '', resource: 'role', resourceName: `cdk-${config.cdkQualifier}-*` })],
            }),
          ],
        }),
      },
    });

    new CfnOutput(this, 'DeployRoleArn', {
      value: this.deployRole.roleArn,
      description: 'Set as the repository variable AWS_DEPLOY_ROLE_ARN (README §5)',
    });
  }
}
