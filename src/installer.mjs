import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadCatalog, pinsVersion, removeGlobalBlock, shippedPins } from './pins.mjs';
import { legacySkillBackups, planSkillBackup, withSkillBackups } from './skill-backups.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export const PACKAGE_ROOT = path.resolve(__dirname, '..');
export const META_FILENAME = '.faber-spec-meta.json';

export function getPackageVersion() {
  const pkgPath = path.join(PACKAGE_ROOT, 'package.json');
  const pkg = JSON.parse(fs.readFileSync(pkgPath, 'utf8'));
  return pkg.version;
}

export function getUserHome() {
  return process.env.FABER_USER_HOME || os.homedir();
}

export function getCanonicalRoot(userHome = getUserHome()) {
  return path.join(userHome, '.faber', 'spec');
}

// Per-skill tools (Codex, Cursor) link into this tree, not into the store: some tools name a
// linked skill after a .claude-plugin manifest found above its real path (feature 02 FR-02).
export function getSkillsTreeRoot(userHome = getUserHome()) {
  return path.join(userHome, '.faber', 'spec-skills');
}

function treeRootFor(canonicalRoot) {
  return path.join(path.dirname(canonicalRoot), 'spec-skills');
}

export function getSkillNames(sourceRoot = PACKAGE_ROOT) {
  const skillsDir = path.join(sourceRoot, 'skills');
  if (!fs.existsSync(skillsDir)) return [];
  return fs
    .readdirSync(skillsDir, { withFileTypes: true })
    .filter((entry) => entry.isDirectory() && entry.name.startsWith('faber-'))
    .map((entry) => entry.name)
    .sort();
}

export function getEngineDefs(userHome = getUserHome()) {
  return [
    {
      id: 'antigravity',
      label: 'Antigravity',
      detectPath: path.join(userHome, '.gemini'),
      detectHint: '~/.gemini',
      mode: 'plugin',
      targetPath: path.join(userHome, '.gemini', 'config', 'plugins', 'faber-spec'),
      targetHint: '~/.gemini/config/plugins/faber-spec',
    },
    {
      id: 'claude-code',
      label: 'Claude Code / Desktop',
      detectPath: path.join(userHome, '.claude'),
      detectHint: '~/.claude',
      mode: 'plugin',
      targetPath: path.join(userHome, '.claude', 'skills', 'faber-spec'),
      targetHint: '~/.claude/skills/faber-spec',
    },
    {
      id: 'codex',
      label: 'OpenAI Codex',
      detectPath: path.join(userHome, '.codex'),
      detectHint: '~/.codex',
      mode: 'skills',
      targetPath: path.join(userHome, '.codex', 'skills'),
      targetHint: '~/.codex/skills/faber-*',
    },
    {
      id: 'cursor',
      label: 'Cursor',
      detectPath: path.join(userHome, '.cursor'),
      detectHint: '~/.cursor',
      mode: 'skills',
      targetPath: path.join(userHome, '.cursor', 'skills'),
      targetHint: '~/.cursor/skills/faber-*',
    },
  ];
}

export function detectEngines(userHome = getUserHome()) {
  return getEngineDefs(userHome).map((engine) => ({
    ...engine,
    detected: fs.existsSync(engine.detectPath),
  }));
}

function shouldCopyEntry(srcPath) {
  const base = path.basename(srcPath);
  if (base === '__pycache__' || base === '.DS_Store' || base.endsWith('.pyc')) {
    return false;
  }
  return true;
}

function copyTree(src, dst) {
  if (!shouldCopyEntry(src)) return;
  const stat = fs.statSync(src);
  if (stat.isDirectory()) {
    fs.mkdirSync(dst, { recursive: true });
    for (const entry of fs.readdirSync(src)) {
      copyTree(path.join(src, entry), path.join(dst, entry));
    }
  } else {
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    fs.copyFileSync(src, dst);
    fs.chmodSync(dst, stat.mode);
  }
}

const STORE_ITEMS = ['plugin.json', '.claude-plugin', 'rules', 'standards', 'templates', 'skills', 'LICENSE', 'README.md'];
// Store folders the per-skill tree reaches through links, so relative paths such as
// ../../templates and local standards packs resolve as they do in the store.
const TREE_SHARED = ['rules', 'templates', 'standards'];
const LINK_DENIED = ['EPERM', 'EACCES', 'EXDEV'];
const SKILL_ENTRY_RE = /^faber-[a-z0-9-]+$/;

// ---------------------------------------------------------------------------
// Ownership: only positive evidence counts (feature 02 FR-03). A faber-* name or a
// SKILL.md file never proves that FaberSEP Spec created a path.
// ---------------------------------------------------------------------------

function lexists(p) {
  try {
    fs.lstatSync(p);
    return true;
  } catch {
    return false;
  }
}

function isSymlink(p) {
  try {
    return fs.lstatSync(p).isSymbolicLink();
  } catch {
    return false;
  }
}

function isRealDir(p) {
  try {
    return fs.lstatSync(p).isDirectory();
  } catch {
    return false;
  }
}

function realOrNull(p) {
  try {
    return fs.realpathSync(p);
  } catch {
    return null;
  }
}

function readJsonObject(p) {
  try {
    const v = JSON.parse(fs.readFileSync(p, 'utf8'));
    return v && typeof v === 'object' && !Array.isArray(v) ? v : null;
  } catch {
    return null;
  }
}

function isInside(child, parent) {
  const rel = path.relative(parent, child);
  return rel === '' || (!rel.startsWith('..') && !path.isAbsolute(rel));
}

function literalTarget(p) {
  return path.resolve(path.dirname(p), fs.readlinkSync(p));
}

function linkTargetOf(p) {
  return isSymlink(p) ? literalTarget(p) : null;
}

function hasSpecMeta(dir) {
  return readJsonObject(path.join(dir, META_FILENAME))?.name === '@fabersep/spec';
}

// A FaberSEP Spec checkout or unpacked package (what --link points at).
export function isVerifiedCheckout(root) {
  return (
    readJsonObject(path.join(root, 'package.json'))?.name === '@fabersep/spec' &&
    readJsonObject(path.join(root, 'plugin.json'))?.name === 'faber-spec'
  );
}

// The templates entry a --link install puts in the store: a link to a checkout's
// templates/, or (where links are not allowed) a copy carrying the install marker.
function isManagedTemplatesEntry(p) {
  if (isSymlink(p)) {
    const real = realOrNull(p);
    return Boolean(real && path.basename(real) === 'templates' && isVerifiedCheckout(path.dirname(real)));
  }
  return isRealDir(p) && hasSpecMeta(p);
}

// 'absent' | 'empty' | 'staged' (a store init wrote) | 'link-only' (only a --link
// templates entry) | 'unowned' (anything else: never replaced or removed as ours).
export function storeOwnership(canonicalRoot) {
  if (!lexists(canonicalRoot)) return 'absent';
  if (!isRealDir(canonicalRoot)) return 'unowned';
  if (hasSpecMeta(canonicalRoot)) return 'staged';
  const entries = fs.readdirSync(canonicalRoot).filter((e) => e !== '.DS_Store');
  if (entries.length === 0) return 'empty';
  if (entries.length === 1 && entries[0] === 'templates' && isManagedTemplatesEntry(path.join(canonicalRoot, 'templates'))) {
    return 'link-only';
  }
  return 'unowned';
}

// 'absent' | 'empty' | 'staged' (a tree init wrote) | 'unowned'.
export function treeOwnership(treeRoot) {
  if (!lexists(treeRoot)) return 'absent';
  if (!isRealDir(treeRoot)) return 'unowned';
  if (hasSpecMeta(treeRoot)) return 'staged';
  return fs.readdirSync(treeRoot).filter((e) => e !== '.DS_Store').length === 0 ? 'empty' : 'unowned';
}

function isOwnedRoot(real, canonicalRoot) {
  if (!real) return false;
  if (storeOwnership(canonicalRoot) === 'staged' && real === realOrNull(canonicalRoot)) return true;
  return isVerifiedCheckout(real);
}

function isOwnedTreeRoot(real, treeRoot) {
  return Boolean(real) && treeOwnership(treeRoot) === 'staged' && real === realOrNull(treeRoot);
}

// kind: 'plugin' (the whole package) or 'skill' (one skills/<name> folder).
function isManagedTarget(p, { canonicalRoot, kind }) {
  if (isSymlink(p)) {
    const real = realOrNull(p);
    if (real) {
      if (kind === 'plugin') return isOwnedRoot(real, canonicalRoot);
      const root = path.dirname(path.dirname(real));
      return (
        path.basename(real) === path.basename(p) &&
        path.basename(path.dirname(real)) === 'skills' &&
        (isOwnedRoot(root, canonicalRoot) || isOwnedTreeRoot(root, treeRootFor(canonicalRoot)))
      );
    }
    // A dangling link is ours only when it names a retired skill in our own store, tree or checkout.
    if (kind !== 'skill') return false;
    const literal = literalTarget(p);
    if (path.basename(literal) !== path.basename(p) || path.basename(path.dirname(literal)) !== 'skills') return false;
    const root = path.dirname(path.dirname(literal));
    if (root === canonicalRoot) return storeOwnership(canonicalRoot) === 'staged';
    if (root === treeRootFor(canonicalRoot)) return treeOwnership(root) === 'staged';
    return isVerifiedCheckout(root);
  }
  if (!isRealDir(p)) return false;
  if (hasSpecMeta(p)) return true;
  if (kind === 'plugin') {
    return (
      readJsonObject(path.join(p, 'plugin.json'))?.name === 'faber-spec' &&
      (isRealDir(path.join(p, 'skills')) || isRealDir(path.join(p, 'rules')))
    );
  }
  return false;
}

function targetsOf(def, skillNames) {
  return def.mode === 'plugin' ? [def.targetPath] : skillNames.map((s) => path.join(def.targetPath, s));
}

// Every faber-* entry a tool folder holds now, shipped or not (backups never match).
// The folder itself may be a link (for example into a dotfiles checkout).
function skillEntriesIn(dir) {
  if (!fs.statSync(dir, { throwIfNoEntry: false })?.isDirectory()) return [];
  return fs.readdirSync(dir).filter((name) => SKILL_ENTRY_RE.test(name)).map((name) => path.join(dir, name));
}

// User links that go through the store to content outside it: replacing or removing the
// store would break or repoint them, so init and uninstall refuse (feature 02 FR-02).
function escapingLinks(userHome, canonicalRoot) {
  const storeReal = realOrNull(canonicalRoot);
  if (!storeReal) return [];
  // A store that is itself a link: any tool link through it would be repointed when the
  // store link is moved aside, even though it resolves inside the store's target.
  const storeIsLink = isSymlink(canonicalRoot);
  const out = [];
  for (const def of getEngineDefs(userHome)) {
    const candidates =
      def.mode === 'plugin'
        ? [def.targetPath]
        : fs.existsSync(def.targetPath)
          ? fs.readdirSync(def.targetPath).filter((n) => n.startsWith('faber-')).map((n) => path.join(def.targetPath, n))
          : [];
    for (const p of candidates) {
      if (!isSymlink(p)) continue;
      const literal = literalTarget(p);
      if (!isInside(literal, canonicalRoot) && !isInside(literal, storeReal)) continue;
      const real = realOrNull(p);
      if (!real) continue;
      if (!isInside(real, storeReal) || (storeIsLink && isInside(literal, canonicalRoot))) out.push(p);
    }
  }
  return out;
}

// A .claude-plugin/plugin.json in any folder above the tree (resolved through links), which
// would make Codex prefix the skill names again. The installer never creates one there.
export function manifestAbove(treeRoot) {
  let dir = path.dirname(treeRoot);
  while (!lexists(dir) && path.dirname(dir) !== dir) dir = path.dirname(dir);
  for (let cur = realOrNull(dir); cur; cur = path.dirname(cur) === cur ? null : path.dirname(cur)) {
    const manifest = path.join(cur, '.claude-plugin', 'plugin.json');
    if (fs.statSync(manifest, { throwIfNoEntry: false })?.isFile()) return manifest;
  }
  return null;
}

// Plans the per-skill tree step without touching disk, like planStore.
function planTree(userHome, treeRoot) {
  const ownership = treeOwnership(treeRoot);
  if (ownership !== 'absent' && ownership !== 'empty') {
    const links = escapingLinks(userHome, treeRoot);
    if (links.length > 0) throw escapingError(links, treeRoot, 'replacing the per-skill tree');
  }
  return { ownership, backup: ownership === 'unowned' ? uniqueBackupPath(treeRoot) : null };
}

function escapingError(links, canonicalRoot, action) {
  return new Error(
    `${links.join(', ')} points through ${canonicalRoot} to files outside it, so ${action} would break that link. ` +
      `Nothing was changed. Move or remove that link (or the link inside ${canonicalRoot}) and run the command again.`,
  );
}

// A backup name that does not exist yet: <base>.bak.<time>, then -1, -2, ...
export function uniqueBackupPath(base, now = Date.now()) {
  let candidate = `${base}.bak.${now}`;
  for (let i = 1; lexists(candidate); i++) candidate = `${base}.bak.${now}-${i}`;
  return candidate;
}

export function validateEngineIds(ids, userHome = getUserHome()) {
  const known = getEngineDefs(userHome).map((e) => e.id);
  for (const id of ids || []) {
    if (!known.includes(id)) throw new Error(`Unknown engine "${id}". Supported: ${known.join(', ')}`);
  }
}

// ---------------------------------------------------------------------------
// Install
// ---------------------------------------------------------------------------

function simulated(step, failAt) {
  if (failAt === step) throw new Error(`simulated ${step} failure`);
}

function writeMeta(dir, extra = {}) {
  fs.writeFileSync(
    path.join(dir, META_FILENAME),
    JSON.stringify({ name: '@fabersep/spec', version: getPackageVersion(), ...extra }, null, 2) + '\n',
    'utf8',
  );
}

// Plans the store step without touching disk: { ownership, backup } or throws a refusal.
function planStore(userHome, canonicalRoot) {
  const ownership = storeOwnership(canonicalRoot);
  if (ownership !== 'absent' && ownership !== 'empty') {
    const links = escapingLinks(userHome, canonicalRoot);
    if (links.length > 0) throw escapingError(links, canonicalRoot, 'replacing the store');
  }
  return { ownership, backup: ownership === 'unowned' ? uniqueBackupPath(canonicalRoot) : null };
}

// Keep local pack files across the store swap. Never follow links from the old store
// or let a previous managed file replace a shipped definition.
function preserveLocalPacks(previous, staging) {
  const standards = path.join(previous, 'standards');
  if (!isRealDir(standards)) return;
  for (const tier of ['stacks', 'topics']) {
    const dir = path.join(standards, tier);
    if (!isRealDir(dir)) continue;
    const entries = fs.readdirSync(dir, { withFileTypes: true });
    const retired = 'node-typescript.md';
    const splitting = tier === 'stacks' && entries.some((entry) => entry.name === retired);
    const target = path.join(staging, 'standards', tier);
    for (const entry of entries) {
      if (!entry.isFile() || (splitting && entry.name === retired)) continue;
      let destination = path.join(target, entry.name);
      if (lexists(destination)) {
        if (!splitting) continue;
        // Before the split, even a file named javascript.md was a local addition.
        // Keep its bytes outside pack discovery rather than overwriting either file.
        destination = uniqueBackupPath(destination);
      }
      fs.mkdirSync(target, { recursive: true });
      fs.copyFileSync(path.join(dir, entry.name), destination, fs.constants.COPYFILE_EXCL);
    }
  }
}

// Stages the new store next to the old one, then swaps it in. The previous store stays in
// place if staging or moving it aside fails, and is put back if publishing fails.
export function stageCanonicalInstall({
  userHome = getUserHome(),
  sourceRoot = PACKAGE_ROOT,
  dryRun = false,
  plan = null,
  deferCleanup = false,
  _failAt = null,
} = {}) {
  const canonicalRoot = getCanonicalRoot(userHome);
  const version = getPackageVersion();
  const storePlan = plan || planStore(userHome, canonicalRoot);
  if (dryRun) {
    return { canonicalRoot, version, staged: false, backedUpTo: storePlan.backup };
  }

  fs.mkdirSync(path.dirname(canonicalRoot), { recursive: true });
  const staging = `${canonicalRoot}.staging-${process.pid}-${Date.now()}`;
  let skills;
  try {
    simulated('stage', _failAt);
    fs.mkdirSync(staging);
    for (const rel of STORE_ITEMS) {
      const src = path.join(sourceRoot, rel);
      if (fs.existsSync(src)) copyTree(src, path.join(staging, rel));
    }
    if (storePlan.ownership === 'staged') preserveLocalPacks(canonicalRoot, staging);
    skills = getSkillNames(staging);
    const templatesDir = path.join(staging, 'templates');
    writeMeta(staging, {
      version,
      // The pins this store offered, for the one-time default-on upgrade (06 FR-11).
      pinsVersion: pinsVersion(shippedPins(loadCatalog(sourceRoot)), version),
      installedAt: new Date().toISOString(),
      skills,
      templates: fs.existsSync(templatesDir) ? fs.readdirSync(templatesDir).sort() : [],
    });
  } catch (err) {
    fs.rmSync(staging, { recursive: true, force: true });
    throw err;
  }

  let movedTo = null;
  if (lexists(canonicalRoot)) {
    movedTo = storePlan.backup || uniqueBackupPath(`${canonicalRoot}.previous`);
    try {
      simulated('backup', _failAt);
      fs.renameSync(canonicalRoot, movedTo);
    } catch (err) {
      fs.rmSync(staging, { recursive: true, force: true });
      throw new Error(`Could not move ${canonicalRoot} aside (${err.message}); it was left unchanged.`);
    }
  }
  try {
    simulated('publish', _failAt);
    fs.renameSync(staging, canonicalRoot);
  } catch (err) {
    fs.rmSync(staging, { recursive: true, force: true });
    if (movedTo) fs.renameSync(movedTo, canonicalRoot);
    throw new Error(`Could not publish the new store at ${canonicalRoot} (${err.message}); the previous one was restored.`);
  }
  const result = { canonicalRoot, version, staged: true, skills, backedUpTo: storePlan.backup, movedTo };
  if (!deferCleanup) commitStore(result);
  return result;
}

// Removes a moved-aside previous copy after a successful publish. Cleanup only: a failure
// is reported as a leftover path and never rolls anything back (feature 02 FR-02).
function cleanupPrevious(previous, step, _failAt) {
  if (!previous) return null;
  try {
    simulated(step, _failAt);
    fs.rmSync(previous, { recursive: true, force: true });
    return null;
  } catch {
    return previous;
  }
}

// Drops the moved-aside previous store once nothing can fail any more.
function commitStore(store, _failAt = null) {
  return store.movedTo && !store.backedUpTo ? cleanupPrevious(store.movedTo, 'store-cleanup', _failAt) : null;
}

// Puts the store back as it was before this run (a later step failed).
function restoreStore(root, movedTo) {
  fs.rmSync(root, { recursive: true, force: true });
  if (movedTo) fs.renameSync(movedTo, root);
}

// Links a store folder into the tree, or (where links are denied) copies it with the marker.
function linkShared(src, dst, _denyLinks) {
  try {
    if (_denyLinks) throw Object.assign(new Error('simulated link denial'), { code: 'EPERM' });
    fs.symlinkSync(src, dst, process.platform === 'win32' ? 'junction' : 'dir');
    return 'symlink';
  } catch (err) {
    if (!err || !LINK_DENIED.includes(err.code)) throw err;
    copyTree(src, dst);
    writeMeta(dst);
    return 'copy';
  }
}

// Stages the per-skill tree from the published store and swaps it in (feature 02 FR-02):
// real skill copies with no plugin manifest above them, plus links to the store's shared
// folders. On any failure the previous tree is left or put back and the error is rethrown.
function stageSkillsTree({ canonicalRoot, treeRoot, plan, _failAt = null, _denyLinks = false }) {
  const staging = `${treeRoot}.staging-${process.pid}-${Date.now()}`;
  let shared = 'symlink';
  try {
    simulated('tree-stage', _failAt);
    fs.mkdirSync(path.join(staging, 'skills'), { recursive: true });
    const skills = getSkillNames(canonicalRoot);
    for (const name of skills) copyTree(path.join(canonicalRoot, 'skills', name), path.join(staging, 'skills', name));
    for (const rel of TREE_SHARED) {
      const src = path.join(canonicalRoot, rel);
      if (fs.existsSync(src) && linkShared(src, path.join(staging, rel), _denyLinks) === 'copy') shared = 'copy';
    }
    writeMeta(staging, { installedAt: new Date().toISOString(), skills, shared });
  } catch (err) {
    fs.rmSync(staging, { recursive: true, force: true });
    throw err;
  }

  let movedTo = null;
  if (lexists(treeRoot)) {
    movedTo = plan.backup || uniqueBackupPath(`${treeRoot}.previous`);
    try {
      simulated('tree-backup', _failAt);
      fs.renameSync(treeRoot, movedTo);
    } catch (err) {
      fs.rmSync(staging, { recursive: true, force: true });
      throw new Error(`Could not move ${treeRoot} aside (${err.message}); it was left unchanged.`);
    }
  }
  try {
    simulated('tree-publish', _failAt);
    fs.renameSync(staging, treeRoot);
  } catch (err) {
    fs.rmSync(staging, { recursive: true, force: true });
    if (movedTo) fs.renameSync(movedTo, treeRoot);
    throw new Error(`Could not publish the per-skill tree at ${treeRoot} (${err.message}); the previous one was restored.`);
  }
  return { shared, movedTo };
}

// Plans the --link store step (feature 02 FR-02): the checkout is never touched; an
// unowned store is moved aside whole; an unowned templates entry in an owned store is
// moved out of it, to ~/.faber/spec-templates.bak.<time>.
function planLinkStore(userHome, canonicalRoot, checkoutRoot) {
  const ownership = storeOwnership(canonicalRoot);
  if (ownership === 'unowned') {
    const links = escapingLinks(userHome, canonicalRoot);
    if (links.length > 0) throw escapingError(links, canonicalRoot, 'moving the store aside');
    return { ownership, backup: uniqueBackupPath(canonicalRoot), templatesBackup: null };
  }
  const entry = path.join(canonicalRoot, 'templates');
  if (ownership !== 'staged' || !lexists(entry) || isManagedTemplatesEntry(entry)) {
    return { ownership, backup: null, templatesBackup: null };
  }
  if (isRealDir(entry)) {
    // The templates folder of a staged store is ours when it holds only shipped files.
    // Stores from earlier releases have no templates list: compare with the checkout's.
    const listed = readJsonObject(path.join(canonicalRoot, META_FILENAME))?.templates;
    const checkoutTemplates = path.join(checkoutRoot, 'templates');
    const shipped = Array.isArray(listed)
      ? listed
      : isRealDir(checkoutTemplates)
        ? fs.readdirSync(checkoutTemplates)
        : [];
    if (fs.readdirSync(entry).every((n) => shipped.includes(n))) {
      return { ownership, backup: null, templatesBackup: null };
    }
  } else if (isSymlink(entry)) {
    const literal = literalTarget(entry);
    const real = realOrNull(entry);
    const storeReal = realOrNull(canonicalRoot);
    if (isInside(literal, canonicalRoot) || (real && storeReal && isInside(real, storeReal))) {
      throw new Error(
        `${entry} links into ${canonicalRoot}, so it cannot be moved out of the store safely. Nothing was changed. ` +
          'Move that link or its target out of the store, then run init --link again.',
      );
    }
  }
  return { ownership, backup: null, templatesBackup: uniqueBackupPath(path.join(path.dirname(canonicalRoot), 'spec-templates')) };
}

// Template pins name the staged template path (feature 06 FR-13). A --link install stages
// nothing else, so it points that one folder of the store at the checkout's templates.
function linkStoreTemplates(checkoutRoot, canonicalRoot, plan) {
  const src = path.join(checkoutRoot, 'templates');
  const dst = path.join(canonicalRoot, 'templates');
  if (!fs.existsSync(src)) return;
  if (plan.backup) fs.renameSync(canonicalRoot, plan.backup);
  try {
    if (plan.templatesBackup) {
      if (isSymlink(dst)) {
        // Keep the link usable from its new place: point the backup at the absolute target.
        fs.symlinkSync(literalTarget(dst), plan.templatesBackup, process.platform === 'win32' ? 'junction' : 'dir');
        fs.unlinkSync(dst);
      } else {
        fs.renameSync(dst, plan.templatesBackup);
      }
    } else if (lexists(dst)) {
      fs.rmSync(dst, { recursive: true, force: true });
    }
    fs.mkdirSync(canonicalRoot, { recursive: true });
    try {
      fs.symlinkSync(src, dst, process.platform === 'win32' ? 'junction' : 'dir');
    } catch (err) {
      if (!err || !['EPERM', 'EACCES', 'EXDEV'].includes(err.code)) throw err;
      copyTree(src, dst);
      writeMeta(dst);
    }
  } catch (error) {
    if (plan.backup) restoreStore(canonicalRoot, plan.backup);
    throw error;
  }
  return plan.backup;
}

function linkOrCopyDir(src, dst, plan, _failAt = null, _denyLinks = false) {
  if (plan.action === 'replace') fs.rmSync(dst, { recursive: true, force: true });
  if (plan.action === 'backup') fs.renameSync(dst, plan.backup);

  try {
    simulated('link', _failAt);
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    try {
      if (_denyLinks) throw Object.assign(new Error('simulated link denial'), { code: 'EPERM' });
      const type = process.platform === 'win32' ? 'junction' : 'dir';
      fs.symlinkSync(src, dst, type);
      return 'symlink';
    } catch (err) {
      if (err && LINK_DENIED.includes(err.code)) {
        // Claim the copy destination before writing so a concurrent entry is never
        // mistaken for our partial copy.
        fs.mkdirSync(dst);
        try {
          copyTree(src, dst);
          if (!hasSpecMeta(dst)) writeMeta(dst);
        } catch (copyError) {
          fs.rmSync(dst, { recursive: true, force: true });
          throw copyError;
        }
        return 'copy';
      }
      throw err;
    }
  } catch (err) {
    // Put a moved-aside user path back (feature 02 FR-02); a partial link or copy goes.
    if (plan.action === 'backup') {
      fs.rmSync(dst, { recursive: true, force: true });
      fs.renameSync(plan.backup, dst);
      throw new Error(`Could not link ${dst} (${err.message}); the previous one was restored.`);
    }
    throw err;
  }
}

// What happens to one target path, decided before anything is changed.
function planTarget(dst, { canonicalRoot, kind }) {
  if (!lexists(dst)) return { action: 'create', backup: null };
  if (isManagedTarget(dst, { canonicalRoot, kind })) return { action: 'replace', backup: null };
  return { action: 'backup', backup: kind === 'plugin' ? uniqueBackupPath(dst) : null };
}

// faber-* entries in a per-skill tool folder that an earlier FaberSEP Spec install
// created but the current version no longer ships. Backups (name.bak.<time>) and other
// packages' faber-* skills never match.
function staleSkills(dir, currentSkills, canonicalRoot) {
  const keep = new Set(currentSkills);
  return skillEntriesIn(dir).filter((p) => !keep.has(path.basename(p)) && isManagedTarget(p, { canonicalRoot, kind: 'skill' }));
}

export function installEngines({
  engines,
  userHome = getUserHome(),
  sourceRoot = PACKAGE_ROOT,
  linkDev = false,
  dryRun = false,
  _failAt = null,
  _denyLinks = false,
  onSkillBackup = () => {},
} = {}) {
  const allDefs = new Map(getEngineDefs(userHome).map((e) => [e.id, e]));
  const selectedIds = engines && engines.length > 0 ? engines : [];
  validateEngineIds(selectedIds, userHome);

  const canonicalRoot = getCanonicalRoot(userHome);
  const effectiveRoot = linkDev ? path.resolve(sourceRoot) : canonicalRoot;
  const skills = getSkillNames(linkDev ? effectiveRoot : sourceRoot);

  // Every decision is made on the state before this run changes anything.
  const storePlan = linkDev ? planLinkStore(userHome, canonicalRoot, effectiveRoot) : planStore(userHome, canonicalRoot);
  // The tree serves per-skill tools only: staged when one is selected or it is already ours;
  // a plugin-only run never creates it or touches someone else's folder there (FR-02).
  const treeRoot = treeRootFor(canonicalRoot);
  const wantsTree = !linkDev && selectedIds.some((id) => allDefs.get(id).mode === 'skills');
  const treePlan = !linkDev && (wantsTree || treeOwnership(treeRoot) === 'staged') ? planTree(userHome, treeRoot) : null;
  const skillsSource = linkDev ? effectiveRoot : treeRoot;
  const plans = selectedIds.map((id) => {
    const def = allDefs.get(id);
    const kind = def.mode === 'plugin' ? 'plugin' : 'skill';
    const targets = targetsOf(def, skills).map((dst) => {
      const src = def.mode === 'plugin' ? effectiveRoot : path.join(skillsSource, 'skills', path.basename(dst));
      const plan = planTarget(dst, { canonicalRoot, kind });
      // A managed link that points elsewhere (an earlier layout) is relinked, not backed up.
      const relink = plan.action === 'replace' && isSymlink(dst) && literalTarget(dst) !== src;
      return { dst, src, relink, ...plan };
    });
    const stale = def.mode === 'plugin' ? [] : staleSkills(def.targetPath, skills, canonicalRoot);
    const legacyBackups = def.mode === 'skills' ? legacySkillBackups(def.targetPath) : [];
    return { id, def, targets, stale, legacyBackups };
  });

  const toolPaths = plans.flatMap(({ targets, stale }) => targets.map(({ dst }) => dst).concat(stale));
  const replaceable = [canonicalRoot, treeRoot, ...toolPaths];
  const changing = [
    !linkDev || storePlan.backup ? canonicalRoot : path.join(canonicalRoot, 'templates'),
    ...(treePlan ? [treeRoot] : []),
    ...toolPaths,
  ];
  const movedStores = [
    { from: canonicalRoot, to: storePlan.backup },
    { from: treeRoot, to: treePlan?.backup },
  ].filter(({ to }) => to);
  const discoveryRoots = [...allDefs.values()].filter(({ mode }) => mode === 'skills').map(({ targetPath }) => targetPath);
  for (const { id, def, targets } of plans) {
    if (def.mode !== 'skills') continue;
    for (const target of targets.filter(({ action }) => action === 'backup')) {
      target.skillBackup = planSkillBackup({
        entry: target.dst,
        parent: path.join(path.dirname(canonicalRoot), 'spec-skill-backups', id),
        discoveryRoots,
        replaceable,
        changing,
        movedStores,
        uniquePath: uniqueBackupPath,
      });
      target.backup = target.skillBackup.bundle;
    }
  }

  const publishSkill = (t) => linkOrCopyDir(t.src, t.dst, { action: 'create' }, _failAt, _denyLinks);
  const failSkillBackup = () => simulated('skill-backup', _failAt);
  const reportSkillBackup = (t) => onSkillBackup({ from: t.dst, to: t.backup });
  const dependent = plans.flatMap(({ targets }) => targets.filter((t) => t.skillBackup?.dependsOnMovedStore));
  const methods = new Map();
  const leftovers = [];
  let store = null;
  let tree = null;

  function publishStores() {
    if (linkDev) {
      const movedTo = linkStoreTemplates(effectiveRoot, canonicalRoot, storePlan);
      if (movedTo) store = { movedTo, backedUpTo: movedTo };
      return;
    }
    store = stageCanonicalInstall({ userHome, sourceRoot, plan: storePlan, deferCleanup: true, _failAt });
    try {
      if (treePlan) tree = stageSkillsTree({ canonicalRoot, treeRoot, plan: treePlan, _failAt, _denyLinks });
    } catch (error) {
      restoreStore(canonicalRoot, store.movedTo);
      throw new Error(`${error.message} The store was restored too.`, { cause: error });
    }
  }

  if (!dryRun) {
    if (dependent.length) {
      // Keep the previous stores and the original link entries until every skill
      // whose links depend on a moved store has published successfully.
      withSkillBackups(dependent.map((t) => t.skillBackup), (onRollback) => {
        publishStores();
        if (store) onRollback(() => restoreStore(canonicalRoot, store.movedTo));
        if (tree) onRollback(() => restoreStore(treeRoot, tree.movedTo));
        for (const t of dependent) {
          methods.set(t.dst, publishSkill(t));
          const installed = fs.lstatSync(t.dst);
          onRollback(() => {
            const current = fs.lstatSync(t.dst, { throwIfNoEntry: false });
            if (!current) return;
            if (current.dev !== installed.dev || current.ino !== installed.ino) {
              throw new Error(`Another entry now occupies ${t.dst}.`);
            }
            fs.rmSync(t.dst, { recursive: true });
          });
        }
      }, failSkillBackup);
      for (const t of dependent) reportSkillBackup(t);
    } else {
      publishStores();
    }
    if (tree && !treePlan.backup) {
      const leftover = cleanupPrevious(tree.movedTo, 'tree-cleanup', _failAt);
      if (leftover) leftovers.push(leftover);
    }
    if (store) {
      const leftover = commitStore(store, _failAt);
      if (leftover) leftovers.push(leftover);
    }
  }

  const results = [];
  for (const { id, def, targets, stale, legacyBackups } of plans) {
    let method = 'symlink';
    for (const t of targets) {
      if (dryRun) continue;
      if (methods.has(t.dst)) {
        method = methods.get(t.dst);
      } else if (t.skillBackup) {
        method = withSkillBackups([t.skillBackup], () => publishSkill(t), failSkillBackup);
        reportSkillBackup(t);
      } else {
        method = linkOrCopyDir(t.src, t.dst, t, _failAt, _denyLinks);
      }
    }
    if (!dryRun) for (const p of stale) fs.rmSync(p, { recursive: true, force: true });
    const backups = targets.filter((t) => t.backup).map((t) => ({ from: t.dst, to: t.backup }));
    results.push({
      engine: id,
      label: def.label,
      mode: def.mode,
      targets: targets.map((t) => t.dst),
      relinked: targets.filter((t) => t.relink).map((t) => t.dst),
      method,
      backups,
      legacyBackups,
      backedUpTo: def.mode === 'plugin' ? backups[0]?.to || null : backups.length > 0 ? backups.map((b) => b.to) : null,
      staleRemoved: def.mode === 'plugin' ? undefined : stale,
    });
  }

  const storeBackups = [];
  if (storePlan.backup) storeBackups.push({ from: canonicalRoot, to: storePlan.backup });
  if (storePlan.templatesBackup) storeBackups.push({ from: path.join(canonicalRoot, 'templates'), to: storePlan.templatesBackup });
  if (treePlan?.backup) storeBackups.push({ from: treeRoot, to: treePlan.backup });

  return {
    version: getPackageVersion(),
    canonicalRoot: effectiveRoot,
    skillsTree: treePlan
      ? {
          root: treeRoot,
          action: treePlan.ownership === 'staged' ? 'refresh' : 'create',
          shared: tree?.shared ?? null,
          manifestAbove: manifestAbove(treeRoot),
        }
      : null,
    leftovers,
    skills,
    dryRun,
    storeBackups,
    results,
  };
}

// ---------------------------------------------------------------------------
// Status
// ---------------------------------------------------------------------------

export function getStatus({ userHome = getUserHome() } = {}) {
  const canonicalRoot = getCanonicalRoot(userHome);
  const treeRoot = treeRootFor(canonicalRoot);
  const ownership = storeOwnership(canonicalRoot);
  const meta = ownership === 'staged' ? readJsonObject(path.join(canonicalRoot, META_FILENAME)) : null;

  const expectedSkills = Array.isArray(meta?.skills) ? meta.skills : getSkillNames(PACKAGE_ROOT);
  const present = (p) => lexists(p);
  const owned = (p, kind) => present(p) && isManagedTarget(p, { canonicalRoot, kind });
  const linkedRoots = new Set();
  const engines = detectEngines(userHome).map((engine) => {
    if (engine.mode === 'plugin') {
      const installed = owned(engine.targetPath, 'plugin');
      const linkTarget = linkTargetOf(engine.targetPath);
      const linked = Boolean(installed && linkTarget && !isInside(linkTarget, canonicalRoot));
      if (linked) linkedRoots.add(linkTarget);
      return {
        ...engine,
        installed,
        linked,
        unmanaged: !installed && present(engine.targetPath),
        unmanagedSkills: [],
        linkTarget,
        installedSkills: installed ? expectedSkills : [],
      };
    }
    const installedSkills = [];
    const unmanagedSkills = [];
    let linked = false;
    for (const skill of expectedSkills) {
      const p = path.join(engine.targetPath, skill);
      if (owned(p, 'skill')) {
        installedSkills.push(skill);
        const t = linkTargetOf(p);
        // Links into the store or the per-skill tree are ordinary installs, not --link ones.
        if (t && !isInside(t, canonicalRoot) && !isInside(t, treeRoot)) {
          linkedRoots.add(path.dirname(path.dirname(t)));
          linked = true;
        }
      } else if (present(p)) {
        unmanagedSkills.push(skill);
      }
    }
    return {
      ...engine,
      installed: installedSkills.length > 0,
      linked,
      unmanaged: installedSkills.length === 0 && unmanagedSkills.length > 0,
      unmanagedSkills,
      legacyBackups: legacySkillBackups(engine.targetPath),
      linkTarget: null,
      installedSkills,
    };
  });

  const linkedRoot = linkedRoots.size > 0 ? [...linkedRoots][0] : null;
  let linkedVersion = null;
  let linkedPinsVersion = null;
  if (linkedRoot) {
    try {
      linkedVersion = JSON.parse(fs.readFileSync(path.join(linkedRoot, 'package.json'), 'utf8')).version;
      linkedPinsVersion = pinsVersion(shippedPins(loadCatalog(linkedRoot)), linkedVersion);
    } catch {
      linkedVersion = null;
    }
  }

  return {
    canonicalRoot,
    // A staged install writes its meta file; a --link install only links templates/ in (06 FR-13).
    canonicalExists: ownership === 'staged',
    canonicalUnmanaged: ownership === 'unowned',
    installedVersion: meta?.version || null,
    installedPinsVersion: meta?.pinsVersion || meta?.version || null,
    linkedRoot,
    linkedVersion,
    linkedPinsVersion,
    // 'managed' | 'absent' | 'unowned' (feature 02 FR-03).
    skillsTreeRoot: treeRoot,
    skillsTreeState: { staged: 'managed', unowned: 'unowned' }[treeOwnership(treeRoot)] || 'absent',
    skillsTreeManifestAbove: manifestAbove(treeRoot),
    packageVersion: getPackageVersion(),
    skills: expectedSkills,
    engines,
  };
}

// ---------------------------------------------------------------------------
// Uninstall
// ---------------------------------------------------------------------------

export function uninstallEngines({
  engines,
  userHome = getUserHome(),
  removeCanonical = true,
  keepSkillsTree = false,
  dryRun = false,
} = {}) {
  validateEngineIds(engines, userHome);
  const allDefs = getEngineDefs(userHome);
  const targetIds = engines && engines.length > 0 ? new Set(engines) : new Set(allDefs.map((e) => e.id));
  const canonicalRoot = getCanonicalRoot(userHome);
  const ownership = storeOwnership(canonicalRoot);
  const treeRoot = treeRootFor(canonicalRoot);
  const treeOwn = treeOwnership(treeRoot);
  const skillNames = [
    ...new Set([
      ...getSkillNames(PACKAGE_ROOT),
      ...(ownership === 'staged' ? getSkillNames(canonicalRoot) : []),
      ...(treeOwn === 'staged' ? getSkillNames(treeRoot) : []),
    ]),
  ];

  // Decide everything on the state before this run changes anything.
  const toRemove = [];
  let remainingInstalled = false;
  let remainingPerSkill = false;
  for (const def of allDefs) {
    const kind = def.mode === 'plugin' ? 'plugin' : 'skill';
    // Per-skill folders: every faber-* entry proven ours, including retired skills (FR-03).
    const candidates = def.mode === 'plugin' ? targetsOf(def, skillNames) : [...new Set([...targetsOf(def, skillNames), ...skillEntriesIn(def.targetPath)])];
    const ours = candidates.filter((p) => lexists(p) && isManagedTarget(p, { canonicalRoot, kind }));
    if (targetIds.has(def.id)) for (const p of ours) toRemove.push({ engine: def.id, label: def.label, path: p });
    else if (ours.length > 0) {
      remainingInstalled = true;
      if (def.mode === 'skills') remainingPerSkill = true;
    }
  }
  // The tree goes with the last per-skill tool, whatever happens to the store (FR-03).
  const removeTree = treeOwn === 'staged' && !remainingPerSkill && !keepSkillsTree;
  if (removeTree) {
    const links = escapingLinks(userHome, treeRoot);
    if (links.length > 0) throw escapingError(links, treeRoot, 'removing the per-skill tree');
  }
  const lastTool = removeCanonical && !remainingInstalled;
  const removeStore = lastTool && (ownership === 'staged' || ownership === 'link-only');
  const templatesEntry = path.join(canonicalRoot, 'templates');
  const removeTemplatesOnly = lastTool && ownership === 'unowned' && isManagedTemplatesEntry(templatesEntry);
  if (removeStore) {
    const links = escapingLinks(userHome, canonicalRoot);
    if (links.length > 0) throw escapingError(links, canonicalRoot, 'removing the store');
  }

  // Global pins blocks go first (feature 06 FR-10): if one cannot be removed, the staged
  // store stays so the rules the block points at are still on disk.
  const blocks = [];
  for (const def of allDefs) {
    if (!targetIds.has(def.id)) continue;
    const res = removeGlobalBlock(def.id, userHome, { dryRun });
    if (res.action !== 'unchanged' && res.action !== 'unsupported') blocks.push({ ...res, label: def.label });
  }
  const blockErrors = blocks.filter((b) => b.error);

  for (const item of toRemove) {
    if (!dryRun) fs.rmSync(item.path, { recursive: true, force: true });
  }
  if (removeTree && !dryRun) fs.rmSync(treeRoot, { recursive: true, force: true });

  let removedCanonical = false;
  let removedTemplates = null;
  if (blockErrors.length === 0) {
    if (removeStore) {
      if (!dryRun) fs.rmSync(canonicalRoot, { recursive: true, force: true });
      removedCanonical = true;
    } else if (removeTemplatesOnly) {
      if (!dryRun) fs.rmSync(templatesEntry, { recursive: true, force: true });
      removedTemplates = templatesEntry;
    }
  }
  const keptUnownedStore = lastTool && ownership === 'unowned' ? canonicalRoot : null;
  const keptUnownedSkillsTree = !remainingPerSkill && treeOwn === 'unowned' ? treeRoot : null;

  return {
    removed: toRemove,
    removedSkillsTree: removeTree ? treeRoot : null,
    keptUnownedSkillsTree,
    removedCanonical,
    removedTemplates,
    keptUnownedStore,
    canonicalRoot,
    dryRun,
    blocks,
    blockErrors,
  };
}
