/** Shared test helpers. Nothing here calls AWS (R9.3). */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { StageConfig, validate } from '../lib/config';

export const FIXTURES = path.join(__dirname, 'fixtures');

/** A fresh copy of the fixture config as parsed JSON, for tests that break one field. */
export function rawFixture(): Record<string, any> {
  return JSON.parse(fs.readFileSync(path.join(FIXTURES, 'config.json'), 'utf8'));
}

/** The validated fixture config, with optional changes applied to the raw JSON first. */
export function fixtureConfig(change?: (raw: Record<string, any>) => void): StageConfig {
  const raw = rawFixture();
  if (change) change(raw);
  return validate(raw, 'test');
}
