// Feature 01 (FR-05, FR-06): architecture and Master PRD coverage fixes from the Wave 1-2 benchmark findings.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PACKAGE_ROOT } from '../src/installer.mjs';

const read = (rel) => fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');
const headings = (text) => [...text.matchAll(/^## (\d+)\. (.+)$/gm)].map((m) => [Number(m[1]), m[2]]);

test('AC-26: Master PRD template has a Checked Concerns table', () => {
  const template = read('templates/master-prd.md');
  assert.match(template, /^### Checked Concerns$/m);
  assert.match(template, /\| Concern \| Mark \| Evidence or Reason \|/);
});

// Delivery status columns: the Status column of every capability table in the PRD templates.
const deliveryStatusCells = (text) => {
  const cells = [];
  const tables = text.match(/(?:^\|[^\n]*\n?)+/gm) ?? [];
  for (const table of tables) {
    const rows = table.trim().split('\n').map((line) => line.trim().replace(/^\||\|$/g, '').split('|').map((cell) => cell.trim()));
    const status = rows[0].indexOf('Status');
    if (status < 0 || rows[0][0] !== 'Capability') continue;
    for (const row of rows.slice(2)) cells.push(row[status]);
  }
  return cells;
};

for (const template of ['templates/master-prd.md', 'templates/feature-prd.md']) {
  test(`AC-48: no delivery status column in ${template} lists None`, () => {
    const cells = deliveryStatusCells(read(template));
    assert.ok(cells.length > 0, 'template has a capability status column');
    for (const cell of cells) assert.doesNotMatch(cell, /None/);
  });
}

test('FR-06: architecture template has Runtime Components and Build, Run & Test with working directory and defining file', () => {
  const template = read('templates/architecture.md');
  assert.match(template, /^### Runtime Components$/m);
  assert.match(template, /^## 5\. Build, Run & Test$/m);
  assert.match(template, /\| Component \| Operation \| Command \| Working Directory \| Defined In \|/);
  const numbers = headings(template).map(([n]) => n);
  assert.deepEqual(numbers, numbers.map((_, i) => i + 1));
});

test('AC-33: faber-init-arch lists every runtime component before covering them', () => {
  const skill = read('skills/faber-init-arch/SKILL.md');
  const list = skill.indexOf('List the runtime components first');
  const cover = skill.indexOf('Cover each component');
  assert.ok(list > 0 && cover > list);
});

test('AC-34: faber-init-arch covers entry, start, storage, commands and one flow per component', () => {
  const skill = read('skills/faber-init-arch/SKILL.md');
  for (const item of ['entry point and how it starts', 'storage it reads or writes', 'install, build, start and test commands', 'at least one traced end-to-end flow']) {
    assert.ok(skill.includes(item), item);
  }
});

test('AC-35: faber-init-arch records working directory and defining file for every command', () => {
  assert.match(read('skills/faber-init-arch/SKILL.md'), /each with the directory it runs in and the file that defines it/);
});

test('AC-39: shared libraries are module boundaries, not components', () => {
  assert.match(read('skills/faber-init-arch/SKILL.md'), /Shared libraries are module boundaries, not components/);
});

test('AC-37 / AC-46: faber-init-arch uses None with places checked, N/A with reason, GAP-XX when evidence is short', () => {
  const skill = read('skills/faber-init-arch/SKILL.md');
  assert.match(skill, /a missing command is `None` \(say where you checked\) or `N\/A` \(one-line reason\)/);
  assert.match(skill, /`GAP-XX` when the evidence is not enough/);
});

test('AC-45 / AC-38: faber-init-prd fills Checked Concerns from implied concerns and not in greenfield', () => {
  const skill = read('skills/faber-init-prd/SKILL.md');
  assert.match(skill, /Check the concerns implied by the product's scope, interfaces and dependencies/);
  assert.match(skill, /In greenfield mode the absence of code is not evidence/);
});
