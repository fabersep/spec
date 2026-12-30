// Consolidated deterministic contract checks for architecture authority tiers,
// verification guidance, consumer alignment, context pin, and PR review rules.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PACKAGE_ROOT } from '../src/installer.mjs';
import { loadCatalog, shippedPins, PIN_TEXT_LIMIT } from '../src/pins.mjs';

const read = (rel) => fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');
// The review skill hands out its later parts step by step; its rules live in all of these files.
const readReview = () => ['SKILL.md', 'turn-3.md', 'cross-model.md', 'after-the-turns.md'].map((file) => read(`skills/faber-pr-review/${file}`)).join('\n');

test('01-antigravity-spec-plugin/FR-09 & FR-14: faber-init-arch defines authority prefixes, Section 3 hygiene, and decision-aware refresh', () => {
  const skill = read('skills/faber-init-arch/SKILL.md');
  const template = read('templates/architecture.md');
  for (const phrase of [
    '`Explicit requirement`',
    '`Scoped default`',
    '`Local info`',
    'Decision-source-aware refresh and greenfield transition',
    'accepted` superseding ADR',
    'three-column `Rule ID | Scope | Reason` schema',
    'excluding `Local info`',
  ]) {
    assert.ok(skill.includes(phrase), `faber-init-arch missing: ${phrase}`);
  }
  assert.match(template, /`Explicit requirement` and `Scoped default` rules.*exclude `Local info`/);
});

test('01-antigravity-spec-plugin/AC-196..AC-199: verification concerns separate static/runtime a11y, levels/harnesses, merge/release/GAP-XX gates, and command rows', () => {
  const catalog = read('rules/architecture-concerns.md');
  const template = read('templates/architecture.md');
  const skill = read('skills/faber-init-arch/SKILL.md');
  assert.match(catalog, /`ARC-61`.*Separate static lint from runtime journey checks/);
  assert.match(catalog, /`ARC-62`.*without prescribing a framework or coverage percentage/);
  assert.match(catalog, /`ARC-63`.*PR\/merge gates, release\/deploy gates.*`GAP-XX`/);
  assert.match(catalog, /`ARC-66`.*one row per distinct command.*`GAP-XX`/);
  assert.match(template, /one row per distinct test level or gate command/);
  assert.match(skill, /Verification concerns \(`ARC-61`, `ARC-62`, `ARC-63`, `ARC-66`\)/);
});

test('04-coding-standards/AC-135 & AC-137: list/history task-index row and companion note match spec', () => {
  const index = read('skills/faber-standards/references/README.md');
  assert.match(
    index,
    /\| \[List, search, history, export\]\(DATA-03\.md\) \| DATA-03, DATA-02, SEC-03, SEC-07, API-03 \(plus API-04, API-06 for published surfaces\) \| ARC-22, ARC-43–45 \|/,
  );
  for (const phrase of [
    'split `docs/architecture/` detail documents',
    'effective source read bounds',
    'response bounds',
    'cursor continuity',
    'caller compatibility',
  ]) {
    assert.ok(index.includes(phrase), `references/README.md missing: ${phrase}`);
  }
});

test('04-coding-standards/FR-11, FR-12 & FR-14: faber-standards skill and reference pages cover authority tiers, pagination, and verification guards', () => {
  const skill = read('skills/faber-standards/SKILL.md');
  const data03 = read('skills/faber-standards/references/DATA-03.md');
  const test06 = read('skills/faber-standards/references/TEST-06.md');
  const test07 = read('skills/faber-standards/references/TEST-07.md');

  for (const phrase of [
    '`Explicit requirement`',
    '`Scoped default`',
    '`Local info`',
    'older unprefixed guide',
    'stale guide',
    '`docs/architecture.md` is optional',
    'unverifiable gate',
  ]) {
    assert.ok(skill.includes(phrase), `faber-standards/SKILL.md missing: ${phrase}`);
  }

  for (const phrase of ['unique tie-breaker', 'never returned in the page', 'terminate cleanly on the final page', 'caller compatibility']) {
    assert.ok(data03.includes(phrase), `DATA-03.md missing: ${phrase}`);
  }

  for (const phrase of [
    'Static accessibility lint alone does not verify a runtime UI accessibility scenario',
    'background job',
    'idempotency or retry boundary',
    'without prescribing a test framework or universal coverage percentage',
    'never report the unverifiable gate as passed',
  ]) {
    assert.ok(test06.includes(phrase), `TEST-06.md missing: ${phrase}`);
  }

  assert.match(test07, /PR description or the project's existing test log, with no mandated repository path/);
});

test('06-pins/FR-12 & PIN-99: context pin is 495 chars within limit and aligns rules/project-context.md with authority tiers', () => {
  const pin = shippedPins(loadCatalog(PACKAGE_ROOT)).find((p) => p.id === 'context');
  assert.ok(pin, 'context pin exists');
  const combined = `${pin.condition} ${pin.rule}`;
  assert.equal(combined.length, 495);
  assert.ok(combined.length <= PIN_TEXT_LIMIT);
  for (const phrase of ['§3 and docs/architecture/ links', 'Local info is non-binding', 'explain Scoped default departures']) {
    assert.ok(pin.rule.includes(phrase), `context pin missing: ${phrase}`);
  }
  const contextRule = read('rules/project-context.md');
  for (const phrase of ['`Explicit requirement`', '`Scoped default`', '`Local info`', 'older unprefixed or stale guides']) {
    assert.ok(contextRule.includes(phrase), `rules/project-context.md missing: ${phrase}`);
  }
});

test('03-pr-review/FR-02 & FR-03: faber-pr-review enforces base split-guide traversal and authority-tier departure policy', () => {
  const skill = readReview();
  for (const phrase of [
    'only the linked detail documents relevant to the touched components and concerns at the pinned base commit',
    'older unprefixed base guide',
    'stale base guide',
    'always a `MINOR` finding in `architecture`',
    'evaluate it on its merits',
    'never establishes an actionable violation',
    'cursor continuity',
  ]) {
    assert.ok(skill.includes(phrase), `faber-pr-review/SKILL.md missing: ${phrase}`);
  }
});
