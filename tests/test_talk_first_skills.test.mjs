// Feature 01 (FR-03, FR-04, AC-06..AC-09): talk-first entry gate and outline confirmation
// for faber-new-feature, faber-init-master-prd, and faber-init-arch.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PACKAGE_ROOT } from '../src/installer.mjs';

const read = (rel) => fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');

test('AC-06: faber-new-feature requires both prior chat discussion AND explicit write go, with no 3-5 question escape', () => {
  const skill = read('skills/faber-new-feature/SKILL.md');
  assert.match(skill, /Entry Gate/i);
  assert.match(skill, /talked through in plain chat AND the owner explicitly asked to write/i);
  assert.match(skill, /stop here and return to normal conversation/i);
  assert.match(skill, /Never.*bypass the conversation/i);
  assert.doesNotMatch(skill, /3\s*(?:to|–|-)\s*5/);
  assert.doesNotMatch(skill, /proceed directly/i);
});

test('AC-07: faber-new-feature confirms a short outline before writing spec files', () => {
  const skill = read('skills/faber-new-feature/SKILL.md');
  assert.match(skill, /Confirm the Outline Before Writing/i);
  assert.match(skill, /STOP before creating or editing any file/i);
  for (const item of ['FR titles', 'Non-goals', 'Flow', 'Assumptions', 'Open questions']) {
    assert.ok(skill.includes(item), `missing outline item: ${item}`);
  }
  assert.match(skill, /explicit yes before running Step 4/i);
});

test('AC-118..AC-120: faber-new-feature enforces scaled discovery, repo-scan limit, scaled gap check, and Assumptions boundary', () => {
  const skill = read('skills/faber-new-feature/SKILL.md');
  assert.match(skill, /Do not scan the repository/);
  assert.match(skill, /Scaled gap check/);
  assert.match(skill, /never carry money\/billing/i);
  assert.match(skill, /exempt from the Step 3 gap check and outline pause/i);
  assert.match(skill, /Open Questions & Dependencies/);
});

test('AC-08 & AC-09: greenfield faber-init-master-prd and faber-init-arch require both talk-first and outline confirmation with no fixed questionnaire', () => {
  for (const rel of ['skills/faber-init-master-prd/SKILL.md', 'skills/faber-init-arch/SKILL.md']) {
    const skill = read(rel);
    assert.match(skill, /talked through in plain chat(?: and the owner has not explicitly asked|, or the owner has yet to ask) to write/i, rel);
    assert.match(skill, /stop and return to normal conversation/i, rel);
    assert.match(skill, /stop before creating or editing any file/i, rel);
    assert.match(skill, /concise outline/i, rel);
    assert.match(skill, /explicit yes before writing/i, rel);
    assert.doesNotMatch(skill, /3\s*(?:to|–|-)\s*5/, rel);
  }
});
