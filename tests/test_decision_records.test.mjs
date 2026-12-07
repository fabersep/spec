// Feature 09 decision records and lessons: package scenarios (DEC-01..04, 08, 09, 11, 15, 16,
// 17, 22). Agent-behavior scenarios are checked by running an agent session, not here.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PACKAGE_ROOT } from '../src/installer.mjs';
import { PIN_TEXT_LIMIT, loadCatalog, pinText, shippedPins } from '../src/pins.mjs';

const read = (rel) => fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');
const headings = (text) => [...text.matchAll(/^## (.+)$/gm)].map((m) => m[1].trim());
const PINS = shippedPins(loadCatalog(PACKAGE_ROOT));

function sectionBody(text, title) {
  const start = text.indexOf(`## ${title}`);
  assert.ok(start >= 0, title);
  const next = text.indexOf('\n## ', start + 3);
  return text.slice(start, next === -1 ? undefined : next);
}

test('DEC-01: the feature PRD template has a decisions section before the open questions', () => {
  const h = headings(read('templates/feature-prd.md'));
  const d = h.findIndex((x) => x.endsWith('Decisions & Rejected Alternatives'));
  const e = h.findIndex((x) => x.endsWith('Edge Cases & Failure Modes'));
  const q = h.findIndex((x) => x.endsWith('Open Questions & Dependencies'));
  assert.ok(e >= 0 && d === e + 1 && q === d + 1, h.join(' | '));
});

test('DEC-02: the decisions section has one row per decision with option, reason and link', () => {
  const body = sectionBody(read('templates/feature-prd.md'), '7. Decisions & Rejected Alternatives');
  assert.match(body, /\| Decision \| Rejected option\(s\) \| Reason \| Link \|/);
});

test('DEC-03: the section guidance says what belongs and what does not', () => {
  const body = sectionBody(read('templates/feature-prd.md'), '7. Decisions & Rejected Alternatives');
  for (const s of ['actually considered and rejected', 'likely to propose it again', 'no real alternative', 'implementation details', 'full argument'])
    assert.ok(body.includes(s), s);
});

test('DEC-04: the section guidance warns when it passes about six rows', () => {
  const body = sectionBody(read('templates/feature-prd.md'), '7. Decisions & Rejected Alternatives');
  assert.match(body, /Past about six rows most entries are probably noise/);
});

test('DEC-08: the ADR template has status, context, options, decision, consequences and scope', () => {
  const t = read('templates/adr.md');
  assert.match(t, /^status: .*proposed \| accepted \| superseded \| deprecated/m);
  assert.match(t, /^supersedes: /m);
  const h = headings(t).map((x) => x.replace(/^\d+\.\s*/, ''));
  for (const s of ['Context', 'Options Considered', 'Decision', 'Consequences', 'Scope']) assert.ok(h.includes(s), s);
});

test('DEC-09: the ADR template says when an ADR is warranted and when a feature decision is enough', () => {
  const t = read('templates/adr.md');
  assert.ok(t.includes('cuts across features or modules, is costly to reverse, and had real alternatives'));
  assert.ok(t.includes('A choice inside one feature goes into that feature PRD'));
});

test('DEC-11: the adr pin ships off by default from the ADR template', () => {
  const pin = PINS.find((p) => p.id === 'adr');
  assert.ok(pin);
  assert.equal(pin.source, 'templates/adr.pin.md');
  // Off until its ask-first step passes the agent check (DEC-12, owner 2026-12-07).
  assert.equal(pin.defaultOn, false);
  assert.ok(pinText(pin).length <= PIN_TEXT_LIMIT);
});

test('DEC-15: the lesson template has status, symptom, cause, rule, scope and source', () => {
  const t = read('templates/lesson.md');
  assert.match(t, /^status: active # active \| obsolete/m);
  assert.match(t, /^source: /m);
  const h = headings(t);
  for (const s of ['What happened', 'Cause', 'Lesson', 'Where it applies']) assert.ok(h.includes(s), s);
});

test('DEC-16: the lesson template says what is and is not a lesson', () => {
  const t = read('templates/lesson.md');
  for (const s of ['cause was not obvious', 'likely to catch someone again', 'routine bug fix', 'typo', 'one-off environment problem', 'rule already in'])
    assert.ok(t.includes(s), s);
});

test('DEC-17: the lesson pin ships default-on from the lesson template', () => {
  const pin = PINS.find((p) => p.id === 'lesson');
  assert.ok(pin);
  assert.equal(pin.source, 'templates/lesson.pin.md');
  assert.equal(pin.defaultOn, true);
  assert.ok(pinText(pin).length <= PIN_TEXT_LIMIT);
  assert.ok(pin.rule.includes('not permission to commit'));
});

test('DEC-22: the documentation rules name decisions, lessons and repository templates', () => {
  const t = read('rules/documentation-rules.md');
  for (const s of ['decisions/', 'lessons/', 'templates/']) assert.ok(t.includes(s), s);
  for (const s of ['**Feature decision**', '**Architecture decision record (ADR)**', '**Lesson**']) assert.ok(t.includes(s), s);
});
