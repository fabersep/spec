// Size of the review skill and the column other skills read.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');

test('03 AC-202: the review skill is one short file', () => {
  const text = read('skills/faber-pr-review/SKILL.md');
  assert.ok(text.split(/\s+/).filter(Boolean).length <= 500);
  assert.deepEqual(fs.readdirSync(path.join(ROOT, 'skills/faber-pr-review')).filter((f) => /\.(py|mjs|js|sh)$/.test(f)), []);
  assert.doesNotMatch(text, /\]\(|\.\.\//, 'the review skill sends the reader to no other file');
});

test('01 AC-08 contract: the architecture template keeps the rule column', () => {
  const template = read('templates/architecture.md');
  assert.match(template, /\| ID \| Concern \| Status \| Approach \| Where \| Rule for New Code \|/);
  assert.match(template, /\| `ARC-25` \| Data access pattern/);
});
