// Feature 06 pins: scenarios PIN-01..PIN-52 (docs/features/06-pins/acceptance_criteria.md).
import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { execFileSync } from 'node:child_process';
import { PACKAGE_ROOT, getCanonicalRoot, getPackageVersion } from '../src/installer.mjs';
import {
  GLOBAL_NOTE,
  PINS_END,
  PINS_START,
  PIN_TEXT_LIMIT,
  PIN_TOTAL_LIMIT,
  loadCatalog,
  pinLine,
  pinText,
  shippedPins,
} from '../src/pins.mjs';
import { PINS_DOCS_URL, initPinsPrompt } from '../src/pins-cli.mjs';

const CLI = path.join(PACKAGE_ROOT, 'src', 'cli.mjs');
const VERSION = getPackageVersion();
const OLD = '0.0.1';
const CATALOG = loadCatalog(PACKAGE_ROOT);
const PINS = shippedPins(CATALOG);
const pinById = (id) => PINS.find((p) => p.id === id);

function makeHome() {
  return fs.mkdtempSync(path.join(os.tmpdir(), 'faber-pins-test-'));
}

function withHome(fn) {
  const home = makeHome();
  try {
    return fn(home);
  } finally {
    fs.rmSync(home, { recursive: true, force: true });
  }
}

function cli(home, args) {
  const env = { ...process.env, FABER_USER_HOME: home, NO_COLOR: '1' };
  try {
    const out = execFileSync(process.execPath, [CLI, ...args], { env, encoding: 'utf8', stdio: 'pipe' });
    return { code: 0, out };
  } catch (err) {
    return { code: err.status, out: `${err.stdout || ''}${err.stderr || ''}` };
  }
}

function install(home, engines) {
  for (const e of engines) {
    const dir = { 'claude-code': '.claude', antigravity: '.gemini', codex: '.codex', cursor: '.cursor' }[e];
    fs.mkdirSync(path.join(home, dir), { recursive: true });
  }
  const res = cli(home, ['init', '--yes', '--engine', engines.join(',')]);
  assert.equal(res.code, 0, res.out);
  return res;
}

const claudeMd = (home) => path.join(home, '.claude', 'CLAUDE.md');
const geminiMd = (home) => path.join(home, '.gemini', 'GEMINI.md');
const codexMd = (home) => path.join(home, '.codex', 'AGENTS.md');
const read = (p) => fs.readFileSync(p, 'utf8');

function blockOf(file) {
  if (!fs.existsSync(file)) return null;
  const t = read(file);
  const s = t.indexOf(PINS_START);
  if (s === -1) return null;
  return t.slice(s, t.indexOf(PINS_END) + PINS_END.length).split(/\r?\n/);
}

function pinIdsIn(file) {
  const b = blockOf(file);
  if (!b) return [];
  return b.map((l) => l.match(/^- \[([a-z0-9-]+)\]/)).filter(Boolean).map((m) => m[1]);
}

function makeRepo(home, { claude } = {}) {
  const repo = path.join(home, 'work', 'shop');
  fs.mkdirSync(path.join(repo, '.git'), { recursive: true });
  if (claude !== undefined) fs.writeFileSync(path.join(repo, 'CLAUDE.md'), claude, 'utf8');
  return repo;
}

function block({ version, global = true, lines }) {
  return [PINS_START, `FaberSEP pinned rules (@fabersep/spec ${version})`, ...(global ? [GLOBAL_NOTE] : []), ...lines, PINS_END].join('\n');
}

// ---------------------------------------------------------------- Group A

test('PIN-01: every shipped pin is within the length limit', () => {
  assert.ok(PINS.length > 0);
  for (const p of PINS) assert.ok(pinText(p).length <= PIN_TEXT_LIMIT, `${p.id}: ${pinText(p).length} chars`);
});

test('PIN-02: all shipped pins together stay within the total limit', () => {
  const total = PINS.reduce((n, p) => n + pinText(p).length, 0);
  assert.ok(total <= PIN_TOTAL_LIMIT, `total ${total}`);
});

test('PIN-03: every shipped pin declares a condition and a rule, and its line starts with the condition', () => {
  for (const p of PINS) {
    assert.ok(p.condition.trim().length > 0, `${p.id} condition`);
    assert.ok(p.rule.trim().length > 0, `${p.id} rule`);
    assert.ok(pinLine(p).startsWith(`- [${p.id}] ${p.condition}`));
  }
});

test('PIN-04: shipped pins contain no home-folder paths, e-mail addresses or secrets', () => {
  const texts = PINS.map(pinText);
  for (const t of texts) {
    assert.ok(!/\/Users\/|\/home\/|C:\\Users\\/.test(t), t);
    assert.ok(!/[\w.+-]+@[\w-]+\.[\w.]+/.test(t), t);
  }
  const script =
    'import sys,json; sys.path.insert(0, sys.argv[1]); from discuss_log import redact_text; ' +
    'print(sum(redact_text(t)[1] for t in json.load(sys.stdin)))';
  const masked = execFileSync('python3', ['-c', script, path.join(PACKAGE_ROOT, 'skills', 'faber-discuss')], {
    input: JSON.stringify(texts),
    encoding: 'utf8',
  }).trim();
  assert.equal(masked, '0');
});

test('PIN-05: the four first pins ship with their IDs and sources', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const data = JSON.parse(cli(home, ['pins', '--json']).out);
    const pinned = data.entries.filter((e) => e.pin).map((e) => [e.pin.id, e.source]);
    assert.deepEqual(pinned, [
      ['new-feature', 'faber-new-feature'],
      ['standards', 'faber-standards'],
      ['docs', 'rules/documentation-rules.md'],
      ['release', 'rules/release-rules.md'],
    ]);
  }));

test('PIN-06: skills that only matter while they run ship without a pin', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const out = cli(home, ['pins']).out.split('\n');
    for (const name of ['faber-init-arch', 'faber-init-prd', 'faber-extract-features', 'faber-pr-review', 'faber-pr-review-and-fix', 'faber-discuss']) {
      const i = out.findIndex((l) => l.startsWith(`${name}  `));
      assert.ok(i >= 0, name);
      assert.equal(out[i + 1].trim(), 'pin: —', name);
    }
  }));

// ---------------------------------------------------------------- Group B

test('PIN-07: pins before any install is refused', () =>
  withHome((home) => {
    const res = cli(home, ['pins', 'on', 'docs']);
    assert.notEqual(res.code, 0);
    assert.match(res.out, /faber-spec init/);
    assert.deepEqual(fs.readdirSync(home), []);
  }));

test('PIN-08: repository reset works without an install', () =>
  withHome((home) => {
    const repo = makeRepo(home);
    fs.writeFileSync(path.join(repo, 'AGENTS.md'), `# Shop\n\n${block({ version: VERSION, global: false, lines: [pinLine(pinById('docs'))] })}\n`);
    const res = cli(home, ['pins', 'reset', 'all', '--repo', repo]);
    assert.equal(res.code, 0, res.out);
    const t = read(path.join(repo, 'AGENTS.md'));
    assert.ok(!t.includes(PINS_START) && !t.includes(PINS_END));
    assert.equal(t, '# Shop\n');
  }));

test('PIN-09: the engine option narrows the target tools', () =>
  withHome((home) => {
    install(home, ['claude-code', 'antigravity']);
    assert.equal(cli(home, ['pins', 'on', 'docs', '--engine', 'claude-code']).code, 0);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['docs']);
    assert.equal(blockOf(geminiMd(home)), null);
  }));

test('PIN-10: Cursor alone gets a notice for a global pin', () =>
  withHome((home) => {
    install(home, ['cursor']);
    const res = cli(home, ['pins', 'on', 'docs']);
    assert.equal(res.code, 0);
    assert.match(res.out, /Cursor keeps its global rules in its app settings/);
    for (const f of [claudeMd(home), geminiMd(home), codexMd(home)]) assert.equal(fs.existsSync(f), false);
  }));

test('PIN-11: the list shows name, description, condition, rule and state', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'docs']);
    const out = cli(home, ['pins']).out;
    for (const e of CATALOG) {
      assert.ok(out.includes(`${e.name}  ${e.description}`), e.name);
      if (e.pin) {
        assert.ok(out.includes(`pin: ${e.pin.id} [${e.pin.id === 'docs' ? 'on' : 'off'}]`), e.pin.id);
        assert.ok(out.includes(`${e.pin.condition} ${e.pin.rule}`), e.pin.id);
      }
    }
  }));

test('PIN-12: the list ends with the block size', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'docs', 'release']);
    const lines = cli(home, ['pins']).out.trimEnd().split('\n');
    const last = lines[lines.length - 1];
    const size = read(claudeMd(home)).trimEnd().length;
    assert.match(last, /\(docs, release\)/);
    assert.ok(last.includes(`${size} characters, about ${Math.ceil(size / 4)} tokens`), last);
  }));

test('PIN-13: the list is available as JSON', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const data = JSON.parse(cli(home, ['pins', '--json']).out);
    for (const e of data.entries) {
      assert.ok('name' in e && 'description' in e && 'pin' in e && 'state' in e);
      if (e.pin) {
        assert.ok(e.pin.id && e.pin.condition && e.pin.rule);
        assert.equal(e.state, 'off');
      }
    }
  }));

test('PIN-14: disagreeing tools show state per tool', () =>
  withHome((home) => {
    install(home, ['claude-code', 'antigravity']);
    cli(home, ['pins', 'on', 'docs', '--engine', 'claude-code']);
    const out = cli(home, ['pins']).out;
    assert.ok(out.includes('pin: docs [on: claude-code; off: antigravity]'), out);
  }));

// ---------------------------------------------------------------- Group C

test('PIN-15: a first install turns no pin on', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    assert.ok(fs.existsSync(path.join(home, '.claude', 'skills', 'faber-spec', 'skills', 'faber-standards')));
    assert.equal(blockOf(claudeMd(home)), null);
  }));

test('PIN-16: a first install prints the pins hint', () =>
  withHome((home) => {
    const res = install(home, ['claude-code']);
    const hints = res.out.split('\n').filter((l) => /Pins .*available and all off.*faber-spec pins/.test(l));
    assert.equal(hints.length, 1, res.out);
  }));

test('PIN-17: turning one pin on writes only that pin', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'new-feature']);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['new-feature']);
  }));

test('PIN-18: turning all pins on writes every pin', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'all']);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['new-feature', 'standards', 'docs', 'release']);
  }));

test('PIN-19: turning one pin off removes only that pin', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'docs', 'release']);
    cli(home, ['pins', 'off', 'docs']);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['release']);
  }));

test('PIN-20: init sets the pin selection non-interactively', () =>
  withHome((home) => {
    fs.mkdirSync(path.join(home, '.claude'));
    assert.equal(cli(home, ['init', '--yes', '--pins', 'docs,release']).code, 0);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['docs', 'release']);
  }));

test('PIN-21: re-running init without a pin selection keeps the pins', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'standards']);
    assert.equal(cli(home, ['init', '--yes']).code, 0);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['standards']);
  }));

test('PIN-22: a newly added tool gets the pins already on', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'docs']);
    fs.mkdirSync(path.join(home, '.codex'));
    const res = cli(home, ['init', '--yes', '--engine', 'claude-code,codex']);
    assert.equal(res.code, 0, res.out);
    assert.deepEqual(pinIdsIn(codexMd(home)), ['docs']);
    assert.match(res.out, /add pins for codex .*: docs/);
  }));

test('PIN-23: an unknown pin ID is rejected', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const res = cli(home, ['pins', 'on', 'foo']);
    assert.notEqual(res.code, 0);
    assert.match(res.out, /Valid pin IDs: new-feature, standards, docs, release/);
    assert.equal(fs.existsSync(claudeMd(home)), false);
  }));

test('PIN-24: a skill without a pin is rejected', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const res = cli(home, ['pins', 'on', 'faber-discuss']);
    assert.notEqual(res.code, 0);
    assert.match(res.out, /faber-discuss has no pin\. Valid pin IDs: new-feature, standards, docs, release/);
    assert.equal(fs.existsSync(claudeMd(home)), false);
  }));

test('PIN-25: preview shows the block change without writing', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const res = cli(home, ['pins', 'on', 'docs', '--preview']);
    assert.equal(res.code, 0);
    assert.ok(res.out.includes('~/.claude/CLAUDE.md'));
    assert.ok(res.out.includes(`+ ${PINS_START}`));
    assert.ok(res.out.includes(`+ ${pinLine(pinById('docs'))}`));
    assert.equal(fs.existsSync(claudeMd(home)), false);
  }));

test('PIN-53: the init pins step is a short checklist with a link to the guide', () => {
  const prompt = initPinsPrompt(PINS);
  const shown = [prompt.title, prompt.subtitle, ...prompt.items.map((i) => `${i.label} ${i.hint}`)].join('\n');
  assert.ok(shown.includes(PINS_DOCS_URL));
  assert.match(PINS_DOCS_URL, /^https:\/\/github\.com\/fabersep\/spec\/blob\/main\/docs\/guide\.md#pins-always-on-rules$/);
  assert.ok(fs.readFileSync(path.join(PACKAGE_ROOT, 'docs', 'guide.md'), 'utf8').includes('\n## Pins (always-on rules)\n'));
  assert.deepEqual(prompt.items.map((i) => i.label), ['new-feature', 'standards', 'docs', 'release']);
  assert.deepEqual(prompt.items.map((i) => i.hint), ['(faber-new-feature)', '(faber-standards)', '(documentation-rules)', '(release-rules)']);
  for (const p of PINS) assert.ok(!shown.includes(p.rule) && !shown.includes(p.condition), p.id);
  for (const e of CATALOG) assert.ok(!shown.includes(e.description), e.name);
  assert.ok(prompt.items.every((i) => !i.checked));
});

// ---------------------------------------------------------------- Group D

test('PIN-26: the block heading names the writing version', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'docs']);
    assert.equal(blockOf(claudeMd(home))[1], `FaberSEP pinned rules (@fabersep/spec ${VERSION})`);
  }));

test('PIN-27: the global block tells agents that repositories override it', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'docs']);
    assert.match(blockOf(claudeMd(home))[2], /repository's own FaberSEP pins block in its AGENTS\.md overrides these pins/);
  }));

test('PIN-28: content outside the block is preserved byte for byte', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const original = '# My rules\r\n\r\nAlways answer in English.\r\n';
    fs.writeFileSync(claudeMd(home), original);
    cli(home, ['pins', 'on', 'docs']);
    assert.ok(read(claudeMd(home)).startsWith(original));
    assert.ok(read(claudeMd(home)).includes(`${PINS_START}\r\n`));
    cli(home, ['pins', 'off', 'docs']);
    assert.equal(read(claudeMd(home)), original);
  }));

test('PIN-29: turning every global pin off removes the block', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), 'user text\n');
    cli(home, ['pins', 'on', 'docs', 'release']);
    cli(home, ['pins', 'off', 'all']);
    const t = read(claudeMd(home));
    assert.ok(!t.includes(PINS_START) && !t.includes(PINS_END));
    assert.equal(t, 'user text\n');
  }));

test('PIN-30: a file that only held the block is deleted', () =>
  withHome((home) => {
    install(home, ['codex']);
    cli(home, ['pins', 'on', 'docs']);
    assert.ok(fs.existsSync(codexMd(home)));
    cli(home, ['pins', 'off', 'all']);
    assert.equal(fs.existsSync(codexMd(home)), false);
  }));

test('PIN-31: a malformed block is reported and left untouched', () =>
  withHome((home) => {
    install(home, ['claude-code', 'antigravity']);
    const bad = `mine\n${PINS_START}\nFaberSEP pinned rules (@fabersep/spec ${VERSION})\n`;
    fs.writeFileSync(claudeMd(home), bad);
    const res = cli(home, ['pins', 'on', 'docs']);
    assert.notEqual(res.code, 0);
    assert.match(res.out, /CLAUDE\.md has a malformed pins block/);
    assert.equal(read(claudeMd(home)), bad);
    assert.deepEqual(pinIdsIn(geminiMd(home)), ['docs']);
  }));

// ---------------------------------------------------------------- Group E

test('PIN-32: a repository pin is written into the repository AGENTS.md', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const repo = makeRepo(home, { claude: '@AGENTS.md\n' });
    const res = cli(home, ['pins', 'on', 'new-feature', '--repo', repo]);
    assert.equal(res.code, 0, res.out);
    assert.deepEqual(pinIdsIn(path.join(repo, 'AGENTS.md')), ['new-feature']);
    assert.ok(blockOf(path.join(repo, 'AGENTS.md')).includes(pinLine(pinById('new-feature'))));
    assert.equal(fs.existsSync(claudeMd(home)), false);
    assert.doesNotMatch(res.out, /Add this line/);
  }));

test('PIN-33: a repository override turns a global pin off', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'standards']);
    const before = read(claudeMd(home));
    const repo = makeRepo(home);
    cli(home, ['pins', 'off', 'standards', '--repo', repo]);
    assert.ok(blockOf(path.join(repo, 'AGENTS.md')).includes('- [standards] Ignore the global FaberSEP pin `standards` in this repository.'));
    assert.equal(read(claudeMd(home)), before);
  }));

test('PIN-34: a repository can turn a pin on that is off globally', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'docs']);
    const repo = makeRepo(home);
    cli(home, ['pins', 'on', 'release', '--repo', repo]);
    assert.deepEqual(pinIdsIn(path.join(repo, 'AGENTS.md')), ['release']);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['docs']);
  }));

test('PIN-35: reset removes a repository entry', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const repo = makeRepo(home);
    cli(home, ['pins', 'off', 'standards', '--repo', repo]);
    cli(home, ['pins', 'on', 'release', '--repo', repo]);
    assert.equal(cli(home, ['pins', 'reset', 'standards', '--repo', repo]).code, 0);
    assert.deepEqual(pinIdsIn(path.join(repo, 'AGENTS.md')), ['release']);
  }));

test('PIN-36: resetting the last entry removes the repository block', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const repo = makeRepo(home);
    fs.writeFileSync(path.join(repo, 'AGENTS.md'), '# Shop\n');
    cli(home, ['pins', 'off', 'standards', '--repo', repo]);
    cli(home, ['pins', 'reset', 'all', '--repo', repo]);
    const t = read(path.join(repo, 'AGENTS.md'));
    assert.ok(!t.includes(PINS_START) && !t.includes(PINS_END));
  }));

test('PIN-37: the repository list shows global state, entry and result', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'standards']);
    const repo = makeRepo(home);
    cli(home, ['pins', 'off', 'standards', '--repo', repo]);
    const out = cli(home, ['pins', '--repo', repo]).out;
    assert.match(out, /standards\s+global: on\s+repository: off\s+effective: off/);
  }));

test('PIN-38: a folder outside a Git repository is rejected', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const notes = path.join(home, 'notes');
    fs.mkdirSync(notes);
    const res = cli(home, ['pins', 'on', 'docs', '--repo', notes]);
    assert.notEqual(res.code, 0);
    assert.match(res.out, /is not inside a Git repository/);
    assert.deepEqual(fs.readdirSync(notes), []);
  }));

test('PIN-39: a repository without the CLAUDE.md import gets the import line', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const repo = makeRepo(home, { claude: '# Shop rules\n' });
    const res = cli(home, ['pins', 'on', 'docs', '--repo', repo]);
    assert.deepEqual(pinIdsIn(path.join(repo, 'AGENTS.md')), ['docs']);
    assert.equal(read(path.join(repo, 'CLAUDE.md')), '# Shop rules\n');
    assert.match(res.out, /^\s*@AGENTS\.md$/m);
  }));

test('PIN-40: a repository without CLAUDE.md gets the import line', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const repo = makeRepo(home);
    const res = cli(home, ['pins', 'on', 'docs', '--repo', repo]);
    assert.deepEqual(pinIdsIn(path.join(repo, 'AGENTS.md')), ['docs']);
    assert.equal(fs.existsSync(path.join(repo, 'CLAUDE.md')), false);
    assert.match(res.out, /^\s*@AGENTS\.md$/m);
  }));

// ---------------------------------------------------------------- Group F

test('PIN-41: changed pin text is refreshed on the next init', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), block({ version: OLD, lines: ['- [docs] When editing docs: be careful.'] }) + '\n');
    const res = cli(home, ['init', '--yes']);
    assert.equal(res.code, 0, res.out);
    const b = blockOf(claudeMd(home));
    assert.equal(b[1], `FaberSEP pinned rules (@fabersep/spec ${VERSION})`);
    assert.ok(b.includes(pinLine(pinById('docs'))));
    assert.match(res.out, /update pin text in .*: docs/);
  }));

test('PIN-42: init refreshes an older heading when no pin text changed', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), block({ version: OLD, lines: [pinLine(pinById('docs'))] }) + '\n');
    const res = cli(home, ['init', '--yes']);
    const b = blockOf(claudeMd(home));
    assert.equal(b[1], `FaberSEP pinned rules (@fabersep/spec ${VERSION})`);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['docs']);
    assert.doesNotMatch(res.out, /update pin text/);
  }));

test('PIN-43: a pin removed by an upgrade is removed from global blocks', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), block({ version: OLD, lines: ['- [retired] When x: do y.', pinLine(pinById('docs'))] }) + '\n');
    const res = cli(home, ['init', '--yes']);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['docs']);
    assert.match(res.out, /remove pins no longer shipped from .*: retired/);
  }));

test('PIN-44: an outdated repository block is reported, not rewritten', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const repo = makeRepo(home);
    const file = path.join(repo, 'AGENTS.md');
    const content = block({ version: OLD, global: false, lines: ['- [docs] When editing docs: be careful.'] }) + '\n';
    fs.writeFileSync(file, content);
    const res = cli(home, ['pins', '--repo', repo]);
    assert.match(res.out, /docs: outdated/);
    assert.ok(res.out.includes(`faber-spec pins on docs --repo ${repo}`));
    assert.equal(read(file), content);
  }));

test('PIN-45: status warns when staged skills are older than the package', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const meta = path.join(getCanonicalRoot(home), '.faber-spec-meta.json');
    fs.writeFileSync(meta, JSON.stringify({ ...JSON.parse(read(meta)), version: OLD }));
    const warn = cli(home, ['status']).out.split('\n').filter((l) => l.includes('!'));
    assert.equal(warn.length, 1);
    assert.match(warn[0], new RegExp(`v${OLD}.*faber-spec init`));
  }));

test('PIN-46: status warns when a global block is older than the package', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), block({ version: OLD, lines: [pinLine(pinById('docs'))] }) + '\n');
    const warn = cli(home, ['status']).out.split('\n').filter((l) => l.includes('!'));
    assert.equal(warn.length, 1);
    assert.match(warn[0], new RegExp(`Pins block .*CLAUDE\\.md is v${OLD}.*faber-spec init`));
  }));

test('PIN-47: a linked install compares the linked checkout', () =>
  withHome((home) => {
    const checkout = path.join(home, 'checkout');
    fs.mkdirSync(checkout);
    fs.writeFileSync(path.join(checkout, 'package.json'), JSON.stringify({ name: '@fabersep/spec', version: OLD }));
    fs.writeFileSync(path.join(checkout, 'plugin.json'), JSON.stringify({ name: 'faber-spec', version: OLD }));
    fs.mkdirSync(path.join(home, '.claude', 'skills'), { recursive: true });
    fs.symlinkSync(checkout, path.join(home, '.claude', 'skills', 'faber-spec'), 'dir');
    const out = cli(home, ['status']).out;
    assert.match(out, /Linked checkout .*checkout is v0\.0\.1.*Update the checkout, then run: faber-spec init --link/);
  }));

// ---------------------------------------------------------------- Group G

test('PIN-48: status shows each tool block state and version', () =>
  withHome((home) => {
    install(home, ['claude-code', 'cursor']);
    cli(home, ['pins', 'on', 'docs', 'release']);
    const out = cli(home, ['status']).out;
    assert.ok(out.includes(`pins: on (docs, release) v${VERSION}`), out);
    assert.match(out, /pins: unsupported/);
  }));

test('PIN-49: uninstall removes global blocks before the staged store', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), 'keep\n');
    cli(home, ['pins', 'on', 'docs']);
    assert.equal(cli(home, ['uninstall']).code, 0);
    assert.equal(read(claudeMd(home)), 'keep\n');
    assert.equal(fs.existsSync(getCanonicalRoot(home)), false);
  }));

test('PIN-50: uninstall keeps the staged store when a block cannot be removed', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), `${PINS_START}\nno end marker\n`);
    const res = cli(home, ['uninstall']);
    assert.notEqual(res.code, 0);
    assert.ok(fs.existsSync(getCanonicalRoot(home)));
    assert.ok(res.out.includes(claudeMd(home)), res.out);
  }));

test('PIN-51: partial uninstall removes only that tool block', () =>
  withHome((home) => {
    install(home, ['claude-code', 'antigravity']);
    cli(home, ['pins', 'on', 'docs']);
    assert.equal(cli(home, ['uninstall', '--engine', 'antigravity']).code, 0);
    assert.equal(blockOf(geminiMd(home)), null);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['docs']);
  }));

test('PIN-52: uninstall leaves repository blocks and says how to remove them', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const repo = makeRepo(home);
    cli(home, ['pins', 'on', 'docs', '--repo', repo]);
    const before = read(path.join(repo, 'AGENTS.md'));
    const res = cli(home, ['uninstall']);
    assert.equal(read(path.join(repo, 'AGENTS.md')), before);
    assert.match(res.out, /Repository pins blocks stay.*npx @fabersep\/spec pins reset all --repo/);
  }));
