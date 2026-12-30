// Feature 01: architecture guide and Master PRD template contracts.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PACKAGE_ROOT } from '../src/installer.mjs';

const read = (rel) => fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');
const headings = (text) => [...text.matchAll(/^## (\d+)\. (.+)$/gm)].map((m) => [Number(m[1]), m[2]]);
const concernRows = (text) => [...text.matchAll(/^\| `(ARC-\d+)` \| (.+) \|$/gm)];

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
  assert.match(template, /^## 11\. Quality, Testing & Build\n[\s\S]*?^### Build, Run & Test$/m);
  assert.match(template, /\| Component \| Kind \| Entry Point \| How It Starts \| Storage \| Stack \|/);
  assert.match(template, /\| Component \| Operation \| Command \| Working Directory \| Defined In \| Tool \|/);
  const numbers = headings(template).map(([n]) => n);
  assert.deepEqual(numbers, numbers.map((_, i) => i + 1));
});

test('AC-35: the template fixes the working directory and shared command format', () => {
  for (const file of ['templates/architecture.md']) {
    const document = read(file);
    assert.match(document, /repository-relative working directory \(`\.` for (?:the repository )?root\)/);
    assert.match(document, /one component and operation per row/i);
    assert.match(document, /`see <Component>\/<Operation>`/);
  }
});

test('AC-50: the template retains the index, tables and cross-component flows', () => {
  for (const file of ['templates/architecture.md']) {
    const document = read(file);
    assert.match(document, /(?:linked document|Link large components).*docs\/architecture\//);
    assert.match(document, /(?:Runtime Components and Build, Run & Test tables|Keep this table).*cross-component flows.*main guide/);
  }
});

test('AC-51: architecture concern rows cover infrastructure', () => {
  const template = read('templates/architecture.md');
  const rows = new Map(concernRows(template).map(([, id, content]) => [id, content.split(' [Component scope]')[0]]));
  for (const [id, name] of [
    ['ARC-24', 'Persistence'], ['ARC-30', 'File & blob storage'],
    ['ARC-36', 'Messaging & queues'], ['ARC-38', 'Scheduling'], ['ARC-42', 'Payments'],
    ['ARC-54', 'Authentication & identity'], ['ARC-50', 'Monitoring & metrics'], ['ARC-51', 'Tracing'],
  ]) {
    assert.equal(rows.get(id), name);
  }
});

test('AC-54: template has twelve architecture sections in reader order', () => {
  const template = read('templates/architecture.md');
  const sections = [
    'System Context & Purpose', 'Architecture Style & Layering', 'Rules for New Code',
    'Runtime Components & Deployment', 'Code Organization & Conventions', 'Request & Execution Pipeline',
    'Data & State', 'Integrations & Async Work', 'Public Interfaces, Contracts & Versioning',
    'Operational Concerns', 'Quality, Testing & Build', 'Invariants, Decisions & Technical Debt',
  ];
  assert.deepEqual(headings(template), sections.map((title, index) => [index + 1, title]));
  assert.match(template.split(/^## 7\./m)[0].split(/^## 6\./m)[1], /^### Core Data & Execution Flows$/m);
});

test('AC-58: shipped concern catalog matches PRD section 4.1', () => {
  const prd = read('docs/features/01-antigravity-spec-plugin/prd.md');
  const normative = prd.match(/^### 4\.1 Architecture Concern Catalog\n[\s\S]+?(?=\n---\n\n## 5\.)/m)[0];
  const shipped = read('rules/architecture-concerns.md');
  assert.ok(concernRows(normative).length > 0);
  assert.equal(shipped.slice(shipped.indexOf('### 4.1 Architecture Concern Catalog')).trimEnd(), normative.trimEnd());
});

test('AC-59: template has one row per catalog concern in its assigned section', () => {
  const template = read('templates/architecture.md');
  const catalog = read('rules/architecture-concerns.md');
  assert.deepEqual(concernRows(template).map(([, id]) => id), concernRows(catalog).map(([, id]) => id));
  const sections = template.split(/^## /m);
  const categories = catalog.split(/(?=^#### Category )/m).slice(1);
  for (const category of categories) {
    const [, first, last] = category.match(/^#### Category .*\(template sections? (\d+)(?:–(\d+))?/);
    for (const [, id, row] of concernRows(category)) {
      const expectedSection = id === 'ARC-01' ? first : last ?? first;
      const body = sections.find((part) => part.startsWith(`${expectedSection}. `));
      assert.match(body, /\| ID \| Concern \| Status \| Approach \| Where \| Rule for New Code \|/);
      const [name] = row.split(' | ');
      const entry = concernRows(body).find(([, rowId]) => rowId === id);
      assert.ok(entry, `${id} belongs in section ${expectedSection}`);
      assert.equal(entry[2].split(' | ')[0], `${name} [Component scope]`);
      assert.equal(entry[2].split(' | ').length, 5);
    }
  }
  for (const [id, title, anchor] of [
    ['ARC-06', 'Runtime Components', 'runtime-components'], ['ARC-12', 'Module Boundaries', 'module-boundaries'],
    ['ARC-43', 'Public Interfaces', 'public-interfaces'], ['ARC-66', 'Build, Run & Test', 'build-run--test'],
  ]) {
    assert.ok(concernRows(template).find(([, rowId]) => rowId === id)[2].includes(`[${title}](#${anchor})`));
    assert.ok(template.includes(`\n### ${title}\n`));
  }
});

test('FR-07: template puts local-template overflow and inapplicable concerns before the optional review record', () => {
  const template = read('templates/architecture.md');
  assert.match(template, /^## Further Concerns\n\n> \[Use this section only when a repository-local template/m);
  assert.match(template, /^## Further Concerns\n[\s\S]*?^## Not Applicable Concerns\n[\s\S]*?^\| ID \| Concern \| Components \| Reason \|\n[\s\S]*?^## Review & Approval Record$/m);
});

test('AC-39: shared libraries are module boundaries, not components', () => {
  assert.match(read('skills/faber-init-arch/SKILL.md'), /Shared libraries are module boundaries, not components/);
});

test('AC-21: the Master PRD concern table starts directly after its heading', () => {
  const template = read('templates/master-prd.md');
  assert.match(template, /^### Checked Concerns\n\n\| Concern \| Mark \| Evidence or Reason \|$/m);
});
