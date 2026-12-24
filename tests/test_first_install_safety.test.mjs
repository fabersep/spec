// First-install safety: ownership proof, store protection, cancel safety and pins file bytes
// (feature 02 AC-56..AC-76, feature 06 PIN-78..PIN-84). Every case runs in its own
// throwaway home with both HOME and FABER_USER_HOME pointing at it.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as crypto from 'node:crypto';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
import {
  PACKAGE_ROOT,
  getCanonicalRoot,
  getSkillNames,
  getSkillsTreeRoot,
  getStatus,
  installEngines,
  uniqueBackupPath,
  uninstallEngines,
} from '../src/installer.mjs';
import { readBlock, spliceBlock } from '../src/pins.mjs';

const CLI = path.join(PACKAGE_ROOT, 'src', 'cli.mjs');
const PTY = path.join(PACKAGE_ROOT, 'tests', 'pty_drive.py');
const SKILLS = getSkillNames(PACKAGE_ROOT);

function makeHome() {
  return fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'faber-spec-safety-')));
}

function envFor(home) {
  return { ...process.env, HOME: home, FABER_USER_HOME: home, NO_COLOR: '1' };
}

function runCli(home, args) {
  const res = spawnSync(process.execPath, [CLI, ...args], { env: envFor(home), encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
  return { code: res.status, out: `${res.stdout}${res.stderr}` };
}

const hasPty = process.platform !== 'win32' && spawnSync('python3', ['-c', 'import pty'], { stdio: 'ignore' }).status === 0;

function runPty(home, args, steps) {
  const res = spawnSync('python3', [PTY, JSON.stringify(steps), process.execPath, CLI, ...args], {
    cwd: home, // outside any repository, so no scaffold screen appears
    env: envFor(home),
    encoding: 'utf8',
  });
  return { code: res.status, out: res.stdout + res.stderr };
}

// Paths, types, link destinations and content hashes of everything under a home.
function snapshot(root) {
  const out = {};
  const walk = (p) => {
    const st = fs.lstatSync(p);
    const rel = path.relative(root, p) || '.';
    if (st.isSymbolicLink()) out[rel] = `link:${fs.readlinkSync(p)}`;
    else if (st.isDirectory()) {
      out[rel] = 'dir';
      for (const e of fs.readdirSync(p)) walk(path.join(p, e));
    } else out[rel] = `file:${crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}`;
  };
  walk(root);
  return out;
}

function withHome(fn) {
  return () => {
    const home = makeHome();
    try {
      return fn(home);
    } finally {
      fs.rmSync(home, { recursive: true, force: true });
    }
  };
}

function customSkill(dir, text = 'My own skill, not FaberSEP.\n') {
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'SKILL.md'), text);
  fs.writeFileSync(path.join(dir, 'notes.txt'), 'sibling note\n');
}

function backupsOf(p) {
  const dir = path.dirname(p);
  return fs.existsSync(dir) ? fs.readdirSync(dir).filter((n) => n.startsWith(`${path.basename(p)}.bak.`)).map((n) => path.join(dir, n)) : [];
}

function skillBackupsOf(home, engine, skill) {
  return backupsOf(path.join(home, '.faber', 'spec-skill-backups', engine, skill));
}

// ---------------------------------------------------------------------------
// A1: a name or SKILL.md alone never proves ownership
// ---------------------------------------------------------------------------

test('AC-56 (a): status reports an independent faber-* skill with SKILL.md as not managed', withHome((home) => {
  customSkill(path.join(home, '.codex', 'skills', 'faber-discuss'));
  const codex = getStatus({ userHome: home }).engines.find((e) => e.id === 'codex');
  assert.equal(codex.installed, false);
  assert.equal(codex.unmanaged, true);
  assert.deepEqual(codex.unmanagedSkills, ['faber-discuss']);
  assert.match(runCli(home, ['status']).out, /OpenAI Codex\s+not managed/);
}));

test('AC-56 (b): status surfaces an unmanaged skill next to managed ones', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  const p = path.join(home, '.codex', 'skills', 'faber-discuss');
  fs.unlinkSync(p);
  customSkill(p);
  const codex = getStatus({ userHome: home }).engines.find((e) => e.id === 'codex');
  assert.equal(codex.installed, true);
  assert.equal(codex.installedSkills.includes('faber-discuss'), false);
  assert.deepEqual(codex.unmanagedSkills, ['faber-discuss']);
  const out = runCli(home, ['status']).out;
  assert.match(out, new RegExp(`${SKILLS.length - 1}/${SKILLS.length} skills`));
  assert.match(out, /not managed: .*faber-discuss/);
}));

test('AC-61: init --preview names the planned backup of an independent skill and writes nothing', withHome((home) => {
  const p = path.join(home, '.codex', 'skills', 'faber-discuss');
  customSkill(p);
  fs.mkdirSync(path.join(home, '.faber', 'spec'), { recursive: true });
  fs.writeFileSync(path.join(home, '.faber', 'spec', 'local-note.md'), 'sentinel\n');
  const before = snapshot(home);
  const res = runCli(home, ['init', '--engine', 'codex', '--preview']);
  assert.equal(res.code, 0, res.out);
  assert.match(res.out, new RegExp(`back up .*${p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')} -> .*faber-discuss\\.bak\\.`));
  assert.ok(res.out.includes(path.join(home, '.faber', 'spec-skill-backups', 'codex', 'faber-discuss.bak.')), res.out);
  assert.match(res.out, /back up .*\.faber\/spec -> .*\.faber\/spec\.bak\./);
  assert.deepEqual(snapshot(home), before);
}));

test('AC-62: init backs up an independent skill directory and a user link before linking', withHome((home) => {
  const p = path.join(home, '.codex', 'skills', 'faber-discuss');
  customSkill(p);
  const mine = path.join(home, 'mine', 'faber-new-feature');
  customSkill(mine, 'linked skill\n');
  fs.symlinkSync(mine, path.join(home, '.codex', 'skills', 'faber-new-feature'));

  const res = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.equal(res.code, 0, res.out);
  const [bundle] = skillBackupsOf(home, 'codex', 'faber-discuss');
  assert.ok(bundle && res.out.includes(bundle), res.out);
  const bak = path.join(bundle, 'skill');
  assert.ok(bak, 'expected a backup of the independent skill');
  assert.equal(fs.readFileSync(path.join(bak, 'SKILL.md'), 'utf8'), 'My own skill, not FaberSEP.\n');
  assert.equal(fs.readFileSync(path.join(bak, 'notes.txt'), 'utf8'), 'sibling note\n');
  const [linkBundle] = skillBackupsOf(home, 'codex', 'faber-new-feature');
  const linkBak = path.join(linkBundle, 'skill');
  assert.equal(fs.readlinkSync(linkBak), mine);
  assert.equal(fs.readFileSync(path.join(mine, 'SKILL.md'), 'utf8'), 'linked skill\n');
  assert.equal(fs.realpathSync(p), path.join(getSkillsTreeRoot(home), 'skills', 'faber-discuss'));
}));

for (const args of [['uninstall', '--engine', 'cursor'], ['uninstall'], ['init', '--undo']]) {
  test(`AC-63: ${args.join(' ')} leaves an independent skill and a user link in place`, withHome((home) => {
    customSkill(path.join(home, '.cursor', 'skills', 'faber-new-feature'));
    const mine = path.join(home, 'mine', 'faber-discuss');
    customSkill(mine);
    fs.symlinkSync(mine, path.join(home, '.cursor', 'skills', 'faber-discuss'));
    // Malformed or unrelated metadata is not proof either.
    const meta = path.join(home, '.cursor', 'skills', 'faber-init-arch');
    customSkill(meta);
    fs.writeFileSync(path.join(meta, '.faber-spec-meta.json'), '{"name":"someone-else"}');
    const bad = path.join(home, '.cursor', 'skills', 'faber-standards');
    customSkill(bad);
    fs.writeFileSync(path.join(bad, '.faber-spec-meta.json'), '{not json');
    const before = snapshot(home);
    const res = runCli(home, args);
    assert.equal(res.code, 0, res.out);
    assert.deepEqual(snapshot(home), before);
  }));
}

test('AC-60: a backup entry is never removed as a stale skill', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  const dir = path.join(home, '.codex', 'skills');
  fs.symlinkSync(path.join(getCanonicalRoot(home), 'skills', 'faber-discuss'), path.join(dir, 'faber-discuss.bak.1'));
  fs.mkdirSync(path.join(dir, 'faber-old.bak.2'));
  fs.writeFileSync(path.join(dir, 'faber-old.bak.2', '.faber-spec-meta.json'), '{"name":"@fabersep/spec"}');
  const res = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.equal(res.code, 0, res.out);
  assert.equal(fs.lstatSync(path.join(dir, 'faber-discuss.bak.1')).isSymbolicLink(), true);
  assert.equal(fs.existsSync(path.join(dir, 'faber-old.bak.2', '.faber-spec-meta.json')), true);
}));

test('A1 control: managed install, repeat install and removal still work', withHome((home) => {
  fs.mkdirSync(path.join(home, '.codex'));
  assert.equal(runCli(home, ['init', '--engine', 'codex', '--pins', 'none']).code, 0);
  assert.equal(runCli(home, ['init', '--engine', 'codex', '--pins', 'none']).code, 0);
  for (const s of SKILLS) assert.equal(fs.lstatSync(path.join(home, '.codex', 'skills', s)).isSymbolicLink(), true);
  assert.deepEqual(backupsOf(path.join(home, '.codex', 'skills', 'faber-discuss')), []);
  const st = getStatus({ userHome: home }).engines.find((e) => e.id === 'codex');
  assert.equal(st.installedSkills.length, SKILLS.length);
  assert.equal(runCli(home, ['uninstall']).code, 0);
  assert.deepEqual(fs.readdirSync(path.join(home, '.codex', 'skills')), []);
  assert.equal(fs.existsSync(getCanonicalRoot(home)), false);
}));

// ---------------------------------------------------------------------------
// A2: engine validation and store ownership
// ---------------------------------------------------------------------------

function unownedStore(home) {
  const store = getCanonicalRoot(home);
  fs.mkdirSync(store, { recursive: true });
  fs.writeFileSync(path.join(store, 'local-note.md'), 'sentinel\n');
  return store;
}

for (const cmd of [['uninstall'], ['init', '--undo']]) {
  for (const list of ['invalid', 'codex,invalid', '']) {
    test(`AC-57: ${cmd.join(' ')} --engine=${list} is rejected before any change`, withHome((home) => {
      fs.mkdirSync(path.join(home, '.codex'));
      assert.equal(runCli(home, ['init', '--engine', 'codex', '--pins', 'docs']).code, 0);
      const before = snapshot(home);
      const res = runCli(home, [...cmd, `--engine=${list}`]);
      assert.notEqual(res.code, 0);
      assert.match(res.out, /Supported( tools)?: antigravity, claude-code, codex, cursor/);
      assert.deepEqual(snapshot(home), before);
    }));
  }
}

for (const args of [['uninstall', '--engine', 'invalid'], ['uninstall'], ['uninstall', '--engine', 'codex'], ['init', '--undo']]) {
  test(`AC-58: ${args.join(' ')} leaves an unowned store untouched`, withHome((home) => {
    const store = unownedStore(home);
    runCli(home, args);
    assert.equal(fs.readFileSync(path.join(store, 'local-note.md'), 'utf8'), 'sentinel\n');
  }));
}

test('AC-58: repeated uninstall is harmless', withHome((home) => {
  fs.mkdirSync(path.join(home, '.codex'));
  runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.equal(runCli(home, ['uninstall']).code, 0);
  const before = snapshot(home);
  const res = runCli(home, ['uninstall']);
  assert.equal(res.code, 0);
  assert.match(res.out, /Nothing to uninstall/);
  assert.deepEqual(snapshot(home), before);
}));

test('AC-64: init backs up an unowned store to a new backup and keeps an existing one', withHome((home) => {
  const store = unownedStore(home);
  const old = `${store}.bak.1`;
  fs.mkdirSync(old);
  fs.writeFileSync(path.join(old, 'old.md'), 'old\n');
  const res = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.equal(res.code, 0, res.out);
  const baks = backupsOf(store).filter((b) => b !== old);
  assert.equal(baks.length, 1);
  assert.equal(fs.readFileSync(path.join(baks[0], 'local-note.md'), 'utf8'), 'sentinel\n');
  assert.equal(fs.readFileSync(path.join(old, 'old.md'), 'utf8'), 'old\n');
  assert.equal(getStatus({ userHome: home }).canonicalExists, true);
  assert.match(res.out, /backed up .*\.faber\/spec/);
}));

test('AC-64: uniqueBackupPath never reuses an existing name', withHome((home) => {
  const base = path.join(home, 'x');
  assert.equal(uniqueBackupPath(base, 5), `${base}.bak.5`);
  fs.mkdirSync(`${base}.bak.5`);
  fs.symlinkSync('/nonexistent', `${base}.bak.5-1`);
  assert.equal(uniqueBackupPath(base, 5), `${base}.bak.5-2`);
}));

test('FR-02: a failed link puts a backed-up user skill back', withHome((home) => {
  const dst = path.join(home, '.codex', 'skills', 'faber-discuss');
  customSkill(dst);
  const before = snapshot(dst);
  assert.throws(() => installEngines({ engines: ['codex'], userHome: home, _failAt: 'link' }), /simulated link failure.*restored/);
  assert.equal(fs.lstatSync(dst).isDirectory(), true);
  assert.deepEqual(snapshot(dst), before);
  assert.deepEqual(skillBackupsOf(home, 'codex', 'faber-discuss'), []);
}));

for (const failAt of ['stage', 'backup', 'publish']) {
  for (const kind of ['unowned', 'managed']) {
    test(`AC-68/71/72: a ${failAt} failure leaves the ${kind} store in place`, withHome((home) => {
      if (kind === 'unowned') unownedStore(home);
      else installEngines({ engines: ['codex'], userHome: home });
      if (failAt === 'backup' && kind === 'managed') return; // managed stores are not backed up
      const store = getCanonicalRoot(home);
      const before = snapshot(store);
      const siblings = fs.readdirSync(path.dirname(store)).sort();
      assert.throws(() => installEngines({ engines: ['codex'], userHome: home, _failAt: failAt }), /simulated/);
      assert.deepEqual(snapshot(store), before);
      assert.deepEqual(fs.readdirSync(path.dirname(store)).sort(), siblings);
    }));
  }
}

test('AC-65 (c), AC-129: a user link escaping through the per-skill tree blocks replacing or removing it', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  const store = getSkillsTreeRoot(home);
  const user = path.join(home, 'user-skill');
  customSkill(user);
  const inner = path.join(store, 'skills', 'faber-discuss');
  fs.rmSync(inner, { recursive: true });
  fs.symlinkSync(user, inner);
  const outer = path.join(home, '.codex', 'skills', 'faber-discuss');
  for (const args of [['init', '--engine', 'claude-code', '--pins', 'none'], ['init', '--engine', 'codex', '--pins', 'none'], ['uninstall']]) {
    const before = snapshot(home);
    const res = runCli(home, args);
    assert.notEqual(res.code, 0, `${args.join(' ')}: ${res.out}`);
    assert.match(res.out, /points through .*\.faber\/spec/);
    assert.deepEqual(snapshot(home), before, args.join(' '));
    assert.equal(fs.realpathSync(outer), user);
  }
}));

test('AC-65 (c): a tool link through a store that is itself a user link blocks init', withHome((home) => {
  const external = path.join(home, 'external-store');
  customSkill(path.join(external, 'skills', 'faber-discuss'));
  const store = getCanonicalRoot(home);
  fs.mkdirSync(path.dirname(store), { recursive: true });
  fs.symlinkSync(external, store);
  const dir = path.join(home, '.codex', 'skills');
  fs.mkdirSync(dir, { recursive: true });
  const outer = path.join(dir, 'faber-discuss');
  fs.symlinkSync(path.join(store, 'skills', 'faber-discuss'), outer);
  for (const args of [['init', '--engine', 'claude-code', '--pins', 'none'], ['init', '--link', '--engine', 'claude-code', '--pins', 'none']]) {
    const before = snapshot(home);
    const res = runCli(home, args);
    assert.notEqual(res.code, 0, `${args.join(' ')}: ${res.out}`);
    assert.match(res.out, /points through .*\.faber\/spec/);
    assert.deepEqual(snapshot(home), before, args.join(' '));
    assert.equal(fs.realpathSync(outer), path.join(external, 'skills', 'faber-discuss'));
  }
}));

test('AC-65 (a)/(b): links into an unowned store or dangling outside are not ours', withHome((home) => {
  const store = unownedStore(home);
  fs.mkdirSync(path.join(store, 'skills', 'faber-discuss'), { recursive: true });
  const dir = path.join(home, '.codex', 'skills');
  fs.mkdirSync(dir, { recursive: true });
  fs.symlinkSync(path.join(store, 'skills', 'faber-discuss'), path.join(dir, 'faber-discuss'));
  fs.symlinkSync(path.join(home, 'gone', 'faber-init-arch'), path.join(dir, 'faber-init-arch'));
  const before = snapshot(home);
  assert.equal(runCli(home, ['uninstall', '--engine', 'codex']).code, 0);
  assert.deepEqual(snapshot(home), before);
  assert.equal(runCli(home, ['init', '--engine', 'codex', '--pins', 'none']).code, 0);
  const [storeLinkBackup] = skillBackupsOf(home, 'codex', 'faber-discuss');
  const [danglingBackup] = skillBackupsOf(home, 'codex', 'faber-init-arch');
  const [storeBackup] = backupsOf(store);
  assert.equal(fs.realpathSync(path.join(storeLinkBackup, 'skill')), path.join(storeBackup, 'skills', 'faber-discuss'));
  assert.equal(fs.readlinkSync(path.join(danglingBackup, 'skill')), path.join(home, 'gone', 'faber-init-arch'));
}));

test('AC-66: init --link backs up an unowned store and leaves the checkout alone', withHome((home) => {
  const store = getCanonicalRoot(home);
  fs.mkdirSync(path.join(store, 'templates'), { recursive: true });
  fs.writeFileSync(path.join(store, 'templates', 'custom.md'), 'custom\n');
  const checkoutBefore = snapshot(path.join(PACKAGE_ROOT, 'templates'));
  installEngines({ engines: ['codex'], userHome: home, linkDev: true });
  const [bak] = backupsOf(store);
  assert.equal(fs.readFileSync(path.join(bak, 'templates', 'custom.md'), 'utf8'), 'custom\n');
  assert.equal(fs.realpathSync(path.join(store, 'templates')), fs.realpathSync(path.join(PACKAGE_ROOT, 'templates')));
  assert.deepEqual(snapshot(path.join(PACKAGE_ROOT, 'templates')), checkoutBefore);
}));

test('AC-70 (a): init --link --preview names the backup of an unowned store', withHome((home) => {
  const store = getCanonicalRoot(home);
  fs.mkdirSync(path.join(store, 'templates'), { recursive: true });
  fs.writeFileSync(path.join(store, 'templates', 'custom.md'), 'custom\n');
  const before = snapshot(home);
  const res = runCli(home, ['init', '--link', '--engine', 'codex', '--preview']);
  assert.equal(res.code, 0, res.out);
  assert.match(res.out, /back up .*\.faber\/spec -> .*\.faber\/spec\.bak\./);
  assert.deepEqual(snapshot(home), before);
}));

test('AC-73: --link keeps a user file in the templates of a store from an earlier release', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  const store = getCanonicalRoot(home);
  const metaPath = path.join(store, '.faber-spec-meta.json');
  const meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
  delete meta.templates; // stores staged before the templates list existed
  fs.writeFileSync(metaPath, JSON.stringify(meta));
  fs.writeFileSync(path.join(store, 'templates', 'custom.md'), 'custom\n');
  installEngines({ engines: ['codex'], userHome: home, linkDev: true });
  const [bak] = backupsOf(path.join(home, '.faber', 'spec-templates'));
  assert.ok(bak, 'templates were not backed up');
  assert.equal(fs.readFileSync(path.join(bak, 'custom.md'), 'utf8'), 'custom\n');
}));

test('AC-73: --link replaces a shipped-only templates folder of an earlier-release store without a backup', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  const store = getCanonicalRoot(home);
  const metaPath = path.join(store, '.faber-spec-meta.json');
  const meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
  delete meta.templates;
  fs.writeFileSync(metaPath, JSON.stringify(meta));
  installEngines({ engines: ['codex'], userHome: home, linkDev: true });
  assert.deepEqual(backupsOf(path.join(home, '.faber', 'spec-templates')), []);
  assert.equal(fs.realpathSync(path.join(store, 'templates')), fs.realpathSync(path.join(PACKAGE_ROOT, 'templates')));
}));

test('AC-69/AC-74: --link templates stay while a tool remains; the last uninstall keeps sibling files', withHome((home) => {
  installEngines({ engines: ['claude-code', 'codex'], userHome: home, linkDev: true });
  const store = getCanonicalRoot(home);
  uninstallEngines({ engines: ['codex'], userHome: home });
  assert.equal(fs.lstatSync(path.join(store, 'templates')).isSymbolicLink(), true);
  fs.writeFileSync(path.join(store, 'local-note.md'), 'sentinel\n');
  uninstallEngines({ engines: ['claude-code'], userHome: home });
  assert.equal(fs.existsSync(path.join(store, 'templates')), false);
  assert.equal(fs.readFileSync(path.join(store, 'local-note.md'), 'utf8'), 'sentinel\n');
}));

test('AC-70/AC-73/AC-75: --link moves an unowned templates entry out of an owned store and keeps it', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  const store = getCanonicalRoot(home);
  fs.rmSync(path.join(store, 'templates'), { recursive: true });
  fs.mkdirSync(path.join(store, 'templates'));
  fs.writeFileSync(path.join(store, 'templates', 'custom.md'), 'custom\n');
  const before = snapshot(home);
  const preview = runCli(home, ['init', '--link', '--engine', 'codex', '--preview']);
  assert.equal(preview.code, 0, preview.out);
  assert.match(preview.out, /back up .*\.faber\/spec\/templates -> .*\.faber\/spec-templates\.bak\./);
  assert.deepEqual(snapshot(home), before);

  installEngines({ engines: ['codex'], userHome: home, linkDev: true });
  const [bak] = backupsOf(path.join(home, '.faber', 'spec-templates'));
  assert.equal(fs.readFileSync(path.join(bak, 'custom.md'), 'utf8'), 'custom\n');
  installEngines({ engines: ['codex'], userHome: home });
  uninstallEngines({ userHome: home });
  assert.equal(fs.readFileSync(path.join(bak, 'custom.md'), 'utf8'), 'custom\n');
}));

test('AC-76: a relative templates link keeps its target when moved; a link into the store refuses', withHome((home) => {
  const mine = path.join(home, 'my-templates');
  fs.mkdirSync(mine);
  fs.writeFileSync(path.join(mine, 'custom.md'), 'mine\n');
  installEngines({ engines: ['codex'], userHome: home });
  const store = getCanonicalRoot(home);
  fs.rmSync(path.join(store, 'templates'), { recursive: true });
  fs.symlinkSync('../../my-templates', path.join(store, 'templates'));
  installEngines({ engines: ['codex'], userHome: home, linkDev: true });
  const [bak] = backupsOf(path.join(home, '.faber', 'spec-templates'));
  installEngines({ engines: ['codex'], userHome: home });
  uninstallEngines({ userHome: home });
  assert.equal(fs.readFileSync(path.join(bak, 'custom.md'), 'utf8'), 'mine\n');

  installEngines({ engines: ['codex'], userHome: home });
  fs.rmSync(path.join(store, 'templates'), { recursive: true });
  fs.mkdirSync(path.join(store, 'custom-templates'));
  fs.symlinkSync(path.join(store, 'custom-templates'), path.join(store, 'templates'));
  const before = snapshot(home);
  assert.throws(() => installEngines({ engines: ['codex'], userHome: home, linkDev: true }), /templates/);
  assert.deepEqual(snapshot(home), before);
}));

// ---------------------------------------------------------------------------
// A3: cancelling either interactive screen changes nothing
// ---------------------------------------------------------------------------

const Q = 'q';
const ESC = '\x1b';
const CTRL_C = '\x03';
const TOOLS = 'Select AI coding tools';
const PINS = 'Pins: short rules';

for (const [name, key] of [['q', Q], ['Esc', ESC], ['Ctrl-C', CTRL_C]]) {
  test(`AC-67: ${name} on the pins screen of init --engine codex changes nothing`, { skip: !hasPty }, withHome((home) => {
    customSkill(path.join(home, '.codex', 'skills', 'faber-pr-review'));
    const before = snapshot(home);
    const res = runPty(home, ['init', '--engine', 'codex'], [[PINS, key]]);
    assert.equal(res.code, 0, res.out);
    assert.match(res.out, /Cancelled\. Nothing was modified\./);
    assert.doesNotMatch(res.out, /Installed FaberSEP Spec|Next step/);
    assert.deepEqual(snapshot(home), before);
  }));

  test(`AC-59: ${name} on the tool screen changes nothing`, { skip: !hasPty }, withHome((home) => {
    customSkill(path.join(home, '.codex', 'skills', 'faber-pr-review'));
    const before = snapshot(home);
    const res = runPty(home, ['init'], [[TOOLS, key]]);
    assert.equal(res.code, 0, res.out);
    assert.match(res.out, /Cancelled\. Nothing was modified\./);
    assert.deepEqual(snapshot(home), before);
  }));
}

test('AC-67: Enter on tools, then cancel pins, leaves an existing install and a deselected tool untouched', { skip: !hasPty }, withHome((home) => {
  fs.mkdirSync(path.join(home, '.claude'));
  fs.mkdirSync(path.join(home, '.codex'));
  assert.equal(runCli(home, ['init', '--yes', '--pins', 'docs']).code, 0);
  fs.appendFileSync(path.join(home, '.codex', 'AGENTS.md'), '\nhandwritten\n');
  const before = snapshot(home);
  // Deselect Claude Code (first row), keep Codex, then cancel the pins screen.
  const res = runPty(home, ['init'], [[TOOLS, ' '], ['1 selected', '\r'], [PINS, Q]]);
  assert.equal(res.code, 0, res.out);
  assert.match(res.out, /Cancelled\. Nothing was modified\./);
  assert.deepEqual(snapshot(home), before);
}));

test('A3 control: Enter on both screens installs with default-on pins', { skip: !hasPty }, withHome((home) => {
  fs.mkdirSync(path.join(home, '.codex'));
  const res = runPty(home, ['init'], [[TOOLS, '\r'], [PINS, '\r']]);
  assert.equal(res.code, 0, res.out);
  assert.match(res.out, /Installed FaberSEP Spec/);
  assert.match(fs.readFileSync(path.join(home, '.codex', 'AGENTS.md'), 'utf8'), /\[docs\]/);
}));

test('A3: --engine cursor never shows the pins screen', { skip: !hasPty }, withHome((home) => {
  const res = runPty(home, ['init', '--engine', 'cursor'], []);
  assert.equal(res.code, 0, res.out);
  assert.doesNotMatch(res.out, /Pins: short rules/);
  assert.equal(fs.existsSync(path.join(home, '.cursor', 'skills', 'faber-discuss')), true);
}));

// ---------------------------------------------------------------------------
// Pins related findings
// ---------------------------------------------------------------------------

test('PIN-78: an unchanged pins checklist keeps distinct per-tool settings and matches preview', { skip: !hasPty }, withHome((home) => {
  fs.mkdirSync(path.join(home, '.claude'));
  fs.mkdirSync(path.join(home, '.codex'));
  assert.equal(runCli(home, ['init', '--yes', '--pins', 'none']).code, 0);
  assert.equal(runCli(home, ['pins', 'on', 'docs', '--engine', 'claude-code']).code, 0);
  const preview = runCli(home, ['init', '--engine', 'claude-code,codex', '--preview']);
  assert.doesNotMatch(preview.out, /for codex/);
  const res = runPty(home, ['init', '--engine', 'claude-code,codex'], [[PINS, '\r']]);
  assert.equal(res.code, 0, res.out);
  assert.equal(fs.existsSync(path.join(home, '.codex', 'AGENTS.md')), false);
  const claude = readBlock(path.join(home, '.claude', 'CLAUDE.md'));
  assert.deepEqual(claude.entries.map((e) => e.id), ['docs']);
}));

test('PIN-83: inheritance ignores a tool deselected in the same run', { skip: !hasPty }, withHome((home) => {
  fs.mkdirSync(path.join(home, '.claude'));
  assert.equal(runCli(home, ['init', '--engine', 'claude-code', '--pins', 'release']).code, 0);
  fs.mkdirSync(path.join(home, '.codex'));
  const res = runPty(home, ['init'], [[TOOLS, ' '], ['1 selected', '\r'], [PINS, '\r']]);
  assert.equal(res.code, 0, res.out);
  const ids = readBlock(path.join(home, '.codex', 'AGENTS.md')).entries.map((e) => e.id);
  assert.equal(ids.includes('release'), false, res.out);
  assert.ok(ids.includes('docs'));
}));

const MALFORMED = '# mine\n<!-- faber-spec:pins:start -->\nno end marker\n';

test('PIN-79/PIN-81: a malformed block is left alone, reported as partial, and other tools still get pins', withHome((home) => {
  fs.mkdirSync(path.join(home, '.claude'));
  fs.mkdirSync(path.join(home, '.codex'));
  fs.writeFileSync(path.join(home, '.codex', 'AGENTS.md'), MALFORMED);
  const res = runCli(home, ['init', '--engine', 'claude-code,codex', '--yes']);
  assert.equal(res.code, 1);
  assert.equal(fs.readFileSync(path.join(home, '.codex', 'AGENTS.md'), 'utf8'), MALFORMED);
  assert.match(res.out, /partially/i);
  assert.match(res.out, /\.codex\/AGENTS\.md/);
  assert.doesNotMatch(res.out, /Next step|all off/);
  assert.ok(readBlock(path.join(home, '.claude', 'CLAUDE.md')).entries.length > 0);
}));

test('PIN-79: a malformed block on the only tool is not reported as all pins off', withHome((home) => {
  fs.mkdirSync(path.join(home, '.codex'));
  fs.writeFileSync(path.join(home, '.codex', 'AGENTS.md'), MALFORMED);
  const res = runCli(home, ['init', '--engine', 'codex', '--yes']);
  assert.equal(res.code, 1);
  assert.doesNotMatch(res.out, /Next step|all off/);
}));

test('PIN-80: init then uninstall or pins off all restores handwritten bytes (LF, CRLF, 0/1/2 newlines)', withHome((home) => {
  fs.mkdirSync(path.join(home, '.codex'));
  const file = path.join(home, '.codex', 'AGENTS.md');
  const variants = [];
  for (const eol of ['\n', '\r\n']) for (const n of [0, 1, 2]) variants.push(`# My rules${eol}line two${eol.repeat(n)}`);
  variants.push('handwritten 19 byte'); // the 19-byte case from the audit
  for (const original of variants) {
    for (const off of [['uninstall'], ['pins', 'off', 'all']]) {
      fs.writeFileSync(file, original);
      assert.equal(runCli(home, ['init', '--engine', 'codex', '--pins', 'docs']).code, 0);
      assert.notEqual(fs.readFileSync(file, 'utf8'), original);
      assert.equal(runCli(home, off).code, 0);
      assert.equal(fs.readFileSync(file, 'utf8'), original, `${JSON.stringify(original)} via ${off.join(' ')}`);
    }
  }
}));

function removeFrom(content) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'faber-splice-'));
  try {
    const f = path.join(dir, 'f.md');
    fs.writeFileSync(f, content);
    return spliceBlock(readBlock(f), null);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

const BLOCK = '<!-- faber-spec:pins:start -->\nFaberSEP pinned rules (@fabersep/spec 0.9.0)\n- [docs] x\n<!-- faber-spec:pins:end -->';

test('PIN-82: removal leaves exact bytes around a non-EOF block and an EOF block', () => {
  assert.equal(removeFrom(`# Before\n\n${BLOCK}\n# After\n`), '# Before\n\n# After\n');
  assert.equal(removeFrom(`# My rules\n\n${BLOCK}\n`), '# My rules\n');
  assert.equal(removeFrom(`# My rules\n${BLOCK}\n`), '# My rules');
});

test('PIN-84: a whitespace-only file is deleted when its block is removed', withHome((home) => {
  fs.mkdirSync(path.join(home, '.codex'));
  const file = path.join(home, '.codex', 'AGENTS.md');
  assert.equal(runCli(home, ['init', '--engine', 'codex', '--pins', 'none']).code, 0);
  fs.writeFileSync(file, `  \n\n${BLOCK}\n`);
  assert.equal(runCli(home, ['pins', 'off', 'all']).code, 0);
  assert.equal(fs.existsSync(file), false);
}));

test('AC-133: Cursor --link stores relative links and their original text for manual recovery', withHome((home) => {
  const engine = 'cursor';
  const skills = path.join(home, '.cursor', 'skills');
  const directory = path.join(skills, 'faber-discuss');
  const linked = path.join(skills, 'faber-new-feature');
  const external = path.join(home, 'external');
  const externalText = path.relative(directory, path.join(external, 'notes.txt'));
  const linkedText = path.relative(skills, external);
  customSkill(directory);
  customSkill(external, 'external skill\n');
  fs.symlinkSync('notes.txt', path.join(directory, 'internal'));
  fs.symlinkSync(externalText, path.join(directory, 'external'));
  fs.symlinkSync(linkedText, linked);
  const before = snapshot(directory);

  const result = runCli(home, ['init', '--engine', engine, '--link']);
  assert.equal(result.code, 0, result.out);
  const [directoryBundle] = skillBackupsOf(home, engine, 'faber-discuss');
  const [linkedBundle] = skillBackupsOf(home, engine, 'faber-new-feature');
  const backedUp = path.join(directoryBundle, 'skill');
  const backedUpLink = path.join(linkedBundle, 'skill');
  assert.equal(fs.realpathSync(backedUpLink), external);
  assert.equal(fs.realpathSync(path.join(backedUp, 'internal')), path.join(backedUp, 'notes.txt'));
  assert.equal(fs.realpathSync(path.join(backedUp, 'external')), path.join(external, 'notes.txt'));
  assert.equal(runCli(home, ['init', '--undo', '--engine', engine]).code, 0);
  assert.equal(fs.readFileSync(path.join(backedUpLink, 'SKILL.md'), 'utf8'), 'external skill\n');

  for (const bundle of [directoryBundle, linkedBundle]) {
    const { originalPath, links } = JSON.parse(fs.readFileSync(path.join(bundle, 'recovery.json'), 'utf8'));
    assert.equal(fs.existsSync(originalPath), false);
    fs.renameSync(path.join(bundle, 'skill'), originalPath);
    for (const [i, link] of links.entries()) {
      const restored = link.path ? path.join(originalPath, link.path) : originalPath;
      fs.unlinkSync(restored);
      fs.renameSync(path.join(bundle, '.original-links', String(i)), restored);
      assert.equal(fs.readlinkSync(restored), link.text);
    }
  }
  assert.deepEqual(snapshot(directory), before);
  assert.equal(fs.readlinkSync(linked), linkedText);
  assert.equal(fs.realpathSync(linked), external);
}));

test('AC-134: legacy backups produce a warning and remain in place', withHome((home) => {
  const kept = path.join(home, '.cursor', 'skills', 'faber-pr-review.bak.100');
  customSkill(kept);
  const before = snapshot(kept);
  for (const args of [['init', '--engine', 'cursor', '--preview'], ['status'], ['init', '--engine', 'cursor']]) {
    const result = runCli(home, args);
    assert.equal(result.code, 0, result.out);
    assert.ok(result.out.includes(`Possible skill discovery conflict: ${kept}`), result.out);
    assert.deepEqual(snapshot(kept), before);
  }
  assert.equal(runCli(home, ['uninstall', '--engine', 'cursor']).code, 0);
  assert.deepEqual(snapshot(kept), before);
}));

test('AC-135: an unsafe link refuses before changing a managed store or user skill', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  const skill = path.join(home, '.codex', 'skills', 'faber-pr-review');
  fs.unlinkSync(skill);
  customSkill(skill);
  fs.symlinkSync(path.join(getCanonicalRoot(home), 'rules'), path.join(skill, 'unsafe'));
  const before = snapshot(home);
  const result = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.notEqual(result.code, 0, result.out);
  assert.match(result.out, /unsafe.*installer replaces or removes/);
  assert.deepEqual(snapshot(home), before);
}));

for (const phase of ['skill-backup', 'link']) {
  test(`AC-135: a ${phase} failure leaves the original skill and relative links in place`, withHome((home) => {
    const skill = path.join(home, '.codex', 'skills', 'faber-discuss');
    customSkill(home);
    customSkill(skill);
    fs.symlinkSync(path.relative(skill, path.join(home, 'notes.txt')), path.join(skill, 'external'));
    const before = snapshot(skill);
    assert.throws(() => installEngines({ engines: ['codex'], userHome: home, _failAt: phase }), /simulated .* failure/);
    assert.deepEqual(snapshot(skill), before);
    assert.deepEqual(skillBackupsOf(home, 'codex', 'faber-discuss'), []);
  }));
}

test('AC-133: an external alias stays usable after it is retargeted', withHome((home) => {
  const skill = path.join(home, '.codex', 'skills', 'faber-discuss');
  const first = path.join(home, 'version-1');
  const second = path.join(home, 'version-2');
  const current = path.join(home, 'current');
  customSkill(skill);
  customSkill(first, 'version 1\n');
  customSkill(second, 'version 2\n');
  fs.symlinkSync(first, current);
  fs.symlinkSync(current, path.join(skill, 'absolute'));
  fs.symlinkSync(path.relative(skill, current), path.join(skill, 'relative'));

  const result = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.equal(result.code, 0, result.out);
  const [bundle] = skillBackupsOf(home, 'codex', 'faber-discuss');
  const payload = path.join(bundle, 'skill');
  fs.unlinkSync(current);
  fs.symlinkSync(second, current);
  fs.rmSync(first, { recursive: true });

  assert.equal(fs.readlinkSync(path.join(payload, 'absolute')), current);
  for (const name of ['absolute', 'relative']) {
    assert.equal(fs.readFileSync(path.join(payload, name, 'SKILL.md'), 'utf8'), 'version 2\n');
  }
}));

test('AC-132: an unrelated dangling discovery root does not block preview or install', withHome((home) => {
  const cursor = path.join(home, '.cursor', 'skills');
  fs.mkdirSync(path.dirname(cursor));
  fs.symlinkSync(path.join(home, 'missing'), cursor);
  customSkill(path.join(home, '.codex', 'skills', 'faber-discuss'));
  const before = snapshot(home);

  const preview = runCli(home, ['init', '--engine', 'codex', '--pins', 'none', '--preview']);
  assert.equal(preview.code, 0, preview.out);
  assert.match(preview.out, /spec-skill-backups/);
  assert.deepEqual(snapshot(home), before);

  const result = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.equal(result.code, 0, result.out);
  const [bundle] = skillBackupsOf(home, 'codex', 'faber-discuss');
  assert.equal(fs.readFileSync(path.join(bundle, 'skill', 'SKILL.md'), 'utf8'), 'My own skill, not FaberSEP.\n');
  assert.equal(fs.readlinkSync(cursor), path.join(home, 'missing'));
}));

test('AC-132: a dangling discovery root cannot be activated by creating the backup parent', withHome((home) => {
  const cursor = path.join(home, '.cursor', 'skills');
  fs.mkdirSync(path.dirname(cursor));
  fs.symlinkSync(path.join(home, '.faber', 'spec-skill-backups'), cursor);
  customSkill(path.join(home, '.codex', 'skills', 'faber-discuss'));
  const before = snapshot(home);

  const result = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.notEqual(result.code, 0, result.out);
  assert.match(result.out, /resolves inside a tool’s skills directory/);
  assert.deepEqual(snapshot(home), before);
}));

for (const mode of ['store', 'tree', 'link']) {
  test(`AC-135: failed publication restores a skill linked into the relocated ${mode}`, withHome((home) => {
    const root = mode === 'tree' ? getSkillsTreeRoot(home) : getCanonicalRoot(home);
    const target = path.join(root, 'independent');
    const skill = path.join(home, '.codex', 'skills', 'faber-discuss');
    customSkill(target, 'independent skill\n');
    fs.mkdirSync(path.dirname(skill), { recursive: true });
    fs.symlinkSync(target, skill);

    assert.throws(() => installEngines({
      engines: ['codex'], userHome: home, linkDev: mode === 'link', _failAt: 'link',
    }), /simulated link failure.*restored/);
    assert.equal(fs.readlinkSync(skill), target);
    assert.equal(fs.readFileSync(path.join(skill, 'SKILL.md'), 'utf8'), 'independent skill\n');
    assert.deepEqual(backupsOf(root), []);
    assert.deepEqual(skillBackupsOf(home, 'codex', 'faber-discuss'), []);
  }));
}

for (const mode of ['managed store', 'managed skills tree', 'unowned templates']) {
  test(`AC-135: a skill alias through replaced ${mode} refuses before any change`, withHome((home) => {
    const tree = mode === 'managed skills tree';
    const linkDev = mode === 'unowned templates';
    installEngines({ engines: [tree ? 'cursor' : 'claude-code'], userHome: home });
    const store = tree ? getSkillsTreeRoot(home) : getCanonicalRoot(home);
    const alias = path.join(linkDev ? path.join(store, 'templates') : store, 'local-notes');
    const external = path.join(home, 'external');
    customSkill(external);
    fs.symlinkSync(external, alias);
    const skill = path.join(home, '.codex', 'skills', 'faber-discuss');
    customSkill(skill);
    const notes = path.join(skill, 'notes');
    fs.symlinkSync(alias, notes);
    const before = snapshot(home);

    for (const dryRun of [true, false]) {
      assert.throws(() => installEngines({
        engines: ['codex'], userHome: home, linkDev, dryRun, _failAt: 'link',
      }), /notes.*points through.*installer replaces or removes/);
      assert.deepEqual(snapshot(home), before);
      assert.equal(fs.readlinkSync(notes), alias);
      assert.equal(fs.readFileSync(path.join(notes, 'notes.txt'), 'utf8'), 'sibling note\n');
    }
  }));
}
