// Feature 10 (docs/features/10-agents-md-scaffold): AGENTS.md scaffold in init and the faber-init-agents skill.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { spawnSync } from 'node:child_process';
import { PACKAGE_ROOT } from '../src/installer.mjs';
import { applyAgentsScaffold, planAgentsScaffold } from '../src/scaffold.mjs';

const CLI = path.join(PACKAGE_ROOT, 'src', 'cli.mjs');
const PTY = path.join(PACKAGE_ROOT, 'tests', 'pty_drive.py');
const hasPty = process.platform !== 'win32' && spawnSync('python3', ['-c', 'import pty'], { stdio: 'ignore' }).status === 0;
const read = (p) => fs.readFileSync(p, 'utf8');
const TEMPLATE = read(path.join(PACKAGE_ROOT, 'templates', 'agents.md'));

function tmp(prefix) {
  return fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), prefix)));
}

// A throwaway home plus a throwaway Git repository; returns helpers bound to both.
function fixture(fn) {
  return () => {
    const home = tmp('faber-ags-home-');
    const repo = tmp('faber-ags-repo-');
    fs.mkdirSync(path.join(repo, '.git'));
    const env = { ...process.env, HOME: home, FABER_USER_HOME: home, NO_COLOR: '1' };
    const cli = (args, cwd = repo) => {
      const res = spawnSync(process.execPath, [CLI, ...args], { env, cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
      return { code: res.status, out: `${res.stdout}${res.stderr}` };
    };
    const pty = (args, steps, cwd = repo) => {
      const res = spawnSync('python3', [PTY, JSON.stringify(steps), process.execPath, CLI, ...args], { env, cwd, encoding: 'utf8' });
      return { code: res.status, out: res.stdout + res.stderr };
    };
    try {
      return fn({ home, repo, cli, pty });
    } finally {
      fs.rmSync(home, { recursive: true, force: true });
      fs.rmSync(repo, { recursive: true, force: true });
    }
  };
}

const INIT = ['init', '--engine', 'codex', '--pins', 'none'];
const SCAFFOLD = [...INIT, '--scaffold-agents'];

test('AGS-01: the template has the five sections in order, no frontmatter and the scaffold marker', () => {
  assert.ok(TEMPLATE.startsWith('<!-- faber-init-agents: scaffold -->\n'));
  assert.doesNotMatch(TEMPLATE, /^---/m);
  const headings = [...TEMPLATE.matchAll(/^## (.+)$/gm)].map((m) => m[1]);
  assert.deepEqual(headings, ['Project', 'Map', 'Gates', 'Rules', 'Working here']);
});

test('AGS-02: --scaffold-agents creates AGENTS.md and a one-line CLAUDE.md', fixture(({ repo, cli }) => {
  const res = cli(SCAFFOLD);
  assert.equal(res.code, 0, res.out);
  assert.equal(read(path.join(repo, 'AGENTS.md')), TEMPLATE);
  assert.equal(read(path.join(repo, 'CLAUDE.md')), '@AGENTS.md\n');
  assert.match(res.out, /Created .*AGENTS\.md/);
}));

test('AGS-03: existing files are left byte for byte as they were', fixture(({ repo, cli }) => {
  fs.writeFileSync(path.join(repo, 'AGENTS.md'), 'mine\r\n');
  fs.writeFileSync(path.join(repo, 'CLAUDE.md'), 'also mine\n@AGENTS.md\n');
  const res = cli(SCAFFOLD);
  assert.equal(res.code, 0, res.out);
  assert.equal(read(path.join(repo, 'AGENTS.md')), 'mine\r\n');
  assert.equal(read(path.join(repo, 'CLAUDE.md')), 'also mine\n@AGENTS.md\n');
  assert.match(res.out, /Skipped .*AGENTS\.md/);
  assert.match(res.out, /Skipped .*CLAUDE\.md/);
}));

test('AGS-04: with only AGENTS.md present, only CLAUDE.md is created', fixture(({ repo, cli }) => {
  fs.writeFileSync(path.join(repo, 'AGENTS.md'), 'mine\n');
  assert.equal(cli(SCAFFOLD).code, 0);
  assert.equal(read(path.join(repo, 'AGENTS.md')), 'mine\n');
  assert.equal(read(path.join(repo, 'CLAUDE.md')), '@AGENTS.md\n');
}));

test('AGS-05: a CLAUDE.md without the import is kept and the line to add is printed', fixture(({ repo, cli }) => {
  fs.writeFileSync(path.join(repo, 'CLAUDE.md'), 'rules\n');
  const res = cli(SCAFFOLD);
  assert.equal(read(path.join(repo, 'CLAUDE.md')), 'rules\n');
  assert.match(res.out, /Add this line to it:\s+@AGENTS\.md/);
}));

test('AGS-06: a symlink at either path counts as existing', fixture(({ repo, cli }) => {
  const target = path.join(repo, 'missing-target');
  fs.symlinkSync(target, path.join(repo, 'CLAUDE.md'));
  const res = cli(SCAFFOLD);
  assert.equal(res.code, 0, res.out);
  assert.equal(fs.readlinkSync(path.join(repo, 'CLAUDE.md')), target);
  assert.equal(fs.existsSync(target), false);
  assert.match(res.out, /Skipped .*CLAUDE\.md/);
  assert.doesNotMatch(res.out, /Add this line/);
}));

test('AGS-07: run from a subfolder, the files go to the repository root', fixture(({ repo, cli }) => {
  const sub = path.join(repo, 'src', 'deep');
  fs.mkdirSync(sub, { recursive: true });
  assert.equal(cli(SCAFFOLD, sub).code, 0);
  assert.ok(fs.existsSync(path.join(repo, 'AGENTS.md')));
  assert.equal(fs.existsSync(path.join(sub, 'AGENTS.md')), false);
}));

test('AGS-08: --scaffold-agents outside a Git repository fails before installing anything', fixture(({ home, cli }) => {
  const outside = tmp('faber-ags-outside-');
  try {
    const res = cli(SCAFFOLD, outside);
    assert.notEqual(res.code, 0);
    assert.match(res.out, /inside a Git repository/);
    assert.equal(fs.existsSync(path.join(home, '.faber')), false);
    assert.deepEqual(fs.readdirSync(outside), []);
  } finally {
    fs.rmSync(outside, { recursive: true, force: true });
  }
}));

test('AGS-09: --preview with the flag lists the files and writes nothing', fixture(({ repo, cli }) => {
  const res = cli([...SCAFFOLD, '--preview']);
  assert.equal(res.code, 0, res.out);
  assert.match(res.out, /Would create .*AGENTS\.md/);
  assert.match(res.out, /Would create .*CLAUDE\.md/);
  assert.equal(fs.existsSync(path.join(repo, 'AGENTS.md')), false);
  assert.equal(fs.existsSync(path.join(repo, 'CLAUDE.md')), false);
}));

test('AGS-10: init --yes without the flag writes nothing into the repository', fixture(({ repo, cli }) => {
  assert.equal(cli(['init', '--yes', '--engine', 'codex', '--pins', 'none']).code, 0);
  assert.deepEqual(fs.readdirSync(repo).sort(), ['.git']);
}));

const SCREEN = 'create the agent entry files';

test('AGS-11: the interactive screen offers one unchecked item; Enter creates nothing', { skip: !hasPty }, fixture(({ repo, pty }) => {
  const res = pty(INIT, [[SCREEN, '\r']]);
  assert.equal(res.code, 0, res.out);
  assert.match(res.out, /\[ \] AGENTS\.md \+ CLAUDE\.md/);
  assert.deepEqual(fs.readdirSync(repo).sort(), ['.git']);
}));

test('AGS-11: choosing the item with Space creates both files', { skip: !hasPty }, fixture(({ repo, pty }) => {
  const res = pty(INIT, [[SCREEN, ' \r']]);
  assert.equal(res.code, 0, res.out);
  assert.equal(read(path.join(repo, 'AGENTS.md')), TEMPLATE);
  assert.equal(read(path.join(repo, 'CLAUDE.md')), '@AGENTS.md\n');
}));

test('AGS-19: no item is shown when both files exist', { skip: !hasPty }, fixture(({ repo, pty }) => {
  fs.writeFileSync(path.join(repo, 'AGENTS.md'), 'a\n');
  fs.writeFileSync(path.join(repo, 'CLAUDE.md'), '@AGENTS.md\n');
  const res = pty(INIT, []);
  assert.equal(res.code, 0, res.out);
  assert.doesNotMatch(res.out, new RegExp(SCREEN));
}));

test('AGS-20: no item is shown outside a Git repository', { skip: !hasPty }, fixture(({ pty }) => {
  const outside = tmp('faber-ags-outside-');
  try {
    const res = pty(INIT, [], outside);
    assert.equal(res.code, 0, res.out);
    assert.doesNotMatch(res.out, new RegExp(SCREEN));
  } finally {
    fs.rmSync(outside, { recursive: true, force: true });
  }
}));

test('AGS-21: cancelling the screen writes nothing, not even the skills', { skip: !hasPty }, fixture(({ home, repo, pty }) => {
  const res = pty(INIT, [[SCREEN, 'q']]);
  assert.equal(res.code, 0, res.out);
  assert.match(res.out, /Cancelled\. Nothing was modified\./);
  assert.deepEqual(fs.readdirSync(repo).sort(), ['.git']);
  assert.equal(fs.existsSync(path.join(home, '.faber')), false);
}));

test('AGS-22: a failed pins step leaves no repository file', fixture(({ home, repo, cli }) => {
  fs.mkdirSync(path.join(home, '.codex'), { recursive: true });
  fs.writeFileSync(
    path.join(home, '.codex', 'AGENTS.md'),
    '<!-- faber-spec:pins:start -->\nFaberSEP pinned rules (@fabersep/spec 0.0.0)\n',
  );
  const res = cli(['init', '--engine', 'codex', '--pins', 'docs', '--scaffold-agents']);
  assert.notEqual(res.code, 0, res.out);
  assert.deepEqual(fs.readdirSync(repo).sort(), ['.git']);
}));

test('AGS-23: a CLAUDE.md that is a directory is skipped without a crash or a hint', fixture(({ repo, cli }) => {
  fs.mkdirSync(path.join(repo, 'CLAUDE.md'));
  const res = cli(SCAFFOLD);
  assert.equal(res.code, 0, res.out);
  assert.ok(fs.statSync(path.join(repo, 'CLAUDE.md')).isDirectory());
  assert.doesNotMatch(res.out, /Add this line/);
}));

test('AGS-24: in a worktree (.git is a file) the files go to the worktree root', fixture(({ repo, cli }) => {
  const wt = path.join(repo, 'wt');
  fs.mkdirSync(path.join(wt, 'sub'), { recursive: true });
  fs.writeFileSync(path.join(wt, '.git'), 'gitdir: ../.git/worktrees/wt\n');
  assert.equal(cli(SCAFFOLD, path.join(wt, 'sub')).code, 0);
  assert.ok(fs.existsSync(path.join(wt, 'AGENTS.md')));
  assert.equal(fs.existsSync(path.join(repo, 'AGENTS.md')), false);
}));

test('AGS-25: a CRLF import line counts as importing', fixture(({ repo, cli }) => {
  fs.writeFileSync(path.join(repo, 'CLAUDE.md'), 'x\r\n@./AGENTS.md\r\n');
  const res = cli(SCAFFOLD);
  assert.doesNotMatch(res.out, /Add this line/);
  assert.equal(read(path.join(repo, 'CLAUDE.md')), 'x\r\n@./AGENTS.md\r\n');
}));

test('AGS-26: --scaffold-agents --preview outside a Git repository fails non-zero', fixture(({ cli }) => {
  const outside = tmp('faber-ags-outside-');
  try {
    const res = cli([...SCAFFOLD, '--preview'], outside);
    assert.notEqual(res.code, 0);
    assert.match(res.out, /inside a Git repository/);
  } finally {
    fs.rmSync(outside, { recursive: true, force: true });
  }
}));

test('AGS-28: an unreadable template writes nothing', fixture(({ repo }) => {
  const plan = planAgentsScaffold(repo);
  assert.throws(() => applyAgentsScaffold(plan, { templatePath: path.join(repo, 'no-such-template.md') }));
  assert.deepEqual(fs.readdirSync(repo).sort(), ['.git']);
}));

test('AGS-18: a file that appears between the plan and the write is not overwritten', fixture(({ repo }) => {
  const plan = planAgentsScaffold(repo);
  fs.writeFileSync(path.join(repo, 'AGENTS.md'), 'raced\n');
  const results = applyAgentsScaffold(plan);
  assert.equal(read(path.join(repo, 'AGENTS.md')), 'raced\n');
  assert.equal(results.find((r) => r.name === 'AGENTS.md').action, 'skip');
  assert.equal(read(path.join(repo, 'CLAUDE.md')), '@AGENTS.md\n');
}));

test('AGS-12 / AGS-31 / AGS-34: the skill is installed, listed by status and user-invoked only', fixture(({ home, cli }) => {
  const skill = read(path.join(PACKAGE_ROOT, 'skills', 'faber-init-agents', 'SKILL.md'));
  assert.match(skill, /^name: faber-init-agents$/m);
  const desc = skill.match(/^description: (.*)$/m)[1];
  assert.match(desc, /Use when the user runs faber-init-agents or asks for it by name/);
  assert.equal(cli(INIT).code, 0);
  assert.ok(fs.existsSync(path.join(home, '.codex', 'skills', 'faber-init-agents', 'SKILL.md')));
  assert.match(cli(['status']).out, /faber-init-agents/);
}));

test('AGS-15: the guide page, skills index, README and user guide list the skill', () => {
  assert.ok(fs.existsSync(path.join(PACKAGE_ROOT, 'docs', 'skills', 'faber-init-agents.md')));
  for (const f of ['docs/skills/README.md', 'README.md', 'docs/guide.md']) {
    assert.match(read(path.join(PACKAGE_ROOT, f)), /faber-init-agents/, f);
  }
});

test('AGS-16: the skill and the agents template declare no pin', () => {
  assert.doesNotMatch(read(path.join(PACKAGE_ROOT, 'skills', 'faber-init-agents', 'SKILL.md')), /pin-id/);
  assert.equal(fs.existsSync(path.join(PACKAGE_ROOT, 'templates', 'agents.pin.md')), false);
});

test('AGS-17 / AGS-33: uninstall leaves scaffolded files and its note names them', fixture(({ repo, cli }) => {
  assert.equal(cli(SCAFFOLD).code, 0);
  const res = cli(['uninstall']);
  assert.match(res.out, /AGENTS\.md and CLAUDE\.md in your repositories were not touched/);
  assert.ok(fs.existsSync(path.join(repo, 'AGENTS.md')));
  assert.ok(fs.existsSync(path.join(repo, 'CLAUDE.md')));
}));

test('AGS-32: features 02 and 06 carry the opt-in carve-out', () => {
  const dir = path.join(PACKAGE_ROOT, 'docs', 'features');
  const f02 = read(path.join(dir, '02-cli-installer-and-cross-model-discuss', 'prd.md'));
  const f06 = read(path.join(dir, '06-pins', 'prd.md'));
  assert.match(f02, /NG-02:\*\*[^\n]*--scaffold-agents/);
  assert.match(f06, /NG-04:\*\*[^\n]*10-agents-md-scaffold/);
});

test('AGS-27: a repository docs/templates/agents.md replaces the shipped template for the scaffold', fixture(({ repo, cli }) => {
  fs.mkdirSync(path.join(repo, 'docs', 'templates'), { recursive: true });
  fs.writeFileSync(path.join(repo, 'docs', 'templates', 'agents.md'), '# own template\n');
  assert.equal(cli(SCAFFOLD).code, 0);
  assert.equal(read(path.join(repo, 'AGENTS.md')), '# own template\n');
}));
