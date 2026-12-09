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

test('AC-34 / AC-35: architecture tables name the component stack and the command tool', () => {
  const template = read('templates/architecture.md');
  assert.match(template, /^### Runtime Components$/m);
  assert.match(template, /^## 5\. Build, Run & Test$/m);
  assert.match(template, /\| Component \| Kind \| Entry Point \| How It Starts \| Storage \| Stack \|/);
  assert.match(template, /\| Component \| Operation \| Command \| Working Directory \| Defined In \| Tool \|/);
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
  for (const item of [
    'entry point, how it starts', 'startup modes and coordination (flags, locks, child processes and worker types)',
    'stack (framework, ORM or driver, state management or dependency injection', 'storage it reads or writes',
    'install, build, start and test commands', 'at least one traced end-to-end flow',
  ]) {
    assert.ok(skill.includes(item), item);
  }
});

test('AC-35: skill and template agree on working directory and shared command format', () => {
  for (const file of ['skills/faber-init-arch/SKILL.md', 'templates/architecture.md']) {
    const document = read(file);
    assert.match(document, /repository-relative working directory \(`\.` for (?:the repository )?root\)/);
    assert.match(document, /one component and operation per row/i);
    assert.match(document, /`see <Component>\/<Operation>`/);
  }
});

test('AC-50: a split guide keeps its index and links per-component files only above four components', () => {
  for (const file of ['skills/faber-init-arch/SKILL.md', 'templates/architecture.md']) {
    const document = read(file);
    assert.match(document, /more than four (?:runtime )?components/);
    assert.match(document, /(?:linked Markdown file per component|link each component name to its own file).*docs\/architecture\//);
    assert.match(document, /overview, shared tables and cross-component flows/);
  }
});

test('AC-51: architecture template freezes the generic infrastructure categories', () => {
  const template = read('templates/architecture.md');
  const checklist = template.split('### Infrastructure Checklist')[1].split('## 7.')[0];
  const categories = [...checklist.matchAll(/^\| \*\*(.+?)\*\* \|/gm)].map((match) => match[1]);
  assert.deepEqual(categories, ['Persistence', 'Blob / Object Storage', 'Broker / Queue', 'Scheduler', 'Payments', 'Identity', 'Telemetry']);
  assert.match(read('skills/faber-init-arch/SKILL.md'), /check every row of the template's cross-cutting concerns and infrastructure checklist/);
});

test('AC-52: init-prd checks README and FAQ limitations and cites confirmed Non-Goals', () => {
  const skill = read('skills/faber-init-prd/SKILL.md');
  assert.match(skill, /Read `README\.md`, the FAQ/);
  assert.match(skill, /numbered Non-Goals marked `None` when confirmed/);
  assert.match(skill, /State the absent capability, source and relevant places checked together/);
});

test('AC-53: extract-features quotes assertions while checking and ships file plus test name', () => {
  const skill = read('skills/faber-extract-features/SKILL.md');
  assert.match(skill, /quote an actual assertion from that test for each `THEN` outcome/);
  assert.match(skill, /leave the row `Pending`/);
  assert.match(skill, /repository-relative test file and exact test name as separate code spans.*without line numbers or the working quotes/);
});

test('AC-39: shared libraries are module boundaries, not components', () => {
  assert.match(read('skills/faber-init-arch/SKILL.md'), /Shared libraries are module boundaries, not components/);
});

test('AC-37 / AC-46: faber-init-arch uses None with places checked, N/A with reason, GAP-XX when evidence is short', () => {
  const skill = read('skills/faber-init-arch/SKILL.md');
  assert.match(skill, /a missing command is `None` \(say where you checked\) or `N\/A` \(one-line reason\)/i);
  assert.match(skill, /`GAP-XX` when the evidence is not enough/);
});

test('AC-45 / AC-38: faber-init-prd fills Checked Concerns from implied concerns and not in greenfield', () => {
  const skill = read('skills/faber-init-prd/SKILL.md');
  assert.match(skill, /Check the concerns implied by the product's scope, interfaces and dependencies/);
  assert.match(skill, /In greenfield mode the absence of code is not evidence/);
});
