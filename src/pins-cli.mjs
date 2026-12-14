// CLI side of pins (feature 06): `faber-spec pins …`, and the pins steps of init, status
// and uninstall.
import { PACKAGE_ROOT, getPackageVersion, getStatus, getUserHome } from './installer.mjs';
import {
  aggregateState,
  blockSize,
  claudeImportsAgents,
  compareVersions,
  defaultOnIds,
  findRepoRoot,
  globalBlockState,
  globalFileFor,
  loadCatalog,
  newDefaultOnIds,
  pinsVersion,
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
  'Pins (short always-on rules from the skills and templates) are available and all off: run `faber-spec pins` to see them and turn them on.\n  What each pin says: https://github.com/fabersep/spec/blob/main/docs/guide.md#pins-always-on-rules';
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
  const version = pinsVersion(pins, getPackageVersion());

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
    title: 'Pins: short rules that load in every session (default-on pins are checked). Check the ones to turn on:',
    subtitle: `What each pin says: ${PINS_DOCS_URL}  (or run: faber-spec pins)`,
    items: pins.map((p) => ({
      id: p.id,
      label: p.id,
      hint: `(${p.source.replace(/^(rules|templates)\//, '').replace(/(\.pin)?\.md$/, '')}${p.defaultOn ? ', default-on' : ''})`,
      checked: onIds.has(p.id),
    })),
  };
}

// The pins init gives one tool when the user makes no selection (FR-05, FR-11): a tool
// installed for the first time gets the default-on pins plus the pins already on in the
// user's other tools; an installed tool keeps its block and gains, once, the default-on pins
// shipped after the version that wrote its block (or, with no block, after the previously
// staged package). `previousVersion` maps each tool to the pins version it had before this
// init. Returns { desired, fromOthers, newDefaults }.
export function proposedPins({ engineId, pins, installedBefore, previousVersion, unionOn, home }) {
  const known = new Set(pins.map((p) => p.id));
  const st = globalBlockState(engineId, home);
  if (!installedBefore.includes(engineId)) {
    const defaults = defaultOnIds(pins);
    const fromOthers = unionOn.filter((id) => !defaults.includes(id));
    return { desired: [...defaults, ...fromOthers], fromOthers, newDefaults: [] };
  }
  const current = st.ids.filter((x) => known.has(x));
  const since = st.info && st.info.state === 'ok' ? st.version : (previousVersion || {})[engineId] || null;
  const newDefaults = newDefaultOnIds(pins, since).filter((x) => !current.includes(x));
  return { desired: [...current, ...newDefaults], fromOthers: [], newDefaults };
}

// Pins on in the tools that stay installed after this run (a tool deselected in the same
// run passes nothing on, 06 FR-05).
function unionOfOn(pins, home, sourceIds) {
  const known = new Set(pins.map((p) => p.id));
  const states = sourceIds.filter((id) => globalFileFor(id, home)).map((id) => globalBlockState(id, home));
  return [...new Set(states.flatMap((s) => s.ids))].filter((id) => known.has(id));
}

// True when at least one of these tools has a global instruction file for pins.
export function hasGlobalPinsTool(selectedIds) {
  return selectedIds.some((id) => globalFileFor(id, getUserHome()));
}

// Interactive pins checklist for init. Reads only; init changes nothing before it returns.
// Returns { cancelled: true }, { selection: null } when the checklist was submitted unchanged
// (each tool keeps its own proposal, as in --preview), or { selection: [ids] }.
export async function promptPins(selectedIds, { installedBefore = [], previousVersion = {}, remainingIds = installedBefore } = {}) {
  const { pins } = catalogAndPins();
  const home = getUserHome();
  const unionOn = unionOfOn(pins, home, remainingIds);
  const onIds = new Set(
    selectedIds
      .filter((id) => globalFileFor(id, home))
      .flatMap((id) => proposedPins({ engineId: id, pins, installedBefore, previousVersion, unionOn, home }).desired),
  );
  console.log('');
  const picked = await promptMultiSelect(initPinsPrompt(pins, onIds));
  if (picked === null) return { cancelled: true };
  const unchanged = picked.length === onIds.size && picked.every((id) => onIds.has(id));
  return { selection: unchanged ? null : picked };
}

// Applies the pins step of init to every selected tool. `selection` is null for the default
// (proposedPins); `previousVersion` maps each tool to the pins version it had before this init.
// `remainingIds` are the tools whose pins a newly installed tool inherits. Returns
// { failed, failedFiles, anyOn }.
export function applyInitPins({ selectedIds, installedBefore, selection, dryRun, previousVersion = {}, remainingIds = installedBefore }) {
  const { pins } = catalogAndPins();
  const version = pinsVersion(pins, getPackageVersion());
  const home = getUserHome();
  const known = new Set(pins.map((p) => p.id));
  const defaults = new Set(defaultOnIds(pins));
  const written = new Set();
  const unionOn = unionOfOn(pins, home, remainingIds);
  const defaultsTurnedOn = new Set();
  const failedFiles = [];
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
      failedFiles.push(tilde(file));
      continue;
    }
    const proposal = selection
      ? { desired: selection, fromOthers: [], newDefaults: [] }
      : proposedPins({ engineId: id, pins, installedBefore, previousVersion, unionOn, home });
    const res = syncGlobalBlock(id, home, proposal.desired, { pins, version, dryRun });
    if (res.after.length > 0) anyOn = true;
    for (const x of res.after) if (defaults.has(x) && !res.before.includes(x)) defaultsTurnedOn.add(x);
    for (const x of res.after) written.add(x);
    const where = tilde(file);
    if (proposal.fromOthers.length > 0) console.log(`  ${green('✓')} ${prefix}add pins for ${id} (already on in your other tools): ${proposal.fromOthers.join(', ')} → ${where}`);
    for (const x of proposal.newDefaults) {
      console.log(`  ${green('✓')} ${prefix}add new default-on pin for ${id}: ${x} → ${where} (turn it off: faber-spec pins off ${x})`);
    }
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
  if (defaultsTurnedOn.size > 0) {
    const ids = [...defaultsTurnedOn];
    // The size of the block written (every pin on, not only the default-on ones).
    const size = blockSize(pins, [...written], version);
    console.log(
      `  ${prefix}Default-on pins on: ${ids.join(', ')} (pins block: ${size.chars} characters, about ${size.tokens} tokens per session). See their text or turn them off: faber-spec pins`,
    );
  }
  return { failed, failedFiles, anyOn };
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
