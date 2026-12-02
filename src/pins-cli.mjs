// CLI side of pins (feature 06): `faber-spec pins …`, and the pins steps of init, status
// and uninstall.
import { PACKAGE_ROOT, getPackageVersion, getStatus, getUserHome } from './installer.mjs';
import {
  aggregateState,
  blockSize,
  claudeImportsAgents,
  compareVersions,
  findRepoRoot,
  globalBlockState,
  globalFileFor,
  loadCatalog,
  repoState,
  shippedPins,
  syncGlobalBlock,
  updateRepoBlock,
} from './pins.mjs';
import { promptMultiSelect } from './prompt.mjs';
import { bold, dim, green, red, yellow } from './term.mjs';

export const REPO_RESET_HINT =
  'Repository pins blocks stay in their AGENTS.md files; `npx @fabersep/spec pins reset all --repo <path>` removes one.';
export const PINS_HINT =
  'Pins (short always-on rules from the skills) are available and all off: run `faber-spec pins` to see them and turn them on.\n  What each pin says: https://github.com/fabersep/spec/blob/main/docs/guide.md#pins-always-on-rules';
const CURSOR_NOTICE =
  'Cursor keeps its global rules in its app settings, so FaberSEP Spec writes no global pins for it; repository pins (--repo) work for Cursor through AGENTS.md.';

function tilde(p, home = getUserHome()) {
  return p && p.startsWith(home) ? `~${p.slice(home.length)}` : p;
}

function catalogAndPins() {
  const catalog = loadCatalog(PACKAGE_ROOT);
  return { catalog, pins: shippedPins(catalog) };
}

class UsageError extends Error {}

// Validates pin IDs typed by the user. Returns the expanded list of shipped pin IDs.
export function resolvePinIds(ids, { catalog, pins, allowNone = false, extraIds = [] }) {
  const valid = pins.map((p) => p.id);
  if (ids.length === 1 && ids[0] === 'all') return [...valid];
  if (allowNone && ids.length === 1 && ids[0] === 'none') return [];
  const out = [];
  for (const id of ids) {
    if (valid.includes(id) || extraIds.includes(id)) {
      if (!out.includes(id)) out.push(id);
      continue;
    }
    const entry = catalog.find((e) => e.name === id || e.source === id);
    const why = entry ? `${id} has no pin.` : `Unknown pin ID: ${id}.`;
    throw new UsageError(`${why} Valid pin IDs: ${valid.join(', ')} (or all).`);
  }
  return out;
}

function installedTargets(flags) {
  const st = getStatus();
  const installed = st.engines.filter((e) => e.installed);
  if (!flags.engines) return { st, installed, targets: installed };
  const known = new Set(st.engines.map((e) => e.id));
  for (const id of flags.engines) {
    if (!known.has(id)) throw new UsageError(`Unknown tool "${id}". Supported: ${[...known].join(', ')}`);
    if (!installed.some((e) => e.id === id)) {
      throw new UsageError(`FaberSEP Spec is not installed for ${id}. Run: faber-spec init --engine ${id}`);
    }
  }
  return { st, installed, targets: installed.filter((e) => flags.engines.includes(e.id)) };
}

export async function runPins(flags, positionals) {
  try {
    return await runPinsInner(flags, positionals);
  } catch (err) {
    if (err instanceof UsageError) {
      console.error(red(err.message));
      return 1;
    }
    throw err;
  }
}

async function runPinsInner(flags, positionals) {
  const [first, ...rest] = positionals;
  const action = first ?? 'list';
  if (!['list', 'on', 'off', 'reset'].includes(action)) {
    throw new UsageError(`Unknown pins action: ${action}. Use: faber-spec pins [on|off|reset] <id…|all> [--repo <path>]`);
  }
  if (action !== 'list' && rest.length === 0) {
    throw new UsageError(`faber-spec pins ${action} needs pin IDs or all.`);
  }
  if (action === 'reset' && !flags.repo) {
    throw new UsageError('faber-spec pins reset works on a repository: add --repo <path>. Global pins are turned off with faber-spec pins off <id>.');
  }
  const { catalog, pins } = catalogAndPins();
  const version = getPackageVersion();

  // Repository reset works without an install (FR-03), so it is handled before the check.
  if (action === 'reset') {
    const root = requireRepo(flags.repo);
    const rs = repoState(root, { pins });
    const all = rest.length === 1 && rest[0] === 'all';
    const ids = all ? [] : resolvePinIds(rest, { catalog, pins, extraIds: [...rs.entries.keys()] });
    const res = updateRepoBlock(root, 'reset', ids, { pins, version, dryRun: flags.dryRun, all });
    return reportRepoWrite(res, flags, root);
  }

  const { installed, targets } = installedTargets(flags);
  if (installed.length === 0) {
    console.error(red('FaberSEP Spec is not installed. Run `faber-spec init` first.'));
    return 1;
  }

  if (action === 'list') {
    return flags.repo ? listRepo(flags, { catalog, pins, targets, version }) : listGlobal(flags, { catalog, pins, targets, version });
  }

  const ids = resolvePinIds(rest, { catalog, pins });

  if (flags.repo) {
    const root = requireRepo(flags.repo);
    const res = updateRepoBlock(root, action, ids, { pins, version, dryRun: flags.dryRun });
    const code = reportRepoWrite(res, flags, root);
    if (installed.some((e) => e.id === 'claude-code')) printClaudeImportHint(root);
    return code;
  }

  const writable = targets.filter((e) => globalFileFor(e.id, getUserHome()));
  if (writable.length === 0) {
    console.log(yellow(CURSOR_NOTICE));
    return 0;
  }
  if (writable.length < targets.length) console.log(dim(CURSOR_NOTICE));

  let failed = false;
  for (const e of writable) {
    const st = globalBlockState(e.id, getUserHome());
    if (st.state === 'malformed') {
      console.error(red(`  ✗ ${e.label}: ${tilde(st.file)} has a malformed pins block (markers missing or repeated); left untouched.`));
      failed = true;
      continue;
    }
    const current = new Set(st.ids.filter((id) => pins.some((p) => p.id === id)));
    for (const id of ids) {
      if (action === 'on') current.add(id);
      else current.delete(id);
    }
    const res = syncGlobalBlock(e.id, getUserHome(), [...current], { pins, version, dryRun: flags.dryRun });
    printGlobalResult(e.label, res, flags);
  }
  return failed ? 1 : 0;
}

function requireRepo(p) {
  const root = findRepoRoot(p);
  if (!root) throw new UsageError(`${p} is not inside a Git repository. --repo needs a folder inside a Git repository; nothing was written.`);
  return root;
}

function printGlobalResult(label, res, flags) {
  const file = tilde(res.file);
  if (flags.dryRun) {
    console.log(bold(`[dry-run] ${label}: ${file}`));
    if (res.preview.length === 0) console.log(dim('  no change'));
    for (const l of res.preview) console.log(`  ${l}`);
    return;
  }
  const what =
    res.action === 'unchanged'
      ? 'no change'
      : res.after.length === 0
        ? res.action === 'deleted'
          ? 'pins block removed (file was empty and was deleted)'
          : 'pins block removed'
        : `pins on: ${res.after.join(', ')}`;
  console.log(`  ${green('✓')} ${bold(label)}: ${file} — ${what}`);
}

function reportRepoWrite(res, flags, root) {
  const file = tilde(res.file);
  if (res.error) {
    console.error(red(`  ✗ ${file} has a malformed pins block (markers missing or repeated); left untouched.`));
    return 1;
  }
  if (flags.dryRun) {
    console.log(bold(`[dry-run] ${file}`));
    if (!res.preview || res.preview.length === 0) console.log(dim('  no change'));
    for (const l of res.preview || []) console.log(`  ${l}`);
    return 0;
  }
  const rs = repoState(root, { pins: catalogAndPins().pins });
  const entries = [...rs.entries.values()].map((e) => `${e.id} ${e.off ? 'off' : 'on'}`);
  const what =
    res.action === 'unchanged'
      ? 'no change'
      : entries.length === 0
        ? 'pins block removed'
        : `repository pins: ${entries.join(', ')}`;
  console.log(`  ${green('✓')} ${file} — ${what}`);
  return 0;
}

function printClaudeImportHint(root) {
  const c = claudeImportsAgents(root);
  if (c.imports) return;
  const where = c.exists ? `${tilde(root)}/CLAUDE.md does not import AGENTS.md` : `${tilde(root)} has no CLAUDE.md`;
  console.log(yellow(`  Claude Code sees this block only through an import: ${where}. Add this line to CLAUDE.md:`));
  console.log('  @AGENTS.md');
}

function toolStates(targets) {
  return targets.map((e) => ({ ...globalBlockState(e.id, getUserHome()), label: e.label }));
}

export function buildListing({ catalog, pins, targets, version }) {
  const states = toolStates(targets);
  const entries = catalog.map((e) => ({
    name: e.name,
    kind: e.kind,
    source: e.source,
    description: e.description,
    pin: e.pin ? { id: e.pin.id, condition: e.pin.condition, rule: e.pin.rule } : null,
    state: e.pin ? aggregateState(e.pin.id, states) : null,
  }));
  const onIds = [...new Set(states.flatMap((s) => s.ids))].filter((id) => pins.some((p) => p.id === id));
  return {
    version,
    tools: states.map((s) => ({ id: s.engine, file: s.file, state: s.state, version: s.version, pins: s.ids })),
    entries,
    block: blockSize(pins, onIds, version),
  };
}

function listGlobal(flags, ctx) {
  const data = buildListing(ctx);
  if (flags.json) {
    console.log(JSON.stringify(data, null, 2));
    return 0;
  }
  console.log(bold(`FaberSEP Spec v${ctx.version} — skills, rules and their pins`));
  console.log(dim(`Global pins go to: ${data.tools.map((t) => (t.file ? tilde(t.file) : `${t.id} (unsupported)`)).join(', ')}`));
  console.log('');
  for (const e of data.entries) {
    console.log(`${bold(e.name)}  ${dim(e.description)}`);
    if (!e.pin) {
      console.log(`  pin: —`);
      continue;
    }
    const st = e.state === 'on' ? green('on') : e.state === 'off' ? dim('off') : yellow(e.state);
    console.log(`  pin: ${bold(e.pin.id)} [${st}]`);
    console.log(`  ${e.pin.condition} ${e.pin.rule}`);
  }
  const malformed = data.tools.filter((t) => t.state === 'malformed');
  for (const t of malformed) console.log(red(`Malformed pins block in ${tilde(t.file)}; fix or remove it by hand.`));
  console.log('');
  console.log(dim('Turn on: faber-spec pins on <id…|all>   off: faber-spec pins off <id…|all>   one repository: add --repo <path>'));
  console.log(
    data.block.chars === 0
      ? 'Block size with the pins on now: 0 characters (no pin is on, no block is written).'
      : `Block size with the pins on now (${data.block.ids.join(', ')}): ${data.block.chars} characters, about ${data.block.tokens} tokens.`,
  );
  return malformed.length > 0 ? 1 : 0;
}

function listRepo(flags, { pins, targets }) {
  const root = requireRepo(flags.repo);
  const states = toolStates(targets);
  const rs = repoState(root, { pins });
  const rows = pins.map((p) => {
    const global = aggregateState(p.id, states);
    const entry = rs.entries.get(p.id);
    const repo = entry ? (entry.off ? 'off' : 'on') : 'none';
    const effective = repo !== 'none' ? repo : global;
    return { id: p.id, global, repository: repo, effective, outdated: rs.outdated.includes(p.id) };
  });
  const unknown = [...rs.entries.keys()].filter((id) => !pins.some((p) => p.id === id));
  if (flags.json) {
    console.log(JSON.stringify({ repository: root, file: rs.file, state: rs.state, version: rs.version, pins: rows, unknown }, null, 2));
    return rs.state === 'malformed' ? 1 : 0;
  }
  console.log(bold(`Pins for ${tilde(root)}`) + dim(`  (${tilde(rs.file)}${rs.version ? `, written by v${rs.version}` : ''})`));
  if (rs.state === 'malformed') {
    console.error(red(`  ${tilde(rs.file)} has a malformed pins block; left untouched.`));
    return 1;
  }
  for (const r of rows) {
    console.log(`  ${r.id.padEnd(12)} global: ${r.global.padEnd(4)}  repository: ${r.repository.padEnd(4)}  effective: ${r.effective}`);
  }
  for (const r of rows.filter((x) => x.outdated)) {
    console.log(yellow(`  ${r.id}: outdated text in this repository's block. Refresh it with: faber-spec pins on ${r.id} --repo ${flags.repo}`));
  }
  for (const id of unknown) {
    console.log(yellow(`  ${id}: no longer shipped. Remove it with: faber-spec pins reset ${id} --repo ${flags.repo}`));
  }
  return 0;
}

// ---------------------------------------------------------------------------
// init, status
// ---------------------------------------------------------------------------

export function parseInitPins(value) {
  if (value == null) return null;
  const { catalog, pins } = catalogAndPins();
  const ids = value.split(',').map((s) => s.trim()).filter(Boolean);
  if (ids.length === 0) throw new UsageError('--pins needs pin IDs, all or none.');
  try {
    return resolvePinIds(ids, { catalog, pins, allowNone: true });
  } catch (err) {
    throw new Error(err.message);
  }
}

// Where users read what each skill and pin does; init links here instead of printing it.
export const PINS_DOCS_URL = 'https://github.com/fabersep/spec/blob/main/docs/guide.md#pins-always-on-rules';

// The short checklist init shows: one line per pin (ID and the skill or rule it comes from),
// with a link to the guide for the full text.
export function initPinsPrompt(pins, onIds = new Set()) {
  return {
    title: 'Pins: short rules that load in every session (all off by default). Check the ones to turn on:',
    subtitle: `What each pin says: ${PINS_DOCS_URL}  (or run: faber-spec pins)`,
    items: pins.map((p) => ({
      id: p.id,
      label: p.id,
      hint: `(${p.source.replace(/^rules\//, '').replace(/\.md$/, '')})`,
      checked: onIds.has(p.id),
    })),
  };
}

// Interactive pins checklist for init. Returns the selected IDs, or null to keep each tool's block.
export async function promptPins(selectedIds) {
  const { pins } = catalogAndPins();
  const home = getUserHome();
  const onIds = new Set(selectedIds.flatMap((id) => globalBlockState(id, home).ids));
  console.log('');
  return promptMultiSelect(initPinsPrompt(pins, onIds));
}

// Applies the pins step of init to every selected tool. `selection` is null to keep each
// tool's own block (sticky). Returns { failed, anyOn }.
export function applyInitPins({ selectedIds, installedBefore, selection, dryRun }) {
  const { pins } = catalogAndPins();
  const version = getPackageVersion();
  const home = getUserHome();
  const known = new Set(pins.map((p) => p.id));
  const allStates = ['antigravity', 'claude-code', 'codex'].map((id) => globalBlockState(id, home));
  const unionOn = [...new Set(allStates.flatMap((s) => s.ids))].filter((id) => known.has(id));
  let failed = false;
  let anyOn = false;
  const prefix = dryRun ? '[dry-run] would ' : '';
  for (const id of selectedIds) {
    const file = globalFileFor(id, home);
    if (!file) {
      if (selection && selection.length > 0) console.log(dim(`  ${CURSOR_NOTICE}`));
      continue;
    }
    const st = globalBlockState(id, home);
    if (st.state === 'malformed') {
      console.error(red(`  ✗ ${tilde(file)} has a malformed pins block; left untouched.`));
      failed = true;
      continue;
    }
    let desired;
    let added = [];
    if (selection) {
      desired = selection;
    } else {
      desired = st.ids.filter((x) => known.has(x));
      if (desired.length === 0 && !installedBefore.includes(id) && unionOn.length > 0) {
        desired = unionOn;
        added = unionOn;
      }
    }
    const res = syncGlobalBlock(id, home, desired, { pins, version, dryRun });
    if (res.after.length > 0) anyOn = true;
    const where = tilde(file);
    if (added.length > 0) console.log(`  ${green('✓')} ${prefix}add pins for ${id} (already on in your other tools): ${added.join(', ')} → ${where}`);
    if (selection) {
      const on = res.after.filter((x) => !res.before.includes(x));
      const off = res.before.filter((x) => !res.after.includes(x) && known.has(x));
      if (on.length) console.log(`  ${green('✓')} ${prefix}turn on pins for ${id}: ${on.join(', ')} → ${where}`);
      if (off.length) console.log(`  ${green('✓')} ${prefix}turn off pins for ${id}: ${off.join(', ')} → ${where}`);
    }
    if (res.textChanged.length) console.log(`  ${green('✓')} ${prefix}update pin text in ${where}: ${res.textChanged.join(', ')}`);
    if (res.dropped.length) console.log(`  ${green('✓')} ${prefix}remove pins no longer shipped from ${where}: ${res.dropped.join(', ')}`);
    if (res.headingUpdated) console.log(dim(`  ${prefix}refresh pins block heading in ${where}: v${res.previousVersion} → v${version}`));
  }
  return { failed, anyOn };
}

export function staleWarnings(st = getStatus()) {
  const pkg = st.packageVersion;
  const out = [];
  if (st.canonicalExists && st.installedVersion && compareVersions(st.installedVersion, pkg) < 0) {
    out.push(`Staged skills in ${tilde(st.canonicalRoot)} are v${st.installedVersion}, older than the installed package v${pkg}. Run: faber-spec init`);
  }
  if (st.linkedRoot && st.linkedVersion && compareVersions(st.linkedVersion, pkg) < 0) {
    out.push(
      `Linked checkout ${tilde(st.linkedRoot)} is v${st.linkedVersion}, older than the installed package v${pkg}. Update the checkout, then run: faber-spec init --link`,
    );
  }
  for (const e of st.engines.filter((x) => x.installed)) {
    const b = globalBlockState(e.id, getUserHome());
    if (b.state === 'on' && b.version && compareVersions(b.version, pkg) < 0) {
      out.push(`Pins block in ${tilde(b.file)} is v${b.version}, older than the installed package v${pkg}. Run: faber-spec init`);
    }
  }
  return out;
}

export function statusPinsLine(engineId) {
  const b = globalBlockState(engineId, getUserHome());
  if (b.state === 'unsupported') return 'pins: unsupported (Cursor global rules live in its app settings)';
  if (b.state === 'malformed') return `pins: malformed (${tilde(b.file)})`;
  if (b.state === 'off') return 'pins: off';
  return `pins: on (${b.ids.join(', ')}) v${b.version || '?'} in ${tilde(b.file)}`;
}
