// Feature 01 (FR-02, FR-04, FR-05): rule, template and skill text fixes from the Wave 1-2 benchmark findings.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PACKAGE_ROOT } from '../src/installer.mjs';

const read = (rel) => fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');

test('AC-47: feature PRD template has a Checked Concerns table', () => {
  const template = read('templates/feature-prd.md');
  assert.match(template, /^### Checked Concerns$/m);
  assert.match(template, /\| Concern \| Mark \| Evidence or Reason \|/);
});

test('AC-48: feature PRD delivery status column never lists None', () => {
  const statusCells = read('templates/feature-prd.md').split('\n')
    .filter((line) => line.includes('[Implemented'));
  assert.ok(statusCells.length > 0);
  for (const line of statusCells) assert.doesNotMatch(line, /None/);
});

test('AC-27: feature PRD template shows the target release as a placeholder', () => {
  const template = read('templates/feature-prd.md');
  assert.match(template, /`<release>`/);
  assert.doesNotMatch(template, /`v0\.1`/);
});
