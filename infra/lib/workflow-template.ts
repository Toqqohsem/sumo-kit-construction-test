/**
 * The study-runner template and its placeholders (M4 design §6; R8.1, R6.8).
 *
 * `workflows/study-runner.asl.json` holds `${Name}` placeholders that the workflow stack fills through
 * `DefinitionSubstitutions`. Numbers and lists are unquoted placeholders, so the file is JSON only after
 * substitution. The tests use the same functions to substitute typed values and parse the result.
 */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { REPO_ROOT } from './data-stack';

export const TEMPLATE_FILE = path.join(REPO_ROOT, 'workflows', 'study-runner.asl.json');
export const KPI_SQL_FILE = path.join(REPO_ROOT, 'workflows', 'sql', 'kpi.sql');

const PLACEHOLDER = /\$\{([A-Za-z][A-Za-z0-9]*)\}/g;

export function readTemplate(file: string = TEMPLATE_FILE): string {
  return fs.readFileSync(file, 'utf8');
}

export function readKpiSql(file: string = KPI_SQL_FILE): string {
  return fs.readFileSync(file, 'utf8');
}

/** The distinct `${Name}` placeholders in the template, sorted. */
export function placeholders(template: string): string[] {
  return [...new Set([...template.matchAll(PLACEHOLDER)].map((m) => m[1]))].sort();
}

/** Fill every placeholder; refuses a missing value, so no `${` survives. */
export function substitute(template: string, values: Record<string, string>): string {
  return template.replace(PLACEHOLDER, (_whole, name: string) => {
    if (!(name in values)) throw new Error(`no value for \${${name}} in the study-runner template`);
    return values[name];
  });
}

/** How many positional parameters kpi.sql binds: one per table reference, each the study id (R6.8). */
export function kpiParameterCount(sql: string): number {
  return (sql.match(/\?/g) ?? []).length;
}
