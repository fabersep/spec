// Verifies the behavior-change contracts introduced by the skills audit (PR B)
// across features 01, 02, and rules/documentation-rules.md.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');

test('F-1 (01 AC-10/16/17): faber-init-arch and faber-init-prd separate new docs from refresh status lifecycle', () => {
  for (const rel of ['skills/faber-init-arch/SKILL.md', 'skills/faber-init-prd/SKILL.md']) {
    const text = read(rel);
    assert.match(text, /Refreshing an existing/, rel);
    assert.match(text, /minor wording or date fixes/, rel);
    assert.match(text, /move `verified` or `stale` to `in_review` on substantive refreshes/, rel);
    assert.match(text, /never reset an existing document back to `draft`/, rel);
  }
  const rules = read('rules/documentation-rules.md');
  assert.match(rules, /For `docs\/architecture\.md` and `docs\/master-prd\.md`/);
});

test('F-2 (01 AC-11): all five writing skills check repo-local docs/templates/ before plugin and fallback paths', () => {
  const skills = [
    ['skills/faber-init-arch/SKILL.md', 'docs/templates/architecture.md', '../../templates/architecture.md', '~/.faber/spec/templates/architecture.md'],
    ['skills/faber-init-prd/SKILL.md', 'docs/templates/master-prd.md', '../../templates/master-prd.md', '~/.faber/spec/templates/master-prd.md'],
    ['skills/faber-extract-features/SKILL.md', 'docs/templates/feature-prd.md', '../../templates/feature-prd.md', '~/.faber/spec/templates/feature-prd.md'],
    ['skills/faber-new-feature/SKILL.md', 'docs/templates/feature-prd.md', '../../templates/feature-prd.md', '~/.faber/spec/templates/feature-prd.md'],
    ['skills/faber-discuss/SKILL.md', 'docs/templates/feature-prd.md', '../../templates/feature-prd.md', '~/.faber/spec/templates/feature-prd.md'],
  ];
  for (const [rel, localPath, pluginPath, fallbackPath] of skills) {
    const text = read(rel);
    const iLocal = text.indexOf(localPath);
    const iPlugin = text.indexOf(pluginPath);
    const iFallback = text.indexOf(fallbackPath);
    assert.ok(iLocal !== -1, `${rel}: missing ${localPath}`);
    assert.ok(iPlugin !== -1, `${rel}: missing ${pluginPath}`);
    assert.ok(iFallback !== -1, `${rel}: missing ${fallbackPath}`);
    assert.ok(iLocal < iPlugin && iPlugin < iFallback, `${rel}: wrong template lookup order`);
    // Ensure later steps do not contradict Step 1/2 by pointing back to bare `templates/<name>.md`.
    const afterLookup = text.slice(iFallback + fallbackPath.length);
    assert.doesNotMatch(afterLookup, /(?:^|[\s`])templates\/(architecture|master-prd|feature-prd|feature-bdd)\.md\b/m, `${rel}: bare templates/ reference after lookup step`);
  }
});

test('F-3 (01 AC-12): documentation-rules.md widens placeholder rule and exempts grammar code spans', () => {
  const rules = read('rules/documentation-rules.md');
  assert.match(rules, /unbracketed template instruction prose/);
  assert.match(rules, /template example rows/);
  assert.match(rules, /Inline code spans.*exempt/);
});

test('F-11 (01 AC-13/18/19): closed BDD matrix status set and evidence rule in rules, template, and skills', () => {
  assert.match(
    read('rules/documentation-rules.md'),
    /closed status set `Pending`, `Verified`, `Failed`, `Deprecated`.*`Verified` requires named evidence/,
  );
  assert.match(
    read('templates/feature-bdd.md'),
    /closed set for new or edited rows.*`Pending` \(default\), `Verified` \(only with named test or recorded manual-run evidence/,
  );
  for (const rel of ['skills/faber-new-feature/SKILL.md', 'skills/faber-extract-features/SKILL.md']) {
    const text = read(rel);
    assert.match(text, /closed status set \(`Pending`, `Verified`, `Failed`, `Deprecated`\)/, rel);
    assert.match(text, /`Failed`.*observed failing run/, rel);
  }
});

test('F-14 (01 AC-14/20): faber-new-feature includes Change an Existing Spec branch', () => {
  const text = read('skills/faber-new-feature/SKILL.md');
  assert.match(text, /### Change an Existing Spec/);
  assert.match(text, /Review & Approval Record/);
  assert.match(text, /`verified` spec to `in_review`/);
  assert.match(text, /changed items and what they touch/);
});

test('F-15 (01 AC-15/22/23): faber-extract-features specifies >6 new slices stop and max(README, folders) numbering', () => {
  const text = read('skills/faber-extract-features/SKILL.md');
  assert.match(text, /higher of existing `docs\/features\/README\.md` entries and existing `docs\/features\/` folders/);
  assert.match(text, /more than \*\*6 new\*\* slices/);
  assert.match(text, /stop before writing feature folders/);
});

test('01 AC-134: feature extraction consumes the shipped Master PRD scope as optional context', () => {
  const skill = read('skills/faber-extract-features/SKILL.md');
  const template = read('templates/master-prd.md');
  const context = skill.split('\n').find((line) => line.includes('`docs/master-prd.md`'));
  assert.ok(context, 'expected the skill to read the canonical Master PRD');
  const headings = template.split('\n').filter((line) => line.startsWith('##'));
  for (const section of ['Non-Goals', 'Checked Concerns']) {
    assert.ok(headings.some((heading) => heading.includes(section)), `template is missing ${section}`);
    assert.ok(context.includes(section), `extraction is missing ${section} context`);
  }
  assert.match(context, /missing or unreadable optional guides and continue/);
});

test('F-4, F-12, F-13 (02 AC-21..25): faber-discuss Phase 2 exemption, direct phase=spec handoff, and out-of-repo ledger', () => {
  const text = read('skills/faber-discuss/SKILL.md');
  assert.match(text, /An \*\*`OWNER` item\*\* is any finding routed to `OWNER` or `STALEMATE`/);
  assert.match(text, /explicitly exempt from `faber-new-feature`'s outline confirmation pause/);
  assert.match(text, /Direct `phase=spec` handoff \(no `decisions\.md`\)/);
  assert.match(text, /absent on the base branch/);
  assert.match(text, /\$\{FABER_USER_HOME:-~\}\/\.faber\/discuss\/<repo-slug>\/YYYY-MM-DD-<reviewer>-<topic>\//);
  assert.doesNotMatch(text, /records\/external-reviews\//);
  assert.doesNotMatch(text, /docs\/reviews\//);
});

test('Feature 01 AC-139: extraction resume checks the exact bundled rules separately', () => {
  const skill = read('skills/faber-extract-features/SKILL.md');
  assert.match(skill, /as a separate command/);
  assert.match(skill, /Keep both parent steps/);
  assert.match(skill, /A failure while reading another file does not make these rules unavailable/);
});

test('Feature 01 AC-15: extraction names the slices before seeking scope confirmation', () => {
  const skill = read('skills/faber-extract-features/SKILL.md');
  assert.match(skill, /List each proposed new slice by name in the numbered scope and ask the owner to confirm that list in your response/);
  assert.match(skill, /Do not write files while awaiting scope confirmation/);
  assert.match(skill, /Keep a supplied pending-recheck file as an input unless the user asks to update it/);
});
