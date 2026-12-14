// Pins (feature 06): short, conditional rules that a skill, rule file or document template
// declares and that the user can turn on so they load in every agent session. A few pins are
// default-on: init turns them on unless the user unchecks them. Turned-on
// pins live in a managed block inside each tool's global instruction file (global pins) or
// in a repository's AGENTS.md (repository pins). The blocks are the only record of what is
// pinned; there is no state file.
import * as fs from 'node:fs';
import * as path from 'node:path';

export const PINS_START = '<!-- faber-spec:pins:start -->';
export const PINS_END = '<!-- faber-spec:pins:end -->';
export const HEADING_PREFIX = 'FaberSEP pinned rules (@fabersep/spec ';
export const GLOBAL_NOTE =
  "A repository's own FaberSEP pins block in its AGENTS.md overrides these pins; when you work in another repository, check that file.";
export const OVERRIDE_PREFIX = 'Ignore the global FaberSEP pin ';
// Per-pin limit only: it keeps a pin from becoming a skill body. There is no total limit;
// the user chooses which pins are on and sees the block size (FR-01, FR-04).
export const PIN_TEXT_LIMIT = 500;
// A template's pin is declared in this companion file, because the template's own
// frontmatter is copied into every document written from it (FR-01, FR-13).
export const TEMPLATE_PIN_SUFFIX = '.pin.md';

const HEADING_RE = /^FaberSEP pinned rules \(@fabersep\/spec ([^)\s]+)\)\s*$/;
const ENTRY_RE = /^- \[([a-z0-9-]+)\] (.*)$/;

// ---------------------------------------------------------------------------
// Declarations
// ---------------------------------------------------------------------------

function unquote(value) {
  const v = value.trim();
  if (v.length >= 2 && ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'")))) {
    return v.slice(1, -1);
  }
  return v;
}

// Minimal frontmatter reader for the shapes the package ships: top-level `key: value`
// lines and one nested `metadata:` map of `  key: value` lines. Comment lines are skipped.
export function parseDeclaration(markdown) {
  const match = markdown.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!match) return { data: {}, metadata: {} };
  const data = {};
  const metadata = {};
  let inMetadata = false;
  for (const line of match[1].split(/\r?\n/)) {
    if (!line.trim() || line.trim().startsWith('#')) continue;
    const nested = line.match(/^\s+([A-Za-z0-9_-]+):\s*(.*)$/);
    if (nested && inMetadata) {
      metadata[nested[1]] = unquote(nested[2]);
      continue;
    }
    const top = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (!top) continue;
    inMetadata = top[1] === 'metadata' && top[2].trim() === '';
    if (!inMetadata) data[top[1]] = unquote(top[2]);
  }
  return { data, metadata };
}

function firstSentence(text) {
  const t = (text || '').trim();
  const m = t.match(/^(.+?[.!?])(\s|$)/);
  return m ? m[1] : t;
}

// Every skill, rule file and template pin declaration under sourceRoot, in display order
// (skills, rules, templates), each with its pin or null.
export function loadCatalog(sourceRoot) {
  const entries = [];
  const skillsDir = path.join(sourceRoot, 'skills');
  if (fs.existsSync(skillsDir)) {
    const names = fs
      .readdirSync(skillsDir, { withFileTypes: true })
      .filter((e) => e.isDirectory() && e.name.startsWith('faber-'))
      .map((e) => e.name)
      .sort();
    for (const name of names) {
      const file = path.join(skillsDir, name, 'SKILL.md');
      if (!fs.existsSync(file)) continue;
      entries.push(toEntry('skill', name, name, fs.readFileSync(file, 'utf8')));
    }
  }
  const rulesDir = path.join(sourceRoot, 'rules');
  if (fs.existsSync(rulesDir)) {
    for (const file of fs.readdirSync(rulesDir).filter((f) => f.endsWith('.md')).sort()) {
      const source = `rules/${file}`;
      entries.push(toEntry('rule', source, source, fs.readFileSync(path.join(rulesDir, file), 'utf8')));
    }
  }
  const templatesDir = path.join(sourceRoot, 'templates');
  if (fs.existsSync(templatesDir)) {
    const files = fs.readdirSync(templatesDir).filter((f) => f.endsWith(TEMPLATE_PIN_SUFFIX)).sort();
    for (const file of files) {
      const source = `templates/${file}`;
      const name = `templates/${file.slice(0, -TEMPLATE_PIN_SUFFIX.length)}.md`;
      entries.push(toEntry('template', name, source, fs.readFileSync(path.join(templatesDir, file), 'utf8')));
    }
  }
  return entries;
}

function toEntry(kind, name, source, markdown) {
  const { data, metadata } = parseDeclaration(markdown);
  const id = metadata['pin-id'];
  const pin = id
    ? {
        id,
        condition: metadata['pin-condition'] || '',
        rule: metadata['pin-rule'] || '',
        defaultOn: metadata['pin-default'] === 'on',
        since: metadata['pin-since'] || null,
      }
    : null;
  return { kind, name, source, description: firstSentence(data.description), pin };
}

export function shippedPins(catalog) {
  return catalog.filter((e) => e.pin).map((e) => ({ ...e.pin, source: e.source }));
}

export function defaultOnIds(pins) {
  return pins.filter((p) => p.defaultOn).map((p) => p.id);
}

// Default-on pins first shipped after `previousVersion`: the ones an upgrade adds once (FR-11).
// An unknown previous version adds nothing, so a pin the user turned off is never re-added.
export function newDefaultOnIds(pins, previousVersion) {
  if (!previousVersion) return [];
  return pins
    .filter((p) => p.defaultOn && p.since && compareVersions(p.since, previousVersion) > 0)
    .map((p) => p.id);
}

// The version a pins block and the staged store record: the package version, or the newest
// pin-since when an unreleased build already ships pins of the next release. A block written
// by such a build then counts as having offered those pins, so turning one off sticks (FR-11).
export function pinsVersion(pins, packageVersion) {
  return pins.reduce((v, p) => (p.since && compareVersions(p.since, v) > 0 ? p.since : v), packageVersion);
}

export function pinText(pin) {
  return `${pin.condition} ${pin.rule}`;
}

export function pinLine(pin) {
  return `- [${pin.id}] ${pinText(pin)}`;
}

export function overrideLine(id) {
  return `- [${id}] ${OVERRIDE_PREFIX}\`${id}\` in this repository.`;
}

// ---------------------------------------------------------------------------
// Managed block parsing and writing
// ---------------------------------------------------------------------------

function countOf(haystack, needle) {
  let n = 0;
  let i = haystack.indexOf(needle);
  while (i !== -1) {
    n++;
    i = haystack.indexOf(needle, i + needle.length);
  }
  return n;
}

function eolOf(content) {
  return content.includes('\r\n') ? '\r\n' : '\n';
}

// Returns { exists, content, state: 'none'|'ok'|'malformed', version, entries, start, end }.
// entries: [{ id, text, off }] in file order.
export function readBlock(filePath) {
  if (!filePath || !fs.existsSync(filePath)) {
    return { exists: false, content: '', state: 'none', version: null, entries: [] };
  }
  const content = fs.readFileSync(filePath, 'utf8');
  const starts = countOf(content, PINS_START);
  const ends = countOf(content, PINS_END);
  if (starts === 0 && ends === 0) {
    return { exists: true, content, state: 'none', version: null, entries: [] };
  }
  const start = content.indexOf(PINS_START);
  const endAt = content.indexOf(PINS_END);
  if (starts !== 1 || ends !== 1 || endAt < start) {
    return { exists: true, content, state: 'malformed', version: null, entries: [] };
  }
  const inner = content.slice(start + PINS_START.length, endAt);
  let version = null;
  const entries = [];
  for (const raw of inner.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line) continue;
    const h = line.match(HEADING_RE);
    if (h) {
      version = h[1];
      continue;
    }
    const m = line.match(ENTRY_RE);
    if (!m) continue;
    entries.push({ id: m[1], text: m[2], off: m[2].startsWith(OVERRIDE_PREFIX) });
  }
  return { exists: true, content, state: 'ok', version, entries, start, end: endAt + PINS_END.length };
}

export function renderBlock({ scope, version, lines, eol = '\n' }) {
  const out = [PINS_START, `${HEADING_PREFIX}${version})`];
  if (scope === 'global') out.push(GLOBAL_NOTE);
  out.push(...lines, PINS_END);
  return out.join(eol);
}

// Computes the new file content for a block (or null to remove it). Every byte outside the
// block is preserved (feature 06 FR-06): adding to a non-empty file puts one line ending
// before the block; removing a block at the end of the file also takes one line ending before
// it, so a block added and later removed leaves the user's bytes exactly as they were.
export function spliceBlock(info, blockText) {
  const content = info.content;
  const eol = eolOf(content);
  if (info.state === 'none') {
    if (blockText === null) return content;
    const block = blockText.replace(/\n/g, eol);
    if (content === '') return block + eol;
    return content + eol + block + eol;
  }
  if (blockText !== null) {
    return content.slice(0, info.start) + blockText.replace(/\n/g, eol) + content.slice(info.end);
  }
  let start = info.start;
  let end = info.end;
  if (content.startsWith(eol, end)) end += eol.length;
  else if (content.startsWith('\n', end)) end += 1;
  if (end === content.length) {
    const before = content.slice(0, start);
    if (before.endsWith(eol)) start -= eol.length;
    else if (before.endsWith('\n')) start -= 1;
  }
  return content.slice(0, start) + content.slice(end);
}

// Writes (or previews) the change. Returns { action, file, beforeLines, afterLines }.
export function writeBlock(filePath, info, blockText, { dryRun = false } = {}) {
  const beforeBlock =
    info.state === 'ok' ? info.content.slice(info.start, info.end).split(/\r?\n/) : [];
  const afterBlock = blockText === null ? [] : blockText.split('\n');
  const next = spliceBlock(info, blockText);
  let action;
  if (next === info.content && info.exists) action = 'unchanged';
  else if (blockText === null && info.state === 'none') action = 'unchanged';
  else if (blockText === null) action = next.trim() === '' ? 'deleted' : 'removed';
  else action = info.state === 'none' ? 'added' : 'updated';
  if (!dryRun && action !== 'unchanged') {
    if (action === 'deleted') {
      fs.rmSync(filePath, { force: true });
    } else {
      fs.mkdirSync(path.dirname(filePath), { recursive: true });
      fs.writeFileSync(filePath, next, 'utf8');
    }
  }
  return { action, file: filePath, beforeLines: beforeBlock, afterLines: afterBlock };
}

// Lines of a preview: removed lines with "-", added lines with "+".
export function diffLines(beforeLines, afterLines) {
  const before = new Set(beforeLines);
  const after = new Set(afterLines);
  return [
    ...beforeLines.filter((l) => !after.has(l)).map((l) => `- ${l}`),
    ...afterLines.filter((l) => !before.has(l)).map((l) => `+ ${l}`),
  ];
}

// ---------------------------------------------------------------------------
// Global blocks
// ---------------------------------------------------------------------------

export function globalFileFor(engineId, userHome) {
  switch (engineId) {
    case 'claude-code':
      return path.join(userHome, '.claude', 'CLAUDE.md');
    case 'codex':
      return path.join(userHome, '.codex', 'AGENTS.md');
    case 'antigravity':
      return path.join(userHome, '.gemini', 'GEMINI.md');
    default:
      return null; // Cursor: global rules live in its app settings.
  }
}

export function globalBlockState(engineId, userHome) {
  const file = globalFileFor(engineId, userHome);
  if (!file) return { engine: engineId, file: null, state: 'unsupported', ids: [], version: null };
  const info = readBlock(file);
  if (info.state === 'malformed') return { engine: engineId, file, state: 'malformed', ids: [], version: null, info };
  const ids = info.entries.filter((e) => !e.off).map((e) => e.id);
  return {
    engine: engineId,
    file,
    state: info.state === 'ok' && ids.length > 0 ? 'on' : 'off',
    ids,
    version: info.version,
    entries: info.entries,
    info,
  };
}

// Brings one global file to exactly `desiredIds` (shipped pins only, in shipped order) with
// the current text and heading. Returns the outcome with what changed.
export function syncGlobalBlock(engineId, userHome, desiredIds, { pins, version, dryRun = false }) {
  const st = globalBlockState(engineId, userHome);
  if (st.state === 'unsupported') return { ...st, action: 'unsupported' };
  if (st.state === 'malformed') return { ...st, action: 'malformed', error: true };
  const known = new Map(pins.map((p) => [p.id, p]));
  const want = new Set(desiredIds);
  const selected = pins.filter((p) => want.has(p.id));
  const oldById = new Map(st.entries.filter((e) => !e.off).map((e) => [e.id, e.text]));
  const textChanged = selected
    .filter((p) => oldById.has(p.id) && oldById.get(p.id) !== pinText(p))
    .map((p) => p.id);
  const dropped = [...oldById.keys()].filter((id) => !known.has(id));
  const blockText =
    selected.length === 0
      ? null
      : renderBlock({ scope: 'global', version, lines: selected.map(pinLine) });
  const res = writeBlock(st.file, st.info, blockText, { dryRun });
  return {
    engine: engineId,
    file: st.file,
    action: res.action,
    before: [...oldById.keys()],
    after: selected.map((p) => p.id),
    textChanged,
    dropped,
    headingUpdated: Boolean(st.version && st.version !== version && selected.length > 0),
    previousVersion: st.version,
    preview: diffLines(res.beforeLines, res.afterLines),
  };
}

export function removeGlobalBlock(engineId, userHome, { dryRun = false } = {}) {
  const st = globalBlockState(engineId, userHome);
  if (st.state === 'unsupported') return { engine: engineId, file: null, action: 'unsupported' };
  if (st.state === 'malformed') return { engine: engineId, file: st.file, action: 'malformed', error: true };
  if (st.info.state === 'none') return { engine: engineId, file: st.file, action: 'unchanged' };
  const res = writeBlock(st.file, st.info, null, { dryRun });
  return { engine: engineId, file: st.file, action: res.action };
}

// Combined state of one pin across tools: 'on', 'off', or 'on: a; off: b'.
export function aggregateState(pinId, toolStates) {
  const usable = toolStates.filter((t) => t.state === 'on' || t.state === 'off');
  if (usable.length === 0) return 'n/a';
  const on = usable.filter((t) => t.ids.includes(pinId)).map((t) => t.engine);
  const off = usable.filter((t) => !t.ids.includes(pinId)).map((t) => t.engine);
  if (off.length === 0) return 'on';
  if (on.length === 0) return 'off';
  return `on: ${on.join(', ')}; off: ${off.join(', ')}`;
}

export function blockSize(pins, ids, version) {
  const selected = pins.filter((p) => ids.includes(p.id));
  if (selected.length === 0) return { chars: 0, tokens: 0, ids: [] };
  const text = renderBlock({ scope: 'global', version, lines: selected.map(pinLine) });
  return { chars: text.length, tokens: Math.ceil(text.length / 4), ids: selected.map((p) => p.id) };
}

// ---------------------------------------------------------------------------
// Repository blocks
// ---------------------------------------------------------------------------

export function findRepoRoot(p) {
  let dir = path.resolve(p);
  if (!fs.existsSync(dir)) return null;
  if (!fs.statSync(dir).isDirectory()) dir = path.dirname(dir);
  for (;;) {
    if (fs.existsSync(path.join(dir, '.git'))) return dir;
    const parent = path.dirname(dir);
    if (parent === dir) return null;
    dir = parent;
  }
}

export function repoAgentsFile(repoRoot) {
  return path.join(repoRoot, 'AGENTS.md');
}

// Applies on/off/reset to a repository block. `ids` are pin IDs (or every entry for reset all).
export function updateRepoBlock(repoRoot, action, ids, { pins, version, dryRun = false, all = false }) {
  const file = repoAgentsFile(repoRoot);
  const info = readBlock(file);
  if (info.state === 'malformed') return { file, action: 'malformed', error: true };
  const known = new Map(pins.map((p) => [p.id, p]));
  const entries = new Map(info.entries.map((e) => [e.id, e.off ? overrideLine(e.id).slice(`- [${e.id}] `.length) : e.text]));
  const offIds = new Set(info.entries.filter((e) => e.off).map((e) => e.id));
  const targetIds = action === 'reset' && all ? [...entries.keys()] : ids;
  for (const id of targetIds) {
    if (action === 'on') {
      entries.set(id, pinText(known.get(id)));
      offIds.delete(id);
    } else if (action === 'off') {
      entries.set(id, overrideLine(id).slice(`- [${id}] `.length));
      offIds.add(id);
    } else {
      entries.delete(id);
      offIds.delete(id);
    }
  }
  const order = [...pins.map((p) => p.id).filter((id) => entries.has(id)), ...[...entries.keys()].filter((id) => !known.has(id))];
  const lines = order.map((id) => `- [${id}] ${entries.get(id)}`);
  const blockText = lines.length === 0 ? null : renderBlock({ scope: 'repo', version, lines });
  if (blockText === null && info.state === 'none') return { file, action: 'unchanged', preview: [] };
  const res = writeBlock(file, info, blockText, { dryRun });
  return { file, action: res.action, preview: diffLines(res.beforeLines, res.afterLines), removed: targetIds };
}

export function repoState(repoRoot, { pins }) {
  const file = repoAgentsFile(repoRoot);
  const info = readBlock(file);
  const known = new Map(pins.map((p) => [p.id, p]));
  const entries = new Map(info.entries.map((e) => [e.id, e]));
  const outdated = info.entries
    .filter((e) => !e.off && known.has(e.id) && e.text !== pinText(known.get(e.id)))
    .map((e) => e.id);
  return { file, state: info.state, version: info.version, entries, outdated };
}

export function claudeImportsAgents(repoRoot) {
  const file = path.join(repoRoot, 'CLAUDE.md');
  if (!fs.existsSync(file)) return { exists: false, imports: false };
  const text = fs.readFileSync(file, 'utf8');
  return { exists: true, imports: /^\s*@(\.\/)?AGENTS\.md\s*$/m.test(text) };
}

// ---------------------------------------------------------------------------
// Versions
// ---------------------------------------------------------------------------

export function compareVersions(a, b) {
  const pa = String(a).split(/[.+-]/).map((x) => parseInt(x, 10) || 0);
  const pb = String(b).split(/[.+-]/).map((x) => parseInt(x, 10) || 0);
  for (let i = 0; i < Math.max(pa.length, pb.length, 3); i++) {
    const d = (pa[i] || 0) - (pb[i] || 0);
    if (d !== 0) return d < 0 ? -1 : 1;
  }
  return 0;
}
