/**
 * Data stack (design §6; R4.1–R4.5).
 *
 * One bucket per stage, `sumo-sim-<account>-<region>`: versioned, all public access blocked, SSE-S3,
 * TLS only, noncurrent versions expire after 30 days, kept when the stack is deleted (D3).
 * The Glue database `sumo_sim` (no crawler anywhere) and an Athena workgroup with enforced settings.
 */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { Aws, CfnOutput, Duration, RemovalPolicy } from 'aws-cdk-lib';
import * as athena from 'aws-cdk-lib/aws-athena';
import * as glue from 'aws-cdk-lib/aws-glue';
import * as s3 from 'aws-cdk-lib/aws-s3';
import { Construct } from 'constructs';
import { GlueTable, parquetTablesFromDir, runsTableFromSchema, TableSpec } from './constructs/glue-table';
import { bucketName, GLUE_DATABASE, prefix } from './naming';
import { ProjectStack, ProjectStackProps } from './project-stack';

/** Athena query results live here (P1, OQ-5): FS › Storage layout lists no such prefix yet. */
export const ATHENA_RESULTS_PREFIX = 'athena-results/';
const GIB = 1024 ** 3;

/** The repository root, two levels above infra/lib/. */
export const REPO_ROOT = path.resolve(__dirname, '..', '..');
/** M2's table schema files (design §6) and run-record schema (OQ-6), relative to the repository root. */
export const TABLE_SCHEMA_DIR = 'scenarios/schema/tables';
export const RUN_RECORD_SCHEMA = 'scenarios/schema/run-record.schema.json';

export interface DataStackProps extends ProjectStackProps {
  /** Folder of Parquet table schema files. Default: the repository's scenarios/schema/tables. */
  readonly tableSchemaDir?: string;
  /** The run-record JSON Schema for the `runs` table, or null for none. Default: the repository's. */
  readonly runRecordSchemaFile?: string | null;
}

/** How errors and table parameters name a file: relative to the repository root, with forward slashes. */
function label(file: string): string {
  return path.relative(REPO_ROOT, file).split(path.sep).join('/');
}

/** Every table spec: the Parquet result tables, then `runs` if its schema file exists. */
export function tableSpecs(
  tableSchemaDir: string = path.join(REPO_ROOT, TABLE_SCHEMA_DIR),
  runRecordSchemaFile: string | null = path.join(REPO_ROOT, RUN_RECORD_SCHEMA),
): TableSpec[] {
  const specs = parquetTablesFromDir(tableSchemaDir, label(tableSchemaDir));
  if (runRecordSchemaFile && fs.existsSync(runRecordSchemaFile)) {
    const runs = runsTableFromSchema(runRecordSchemaFile, label(runRecordSchemaFile));
    if (specs.some((s) => s.name === runs.name)) throw new Error(`${label(tableSchemaDir)}: a table file may not be named "runs"`);
    specs.push(runs);
  }
  return specs;
}

export class DataStack extends ProjectStack {
  readonly bucket: s3.Bucket;
  readonly database: glue.CfnDatabase;
  readonly workGroup: athena.CfnWorkGroup;
  readonly tables: Record<string, GlueTable> = {};

  constructor(scope: Construct, id: string, props: DataStackProps) {
    super(scope, id, props);
    const { config } = props;

    const lifecycleRules: s3.LifecycleRule[] = [{ id: 'noncurrent-30-days', noncurrentVersionExpiration: Duration.days(30) }];
    if (config.athena.resultsExpiryDays !== null) {
      lifecycleRules.push({
        id: 'athena-results-expiry',
        prefix: ATHENA_RESULTS_PREFIX,
        expiration: Duration.days(config.athena.resultsExpiryDays),
      });
    }

    this.bucket = new s3.Bucket(this, 'Bucket', {
      bucketName: bucketName(config.account ?? Aws.ACCOUNT_ID, config.region),
      versioned: true,
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      encryption: s3.BucketEncryption.S3_MANAGED,
      enforceSSL: true,
      objectOwnership: s3.ObjectOwnership.BUCKET_OWNER_ENFORCED,
      lifecycleRules,
      removalPolicy: RemovalPolicy.RETAIN,
      autoDeleteObjects: false,
    });

    this.database = new glue.CfnDatabase(this, 'GlueDatabase', {
      catalogId: Aws.ACCOUNT_ID,
      databaseInput: {
        name: GLUE_DATABASE,
        description: `sumo-sim ${config.stage}: result tables, one Parquet file per run, partitioned by study_id`,
      },
    });

    this.workGroup = new athena.CfnWorkGroup(this, 'WorkGroup', {
      name: prefix(config.stage),
      description: `sumo-sim ${config.stage}: KPI queries over the result tables`,
      state: 'ENABLED',
      recursiveDeleteOption: false,
      workGroupConfiguration: {
        enforceWorkGroupConfiguration: true,
        publishCloudWatchMetricsEnabled: true,
        bytesScannedCutoffPerQuery: Math.round(config.athena.bytesScannedCutoffGb * GIB),
        resultConfiguration: {
          outputLocation: this.bucket.s3UrlForObject(ATHENA_RESULTS_PREFIX),
          encryptionConfiguration: { encryptionOption: 'SSE_S3' },
        },
      },
    });

    // Glue tables from M2's schema files (R4.5, OQ-6). No schema files → no tables.
    for (const spec of tableSpecs(props.tableSchemaDir, props.runRecordSchemaFile)) {
      const id = `Table${spec.name.split('_').map((w) => w[0].toUpperCase() + w.slice(1)).join('')}`;
      const table = new GlueTable(this, id, { spec, databaseName: GLUE_DATABASE, bucket: this.bucket });
      table.table.addResourceDependency(this.database);
      this.tables[spec.name] = table;
    }

    new CfnOutput(this, 'BucketName', { value: this.bucket.bucketName });
    new CfnOutput(this, 'GlueDatabaseName', { value: GLUE_DATABASE });
    new CfnOutput(this, 'AthenaWorkGroupName', { value: this.workGroup.name });
  }
}
