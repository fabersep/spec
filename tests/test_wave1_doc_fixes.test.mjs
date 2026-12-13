// Feature 01 (FR-02, FR-04, FR-05): rule, template and skill text fixes from the Wave 1-2 benchmark findings.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PACKAGE_ROOT } from '../src/installer.mjs';

const read = (rel) => fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');

test('AC-24: documentation rules define None, N/A and GAP-XX as the one absent-concern notation', () => {
  const rules = read('rules/documentation-rules.md');
  assert.match(rules, /`None` — relevant to this project but not present in the code, followed by the parts of the repository that were checked/);
  assert.match(rules, /`N\/A` — does not apply to this project archetype, followed by a one-line reason/);
  assert.match(rules, /`GAP-XX` — the evidence was not enough to decide/);
  assert.doesNotMatch(rules, /UNKNOWN:/);
});

test('AC-38: rules say the absence of code is never evidence in a greenfield draft', () => {
  assert.match(read('rules/documentation-rules.md'), /greenfield draft the absence of code is never evidence/);
});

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

test('AC-29: faber-extract-features takes the release from evidence, then Shipped, then a dash', () => {
  const skill = read('skills/faber-extract-features/SKILL.md');
  assert.match(skill, /tag, changelog entry or manifest history\)\. If no version is evidenced, use `Shipped`.*else `—`/);
  assert.match(skill, /current package version alone is not evidence/);
});

test('AC-31: Verified needs evidence covering GIVEN, WHEN and every THEN, else Pending partial', () => {
  for (const rel of ['rules/documentation-rules.md', 'skills/faber-extract-features/SKILL.md']) {
    const text = read(rel);
    assert.match(text, /every `THEN` outcome/, rel);
    assert.match(text, /`partial: <test>`/, rel);
  }
});

test('AC-32: extract-features and new-feature split multi-outcome scenarios after writing', () => {
  for (const rel of ['skills/faber-extract-features/SKILL.md', 'skills/faber-new-feature/SKILL.md']) {
    const text = read(rel);
    assert.match(text, /Self-check/i, rel);
    assert.match(text, /[Ss]plit any scenario with more, then recheck each resulting scenario's `FR-XX` link/, rel);
  }
});
