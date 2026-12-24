// Plain skill names in per-skill tools (feature 02 AC-118..AC-129): Codex and Cursor link
// into ~/.faber/spec-skills/, a tree with no plugin manifest above it. Every case runs in
// its own throwaway home with both HOME and FABER_USER_HOME pointing at it.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as crypto from 'node:crypto';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
import {
  META_FILENAME,
  PACKAGE_ROOT,
  getCanonicalRoot,
  getPackageVersion,
  getSkillNames,
  getSkillsTreeRoot,
  getStatus,
  installEngines,
} from '../src/installer.mjs';

const CLI = path.join(PACKAGE_ROOT, 'src', 'cli.mjs');
const PTY = path.join(PACKAGE_ROOT, 'tests', 'pty_drive.py');
const SKILLS = getSkillNames(PACKAGE_ROOT);
const PER_SKILL = ['codex', 'cursor'];
const hasPty = process.platform !== 'win32' && spawnSync('python3', ['-c', 'import pty'], { stdio: 'ignore' }).status === 0;

function makeHome() {
  return fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'faber-spec-tree-')));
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

function envFor(home) {
  return { ...process.env, HOME: home, FABER_USER_HOME: home, NO_COLOR: '1' };
}

function runCli(home, args) {
  const res = spawnSync(process.execPath, [CLI, ...args], { env: envFor(home), encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
  return { code: res.status, out: `${res.stdout}${res.stderr}` };
}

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
  if (fs.existsSync(root)) walk(root);
  return out;
}

function toolSkill(home, tool, name) {
  return path.join(home, `.${tool}`, 'skills', name);
}

function treeSkill(home, name) {
  return path.join(getSkillsTreeRoot(home), 'skills', name);
}

function addLocalPack(home) {
  const pack = path.join(getCanonicalRoot(home), 'standards', 'topics', 'zz-local.md');
  fs.mkdirSync(path.dirname(pack), { recursive: true });
  fs.writeFileSync(pack, '# local pack\n');
  return pack;
}

function unownedTree(home) {
  const tree = getSkillsTreeRoot(home);
  fs.mkdirSync(tree, { recursive: true });
  fs.writeFileSync(path.join(tree, 'note.txt'), 'user note\n');
  return tree;
}

function backupsOf(p) {
  const dir = path.dirname(p);
  return fs.existsSync(dir) ? fs.readdirSync(dir).filter((n) => n.startsWith(`${path.basename(p)}.bak.`)) : [];
}

test('AC-118: per-skill links resolve into a tree with no plugin manifest above them', withHome((home) => {
  for (const d of ['.codex', '.cursor', '.claude', '.gemini']) fs.mkdirSync(path.join(home, d));
  const res = runCli(home, ['init', '--yes', '--pins', 'none']);
  assert.equal(res.code, 0, res.out);
  for (const tool of PER_SKILL) {
    for (const name of SKILLS) {
      const real = fs.realpathSync(toolSkill(home, tool, name));
      assert.equal(real, treeSkill(home, name));
      for (let dir = real; dir !== path.dirname(dir); dir = path.dirname(dir)) {
        assert.equal(fs.existsSync(path.join(dir, 'plugin.json')), false, `plugin.json above ${real} in ${dir}`);
        assert.equal(fs.existsSync(path.join(dir, '.claude-plugin')), false, `.claude-plugin above ${real} in ${dir}`);
      }
    }
  }
  const store = getCanonicalRoot(home);
  assert.equal(fs.realpathSync(path.join(home, '.claude', 'skills', 'faber-spec')), store);
  assert.equal(fs.realpathSync(path.join(home, '.gemini', 'config', 'plugins', 'faber-spec')), store);
}));

// Renders Codex's model-visible prompt (no model call) for a home where only Codex is set up.
function codexCatalog(home) {
  return spawnSync('codex', ['debug', 'prompt-input'], {
    cwd: home,
    env: { ...envFor(home), CODEX_HOME: path.join(home, '.codex') },
    encoding: 'utf8',
    timeout: 60_000,
  });
}

const hasCodex = spawnSync('codex', ['--version'], { stdio: 'ignore' }).status === 0;

test('AC-119: Codex lists the installed skills without a faber-spec: prefix', { skip: hasCodex ? false : 'no Codex CLI on this machine' }, (t) =>
  withHome((home) => {
    fs.mkdirSync(path.join(home, '.codex'));
    fs.writeFileSync(path.join(home, '.codex', 'config.toml'), '');
    const res = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
    assert.equal(res.code, 0, res.out);
    const render = codexCatalog(home);
    if (render.status !== 0) {
      // Reported as skipped, never as a pass: this Codex could not render its prompt offline.
      t.skip(`codex debug prompt-input failed (status ${render.status}): ${String(render.stderr || render.error || '').trim().slice(0, 200)}`);
      return;
    }
    assert.match(render.stdout, /faber-pr-review: \(file: /);
    assert.doesNotMatch(render.stdout, /faber-spec:faber-/);
  })(),
);

test('AC-132: Codex discovers the shipped copy only and keeps an inactive backup after uninstall', {
  skip: hasCodex ? false : 'no Codex CLI on this machine',
}, withHome((home) => {
  const skill = toolSkill(home, 'codex', 'faber-pr-review');
  fs.mkdirSync(skill, { recursive: true });
  fs.writeFileSync(path.join(home, '.codex', 'config.toml'), '');
  const original = '---\nname: faber-pr-review\ndescription: Independent test skill\n---\n';
  fs.writeFileSync(path.join(skill, 'SKILL.md'), original);
  const [entry] = installEngines({ engines: ['codex'], userHome: home }).results[0].backups;
  const installed = codexCatalog(home);
  assert.equal(installed.status, 0, installed.stderr || installed.error);
  const listings = [...installed.stdout.matchAll(/(?:^|\\n|\n)- ([^\s]*faber-pr-review): \(file: ([^)]+)\)/g)];
  assert.equal(listings.length, 1, listings.map(([line]) => line).join('\n'));
  const [, name, listedFile] = listings[0];
  assert.equal(name, 'faber-pr-review');
  const rooted = listedFile.match(/^(r\d+)\/(.*)$/);
  const roots = new Map([...installed.stdout.matchAll(/- `(r\d+)` = `([^`]+)`/g)].map(([, alias, directory]) => [alias, directory]));
  if (rooted) assert.ok(roots.has(rooted[1]), `Missing Codex skill root ${rooted[1]}`);
  const file = rooted ? path.join(roots.get(rooted[1]), rooted[2]) : listedFile;
  assert.equal(fs.realpathSync(file), path.join(treeSkill(home, 'faber-pr-review'), 'SKILL.md'));
  assert.doesNotMatch(installed.stdout, /Independent test skill/);

  assert.equal(runCli(home, ['uninstall', '--engine', 'codex']).code, 0);
  const removed = codexCatalog(home);
  assert.equal(removed.status, 0, removed.stderr || removed.error);
  assert.doesNotMatch(removed.stdout, /faber-pr-review: \(file: /);
  assert.equal(fs.readFileSync(path.join(entry.to, 'skill', 'SKILL.md'), 'utf8'), original);
}));

test('AC-120: skills linked for Codex reach the store, including a local standards pack', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  addLocalPack(home);
  installEngines({ engines: ['codex'], userHome: home });
  const store = getCanonicalRoot(home);
  const skillDir = fs.realpathSync(toolSkill(home, 'codex', 'faber-standards'));
  assert.ok(fs.existsSync(path.join(skillDir, '..', '..', 'standards', 'topics', 'zz-local.md')));
  for (const name of SKILLS) {
    const real = fs.realpathSync(toolSkill(home, 'codex', name));
    assert.equal(fs.realpathSync(path.join(real, '..', '..', 'rules')), path.join(store, 'rules'));
    assert.equal(fs.realpathSync(path.join(real, '..', '..', 'templates')), path.join(store, 'templates'));
  }
  const out = JSON.parse(
    execFileSync(process.execPath, [path.join(toolSkill(home, 'codex', 'faber-standards'), 'resolve.mjs'), '--root', home, 'app.js'], {
      encoding: 'utf8',
      env: envFor(home),
    }),
  );
  assert.equal(fs.realpathSync(out.standards_root), path.join(store, 'standards'));
}));

test('AC-121: links made by the previous layout are installed, previewed as relinks and relinked without backups', withHome((home) => {
  installEngines({ engines: PER_SKILL, userHome: home });
  // The previous release linked each skill straight into the store and had no tree.
  const store = getCanonicalRoot(home);
  for (const tool of PER_SKILL) {
    for (const name of SKILLS) {
      const p = toolSkill(home, tool, name);
      fs.unlinkSync(p);
      fs.symlinkSync(path.join(store, 'skills', name), p);
    }
  }
  fs.rmSync(getSkillsTreeRoot(home), { recursive: true });

  const st = getStatus({ userHome: home });
  for (const tool of PER_SKILL) {
    const e = st.engines.find((x) => x.id === tool);
    assert.equal(e.installed, true);
    assert.equal(e.installedSkills.length, SKILLS.length);
  }
  const preview = runCli(home, ['init', '--engine', 'codex,cursor', '--preview', '--pins', 'none']);
  assert.equal(preview.code, 0, preview.out);
  assert.match(preview.out, new RegExp(`would relink ${SKILLS.length} skills`));
  assert.doesNotMatch(preview.out, /would back up/);

  const res = runCli(home, ['init', '--engine', 'codex,cursor', '--pins', 'none']);
  assert.equal(res.code, 0, res.out);
  for (const tool of PER_SKILL) {
    for (const name of SKILLS) assert.equal(fs.realpathSync(toolSkill(home, tool, name)), treeSkill(home, name));
    assert.deepEqual(fs.readdirSync(path.join(home, `.${tool}`, 'skills')).filter((n) => n.includes('.bak.')), []);
  }
}));

test('AC-122: an unowned per-skill tree is reported, kept, previewed and backed up', withHome((home) => {
  fs.mkdirSync(path.join(home, '.codex'));
  const tree = unownedTree(home);

  const status = runCli(home, ['status']);
  assert.match(status.out, /Per-skill tree: .*spec-skills \(not managed/);
  for (const args of [['uninstall'], ['init', '--undo']]) {
    const res = runCli(home, args);
    assert.equal(res.code, 0, res.out);
    assert.match(res.out, /Kept .*spec-skills: it holds files FaberSEP Spec did not create/);
    assert.equal(fs.readFileSync(path.join(tree, 'note.txt'), 'utf8'), 'user note\n');
  }
  const before = snapshot(home);
  const preview = runCli(home, ['init', '--engine', 'codex', '--preview', '--pins', 'none']);
  assert.equal(preview.code, 0, preview.out);
  assert.match(preview.out, /would back up .*spec-skills -> .*spec-skills\.bak\./);
  assert.deepEqual(snapshot(home), before);

  const res = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.equal(res.code, 0, res.out);
  const [bak] = backupsOf(tree);
  assert.ok(bak, res.out);
  assert.equal(fs.readFileSync(path.join(home, '.faber', bak, 'note.txt'), 'utf8'), 'user note\n');
  assert.equal(fs.realpathSync(toolSkill(home, 'codex', 'faber-discuss')), treeSkill(home, 'faber-discuss'));
}));

test('AC-123: the tree stays while a per-skill tool remains and goes with the last one', withHome((home) => {
  installEngines({ engines: ['codex', 'cursor', 'claude-code'], userHome: home });
  const pack = addLocalPack(home);
  const tree = getSkillsTreeRoot(home);

  let res = runCli(home, ['uninstall', '--engine', 'codex']);
  assert.equal(res.code, 0, res.out);
  assert.equal(fs.realpathSync(toolSkill(home, 'cursor', 'faber-discuss')), treeSkill(home, 'faber-discuss'));

  res = runCli(home, ['uninstall', '--engine', 'cursor']);
  assert.equal(res.code, 0, res.out);
  assert.match(res.out, /Removed per-skill tree: .*spec-skills/);
  assert.equal(fs.existsSync(tree), false);
  assert.equal(fs.readFileSync(pack, 'utf8'), '# local pack\n');
  assert.equal(fs.realpathSync(path.join(home, '.claude', 'skills', 'faber-spec')), getCanonicalRoot(home));
}));

test('AC-123: unticking the per-skill tools in interactive init removes the tree and keeps Claude Code', { skip: !hasPty }, withHome((home) => {
  installEngines({ engines: ['claude-code', 'codex', 'cursor'], userHome: home });
  const pack = addLocalPack(home);
  // Tool list order: Claude Code, Codex, Cursor. Untick the last two and confirm.
  const res = spawnSync('python3', [PTY, JSON.stringify([['Select AI coding tools', '\x1b[B \x1b[B \r']]), process.execPath, CLI, 'init', '--pins', 'none'], {
    cwd: home,
    env: envFor(home),
    encoding: 'utf8',
  });
  assert.equal(res.status, 0, res.stdout + res.stderr);
  assert.match(res.stdout, /Removed per-skill tree: .*spec-skills/);
  assert.equal(fs.existsSync(getSkillsTreeRoot(home)), false);
  assert.equal(fs.existsSync(toolSkill(home, 'codex', 'faber-discuss')), false);
  assert.equal(fs.readFileSync(pack, 'utf8'), '# local pack\n');
  assert.equal(fs.realpathSync(path.join(home, '.claude', 'skills', 'faber-spec')), getCanonicalRoot(home));
}));

for (const failAt of ['tree-stage', 'tree-backup', 'tree-publish']) {
  for (const kind of ['managed', 'unowned']) {
    test(`AC-124: a ${failAt} failure with a ${kind} tree restores the tree, its links and the store`, withHome((home) => {
      installEngines({ engines: ['codex'], userHome: home });
      if (kind === 'unowned') {
        fs.rmSync(getSkillsTreeRoot(home), { recursive: true });
        unownedTree(home);
      }
      const before = snapshot(home);
      assert.throws(() => installEngines({ engines: ['codex'], userHome: home, _failAt: failAt }), /simulated .*restored too/);
      assert.deepEqual(snapshot(home), before);
    }));
  }
}

test('AC-125: a plugin-only init leaves an unowned tree alone and refreshes an owned one', withHome((home) => {
  const first = path.join(home, 'first');
  const second = path.join(home, 'second');
  fs.mkdirSync(path.join(first, '.claude'), { recursive: true });
  const tree = unownedTree(first);
  const before = snapshot(tree);
  let res = runCli(first, ['init', '--engine', 'claude-code', '--pins', 'none']);
  assert.equal(res.code, 0, res.out);
  assert.deepEqual(snapshot(tree), before);
  assert.deepEqual(backupsOf(tree), []);

  installEngines({ engines: ['codex', 'claude-code'], userHome: second });
  const metaPath = path.join(getSkillsTreeRoot(second), META_FILENAME);
  fs.writeFileSync(metaPath, JSON.stringify({ name: '@fabersep/spec', version: '0.0.1' }));
  fs.writeFileSync(path.join(treeSkill(second, 'faber-discuss'), 'SKILL.md'), 'old copy\n');
  res = runCli(second, ['init', '--engine', 'claude-code', '--pins', 'none']);
  assert.equal(res.code, 0, res.out);
  assert.equal(JSON.parse(fs.readFileSync(metaPath, 'utf8')).version, getPackageVersion());
  assert.equal(
    fs.readFileSync(path.join(treeSkill(second, 'faber-discuss'), 'SKILL.md'), 'utf8'),
    fs.readFileSync(path.join(PACKAGE_ROOT, 'skills', 'faber-discuss', 'SKILL.md'), 'utf8'),
  );
}));

test('AC-126: status reports tree-based installs as installed and not linked, and the tree state', withHome((home) => {
  const a = path.join(home, 'a');
  const b = path.join(home, 'b');
  const c = path.join(home, 'c');
  installEngines({ engines: PER_SKILL, userHome: a });
  installEngines({ engines: ['claude-code'], userHome: b });
  fs.mkdirSync(c);
  unownedTree(c);

  const st = getStatus({ userHome: a });
  for (const tool of PER_SKILL) {
    const e = st.engines.find((x) => x.id === tool);
    assert.equal(e.installed, true);
    assert.equal(e.linked, false);
  }
  assert.equal(st.linkedRoot, null);
  assert.equal(st.skillsTreeState, 'managed');
  assert.match(runCli(a, ['status']).out, /Per-skill tree: .*spec-skills \(managed\)/);
  assert.equal(getStatus({ userHome: b }).skillsTreeState, 'absent');
  assert.equal(getStatus({ userHome: c }).skillsTreeState, 'unowned');
}));

test('AC-127: a dangling link to a retired skill in an owned tree is removed, one into an unowned tree is kept', withHome((home) => {
  for (const args of [['init', '--engine', 'codex', '--pins', 'none'], ['uninstall', '--engine', 'codex']]) {
    const owned = path.join(home, `owned-${args[0]}`);
    installEngines({ engines: ['codex'], userHome: owned });
    const old = toolSkill(owned, 'codex', 'faber-old');
    fs.symlinkSync(treeSkill(owned, 'faber-old'), old);
    const res = runCli(owned, args);
    assert.equal(res.code, 0, res.out);
    assert.equal(fs.existsSync(old) || fs.lstatSync(old, { throwIfNoEntry: false }) !== undefined, false, args.join(' '));

    const foreign = path.join(home, `foreign-${args[0]}`);
    fs.mkdirSync(path.join(foreign, '.codex', 'skills'), { recursive: true });
    unownedTree(foreign);
    const kept = toolSkill(foreign, 'codex', 'faber-old');
    fs.symlinkSync(treeSkill(foreign, 'faber-old'), kept);
    const res2 = runCli(foreign, args);
    assert.equal(res2.code, 0, res2.out);
    assert.equal(fs.lstatSync(kept).isSymbolicLink(), true, args.join(' '));
  }
}));

test('AC-128: where links are denied, the tree holds marked copies of the store and skills still reach them', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  addLocalPack(home);
  const res = installEngines({ engines: ['codex'], userHome: home, _denyLinks: true });
  assert.equal(res.skillsTree.shared, 'copy');
  assert.equal(res.results[0].method, 'copy');
  const tree = getSkillsTreeRoot(home);
  for (const rel of ['rules', 'templates', 'standards']) {
    const p = path.join(tree, rel);
    assert.equal(fs.lstatSync(p).isDirectory(), true, rel);
    assert.equal(JSON.parse(fs.readFileSync(path.join(p, META_FILENAME), 'utf8')).name, '@fabersep/spec');
  }
  assert.ok(fs.existsSync(path.join(tree, 'standards', 'topics', 'zz-local.md')));
  for (const name of SKILLS) {
    assert.ok(fs.existsSync(path.join(treeSkill(home, name), '..', '..', 'templates', 'feature-prd.md')), name);
  }
}));

test('AC-129: a user link through the tree to outside content blocks replacing or removing the tree', withHome((home) => {
  installEngines({ engines: ['codex'], userHome: home });
  fs.mkdirSync(path.join(home, '.cursor', 'skills'), { recursive: true });
  const mine = path.join(home, 'my-skills');
  fs.mkdirSync(path.join(mine, 'faber-discuss'), { recursive: true });
  fs.writeFileSync(path.join(mine, 'faber-discuss', 'SKILL.md'), 'mine\n');
  fs.symlinkSync(mine, path.join(getSkillsTreeRoot(home), 'mine'));
  const userLink = toolSkill(home, 'cursor', 'faber-discuss');
  fs.symlinkSync(path.join(getSkillsTreeRoot(home), 'mine', 'faber-discuss'), userLink);
  for (const args of [['init', '--engine', 'codex', '--pins', 'none'], ['uninstall']]) {
    const before = snapshot(home);
    const res = runCli(home, args);
    assert.notEqual(res.code, 0, `${args.join(' ')}: ${res.out}`);
    assert.match(res.out, /points through .*spec-skills/);
    assert.deepEqual(snapshot(home), before, args.join(' '));
    assert.equal(fs.realpathSync(userLink), path.join(mine, 'faber-discuss'));
  }
}));

test('AC-11, AC-127: retired skills are cleaned through a tool skills folder that is itself a link', withHome((home) => {
  for (const args of [['init', '--engine', 'codex', '--pins', 'none'], ['uninstall', '--engine', 'codex']]) {
    const h = path.join(home, args[0]);
    const real = path.join(h, 'dotfiles', 'codex-skills');
    fs.mkdirSync(real, { recursive: true });
    fs.mkdirSync(path.join(h, '.codex'));
    fs.symlinkSync(real, path.join(h, '.codex', 'skills'));
    installEngines({ engines: ['codex'], userHome: h });
    const old = path.join(real, 'faber-old');
    fs.symlinkSync(treeSkill(h, 'faber-old'), old);
    const res = runCli(h, args);
    assert.equal(res.code, 0, res.out);
    assert.equal(fs.lstatSync(old, { throwIfNoEntry: false }), undefined, args.join(' '));
  }
}));

test('AC-130: a plugin manifest above the tree is named in preview, init and status', withHome((home) => {
  fs.mkdirSync(path.join(home, '.codex'));
  const manifest = path.join(home, '.claude-plugin', 'plugin.json');
  fs.mkdirSync(path.dirname(manifest));
  fs.writeFileSync(manifest, '{"name":"mine"}\n');
  const warning = new RegExp(`${manifest.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')} sits above the per-skill tree`);
  const preview = runCli(home, ['init', '--engine', 'codex', '--preview', '--pins', 'none']);
  assert.match(preview.out, warning);
  const res = runCli(home, ['init', '--engine', 'codex', '--pins', 'none']);
  assert.equal(res.code, 0, res.out);
  assert.match(res.out, warning);
  assert.match(runCli(home, ['status']).out, warning);
  for (const name of SKILLS) assert.equal(fs.realpathSync(toolSkill(home, 'codex', name)), treeSkill(home, name));
}));

for (const failAt of ['tree-cleanup', 'store-cleanup']) {
  test(`AC-131: a ${failAt} failure after publishing keeps the new store and tree and reports the leftover`, withHome((home) => {
    installEngines({ engines: ['codex'], userHome: home });
    const tree = getSkillsTreeRoot(home);
    const store = getCanonicalRoot(home);
    fs.writeFileSync(path.join(tree, META_FILENAME), JSON.stringify({ name: '@fabersep/spec', version: '0.0.1' }));
    const res = installEngines({ engines: ['codex'], userHome: home, _failAt: failAt });
    assert.equal(res.leftovers.length, 1);
    assert.ok(fs.existsSync(res.leftovers[0]), res.leftovers[0]);
    assert.ok(path.basename(res.leftovers[0]).startsWith(failAt === 'tree-cleanup' ? 'spec-skills.previous' : 'spec.previous'));
    assert.equal(JSON.parse(fs.readFileSync(path.join(tree, META_FILENAME), 'utf8')).version, getPackageVersion());
    assert.equal(JSON.parse(fs.readFileSync(path.join(store, META_FILENAME), 'utf8')).version, getPackageVersion());
    for (const name of SKILLS) assert.equal(fs.realpathSync(toolSkill(home, 'codex', name)), treeSkill(home, name));
  }));
}
