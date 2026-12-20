#!/usr/bin/env node
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export const RULE_ID_REGEX = /^[A-Z][A-Z0-9]*-\d{2,3}$/;
const RULE_HEADING_REGEX = /^###\s+([A-Z][A-Z0-9]*-\d{2,3})\s+—\s+(.+)$/;

export function getUserHome() {
  return process.env.FABER_USER_HOME || os.homedir();
}

function parseYamlValue(raw) {
  const trimmed = raw.trim();
  if (trimmed === '') return '';
  if (trimmed === 'true') return true;
  if (trimmed === 'false') return false;
  if (
    (trimmed.startsWith('[') && trimmed.endsWith(']')) ||
    (trimmed.startsWith('{') && trimmed.endsWith('}'))
  ) {
    try {
      return JSON.parse(trimmed);
    } catch {
      // Fall back to single-quote normalization for simple YAML inline arrays.
      const normalized = trimmed.replace(/'([^']*)'/g, '"$1"');
      return JSON.parse(normalized);
    }
  }
  if (
    (trimmed.startsWith('"') && trimmed.endsWith('"')) ||
    (trimmed.startsWith("'") && trimmed.endsWith("'"))
  ) {
    return trimmed.slice(1, -1);
  }
  return trimmed;
}

export function parseFrontmatter(markdown) {
  const match = markdown.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!match) {
    return { data: null, body: markdown };
  }
  const block = match[1];
  const body = markdown.slice(match[0].length);
  const data = {};
  const lines = block.split(/\r?\n/);

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (!line.trim() || line.trim().startsWith('#')) continue;
    const kv = line.match(/^([a-zA-Z0-9_-]+):\s*(.*)$/);
    if (!kv) continue;
    const key = kv[1];
    const rest = kv[2].trim();
    if (rest === '') {
      const items = [];
      while (i + 1 < lines.length && /^\s+-\s+/.test(lines[i + 1])) {
        i++;
        items.push(parseYamlValue(lines[i].replace(/^\s+-\s+/, '')));
      }
      data[key] = items;
    } else {
      data[key] = parseYamlValue(rest);
    }
  }

  return { data, body };
}

export function parseStandardFile(filePath) {
  const raw = fs.readFileSync(filePath, 'utf8');
  const { data: frontmatter, body } = parseFrontmatter(raw);
  const lines = body.split(/\r?\n/);
  const rules = [];
  let current = null;

  for (const line of lines) {
    const headingMatch = line.match(RULE_HEADING_REGEX);
    if (headingMatch) {
      if (current) rules.push(current);
      current = {
        id: headingMatch[1],
        statement: headingMatch[2].trim(),
        violation: null,
        deprecated: false,
      };
      continue;
    }

    if (/^##\s+/.test(line)) {
      if (current) {
        rules.push(current);
        current = null;
      }
      continue;
    }

    if (current) {
      const violationMatch = line.match(/^-\s+\*\*Violation:\*\*\s+(.+)$/);
      if (violationMatch) {
        current.violation = violationMatch[1].trim();
        continue;
      }
      const deprecatedMatch = line.match(/^-\s+\*\*Deprecated:\*\*\s+(true|false)\s*$/i);
      if (deprecatedMatch) {
        current.deprecated = deprecatedMatch[1].toLowerCase() === 'true';
      }
    }
  }

  if (current) rules.push(current);

  return {
    path: filePath,
    frontmatter,
    rules,
  };
}

export function findStandardsRoot({
  standardsRoot,
  invokedScriptPath,
  userHome = getUserHome(),
} = {}) {
  if (standardsRoot) {
    const resolved = path.resolve(standardsRoot);
    if (fs.existsSync(path.join(resolved, 'universal.md'))) {
      return resolved;
    }
    throw new Error(
      `Standards not found at "${resolved}" (missing universal.md). Run "npx @fabersep/spec init" to restore the standards files.`,
    );
  }

  const candidates = [];

  // Step 1: ../../standards/ relative to the invoked path (as read before symlink resolution)
  if (invokedScriptPath) {
    candidates.push(path.resolve(path.dirname(invokedScriptPath), '..', '..', 'standards'));
  }

  // Step 2: ../../standards/ relative to the symlink-resolved real path of this script
  try {
    const realDir = path.dirname(fs.realpathSync(__filename));
    candidates.push(path.resolve(realDir, '..', '..', 'standards'));
  } catch {
    candidates.push(path.resolve(__dirname, '..', '..', 'standards'));
  }

  // Step 3: Canonical ~/.faber/spec/standards/ fallback
  candidates.push(path.join(userHome, '.faber', 'spec', 'standards'));

  const seen = new Set();
  for (const dir of candidates) {
    if (seen.has(dir)) continue;
    seen.add(dir);
    if (fs.existsSync(path.join(dir, 'universal.md'))) {
      return dir;
    }
  }

  throw new Error(
    `Standards not found (missing standards/universal.md across all lookup paths: ${[...seen].join(', ')}). Run "npx @fabersep/spec init" to restore the standards files.`,
  );
}

export function loadStandardsCatalog(standardsRoot) {
  const universalPath = path.join(standardsRoot, 'universal.md');
  if (!fs.existsSync(universalPath)) {
    throw new Error(
      `Standards not found at "${standardsRoot}" (missing universal.md). Run "npx @fabersep/spec init" to restore the standards files.`,
    );
  }

  const universal = {
    ...parseStandardFile(universalPath),
    relFile: 'universal.md',
  };

  const stacks = [];
  const stacksDir = path.join(standardsRoot, 'stacks');
  if (fs.existsSync(stacksDir)) {
    const files = fs
      .readdirSync(stacksDir)
      .filter((f) => f.endsWith('.md'))
      .sort();
    for (const f of files) {
      stacks.push({
        ...parseStandardFile(path.join(stacksDir, f)),
        relFile: `stacks/${f}`,
        slug: f.slice(0, -3),
      });
    }
  }

  const topics = [];
  const topicsDir = path.join(standardsRoot, 'topics');
  if (fs.existsSync(topicsDir)) {
    const files = fs
      .readdirSync(topicsDir)
      .filter((f) => f.endsWith('.md'))
      .sort();
    for (const f of files) {
      topics.push({
        ...parseStandardFile(path.join(topicsDir, f)),
        relFile: `topics/${f}`,
        slug: f.slice(0, -3),
      });
    }
  }

  const allKnownIds = new Set();
  for (const pack of [universal, ...stacks, ...topics]) {
    for (const rule of pack.rules) {
      allKnownIds.add(rule.id);
    }
  }

  return { universal, stacks, topics, allKnownIds };
}

export function findRepoRoot(startDir = process.cwd()) {
  let cur = path.resolve(startDir);
  while (true) {
    if (fs.existsSync(path.join(cur, '.git'))) {
      return cur;
    }
    const parent = path.dirname(cur);
    if (parent === cur) {
      return path.resolve(startDir);
    }
    cur = parent;
  }
}

function filenameGlobToRegex(pattern) {
  const escaped = pattern.replace(/[.+^${}()|[\]\\]/g, '\\$&');
  const regexStr = '^' + escaped.replace(/\*/g, '.*').replace(/\?/g, '.') + '$';
  return new RegExp(regexStr);
}

function matchesFilenamePattern(entries, pattern) {
  if (!pattern.includes('*') && !pattern.includes('?')) {
    return entries.includes(pattern);
  }
  const re = filenameGlobToRegex(pattern);
  return entries.some((name) => re.test(name));
}

function matchesDetect(entries, detectAlternatives) {
  if (!Array.isArray(detectAlternatives) || detectAlternatives.length === 0) {
    return false;
  }
  return detectAlternatives.some(
    (alt) => Array.isArray(alt) && alt.length > 0 && alt.every((pat) => matchesFilenamePattern(entries, pat)),
  );
}

export function matchScopeGlob(pattern, targetRelPath, { isDirectory = true } = {}) {
  const normPattern = pattern.trim().replace(/^`+|`+$/g, '').replace(/^\.\//, '');
  const slashTarget = targetRelPath.replace(/\\/g, '/');
  const normTarget = slashTarget.replace(/^\.\//, '').replace(/\/+$/, '');

  if (normPattern === '*' || normPattern === '**' || normPattern === '.') {
    return true;
  }
  if (!normPattern.endsWith('/')) {
    return globToRegExp(normPattern).test(normTarget);
  }
  // Gitignore semantics: a trailing `/` names a directory. It matches every
  // path below it and the directory itself (`src` or `src/`), but never a
  // sibling such as `srcx`, a regular file named `src`, or the repository root.
  if (globToRegExp(`${normPattern}**`).test(normTarget)) {
    return true;
  }
  const targetIsDirectory = isDirectory || slashTarget.endsWith('/');
  const isRoot = normTarget === '' || normTarget === '.';
  return targetIsDirectory && !isRoot && globToRegExp(normPattern.replace(/\/+$/, '')).test(normTarget);
}

// Convert a gitignore-style glob to an anchored RegExp:
// ** crosses path boundaries; * matches within a single path segment.
function globToRegExp(glob) {
  let regexStr = '^';
  let i = 0;
  while (i < glob.length) {
    const ch = glob[i];
    if (ch === '*') {
      if (glob[i + 1] === '*') {
        if (glob[i + 2] === '/') {
          regexStr += '(?:.+/)?';
          i += 3;
        } else {
          regexStr += '.*';
          i += 2;
        }
      } else {
        regexStr += '[^/]*';
        i += 1;
      }
    } else if (ch === '?') {
      regexStr += '[^/]';
      i += 1;
    } else if (/[.+^${}()|[\]\\]/.test(ch)) {
      regexStr += '\\' + ch;
      i += 1;
    } else {
      regexStr += ch;
      i += 1;
    }
  }
  return new RegExp(`${regexStr}$`);
}

function stripCell(cell) {
  return cell.trim().replace(/^`+|`+$/g, '').trim();
}

function parseExceptionsTable(archPath) {
  let content;
  try {
    if (!fs.statSync(archPath).isFile()) {
      return { rows: [], warnings: [`Could not check coding standard exceptions: ${archPath} is not a file.`] };
    }
    content = fs.readFileSync(archPath, 'utf8');
  } catch (error) {
    return {
      rows: [],
      warnings: [`Could not check coding standard exceptions at "${archPath}" (${error.code}).`],
    };
  }

  const lines = content.split(/\r?\n/);

  let sectionStart = -1;
  for (let i = 0; i < lines.length; i++) {
    if (/^##\s+Coding Standard Exceptions\s*$/.test(lines[i].trim())) {
      sectionStart = i + 1;
      break;
    }
  }
  if (sectionStart === -1) {
    return { rows: [], warnings: [] };
  }

  const rows = [];
  const warnings = [];
  let sawHeader = false;
  let sawSeparator = false;

  for (let i = sectionStart; i < lines.length; i++) {
    const line = lines[i].trim();
    if (/^##\s+/.test(line)) break;
    if (!line.startsWith('|')) continue;

    // Split on | removing leading and trailing pipes.
    const rawCells = line
      .replace(/^\|/, '')
      .replace(/\|$/, '')
      .split('|')
      .map((c) => c.trim());

    if (!sawHeader) {
      if (
        rawCells.length >= 3 &&
        rawCells[0].toLowerCase() === 'rule id' &&
        rawCells[1].toLowerCase() === 'scope' &&
        rawCells[2].toLowerCase() === 'reason'
      ) {
        sawHeader = true;
        continue;
      }
    }

    if (sawHeader && !sawSeparator && rawCells.every((c) => /^:?-{2,}:?$/.test(c))) {
      sawSeparator = true;
      continue;
    }

    const lineNo = i + 1;
    if (rawCells.length < 3) {
      warnings.push(`Malformed row in Coding Standard Exceptions (line ${lineNo}): expected 3 columns (Rule ID | Scope | Reason).`);
      continue;
    }

    const ruleId = stripCell(rawCells[0]);
    const scope = stripCell(rawCells[1]);
    const reason = rawCells[2].trim();

    // Ignore template placeholder rows if someone left an example untouched.
    if (!ruleId || !scope || !reason) {
      warnings.push(
        `Malformed row in Coding Standard Exceptions (line ${lineNo}): missing Rule ID, Scope, or Reason.`,
      );
      continue;
    }

    rows.push({ ruleId, scope, reason, lineNo });
  }

  return { rows, warnings };
}

function isInside(child, parent) {
  const rel = path.relative(parent, child);
  return rel === '' || (!rel.startsWith('..') && !path.isAbsolute(rel));
}

function findReferencesDir({ invokedScriptPath } = {}) {
  const candidates = [];
  if (invokedScriptPath) {
    candidates.push(path.resolve(path.dirname(invokedScriptPath), 'references'));
  }
  try {
    const realDir = path.dirname(fs.realpathSync(__filename));
    candidates.push(path.resolve(realDir, 'references'));
  } catch {
    candidates.push(path.resolve(__dirname, 'references'));
  }

  const seen = new Set();
  for (const dir of candidates) {
    if (seen.has(dir)) continue;
    seen.add(dir);
    if (fs.existsSync(path.join(dir, 'README.md'))) {
      return dir;
    }
  }
  return null;
}

function resolveRulePage(referencesDir, ruleId) {
  if (!referencesDir) return null;
  const pagePath = path.join(referencesDir, `${ruleId}.md`);
  return fs.existsSync(pagePath) ? pagePath : null;
}

function buildImplementationChecks(activeIds, referencesDir, hasSharedOutboundTarget) {
  const activeSet = new Set(activeIds);
  const criticalChecks = [];

  if (activeSet.has('DATA-03')) {
    criticalChecks.push({
      id: 'DATA-03',
      page: resolveRulePage(referencesDir, 'DATA-03'),
      check:
        'For any list, search, or history surface, trace source reads through reused helpers, enforce a default and maximum cap on reads and responses, and verify with more records than fit in one page (comparing observed source reads against the limit).',
    });
  }

  if (activeSet.has('ERR-03')) {
    const entry = {
      id: 'ERR-03',
      page: resolveRulePage(referencesDir, 'ERR-03'),
      check:
        'For any outbound call, trace reused helpers to the real transport; if it does not guarantee finishing at a deadline, enforce a bounded timeout, release owned timers on every exit, preserve the project retry and failure contract, and verify with a transport that never settles plus transient versus permanent failure checks.',
    };
    if (activeSet.has('NODE-06') && hasSharedOutboundTarget) {
      entry.also_read = [{ id: 'NODE-06', page: resolveRulePage(referencesDir, 'NODE-06') }];
    }
    criticalChecks.push(entry);
  }

  return {
    next_step:
      'Resolve only lists active IDs; it does not load rule text or verify code. Before editing, open references_index, read the local page for every critical rule, trace reused helpers to their leaf operation, and verify each critical outcome directly rather than relying on an unrelated passing test suite.',
    critical_checks: criticalChecks,
  };
}

export function resolveStandards({
  root,
  targets = [],
  topics = [],
  standardsRoot,
  invokedScriptPath,
  userHome = getUserHome(),
  forImplementation = false,
} = {}) {
  const repoRoot = root === undefined ? findRepoRoot(process.cwd()) : path.resolve(root);
  if (root !== undefined) {
    let isDirectory;
    try {
      isDirectory = root !== '' && fs.statSync(repoRoot, { throwIfNoEntry: false })?.isDirectory();
    } catch (error) {
      throw new Error(`Could not inspect repository root "${repoRoot}" (${error.code}).`, { cause: error });
    }
    if (!isDirectory) {
      throw new Error(`Invalid repository root "${root || '(empty)'}": expected an existing directory.`);
    }
  }
  const resolvedStandardsRoot = findStandardsRoot({
    standardsRoot,
    invokedScriptPath,
    userHome,
  });
  const catalog = loadStandardsCatalog(resolvedStandardsRoot);

  const warnings = [];
  const dirCache = new Map();
  const readDirEntries = (dir) => {
    if (dirCache.has(dir)) return dirCache.get(dir);
    let entries = [];
    try {
      entries = fs.readdirSync(dir);
    } catch {
      entries = [];
    }
    dirCache.set(dir, entries);
    return entries;
  };

  const rawTargets = targets.length > 0 ? targets : ['.'];
  const normalizedTargets = [];
  const directoryTargets = new Set();
  const stackScopes = new Map(); // packId -> Set<scope>
  const stackTargets = new Map(); // Scope prefixes alone cannot distinguish nested components.

  for (const t of rawTargets) {
    const absTarget = path.isAbsolute(t) ? path.resolve(t) : path.resolve(repoRoot, t);
    const relTarget = path.relative(repoRoot, absTarget).split(path.sep).join('/') || '.';
    normalizedTargets.push(relTarget);
    const targetIsDirectory = fs.existsSync(absTarget) && fs.statSync(absTarget).isDirectory();
    if (targetIsDirectory || /[\\/]$/.test(t)) {
      directoryTargets.add(relTarget);
    }

    let startDir;
    if (targetIsDirectory) {
      startDir = absTarget;
    } else {
      startDir = path.dirname(absTarget);
    }

    if (!isInside(startDir, repoRoot)) {
      startDir = repoRoot;
    }

    // Walk upward from startDir to repoRoot (inclusive), stopping at nearest matching ancestor.
    let cur = startDir;
    while (true) {
      const entries = readDirEntries(cur);
      const matchedHere = catalog.stacks.filter((pack) =>
        matchesDetect(entries, pack.frontmatter?.detect),
      );

      if (matchedHere.length > 0) {
        const relDir = path.relative(repoRoot, cur).split(path.sep).join('/');
        const scopeLabel = relDir === '' ? '.' : `${relDir}/`;
        for (const pack of matchedHere) {
          const packId = pack.frontmatter.id;
          if (!stackScopes.has(packId)) stackScopes.set(packId, new Set());
          stackScopes.get(packId).add(scopeLabel);
          if (!stackTargets.has(packId)) stackTargets.set(packId, new Set());
          stackTargets.get(packId).add(relTarget);
        }
        break;
      }

      if (cur === repoRoot) break;
      const parent = path.dirname(cur);
      if (parent === cur || !isInside(parent, repoRoot)) break;
      cur = parent;
    }
  }

  const loadedPacks = [
    {
      pack: catalog.universal,
      scopes: ['.'],
    },
  ];

  for (const stack of catalog.stacks) {
    const scopes = stackScopes.get(stack.frontmatter.id);
    if (scopes && scopes.size > 0) {
      loadedPacks.push({
        pack: stack,
        scopes: [...scopes].sort(),
      });
    }
  }

  const loadedTopicIds = new Set();
  for (const requested of topics) {
    const slug = requested.trim().toLowerCase();
    if (!slug) continue;
    const found = catalog.topics.find(
      (t) =>
        t.slug.toLowerCase() === slug ||
        (Array.isArray(t.frontmatter?.applies_to) &&
          t.frontmatter.applies_to.some((tok) => String(tok).toLowerCase() === slug)),
    );
    if (!found) {
      warnings.push(`Requested topic pack "${requested}" was not found under standards/topics/.`);
      continue;
    }
    if (!loadedTopicIds.has(found.frontmatter.id)) {
      loadedTopicIds.add(found.frontmatter.id);
      loadedPacks.push({
        pack: found,
        scopes: ['.'],
      });
    }
  }

  const targetsByRule = new Map();
  const deprecatedIds = [];
  const candidateActiveIds = [];

  for (const { pack } of loadedPacks) {
    for (const rule of pack.rules) {
      targetsByRule.set(rule.id, stackTargets.get(pack.frontmatter.id) ?? normalizedTargets);
      if (rule.deprecated) {
        deprecatedIds.push(rule.id);
      } else {
        candidateActiveIds.push(rule.id);
      }
    }
  }

  // Normative exceptions from repo-root docs/architecture.md
  const archPath = path.join(repoRoot, 'docs', 'architecture.md');
  const parsedExceptions = parseExceptionsTable(archPath);
  warnings.push(...parsedExceptions.warnings);

  const seenExceptionKeys = new Set();
  const matchedExceptions = [];
  const exceptedPathsByRule = new Map(); // ruleId -> Set<relTarget>

  for (const row of parsedExceptions.rows) {
    if (!catalog.allKnownIds.has(row.ruleId)) {
      warnings.push(
        `Unknown rule ID "${row.ruleId}" in Coding Standard Exceptions (line ${row.lineNo}).`,
      );
      continue;
    }

    const dedupeKey = `${row.ruleId}::${row.scope}`;
    if (seenExceptionKeys.has(dedupeKey)) {
      warnings.push(
        `Duplicate exception row for "${row.ruleId}" with scope "${row.scope}" (line ${row.lineNo}).`,
      );
      continue;
    }
    seenExceptionKeys.add(dedupeKey);

    // Valid shipped ID for an inactive stack/topic pack: ignore silently with zero warnings.
    const applicable = targetsByRule.get(row.ruleId);
    if (!applicable) {
      continue;
    }

    const matchedPaths = [...applicable].filter((t) =>
      matchScopeGlob(row.scope, t, { isDirectory: directoryTargets.has(t) }),
    );
    if (matchedPaths.length > 0) {
      matchedExceptions.push({
        id: row.ruleId,
        scope: row.scope,
        reason: row.reason,
        matched_paths: matchedPaths,
      });
      if (!exceptedPathsByRule.has(row.ruleId)) {
        exceptedPathsByRule.set(row.ruleId, new Set());
      }
      for (const mp of matchedPaths) {
        exceptedPathsByRule.get(row.ruleId).add(mp);
      }
    }
  }

  // An unmatched sibling cannot reactivate a rule excepted on all applicable paths.
  const activeIds = candidateActiveIds.filter((id) => {
    const covered = exceptedPathsByRule.get(id);
    if (!covered) return true;
    return [...targetsByRule.get(id)].some((t) => !covered.has(t));
  });

  const result = {
    packs: loadedPacks.map(({ pack, scopes }) => ({
      id: pack.frontmatter.id,
      file: pack.relFile,
      scopes,
    })),
    active_ids: activeIds,
    deprecated_ids: deprecatedIds,
    exceptions: matchedExceptions,
    warnings,
    standards_root: resolvedStandardsRoot,
  };

  if (forImplementation) {
    const referencesDir = findReferencesDir({ invokedScriptPath });
    const outboundTargets = new Set(targetsByRule.get('ERR-03'));
    const outboundExceptions = exceptedPathsByRule.get('ERR-03');
    const cancellationExceptions = exceptedPathsByRule.get('NODE-06');
    const hasSharedOutboundTarget = [...(targetsByRule.get('NODE-06') ?? [])].some(
      (target) =>
        outboundTargets.has(target) &&
        !outboundExceptions?.has(target) &&
        !cancellationExceptions?.has(target),
    );
    result.references_index = referencesDir ? path.join(referencesDir, 'README.md') : null;
    result.implementation_checks = buildImplementationChecks(activeIds, referencesDir, hasSharedOutboundTarget);
  }

  return result;
}

function parseCliArgs(argv) {
  const args = argv.slice(2);
  let root = null;
  let standardsRoot = null;
  let forImplementation = false;
  const topics = [];
  const targets = [];

  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    if (arg === '--root') {
      root = args[++i];
      if (!root) throw new Error('--root requires a directory path');
    } else if (arg.startsWith('--root=')) {
      root = arg.slice('--root='.length);
    } else if (arg === '--standards') {
      standardsRoot = args[++i];
      if (!standardsRoot) throw new Error('--standards requires a directory path');
    } else if (arg.startsWith('--standards=')) {
      standardsRoot = arg.slice('--standards='.length);
    } else if (arg === '--for-implementation') {
      forImplementation = true;
    } else if (arg === '--topic' || arg === '--topics') {
      const val = args[++i];
      if (!val) throw new Error(`${arg} requires a topic slug`);
      topics.push(...val.split(',').map((s) => s.trim()).filter(Boolean));
    } else if (arg.startsWith('--topic=')) {
      topics.push(
        ...arg
          .slice('--topic='.length)
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
      );
    } else if (arg === '-h' || arg === '--help') {
      return { help: true };
    } else if (arg.startsWith('-')) {
      throw new Error(`Unknown option: ${arg}`);
    } else {
      targets.push(arg);
    }
  }

  return { help: false, root, standardsRoot, forImplementation, topics, targets };
}

function isMainModule() {
  if (!process.argv[1]) return false;
  try {
    return fs.realpathSync(process.argv[1]) === fs.realpathSync(__filename);
  } catch {
    return path.resolve(process.argv[1]) === path.resolve(__filename);
  }
}

if (isMainModule()) {
  try {
    const parsed = parseCliArgs(process.argv);
    if (parsed.help) {
      console.log(
        'Usage: node resolve.mjs [--root <dir>] [--for-implementation] [--topic <slug>[,<slug>...]] [--standards <dir>] [path...]',
      );
      process.exit(0);
    }
    const result = resolveStandards({
      root: parsed.root ?? undefined,
      standardsRoot: parsed.standardsRoot || undefined,
      forImplementation: parsed.forImplementation,
      topics: parsed.topics,
      targets: parsed.targets,
      invokedScriptPath: process.argv[1],
    });
    console.log(JSON.stringify(result, null, 2));
    process.exit(0);
  } catch (err) {
    console.error(`Error: ${err.message}`);
    process.exit(1);
  }
}
