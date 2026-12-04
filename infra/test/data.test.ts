import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { StageConfig } from '../lib/config';
import { DataStack } from '../lib/data-stack';
import { checkTemplate, glueCrawlers, nonTlsBuckets, publicBuckets } from '../lib/guardrails';
import { projectStackProps } from '../lib/project-stack';
import { fixtureConfig } from './helpers';

function synth(config: StageConfig = fixtureConfig()): { stack: DataStack; t: Template } {
  const app = new App();
  const stack = new DataStack(app, 'Data', projectStackProps(config, 'data', 'data'));
  return { stack, t: Template.fromStack(stack) };
}

const { stack, t } = synth();
const bucketId = stack.getLogicalId(stack.bucket.node.defaultChild as any);

describe('data stack', () => {
  test('every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1)', () => {
    const tpl = t.toJSON();
    expect(publicBuckets(tpl)).toEqual([]);
    expect(nonTlsBuckets(tpl)).toEqual([]);
    expect(glueCrawlers(tpl)).toEqual([]);
    expect(checkTemplate(tpl)).toEqual([]);
  });

  test('the bucket is named sumo-sim-<account>-<region> (R4.1)', () => {
    t.resourceCountIs('AWS::S3::Bucket', 1);
    t.hasResourceProperties('AWS::S3::Bucket', { BucketName: 'sumo-sim-111111111111-ap-southeast-5' });
  });

  test('with no account in config, the bucket name takes the deploying account', () => {
    const { t: t2 } = synth(fixtureConfig((r) => (r.account = null)));
    t2.hasResourceProperties('AWS::S3::Bucket', {
      BucketName: { 'Fn::Join': ['', ['sumo-sim-', { Ref: 'AWS::AccountId' }, '-ap-southeast-5']] },
    });
  });

  test('versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1)', () => {
    t.hasResourceProperties('AWS::S3::Bucket', {
      VersioningConfiguration: { Status: 'Enabled' },
      PublicAccessBlockConfiguration: {
        BlockPublicAcls: true,
        BlockPublicPolicy: true,
        IgnorePublicAcls: true,
        RestrictPublicBuckets: true,
      },
      BucketEncryption: { ServerSideEncryptionConfiguration: [{ ServerSideEncryptionByDefault: { SSEAlgorithm: 'AES256' } }] },
      OwnershipControls: { Rules: [{ ObjectOwnership: 'BucketOwnerEnforced' }] },
    });
  });

  test('the bucket policy denies every request that is not TLS (R4.1)', () => {
    const policies = t.findResources('AWS::S3::BucketPolicy');
    expect(Object.keys(policies)).toHaveLength(1);
    const statements = Object.values<any>(policies)[0].Properties.PolicyDocument.Statement;
    expect(statements).toEqual([
      expect.objectContaining({
        Effect: 'Deny',
        Action: 's3:*',
        Principal: { AWS: '*' },
        Condition: { Bool: { 'aws:SecureTransport': 'false' } },
      }),
    ]);
  });

  test('noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5)', () => {
    t.hasResourceProperties('AWS::S3::Bucket', {
      LifecycleConfiguration: { Rules: [{ Id: 'noncurrent-30-days', NoncurrentVersionExpiration: { NoncurrentDays: 30 }, Status: 'Enabled' }] },
    });
    const { t: t2 } = synth(fixtureConfig((r) => (r.athena.resultsExpiryDays = 7)));
    t2.hasResourceProperties('AWS::S3::Bucket', {
      LifecycleConfiguration: {
        Rules: [
          { Id: 'noncurrent-30-days', NoncurrentVersionExpiration: { NoncurrentDays: 30 }, Status: 'Enabled' },
          { Id: 'athena-results-expiry', Prefix: 'athena-results/', ExpirationInDays: 7, Status: 'Enabled' },
        ],
      },
    });
  });

  test('the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)', () => {
    t.hasResource('AWS::S3::Bucket', { DeletionPolicy: 'Retain', UpdateReplacePolicy: 'Retain' });
    t.resourceCountIs('Custom::S3AutoDeleteObjects', 0);
  });

  test('the Glue database is sumo_sim, and there is no crawler (R4.3)', () => {
    t.hasResourceProperties('AWS::Glue::Database', { DatabaseInput: { Name: 'sumo_sim' } });
    t.resourceCountIs('AWS::Glue::Crawler', 0);
  });

  test('the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4)', () => {
    t.hasResourceProperties('AWS::Athena::WorkGroup', {
      Name: 'sumo-sim-test',
      WorkGroupConfiguration: {
        EnforceWorkGroupConfiguration: true,
        BytesScannedCutoffPerQuery: 10 * 1024 ** 3,
        ResultConfiguration: {
          OutputLocation: { 'Fn::Join': ['', ['s3://', { Ref: bucketId }, '/athena-results/']] },
          EncryptionConfiguration: { EncryptionOption: 'SSE_S3' },
        },
      },
    });
  });

  test('outputs name the bucket, database and workgroup', () => {
    t.hasOutput('BucketName', { Value: { Ref: bucketId } });
    t.hasOutput('GlueDatabaseName', { Value: 'sumo_sim' });
    t.hasOutput('AthenaWorkGroupName', { Value: 'sumo-sim-test' });
  });
});
