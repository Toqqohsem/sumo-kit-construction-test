/**
 * Bootstrap stack (design §10; R6.3–R6.6, D2, OQ-3). The trust's `sub` is GitHub's immutable form, not
 * R6.3's name-only form (deviation 22, docs/50-implementations/m1-infra-baseline.md).
 *
 * The GitHub OIDC deploy role that deploy-dev.yml assumes. Only in the app with `-c bootstrap=true`,
 * so CI's `cdk deploy --all` never deploys or changes the role it runs as. Ahmad deploys it (README §5 step 6).
 *
 * OIDC provider (OQ-3): `github.oidcProvider` "create" makes it; "import" uses the one already in the
 * deploying account, by the ARN built from that account. An account holds one provider per URL, so if
 * the create fails because it exists, set "import" and deploy again (README §5).
 */
import { Aws, CfnOutput, Duration, Stack } from 'aws-cdk-lib';
import * as iam from 'aws-cdk-lib/aws-iam';
import { Construct } from 'constructs';
import { StageConfig } from './config';
import { resourceName } from './naming';
import { ProjectStack, ProjectStackProps } from './project-stack';

export const GITHUB_OIDC_HOST = 'token.actions.githubusercontent.com';
export const STS_AUDIENCE = 'sts.amazonaws.com';

/**
 * The `sub` a deploy job's token carries. The repository uses GitHub's immutable subject
 * (`gh api repos/<owner>/<repo>/actions/oidc/customization/sub` shows `use_immutable_subject: true`), so the
 * owner and the repository each carry their numeric id, and the name-only form never matches. With the ids, a
 * repository that takes this name after a rename or a deletion cannot assume the role.
 */
export function githubSubject(github: StageConfig['github']): string {
  const { owner, ownerId, repo, repoId, environment } = github;
  return `repo:${owner}@${ownerId}/${repo}@${repoId}:environment:${environment}`;
}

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
            [`${GITHUB_OIDC_HOST}:sub`]: githubSubject(config.github),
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
