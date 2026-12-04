/**
 * Glue tables defined from the schema files M2 publishes (design §6, R4.5, OQ-6).
 *
 * Columns are generated from the files at synthesis time, never copied by hand:
 * - every `scenarios/schema/tables/*.json` becomes a Parquet table under `results/<table>/`;
 * - `scenarios/schema/run-record.schema.json` becomes the `runs` table: JSON run records under `runs/`,
 *   read with the OpenX JSON SerDe (Ahmad's answer to OQ-6), because AGENTS §4 writes them as `.json`.
 *
 * Every table is partitioned by `study_id`. M4 registers the partitions; M1 adds no partition projection.
 * A type or schema construct this file does not know fails synthesis, naming the file and the column.
 */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { Aws } from 'aws-cdk-lib';
import * as glue from 'aws-cdk-lib/aws-glue';
import * as s3 from 'aws-cdk-lib/aws-s3';
import { Construct } from 'constructs';

export interface GlueColumn {
  readonly name: string;
  readonly type: string;
  readonly comment?: string;
}

export type TableFormat = 'parquet' | 'json';

export interface TableSpec {
  readonly name: string;
  readonly description: string;
  readonly format: TableFormat;
  /** Key prefix in the bucket, ending in `/`. */
  readonly location: string;
  readonly columns: readonly GlueColumn[];
  readonly partitionKeys: readonly GlueColumn[];
  /** The schema file the columns came from, relative to the repository root, for the table's parameters. */
  readonly source: string;
}

/** The one partition key every result table has (aws.md › Data). */
export const PARTITION_KEYS: readonly GlueColumn[] = [{ name: 'study_id', type: 'string' }];

/** Table-file types → Glue (Hive) types (design §6). */
export const TABLE_TYPE_MAP: Readonly<Record<string, string>> = {
  string: 'string',
  int64: 'bigint',
  int32: 'int',
  float64: 'double',
  float32: 'float',
  bool: 'boolean',
};

/** Glue column comments are limited to 255 characters. */
const COMMENT_MAX = 255;
const NAME_RE = /^[a-z_][a-z0-9_]*$/;

export class SchemaError extends Error {
  constructor(file: string, where: string, reason: string) {
    super(`${file}: ${where}: ${reason}`);
    this.name = 'SchemaError';
  }
}

function comment(...parts: Array<string | undefined>): string | undefined {
  const text = parts.filter((p) => p && p.trim()).join(' ').replace(/\s+/g, ' ').trim();
  if (!text) return undefined;
  return text.length <= COMMENT_MAX ? text : `${text.slice(0, COMMENT_MAX - 1)}…`;
}

function sameColumns(a: readonly GlueColumn[], b: readonly GlueColumn[]): boolean {
  return a.length === b.length && a.every((c, i) => c.name === b[i].name && c.type === b[i].type);
}

/**
 * Read one table file (M2's contract, design §6) into a Parquet table spec.
 * `label` is how errors name the file, for example `scenarios/schema/tables/tripinfo.json`.
 */
export function parquetTableFromFile(file: string, label: string = file): TableSpec {
  let raw: any;
  try {
    raw = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (e) {
    throw new SchemaError(label, '(file)', `not valid JSON (${(e as Error).message})`);
  }
  const name = raw.table;
  if (typeof name !== 'string' || !NAME_RE.test(name)) throw new SchemaError(label, 'table', 'must be a lowercase table name');
  if (!Array.isArray(raw.columns) || raw.columns.length === 0) throw new SchemaError(label, 'columns', 'must be a non-empty list');

  const seen = new Set<string>();
  const columns = raw.columns.map((c: any, i: number): GlueColumn => {
    const where = `columns[${i}]${typeof c?.name === 'string' ? ` (${c.name})` : ''}`;
    if (typeof c?.name !== 'string' || !NAME_RE.test(c.name)) throw new SchemaError(label, where, 'name must be lowercase letters, digits and underscores');
    if (seen.has(c.name)) throw new SchemaError(label, where, 'duplicate column name');
    seen.add(c.name);
    const type = TABLE_TYPE_MAP[c.type];
    if (!type) throw new SchemaError(label, where, `type "${c.type}" has no Glue mapping (known: ${Object.keys(TABLE_TYPE_MAP).join(', ')})`);
    return { name: c.name, type, comment: comment(c.unit ? `[${c.unit}]` : undefined, c.doc) };
  });

  const partitionKeys = (raw.partition_keys ?? []).map((k: any) => ({ name: k?.name, type: TABLE_TYPE_MAP[k?.type] ?? k?.type }));
  if (!sameColumns(partitionKeys, PARTITION_KEYS))
    throw new SchemaError(label, 'partition_keys', 'must be exactly [{"name": "study_id", "type": "string"}] (aws.md › Data)');
  if (seen.has('study_id')) throw new SchemaError(label, 'columns (study_id)', 'study_id is the partition key and may not also be a column');

  return {
    name,
    description: comment(raw.doc) ?? `sumo-sim result table ${name}`,
    format: 'parquet',
    location: `results/${name}/`,
    columns,
    partitionKeys: PARTITION_KEYS,
    source: label,
  };
}

/** Every `*.json` in `dir`, sorted, as Parquet table specs. A missing folder means no tables yet. */
export function parquetTablesFromDir(dir: string, labelDir: string): TableSpec[] {
  if (!fs.existsSync(dir)) return [];
  const specs = fs
    .readdirSync(dir)
    .filter((f) => f.endsWith('.json'))
    .sort()
    .map((f) => parquetTableFromFile(path.join(dir, f), `${labelDir}/${f}`));
  const names = new Set<string>();
  for (const s of specs) {
    if (names.has(s.name)) throw new SchemaError(s.source, 'table', `table "${s.name}" is defined twice`);
    names.add(s.name);
  }
  return specs;
}

/**
 * Convert a JSON Schema (pydantic's export) to Hive types, for the JSON `runs` table (OQ-6).
 *
 * integer→bigint, number→double, boolean→boolean, string (with const or enum)→string,
 * object with properties→struct<…>, object with only additionalProperties→map<string,…>,
 * array→array<…>, a fixed-length tuple whose items share one type→array<…>, X-or-null→X.
 * Anything else throws a SchemaError naming the path.
 */
export function jsonSchemaToHive(schema: any, root: any, file: string, where: string, refs: readonly string[] = []): string {
  const fail = (reason: string): never => {
    throw new SchemaError(file, where, reason);
  };
  if (typeof schema !== 'object' || schema === null) return fail('is not a schema object');

  if (typeof schema.$ref === 'string') {
    const m = /^#\/\$defs\/([A-Za-z0-9_]+)$/.exec(schema.$ref);
    if (!m) return fail(`$ref "${schema.$ref}" is not a local #/$defs reference`);
    if (refs.includes(m[1])) return fail(`$ref "${m[1]}" is recursive`);
    const target = root.$defs?.[m[1]];
    if (!target) return fail(`$ref "${m[1]}" is not defined`);
    return jsonSchemaToHive(target, root, file, where, [...refs, m[1]]);
  }

  for (const key of ['anyOf', 'oneOf'] as const) {
    if (Array.isArray(schema[key])) {
      const alternatives = schema[key].filter((s: any) => s?.type !== 'null');
      if (alternatives.length !== 1) return fail(`${key} with ${alternatives.length} non-null alternatives has no single Glue type`);
      return jsonSchemaToHive(alternatives[0], root, file, where, refs);
    }
  }
  if (Array.isArray(schema.allOf)) return fail('allOf has no Glue mapping');

  let type = schema.type;
  if (Array.isArray(type)) {
    const nonNull = type.filter((t: string) => t !== 'null');
    if (nonNull.length !== 1) return fail(`type ${JSON.stringify(type)} has no single Glue type`);
    type = nonNull[0];
  }
  if (type === undefined && 'const' in schema) {
    const v = schema.const;
    type = typeof v === 'string' ? 'string' : typeof v === 'boolean' ? 'boolean' : Number.isInteger(v) ? 'integer' : typeof v === 'number' ? 'number' : undefined;
  }

  switch (type) {
    case 'string':
      return 'string';
    case 'integer':
      return 'bigint';
    case 'number':
      return 'double';
    case 'boolean':
      return 'boolean';
    case 'object': {
      const props = schema.properties;
      const extra = schema.additionalProperties;
      if (props && Object.keys(props).length > 0) {
        if (typeof extra === 'object' && extra !== null) return fail('an object with both properties and typed additionalProperties has no Glue mapping');
        const fields = Object.entries(props).map(([k, v]) => {
          if (!NAME_RE.test(k)) fail(`field "${k}" is not a lowercase Glue name`);
          return `${k}:${jsonSchemaToHive(v, root, file, `${where}.${k}`, refs)}`;
        });
        return `struct<${fields.join(',')}>`;
      }
      if (typeof extra === 'object' && extra !== null) return `map<string,${jsonSchemaToHive(extra, root, file, `${where}{}`, refs)}>`;
      return fail('a free-form object (no properties, no typed additionalProperties) has no Glue mapping');
    }
    case 'array': {
      if (Array.isArray(schema.prefixItems)) {
        if (schema.items !== undefined && schema.items !== false) return fail('a tuple with extra items has no Glue mapping');
        const types = schema.prefixItems.map((s: any, i: number) => jsonSchemaToHive(s, root, file, `${where}[${i}]`, refs));
        if (types.length === 0 || new Set(types).size !== 1) return fail(`a tuple of mixed types (${types.join(', ')}) has no Glue mapping`);
        return `array<${types[0]}>`;
      }
      if (schema.items && typeof schema.items === 'object') return `array<${jsonSchemaToHive(schema.items, root, file, `${where}[]`, refs)}>`;
      return fail('an array without an items schema has no Glue mapping');
    }
    default:
      return fail(`type ${JSON.stringify(type)} has no Glue mapping`);
  }
}

/** The `runs` table spec from the run-record JSON Schema. The partition key is left out of the columns. */
export function runsTableFromSchema(file: string, label: string = file): TableSpec {
  let root: any;
  try {
    root = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (e) {
    throw new SchemaError(label, '(file)', `not valid JSON (${(e as Error).message})`);
  }
  if (root?.type !== 'object' || typeof root.properties !== 'object') throw new SchemaError(label, '$', 'must be an object schema with properties');
  const partitionNames = new Set(PARTITION_KEYS.map((k) => k.name));
  const columns = Object.entries<any>(root.properties)
    .filter(([name]) => !partitionNames.has(name))
    .map(([name, schema]): GlueColumn => {
      if (!NAME_RE.test(name)) throw new SchemaError(label, `$.${name}`, 'is not a lowercase Glue name');
      const resolved = typeof schema.$ref === 'string' ? root.$defs?.[schema.$ref.split('/').pop()] : schema;
      return { name, type: jsonSchemaToHive(schema, root, label, `$.${name}`), comment: comment(resolved?.description ?? schema.description) };
    });
  return {
    name: 'runs',
    description: 'sumo-sim run records, one JSON object per run, written last by each run (AGENTS §4)',
    format: 'json',
    location: 'runs/',
    columns,
    partitionKeys: PARTITION_KEYS,
    source: label,
  };
}

const FORMATS: Record<TableFormat, { input: string; output: string; serde: string; serdeParameters: Record<string, string> }> = {
  parquet: {
    input: 'org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat',
    output: 'org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat',
    serde: 'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe',
    serdeParameters: { 'serialization.format': '1' },
  },
  json: {
    input: 'org.apache.hadoop.mapred.TextInputFormat',
    output: 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
    serde: 'org.openx.data.jsonserde.JsonSerDe',
    // A malformed record must fail the query, not turn into a row of nulls (AGENTS §9: no silent failures).
    serdeParameters: { 'ignore.malformed.json': 'false' },
  },
};

export interface GlueTableProps {
  readonly spec: TableSpec;
  readonly databaseName: string;
  readonly bucket: s3.IBucket;
}

/** One external Glue table, defined in CloudFormation. Never a crawler (FS › Decisions, Catalog). */
export class GlueTable extends Construct {
  readonly table: glue.CfnTable;

  constructor(scope: Construct, id: string, props: GlueTableProps) {
    super(scope, id);
    const { spec } = props;
    const format = FORMATS[spec.format];
    const glueColumn = (c: GlueColumn): glue.CfnTable.ColumnProperty => ({ name: c.name, type: c.type, ...(c.comment ? { comment: c.comment } : {}) });
    this.table = new glue.CfnTable(this, 'Table', {
      catalogId: Aws.ACCOUNT_ID,
      databaseName: props.databaseName,
      tableInput: {
        name: spec.name,
        description: spec.description,
        tableType: 'EXTERNAL_TABLE',
        parameters: { classification: spec.format, EXTERNAL: 'TRUE', 'sumo_sim.schema_source': spec.source },
        partitionKeys: spec.partitionKeys.map(glueColumn),
        storageDescriptor: {
          location: props.bucket.s3UrlForObject(spec.location),
          inputFormat: format.input,
          outputFormat: format.output,
          serdeInfo: { serializationLibrary: format.serde, parameters: format.serdeParameters },
          columns: spec.columns.map(glueColumn),
        },
      },
    });
  }
}
