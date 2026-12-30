// Verifies the behavior-change contracts introduced by the skills audit (PR B)
// across features 01, 02, and rules/documentation-rules.md.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');
// The review skill hands out its later parts step by step; its rules live in all of these files.
const readReview = () => ['SKILL.md', 'turn-3.md', 'cross-model.md', 'after-the-turns.md'].map((file) => read(`skills/faber-pr-review/${file}`)).join('\n');

test('F-1 (01 AC-10/16/17): faber-init-arch and faber-init-master-prd separate new docs from refresh status lifecycle', () => {
  for (const rel of ['skills/faber-init-arch/SKILL.md', 'skills/faber-init-master-prd/SKILL.md']) {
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
    ['skills/faber-init-master-prd/SKILL.md', 'docs/templates/master-prd.md', '../../templates/master-prd.md', '~/.faber/spec/templates/master-prd.md'],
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

test('Feature 01 AC-128: both PRD writers use one set of shared authoring rules', () => {
  for (const skill of ['faber-init-master-prd', 'faber-new-feature']) {
    const definition = read(`skills/${skill}/SKILL.md`);
    assert.match(definition, /rules\/documentation-rules\.md/);
    assert.match(definition, /Shared PRD Authoring Rules/);
  }
  const rules = read('rules/documentation-rules.md').split('## Shared PRD Authoring Rules\n')[1].split('\n---')[0];
  assert.match(rules, /Resolve and preflight/);
  assert.match(rules, /Write within the evidence/);
  assert.match(rules, /Check the result/);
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
  assert.match(text, /When no critical owner decision remains unanswered/);
  assert.match(text, /explicitly exempt from `faber-new-feature`'s outline confirmation pause/);
  assert.match(text, /Direct `phase=spec` handoff \(no `decisions\.md`\)/);
  assert.match(text, /absent on the base branch/);
  assert.match(text, /\$\{FABER_USER_HOME:-~\}\/\.faber\/discuss\/<repo-slug>\/YYYY-MM-DD-<reviewer>-<topic>\//);
  assert.doesNotMatch(text, /records\/external-reviews\//);
  assert.doesNotMatch(text, /docs\/reviews\//);
});

// These assertions protect the instruction/artifact contract; a live model run
// is still needed to assess whether an agent follows the policy.
test('02 AC-28..32: discuss context, risk boundary, concern coverage and input preflight', () => {
  const text = read('skills/faber-discuss/SKILL.md');
  for (const token of ['Rule for New Code', 'ADRs', 'non-goals', 'absent optional guides',
    'authentication/permission/security exposure', 'failure/concurrency',
    'before any round or write', 'reviewer CLI not found']) assert.ok(text.includes(token), token);
});

test('02 AC-33..36, AC-49: isolated author and shared brief headings remain a runtime contract', () => {
  const text = read('skills/faber-discuss/SKILL.md');
  const headings = ['Goal', 'Scope and non-goals', 'Confirmed decisions', 'Rejected alternatives',
    'Owner constraints', 'Open questions and proposed assumptions', 'Files and review scope',
    'Execution settings and limits', 'Resume state'];
  for (const heading of headings) assert.ok(text.includes(`## ${heading}`), heading);
  for (const phrase of ['fresh session dedicated', 'no inherited main transcript',
    'same model and effort', 'never recursively delegate', 'warn about main-context growth']) {
    assert.ok(text.includes(phrase), phrase);
  }
  assert.ok(text.split('\n').length <= 250);
  assert.doesNotMatch(text, /skill-design-methodology\.md/);
});

test('02 AC-37..43, AC-47..48, AC-50: defaults, critical handoff and honest reporting', () => {
  const text = read('skills/faber-discuss/SKILL.md');
  for (const phrase of ['Reuse explicit owner decisions', 'low-risk', 'stable `A-n`',
    'selecting a default does not close a technical finding', 'other model checks',
    'Explicit user instructions', 'same author subagent', 'without replacing the reviewer',
    'never promise cache retention', '**every** chosen `A-n`', 'label unavailable measurements `unknown`',
    'before reviewer launch, template loading, or broader research']) {
    assert.ok(text.includes(phrase), phrase);
  }
  const rules = read('rules/documentation-rules.md');
  assert.match(rules, /choosing a default alone never closes a finding/);
  assert.match(rules, /These assumptions are not owner approval/);
});

test('02 AC-44..46: spec-only continuation preserves history and cumulative allowance', () => {
  const text = read('skills/faber-discuss/SKILL.md');
  for (const phrase of ['Spec-only runs without Phase 1 decisions', 'continuations.jsonl',
    'initial `run.json` budget plus all recorded increments', 'omitted budget adds **zero**',
    '--unique-tag', 'never overwrite earlier attempts', 'discussion rows remain append-only']) {
    assert.ok(text.includes(phrase), phrase);
  }
});

test('02 AC-51..55: discuss uses the shared budget without default attempt or phase caps', () => {
  const text = read('skills/faber-discuss/SKILL.md');
  for (const phrase of ['| `rounds` | No cap |', '| `phase1` | No separate ceiling |',
    'Continue past five attempts', 'leaves an uncapped run uncapped',
    '--estimate <uncached-tokens>', 'previews the same check against the saved allowance in both phases',
    'cap attempts per phase, including retries', 'including limits in legacy ledgers']) {
    assert.ok(text.includes(phrase), phrase);
  }
});

test('03 AC-08, AC-11, AC-37: review consumes the base architecture contract', () => {
  const template = read('templates/architecture.md');
  const review = readReview();
  assert.match(template, /\| ID \| Concern \| Status \| Approach \| Where \| Rule for New Code \|/);
  assert.match(template, /\| `ARC-25` \| Data access pattern/);
  assert.match(review, /base `Rule for New Code` rows/);
  assert.match(review, /Cite the applicable `ARC-XX` ID, binding rule and changed code evidence/);
  assert.match(review, /explicit repo instructions\/config; linked feature spec, BDD, and published contracts; accepted ADRs and base `Explicit requirement` architecture rules/);
  assert.match(review, /list the missing path\(s\) in the ledger and finish the supported review/);
});

test('03 AC-19, AC-38..40: review reports assumptions and reserves critical choices', () => {
  const review = readReview();
  assert.match(review, /Use explicit owner decisions already in scope/);
  assert.match(review, /Pause dependent decisions and fixes while completing independent review work/);
  assert.match(review, /proposed low-risk assumptions, their reasons and effects, and ask the reviewer for a disposition/);
  assert.match(review, /select one concrete option/);
  assert.match(review, /use the first documented option and explain that tie-break/);
  assert.match(review, /Report each selected option, rationale and effect in both the user report and the ledger/);
  assert.match(review, /with the reviewer disposition or “independent review unavailable” on that assumption/);
  assert.match(review, /Defaults cannot close technical findings, authorize patches or change external state/);
  assert.match(review, /`OQ-n`, assumptions when present/);
});

test('03 AC-36, AC-41..42: review preflights targets and preserves pinned evidence across a pause', () => {
  const review = readReview();
  assert.match(review, /Stop before ledger writes or reviewer calls/);
  assert.match(review, /verify the target before reusing evidence; if changed, preserve the ledger and inspect anew/);
  assert.match(review, /same model and effort, no inherited transcript, and a compact brief/);
  assert.doesNotMatch(review, /skill-design-methodology\.md/);
  assert.ok(review.split('\n').length <= 300);
});

test('03 AC-20: the ledger and compact report use the same verified actionables', () => {
  const review = readReview();
  // The agreement itself is checked with fixtures in tests/test_pr_review_handoff.py (Feature 05 AC-40..AC-45).
  assert.match(review, /<review_result_path> record <ledger>/);
  assert.match(review, /which the writer derives from `verified\.json`/);
  assert.match(review, /Copy the verdict, findings, `OQ-n`, unconfirmed items and uncovered files of both report formats from that printed block/);
  const fix = read('skills/faber-pr-review-and-fix/SKILL.md');
  assert.match(fix, /When the saved stage is past `review` \(the handoff was written\)/);
  assert.match(fix, /omitting `--head` for a `working-tree` target/);
  assert.match(fix, /At stage `review` there may be no handoff yet: resume the review from the checkpoint/);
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

test('03 AC-67..69 and 05 AC-58: working-tree safeguards apply in both fix paths', () => {
  const review = readReview();
  const fix = read('skills/faber-pr-review-and-fix/SKILL.md');
  assert.match(review, /working-tree-fingerprint .*--ledger <ledger> --review-input/);
  assert.match(review, /secrets_detected=true.*same pause/);
  assert.match(review, /truncated or uncovered.*NEEDS_DECISION/);
  assert.match(review, /fingerprint command.*immediately before the first edit/);
  assert.match(fix, /secrets_detected.*link text/);
  assert.match(fix, /before the first edit of a working-tree run/);
  assert.match(fix, /except reviewed `working-tree` paths the user approved for editing/);
});
