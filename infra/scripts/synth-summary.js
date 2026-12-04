#!/usr/bin/env node
// Prints each stack in a synthesized cloud assembly: name, environment, resource count, and the
// resource types. Reads files only; calls nothing. Usage: node scripts/synth-summary.js cdk.out
'use strict';
const fs = require('node:fs');
const path = require('node:path');

const dir = process.argv[2] || 'cdk.out';
const manifest = JSON.parse(fs.readFileSync(path.join(dir, 'manifest.json'), 'utf8'));
for (const artifact of Object.values(manifest.artifacts)) {
  if (artifact.type !== 'aws:cloudformation:stack') continue;
  const template = JSON.parse(fs.readFileSync(path.join(dir, artifact.properties.templateFile), 'utf8'));
  const types = {};
  for (const r of Object.values(template.Resources)) types[r.Type] = (types[r.Type] || 0) + 1;
  const count = Object.keys(template.Resources).length;
  console.log(`${artifact.properties.stackName.padEnd(24)} ${artifact.environment.padEnd(36)} ${String(count).padStart(3)} resources`);
  console.log(`    ${Object.entries(types).map(([t, n]) => `${t.replace('AWS::', '')} x${n}`).join(', ')}`);
}
