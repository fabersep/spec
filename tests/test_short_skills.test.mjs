// Skills stay short, find their files and keep the formats that other skills or people rely on.
// These tests check sizes, paths, commands and names, never sentences.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { execFileSync } from 'node:child_process';
import { PACKAGE_ROOT } from '../src/installer.mjs';

const read = (rel) => fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');
const words = (text) => text.split(/\s+/).filter(Boolean).length;
const skill = (name) => read(`skills/${name}/SKILL.md`);
const LIMITS = { 'faber-discuss': 800, 'faber-init-arch': 800, 'faber-init-agents': 600 };
const names = fs.readdirSync(path.join(PACKAGE_ROOT, 'skills'));

test('every skill stays within its word limit', () => {
  for (const name of names) assert.ok(words(skill(name)) <= (LIMITS[name] ?? 550), `${name}: ${words(skill(name))} words`);
  assert.ok(words(read('rules/documentation-rules.md')) <= 850);
  assert.ok(words(read('rules/architecture-concerns.md')) <= 2500);
  assert.ok(words(read('templates/architecture.md')) <= 1900);
  assert.ok(words(read('docs/skill-design-methodology.md')) <= 1000);
});

test('every file a skill names exists in the package', () => {
  for (const name of names) {
    const dir = path.join(PACKAGE_ROOT, 'skills', name);
    const text = skill(name);
    const paths = [...text.matchAll(/`(\.\.\/[\w./-]+)`/g), ...text.matchAll(/\]\(([\w./-]+)\)/g)].map((m) => m[1]);
    for (const file of paths) assert.ok(fs.existsSync(path.resolve(dir, file)), `${name}: ${file}`);
    for (const [, file] of text.matchAll(/~\/\.faber\/spec\/([\w./-]+)/g)) {
      assert.ok(fs.existsSync(path.join(PACKAGE_ROOT, file)), `${name}: ${file}`);
    }
  }
});

test('writing skills look for a project template first', () => {
  for (const name of ['faber-init-arch', 'faber-init-master-prd', 'faber-extract-features', 'faber-new-feature']) {
    const text = skill(name);
    const order = ['docs/templates/', '../../templates/', '~/.faber/spec/templates/'].map((p) => text.indexOf(p));
    assert.ok(order[0] > 0 && order[0] < order[1] && order[1] < order[2], name);
  }
});

test('skills that write from an idea wait for a yes before any file', () => {
  for (const name of ['faber-init-arch', 'faber-init-master-prd', 'faber-new-feature']) {
    assert.match(skill(name), /\*\*wait for the owner's yes before you write any file\*\*/, name);
  }
});

test('shared marks, statuses and headings keep their names', () => {
  const rules = read('rules/documentation-rules.md');
  for (const mark of ['`None`', '`N/A`', '`GAP-XX`', '`draft`', '`in_review`', '`verified`', '`stale`', '`deprecated`',
    '`Pending`', '`Failed`', '`Deprecated`', '`partial: <test>`', '`waiver`', '`approval`', '`discussion`']) {
    assert.ok(rules.includes(mark), mark);
  }
  for (const outcome of ['done', 'cap', 'budget', 'stalemate', 'stopped', 'error']) {
    assert.ok(rules.includes(`\`${outcome}\``) && skill('faber-discuss').includes(`\`${outcome}\``), outcome);
  }
  for (const authority of ['`Explicit requirement`', '`Scoped default`', '`Local info`']) {
    for (const text of [skill('faber-init-arch'), skill('faber-standards'), read('templates/architecture.md')]) {
      assert.ok(text.includes(authority), authority);
    }
  }
  assert.match(skill('faber-init-arch'), /`## Coding Standard Exceptions`.*`Rule ID \| Scope \| Reason`/);
  assert.match(skill('faber-extract-features'), /`pending-recheck`/);
});

test('faber-discuss names only commands that its helper has', () => {
  const help = execFileSync('python3', [path.join(PACKAGE_ROOT, 'skills/faber-discuss/discuss_log.py'), '--help'], { encoding: 'utf8' });
  const text = skill('faber-discuss') + read('skills/faber-discuss/decision-summary.md');
  const used = new Set([...text.matchAll(/`log ([a-z-]+)/g)].map((m) => m[1]));
  assert.ok(used.size >= 8);
  for (const command of used) assert.ok(help.includes(command), command);
});
