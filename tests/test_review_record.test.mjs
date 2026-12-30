// Feature 07 review record: document-level scenarios (docs/features/07-spec-review-record/acceptance_criteria.md).
// Agent-behavior scenarios are checked by the skill text they depend on.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PACKAGE_ROOT } from '../src/installer.mjs';
import { PIN_TEXT_LIMIT, loadCatalog, pinText, shippedPins } from '../src/pins.mjs';

const read = (rel) => fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');
// The review skill hands out its later parts step by step; its rules live in all of these files.
const readReview = () => ['SKILL.md', 'turn-3.md', 'cross-model.md', 'after-the-turns.md'].map((file) => read(`skills/faber-pr-review/${file}`)).join('\n');
const HEADER = '| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |';

function lastSection(text) {
  const heads = [...text.matchAll(/^## .*$/gm)];
  const last = heads[heads.length - 1];
  return { title: last[0], body: text.slice(last.index) };
}

test('REV-01: the feature PRD template ends with the review & approval record', () => {
  const { title, body } = lastSection(read('templates/feature-prd.md'));
  assert.match(title, /Review & Approval Record$/);
  assert.equal(body.split('\n').filter((l) => l.startsWith('| Date |')).length, 1);
});

test('REV-02: the record table has the agreed columns', () => {
  assert.ok(lastSection(read('templates/feature-prd.md')).body.includes(HEADER));
});

test('REV-03: the acceptance criteria template points to the PRD record', () => {
  const bdd = read('templates/feature-bdd.md');
  assert.match(bdd, /Review & Approval Record\*\* \(\[prd\.md\]\(prd\.md\)\)/);
  assert.ok(!bdd.includes(HEADER));
});

test('REV-22: master PRD and architecture templates offer the record as optional', () => {
  for (const rel of ['templates/master-prd.md', 'templates/architecture.md']) {
    const { title, body } = lastSection(read(rel));
    assert.match(title, /Review & Approval Record$/, rel);
    assert.match(body, /\*\*Optional:\*\*/, rel);
    assert.ok(body.includes(HEADER), rel);
  }
});

test('REV-20: the docs pin states the gate and keeps its guarantees', () => {
  const docs = shippedPins(loadCatalog(PACKAGE_ROOT)).find((p) => p.id === 'docs');
  const text = pinText(docs);
  for (const part of [
    'frontmatter and IDs stable',
    'last_updated',
    "verified only with the owner's approval",
    'done discussion or owner waiver',
    'then owner approval',
    'before code',
  ]) {
    assert.ok(text.includes(part), part);
  }
});

test('REV-43: the docs pin stays within the pin limits', () => {
  const pins = shippedPins(loadCatalog(PACKAGE_ROOT));
  const docs = pins.find((p) => p.id === 'docs');
  assert.ok(pinText(docs).length <= PIN_TEXT_LIMIT, String(pinText(docs).length));
});

test('REV-17/38/51/52: faber-discuss records one row with the agreed outcome mapping', () => {
  const skill = read('skills/faber-discuss/SKILL.md');
  assert.match(skill, /a `phase=discuss` run writes no row/);
  assert.match(skill, /append the discussion row even when the segment ends at a cap, on a budget stop, or at an owner-question checkpoint/);
  assert.match(skill, /`zero-progress` gives `stopped`/);
  assert.match(skill, /left with the owner or in stalemate gives `stalemate`/);
  assert.match(skill, /never write an approval or waiver row/);
});

test('REV-19/42: faber-new-feature names discussion next and keeps summary and standards reminder', () => {
  const skill = read('skills/faber-new-feature/SKILL.md');
  assert.match(skill, /next step is a discussion of the whole spec/);
  assert.match(skill, /short key-point summary/);
  assert.match(skill, /faber-standards/);
});

test('REV-23/24/47: faber-pr-review notes a missing discussion without changing the verdict', () => {
  const skill = readReview();
  assert.match(skill, /Missing-discussion note \(advisory\)/);
  assert.match(skill, /never changes the verdict/);
  assert.match(skill, /`output=compact`, show \*\*only\*\*[^\n]+missing-discussion note/);
});

test('REV-53: faber-discuss reviews snapshots and leaves later edits out of the row scope', () => {
  const skill = read('skills/faber-discuss/SKILL.md');
  assert.match(skill, /this round's PRD and BDD snapshots/);
  assert.match(skill, /snapshot pair of the final round the reviewer answered/);
  assert.match(skill, /whole spec except AC-04/);
});

test('REV-35: the implementing pull request sets verified and the merge approves it', () => {
  const rules = read('rules/documentation-rules.md');
  assert.match(rules, /sets it back to `verified` in the same pull request/);
  assert.match(rules, /owner's merge of that pull request is the owner's approval of `verified`/);
});
