import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { jsonSchemaToHive, parquetTableFromFile, runsTableFromSchema } from '../lib/constructs/glue-table';
import { DataStack, DataStackProps, REPO_ROOT, RUN_RECORD_SCHEMA, TABLE_SCHEMA_DIR, tableSpecs } from '../lib/data-stack';
import { projectStackProps } from '../lib/project-stack';
import { FIXTURES, fixtureConfig } from './helpers';

const FIXTURE_TABLES = path.join(FIXTURES, 'schema', 'tables');
const FIXTURE_RECORD = path.join(FIXTURES, 'schema', 'run-record.schema.json');

function synth(extra: Partial<DataStackProps>): { stack: DataStack; t: Template } {
  const app = new App();
  const stack = new DataStack(app, 'Data', { ...projectStackProps(fixtureConfig(), 'data', 'data'), ...extra });
  return { stack, t: Template.fromStack(stack) };
}

function tablesByName(t: Template): Record<string, any> {
  const out: Record<string, any> = {};
  for (const r of Object.values<any>(t.findResources('AWS::Glue::Table'))) out[r.Properties.TableInput.Name] = r;
  return out;
}

describe('Glue tables from schema files', () => {
  test('the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5)', () => {
    const { stack, t } = synth({ tableSchemaDir: FIXTURE_TABLES, runRecordSchemaFile: null });
    const bucketId = stack.getLogicalId(stack.bucket.node.defaultChild as any);
    const tables = tablesByName(t);
    expect(Object.keys(tables)).toEqual(['example']);
    const input = tables.example.Properties.TableInput;
    expect(tables.example.Properties.DatabaseName).toBe('sumo_sim');
    expect(tables.example.DependsOn).toEqual([stack.getLogicalId(stack.database)]);
    expect(input.TableType).toBe('EXTERNAL_TABLE');
    expect(input.Parameters).toEqual({
      classification: 'parquet',
      EXTERNAL: 'TRUE',
      'sumo_sim.schema_source': 'infra/test/fixtures/schema/tables/example.json',
    });
    expect(input.PartitionKeys).toEqual([{ Name: 'study_id', Type: 'string' }]);
    const sd = input.StorageDescriptor;
    expect(sd.Location).toEqual({ 'Fn::Join': ['', ['s3://', { Ref: bucketId }, '/results/example/']] });
    expect(sd.InputFormat).toBe('org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat');
    expect(sd.OutputFormat).toBe('org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat');
    expect(sd.SerdeInfo.SerializationLibrary).toBe('org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe');
    expect(sd.Columns.map((c: any) => [c.Name, c.Type])).toEqual([
      ['variant_id', 'string'],
      ['count_total', 'bigint'],
      ['count_small', 'int'],
      ['duration_s', 'double'],
      ['ratio', 'float'],
      ['finished', 'boolean'],
    ]);
    expect(sd.Columns[3].Comment).toBe('[s] Time spent');
  });

  test('an unknown type fails synthesis with the file and the column named', () => {
    expect(() => parquetTableFromFile(path.join(FIXTURES, 'schema', 'broken', 'unknown-type.json'), 'broken/unknown-type.json')).toThrow(
      /^broken\/unknown-type\.json: columns\[1\] \(when\): type "timestamp" has no Glue mapping/,
    );
    expect(() => synth({ tableSchemaDir: path.join(FIXTURES, 'schema', 'broken'), runRecordSchemaFile: null })).toThrow(
      /infra\/test\/fixtures\/schema\/broken\/unknown-type\.json: columns\[1\] \(when\): type "timestamp" has no Glue mapping/,
    );
  });

  test('a table file must be partitioned by study_id only, and may not carry study_id as a column', () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sumo-sim-schema-'));
    try {
      const write = (name: string, body: object): string => {
        const f = path.join(dir, name);
        fs.writeFileSync(f, JSON.stringify(body));
        return f;
      };
      const cols = [{ name: 'variant_id', type: 'string' }];
      expect(() => parquetTableFromFile(write('a.json', { table: 'a', columns: cols, partition_keys: [] }), 'a.json')).toThrow(/a\.json: partition_keys: must be exactly/);
      expect(() =>
        parquetTableFromFile(
          write('b.json', { table: 'b', columns: [...cols, { name: 'study_id', type: 'string' }], partition_keys: [{ name: 'study_id', type: 'string' }] }),
          'b.json',
        ),
      ).toThrow(/b\.json: columns \(study_id\): study_id is the partition key/);
    } finally {
      fs.rmSync(dir, { recursive: true, force: true });
    }
  });

  test('no schema files and no run-record schema → no tables', () => {
    const { t } = synth({ tableSchemaDir: path.join(FIXTURES, 'does-not-exist'), runRecordSchemaFile: null });
    t.resourceCountIs('AWS::Glue::Table', 0);
  });

  test('the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6)', () => {
    const { stack, t } = synth({ tableSchemaDir: path.join(FIXTURES, 'does-not-exist'), runRecordSchemaFile: FIXTURE_RECORD });
    const bucketId = stack.getLogicalId(stack.bucket.node.defaultChild as any);
    const input = tablesByName(t).runs.Properties.TableInput;
    expect(input.Parameters.classification).toBe('json');
    expect(input.PartitionKeys).toEqual([{ Name: 'study_id', Type: 'string' }]);
    const sd = input.StorageDescriptor;
    expect(sd.Location).toEqual({ 'Fn::Join': ['', ['s3://', { Ref: bucketId }, '/runs/']] });
    expect(sd.InputFormat).toBe('org.apache.hadoop.mapred.TextInputFormat');
    expect(sd.OutputFormat).toBe('org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat');
    expect(sd.SerdeInfo).toEqual({ SerializationLibrary: 'org.openx.data.jsonserde.JsonSerDe', Parameters: { 'ignore.malformed.json': 'false' } });
    // study_id is the partition key, so it is not also a column.
    expect(sd.Columns.map((c: any) => [c.Name, c.Type])).toEqual([
      ['schema_version', 'bigint'],
      ['status', 'string'],
      ['variant_id', 'string'],
      ['ratio', 'double'],
      ['counts', 'struct<loaded:bigint,valid:boolean>'],
      ['sha256', 'map<string,string>'],
      ['range_s', 'array<double>'],
      ['checks', 'array<struct<name:string,value:double>>'],
      ['mode', 'string'],
    ]);
  });

  test.each([
    ['two non-null alternatives', { anyOf: [{ type: 'string' }, { type: 'integer' }] }, /anyOf with 2 non-null alternatives/],
    ['a free-form object', { type: 'object' }, /a free-form object/],
    ['a tuple of mixed types', { type: 'array', prefixItems: [{ type: 'number' }, { type: 'string' }] }, /a tuple of mixed types/],
    ['an array without items', { type: 'array' }, /an array without an items schema/],
    ['a missing $ref', { $ref: '#/$defs/Nope' }, /\$ref "Nope" is not defined/],
    ['allOf', { allOf: [{ type: 'string' }] }, /allOf has no Glue mapping/],
    ['null alone', { type: 'null' }, /type "null" has no Glue mapping/],
  ])('a schema construct with no obvious Glue type fails with its path named: %s', (_name, schema, message) => {
    expect(() => jsonSchemaToHive(schema, { $defs: {} }, 'x.json', '$.field')).toThrow(message);
    expect(() => jsonSchemaToHive(schema, { $defs: {} }, 'x.json', '$.field')).toThrow(/^x\.json: \$\.field/);
  });

  test('a recursive $ref fails instead of looping', () => {
    const root = { $defs: { Node: { type: 'object', properties: { child: { $ref: '#/$defs/Node' } } } } };
    expect(() => jsonSchemaToHive({ $ref: '#/$defs/Node' }, root, 'x.json', '$.n')).toThrow(/x\.json: \$\.n\.child: \$ref "Node" is recursive/);
  });

  test("the repository's own schemas give the five Parquet tables plus runs, generated from M2's files", () => {
    const specs = tableSpecs();
    expect(specs.map((s) => s.name)).toEqual(['conflicts', 'edgedata', 'gate_queue', 'stats', 'tripinfo', 'runs']);
    for (const spec of specs.slice(0, 5)) {
      const file = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, TABLE_SCHEMA_DIR, `${spec.name}.json`), 'utf8'));
      // Same columns, same order as the file: nothing hand-copied.
      expect(spec.columns.map((c) => c.name)).toEqual(file.columns.map((c: any) => c.name));
      expect(spec.source).toBe(`${TABLE_SCHEMA_DIR}/${spec.name}.json`);
    }
    const runs = specs[5];
    const record = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, RUN_RECORD_SCHEMA), 'utf8'));
    expect(runs.columns.map((c) => c.name)).toEqual(Object.keys(record.properties).filter((k) => k !== 'study_id'));
    expect(runs.source).toBe(RUN_RECORD_SCHEMA);
  });

  test('every runs column type in the real run record, printed for review', () => {
    const runs = runsTableFromSchema(path.join(REPO_ROOT, RUN_RECORD_SCHEMA), RUN_RECORD_SCHEMA);
    const types = Object.fromEntries(runs.columns.map((c) => [c.name, c.type]));
    expect(types.seed).toBe('bigint');
    expect(types.counts).toMatch(/^struct<loaded:bigint,inserted:bigint,/);
    expect(types.tables).toMatch(/^map<string,struct<key:string,rows:bigint,/);
    expect(types.inputs).toContain('depart_range_s:array<double>');
    expect(types.inputs).toContain('departures_before_begin:bigint');
    expect(types.quality_gate).toMatch(/checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>/);
    expect(types.integrity_warnings).toBe('array<string>');
    // The full mapping goes into the evidence file.
    console.log(runs.columns.map((c) => `${c.name}: ${c.type}`).join('\n'));
  });
});
