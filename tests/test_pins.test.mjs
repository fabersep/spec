// Feature 06 pins: scenarios PIN-01..PIN-75 (agent-session scenarios PIN-72, PIN-73, PIN-75 are
// checked by running an agent, not here) (docs/features/06-pins/acceptance_criteria.md).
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
  blockSize,
  defaultOnIds,
  loadCatalog,
  newDefaultOnIds,
  pinLine,
  pinsVersion,
  pinText,
  shippedPins,
} from '../src/pins.mjs';
import { PINS_DOCS_URL, initPinsPrompt, proposedPins } from '../src/pins-cli.mjs';

const CLI = path.join(PACKAGE_ROOT, 'src', 'cli.mjs');
const VERSION = getPackageVersion();
const OLD = '0.0.1';
const CATALOG = loadCatalog(PACKAGE_ROOT);
const PINS = shippedPins(CATALOG);
const pinById = (id) => PINS.find((p) => p.id === id);
// Blocks name the package version, or the newest pin-since on an unreleased build (FR-11).
const BLOCK_VERSION = pinsVersion(PINS, VERSION);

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

// Installs with no pins unless `pins` says otherwise, so scenarios start from a known block.
function install(home, engines, pins = 'none') {
  for (const e of engines) {
    const dir = { 'claude-code': '.claude', antigravity: '.gemini', codex: '.codex', cursor: '.cursor' }[e];
    fs.mkdirSync(path.join(home, dir), { recursive: true });
  }
  const args = ['init', '--yes', '--engine', engines.join(',')];
  if (pins !== null) args.push('--pins', pins);
  const res = cli(home, args);
  assert.equal(res.code, 0, res.out);
  return res;
}

const DEFAULTS = defaultOnIds(PINS);
const ALL_IDS = PINS.map((p) => p.id);
// Fakes the package version staged before an upgrade.
function setStagedVersion(home, version) {
  const meta = path.join(getCanonicalRoot(home), '.faber-spec-meta.json');
  const data = JSON.parse(read(meta));
  fs.writeFileSync(meta, JSON.stringify({ ...data, version, pinsVersion: version }), 'utf8');
}
function setBlockVersion(file, version) {
  fs.writeFileSync(file, read(file).replace(/\(@fabersep\/spec [^)]+\)/, `(@fabersep/spec ${version})`), 'utf8');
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

// PIN-02 is deprecated: there is no total limit (FR-01); PIN-55 and PIN-71 cover the size.

test('PIN-54: a template file carries no pin text; its pin lives in a companion declaration file', () => {
  const tpl = fs.readFileSync(path.join(PACKAGE_ROOT, 'templates', 'feature-prd.md'), 'utf8');
  const pin = pinById('template-feature-prd');
  assert.ok(pin, 'template-feature-prd pin');
  assert.equal(pin.source, 'templates/feature-prd.pin.md');
  assert.ok(!tpl.includes('pin-id') && !tpl.includes(pin.rule) && !tpl.includes(pin.condition));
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

test('PIN-05: the four first pins ship with their IDs and sources, and stay off by default', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const data = JSON.parse(cli(home, ['pins', '--json']).out);
    const pinned = data.entries.filter((e) => e.pin).map((e) => [e.pin.id, e.source]);
    for (const pair of [
      ['new-feature', 'faber-new-feature'],
      ['standards', 'faber-standards'],
      ['docs', 'rules/documentation-rules.md'],
      ['release', 'rules/release-rules.md'],
    ]) assert.ok(pinned.some(([id, src]) => id === pair[0] && src === pair[1]), pair[0]);
    for (const id of ['new-feature', 'release']) assert.ok(!pinById(id).defaultOn, id);
    for (const id of ['standards', 'docs']) assert.ok(pinById(id).defaultOn, id);
  }));

test('PIN-06: skills that only matter while they run ship without a pin', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const out = cli(home, ['pins']).out.split('\n');
    for (const name of ['faber-init-arch', 'faber-init-master-prd', 'faber-extract-features', 'faber-pr-review', 'faber-pr-review-and-fix', 'faber-discuss']) {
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

test('PIN-15: a first install turns only the default-on pins on', () =>
  withHome((home) => {
    install(home, ['claude-code'], null);
    assert.ok(fs.existsSync(path.join(home, '.claude', 'skills', 'faber-spec', 'skills', 'faber-standards')));
    assert.deepEqual(pinIdsIn(claudeMd(home)), DEFAULTS);
    for (const id of ['new-feature', 'release', 'adr']) assert.ok(!pinIdsIn(claudeMd(home)).includes(id));
  }));

test('PIN-57: a first install names the default-on pins and the block size', () =>
  withHome((home) => {
    const res = install(home, ['claude-code'], null);
    const size = blockSize(PINS, DEFAULTS, VERSION);
    const lines = res.out.split('\n').filter((l) => l.includes('Default-on pins on:'));
    assert.equal(lines.length, 1, res.out);
    for (const id of DEFAULTS) assert.ok(lines[0].includes(id), id);
    assert.ok(lines[0].includes(`${size.chars} characters`) && lines[0].includes(`about ${size.tokens} tokens`), lines[0]);
    assert.ok(lines[0].includes('faber-spec pins'));
  }));

test('PIN-58: a first install with no pins writes no block', () =>
  withHome((home) => {
    install(home, ['claude-code'], 'none');
    assert.equal(blockOf(claudeMd(home)), null);
  }));

test('PIN-59: an upgrade adds a newly shipped default-on pin once', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'release']);
    setBlockVersion(claudeMd(home), OLD);
    const res = cli(home, ['init', '--yes']);
    assert.equal(res.code, 0, res.out);
    assert.deepEqual(pinIdsIn(claudeMd(home)), [...new Set(['release', ...DEFAULTS])].sort((a, b) => ALL_IDS.indexOf(a) - ALL_IDS.indexOf(b)));
    assert.match(res.out, /add new default-on pin for claude-code: context .*faber-spec pins off context/);
  }));

test('PIN-60: a default-on pin turned off stays off after an upgrade', () =>
  withHome((home) => {
    install(home, ['claude-code'], null);
    cli(home, ['pins', 'off', 'context']);
    const res = cli(home, ['init', '--yes']);
    assert.equal(res.code, 0, res.out);
    assert.ok(!pinIdsIn(claudeMd(home)).includes('context'));
  }));

test('PIN-61: an upgrade does not add default-on pins to repository blocks', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const repo = makeRepo(home);
    cli(home, ['pins', 'on', 'docs', '--repo', repo]);
    const before = read(path.join(repo, 'AGENTS.md'));
    setStagedVersion(home, OLD);
    assert.equal(cli(home, ['init', '--yes']).code, 0);
    assert.equal(read(path.join(repo, 'AGENTS.md')), before);
  }));

test('PIN-69: an upgrade from an install without a block adds a newly shipped default-on pin', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    assert.equal(blockOf(claudeMd(home)), null);
    setStagedVersion(home, OLD);
    assert.equal(cli(home, ['init', '--yes']).code, 0);
    assert.ok(pinIdsIn(claudeMd(home)).includes('context'));
  }));

test('PIN-70: an install whose pins were all turned off stays without a block after an upgrade', () =>
  withHome((home) => {
    install(home, ['claude-code'], null);
    cli(home, ['pins', 'off', 'all']);
    assert.equal(cli(home, ['init', '--yes']).code, 0);
    assert.equal(blockOf(claudeMd(home)), null);
  }));

test('PIN-74: a tool installed for the first time gets the default-on pins even when another tool has none', () =>
  withHome((home) => {
    install(home, ['claude-code'], null);
    cli(home, ['pins', 'off', 'all']);
    fs.mkdirSync(path.join(home, '.codex'));
    const res = cli(home, ['init', '--yes', '--engine', 'codex']);
    assert.equal(res.code, 0, res.out);
    assert.deepEqual(pinIdsIn(codexMd(home)), DEFAULTS);
  }));

test('PIN-16: a first install with no pins prints the pins hint', () =>
  withHome((home) => {
    const res = install(home, ['claude-code'], 'none');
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
    assert.deepEqual(pinIdsIn(claudeMd(home)), ALL_IDS);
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
    cli(home, ['pins', 'on', 'release']);
    fs.mkdirSync(path.join(home, '.codex'));
    const res = cli(home, ['init', '--yes', '--engine', 'claude-code,codex']);
    assert.equal(res.code, 0, res.out);
    assert.deepEqual(pinIdsIn(codexMd(home)), [...new Set([...DEFAULTS, 'release'])].sort((a, b) => ALL_IDS.indexOf(a) - ALL_IDS.indexOf(b)));
    assert.match(res.out, /add pins for codex .*: release/);
  }));

test('PIN-23: an unknown pin ID is rejected', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const res = cli(home, ['pins', 'on', 'foo']);
    assert.notEqual(res.code, 0);
    assert.match(res.out, new RegExp(`Valid pin IDs: ${ALL_IDS.join(', ')}`));
    assert.equal(fs.existsSync(claudeMd(home)), false);
  }));

test('PIN-24: a skill without a pin is rejected', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const res = cli(home, ['pins', 'on', 'faber-discuss']);
    assert.notEqual(res.code, 0);
    assert.match(res.out, new RegExp(`faber-discuss has no pin\\. Valid pin IDs: ${ALL_IDS.join(', ')}`));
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
  assert.deepEqual(prompt.items.map((i) => i.label), ALL_IDS);
  assert.equal(prompt.items.find((i) => i.label === 'docs').hint, '(documentation-rules, default-on)');
  assert.equal(prompt.items.find((i) => i.label === 'release').hint, '(release-rules)');
  assert.equal(prompt.items.find((i) => i.label === 'context').hint, '(project-context, default-on)');
  assert.equal(prompt.items.find((i) => i.label === 'template-feature-prd').hint, '(feature-prd, default-on)');
  for (const p of PINS) assert.ok(!shown.includes(p.rule) && !shown.includes(p.condition), p.id);
  for (const e of CATALOG) assert.ok(!shown.includes(e.description), e.name);
  assert.ok(prompt.items.every((i) => !i.checked));
});

// ---------------------------------------------------------------- Group D

test('PIN-26: the block heading names the writing version', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    cli(home, ['pins', 'on', 'docs']);
    assert.equal(blockOf(claudeMd(home))[1], `FaberSEP pinned rules (@fabersep/spec ${BLOCK_VERSION})`);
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
    assert.equal(b[1], `FaberSEP pinned rules (@fabersep/spec ${BLOCK_VERSION})`);
    assert.ok(b.includes(pinLine(pinById('docs'))));
    assert.match(res.out, /update pin text in .*: docs/);
  }));

test('PIN-42: init refreshes an older heading when no pin text changed', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), block({ version: OLD, lines: [pinLine(pinById('docs'))] }) + '\n');
    const res = cli(home, ['init', '--yes']);
    const b = blockOf(claudeMd(home));
    assert.equal(b[1], `FaberSEP pinned rules (@fabersep/spec ${BLOCK_VERSION})`);
    // A block from an older version also gains the default-on pins shipped since (FR-11).
    assert.deepEqual(pinIdsIn(claudeMd(home)), [...new Set([...DEFAULTS, 'docs'])].sort((a, b) => ALL_IDS.indexOf(a) - ALL_IDS.indexOf(b)));
    assert.doesNotMatch(res.out, /update pin text/);
  }));

test('PIN-43: a pin removed by an upgrade is removed from global blocks', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), block({ version: OLD, lines: ['- [retired] When x: do y.', pinLine(pinById('docs'))] }) + '\n');
    const res = cli(home, ['init', '--yes']);
    assert.deepEqual(pinIdsIn(claudeMd(home)), [...new Set([...DEFAULTS, 'docs'])].sort((a, b) => ALL_IDS.indexOf(a) - ALL_IDS.indexOf(b)));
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
    assert.ok(out.includes(`pins: on (docs, release) v${BLOCK_VERSION}`), out);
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

// ---------------------------------------------------------------- Group H

test('PIN-55: the list shows the size of the block all turned-on pins produce', () =>
  withHome((home) => {
    install(home, ['claude-code'], 'all');
    const res = cli(home, ['pins']);
    assert.equal(res.code, 0, res.out);
    const size = blockSize(PINS, ALL_IDS, VERSION);
    const last = res.out.trim().split('\n').pop();
    assert.ok(last.includes(String(size.chars)) && last.includes(String(size.tokens)), last);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ALL_IDS);
  }));

test('PIN-56: an interactive first install shows the default-on pins checked', () =>
  withHome((home) => {
    const proposal = proposedPins({ engineId: 'claude-code', pins: PINS, installedBefore: [], previousVersion: {}, unionOn: [], home });
    const prompt = initPinsPrompt(PINS, new Set(proposal.desired));
    for (const item of prompt.items) assert.equal(item.checked, DEFAULTS.includes(item.id), item.id);
  }));

test('PIN-62: the context pin ships default-on from the project context rule file', () => {
  const pin = pinById('context');
  assert.ok(pin);
  assert.equal(pin.source, 'rules/project-context.md');
  assert.equal(pin.defaultOn, true);
});

test('PIN-63: the context pin names the constitution role, the reading step, recorded decisions and the developer\'s precedence', () => {
  const pin = pinById('context');
  for (const s of ['docs/master-prd.md', 'docs/architecture.md']) assert.ok(pin.condition.includes(s), s);
  for (const s of ['constitution', 'read the parts that bear on it', 'docs/decisions/', 'docs/lessons/', 'current instructions take precedence'])
    assert.ok(pin.rule.includes(s), s);
});

test('PIN-64: the context pin carries no document content', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    const repo = makeRepo(home);
    fs.mkdirSync(path.join(repo, 'docs'));
    const prdLine = 'Refunds are issued only as credit notes.';
    fs.writeFileSync(path.join(repo, 'docs', 'master-prd.md'), `# Shop\n\n${prdLine}\n`);
    cli(home, ['pins', 'on', 'context', '--repo', repo]);
    const agents = read(path.join(repo, 'AGENTS.md'));
    assert.ok(agents.includes(pinLine(pinById('context'))));
    assert.ok(!agents.includes(prdLine));
  }));

test('PIN-65: every document template ships one default-on template pin', () => {
  for (const name of ['master-prd', 'architecture', 'feature-prd', 'feature-bdd']) {
    const pins = PINS.filter((p) => p.source === `templates/${name}.pin.md`);
    assert.equal(pins.length, 1, name);
    assert.equal(pins[0].id, `template-${name}`);
    assert.equal(pins[0].defaultOn, true, name);
  }
});

test('PIN-66: a template pin names the staged template and the repository\'s own template', () => {
  const rule = pinById('template-feature-prd').rule;
  assert.ok(rule.includes('~/.faber/spec/templates/feature-prd.md'));
  assert.ok(rule.includes('docs/templates/feature-prd.md'));
});

test('PIN-67: a linked install makes the templates readable at the pinned path', () =>
  withHome((home) => {
    fs.mkdirSync(path.join(home, '.claude'));
    const res = cli(home, ['init', '--link', '--yes', '--engine', 'claude-code', '--pins', 'none']);
    assert.equal(res.code, 0, res.out);
    const staged = path.join(getCanonicalRoot(home), 'templates', 'feature-prd.md');
    assert.equal(read(staged), read(path.join(PACKAGE_ROOT, 'templates', 'feature-prd.md')));
  }));

test('PIN-68: a template pin can be turned off in one repository', () =>
  withHome((home) => {
    install(home, ['claude-code'], null);
    const repo = makeRepo(home);
    const res = cli(home, ['pins', 'off', 'template-feature-prd', '--repo', repo]);
    assert.equal(res.code, 0, res.out);
    assert.ok(read(path.join(repo, 'AGENTS.md')).includes('[template-feature-prd] Ignore the global FaberSEP pin `template-feature-prd` in this repository.'));
  }));

// A fixed version in the heading: a release that only bumps the version must not change the
// stated size (a longer version string can add a token and fail the release PR).
const SIZE_REFERENCE_VERSION = '0.00.0';

test('PIN-71: a package test measures the default-on block size', () => {
  const size = blockSize(PINS, DEFAULTS, SIZE_REFERENCE_VERSION);
  for (const v of ['0.0.0', '9.99.99', '10.0.0']) assert.ok(Math.abs(blockSize(PINS, DEFAULTS, v).tokens - size.tokens) <= 1, v);
  assert.ok(size.tokens > 0);
  const stated = (rel, re) => {
    const text = fs.readFileSync(path.join(PACKAGE_ROOT, rel), 'utf8');
    const found = [...text.matchAll(re)].map((m) => Number(m[1]));
    assert.ok(found.length > 0, `${rel}: no stated size`);
    return found;
  };
  for (const n of stated('README.md', /(\d+) tokens(?:\*\*)? (?:per session )?for the default-on pins/g)) assert.equal(n, size.tokens, 'README');
  for (const n of stated('docs/guide.md', /cost \*\*(\d+) tokens\*\* per session together/g)) assert.equal(n, size.tokens, 'guide');
  for (const n of stated('docs/master-prd.md', /\*\*KPI-03\*\*.*?(\d+) tokens per session for the default-on pins/g)) assert.equal(n, size.tokens, 'KPI-03');
  for (const n of stated('docs/why-faber-spec.md', /\*\*(\d+) tokens\*\* per session for the default-on pins/g)) assert.equal(n, size.tokens, 'why-faber-spec');
});

test('PIN-60 (unreleased build): a block written by this build has offered every shipped default-on pin', () => {
  // A pin turned off under an unreleased build must stay off after the release that ships it.
  assert.deepEqual(newDefaultOnIds(PINS, BLOCK_VERSION), []);
});

test('PIN-70 (linked install): an older staged store left behind does not bring default-on pins back', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    setStagedVersion(home, OLD);
    assert.equal(cli(home, ['init', '--link', '--yes', '--engine', 'claude-code', '--pins', 'none']).code, 0);
    const res = cli(home, ['init', '--link', '--yes', '--engine', 'claude-code']);
    assert.equal(res.code, 0, res.out);
    assert.equal(blockOf(claudeMd(home)), null);
  }));

test('PIN-76: docs and standards are declared default-on with pin-since 0.8.0 while new-feature, release, and adr stay off', () => {
  for (const id of ['docs', 'standards']) {
    const p = pinById(id);
    assert.ok(p && p.defaultOn, `${id} should be default-on`);
    assert.equal(p.since, '0.8.0', `${id} pin-since`);
  }
  for (const id of ['new-feature', 'release', 'adr']) {
    const p = pinById(id);
    assert.ok(p && !p.defaultOn, `${id} should stay off by default`);
  }
});

test('PIN-77: upgrading a 0.7.0 block holding only release adds docs and standards once and names them', () =>
  withHome((home) => {
    install(home, ['claude-code']);
    fs.writeFileSync(claudeMd(home), block({ version: '0.7.0', lines: [pinLine(pinById('release'))] }) + '\n');
    const res = cli(home, ['init', '--yes']);
    assert.equal(res.code, 0, res.out);
    const ids = pinIdsIn(claudeMd(home));
    assert.ok(ids.includes('release'), 'keeps release');
    assert.ok(ids.includes('docs'), 'adds docs');
    assert.ok(ids.includes('standards'), 'adds standards');
    assert.match(res.out, /add new default-on pin for claude-code: docs/);
    assert.match(res.out, /add new default-on pin for claude-code: standards/);
    // Turning docs off after the 0.8.0 upgrade must stick on a subsequent init --yes (added once).
    assert.equal(cli(home, ['pins', 'off', 'docs']).code, 0);
    const res2 = cli(home, ['init', '--yes']);
    assert.equal(res2.code, 0, res2.out);
    assert.ok(!pinIdsIn(claudeMd(home)).includes('docs'), 'docs stays off on re-init');
    assert.doesNotMatch(res2.out, /add new default-on pin for claude-code: docs/);
  }));

test('PIN-69 (mixed tools): a staged tool gains new default-on pins even when another tool is linked', () =>
  withHome((home) => {
    install(home, ['codex']);
    setStagedVersion(home, OLD);
    fs.mkdirSync(path.join(home, '.claude'));
    assert.equal(cli(home, ['init', '--link', '--yes', '--engine', 'claude-code', '--pins', 'none']).code, 0);
    const res = cli(home, ['init', '--yes', '--engine', 'codex']);
    assert.equal(res.code, 0, res.out);
    assert.ok(pinIdsIn(codexMd(home)).includes('context'), res.out);
  }));

test('PIN-85, PIN-86: standards respects project rules and coding has an independent declaration', () => {
  const standards = pinById('standards');
  assert.equal(standards.condition, 'If the faber-standards skill is available:');
  assert.match(standards.rule, /once per task.*non-trivial code.*project standards first.*compatible rules/);
  withHome((home) => {
    install(home, ['claude-code'], 'standards');
    const repo = makeRepo(home);
    fs.writeFileSync(path.join(repo, 'AGENTS.md'), 'Use lower case filenames.\n');
    assert.equal(cli(home, ['pins', 'on', 'standards', '--repo', repo]).code, 0);
    assert.ok(blockOf(path.join(repo, 'AGENTS.md')).includes(pinLine(standards)));
  });
  const pin = pinById('coding');
  assert.equal(pin.source, 'rules/coding.md');
  assert.equal(pin.defaultOn, true);
  assert.equal(pin.since, '0.12.0');
  assert.equal(pin.condition, 'When writing or changing code,');
  const spec = read(path.join(PACKAGE_ROOT, 'docs/features/06-pins/prd.md'));
  assert.equal(pinText(pin), spec.match(/^  > (When writing or changing code, .+)$/m)[1]);
});

test('PIN-90, PIN-91, PIN-92: coding upgrades once and respects independent opt-out', () =>
  withHome((home) => {
    install(home, ['claude-code'], 'standards,context');
    const file = claudeMd(home);
    setBlockVersion(file, '0.11.1');
    assert.equal(cli(home, ['init', '--yes']).code, 0);
    assert.equal(blockOf(file).filter((line) => line === pinLine(pinById('coding'))).length, 1);
    assert.equal(cli(home, ['pins', 'off', 'coding']).code, 0);
    assert.deepEqual(pinIdsIn(file).sort(), ['context', 'standards']);
    assert.equal(cli(home, ['init', '--yes']).code, 0);
    assert.deepEqual(pinIdsIn(file).sort(), ['context', 'standards']);
  }));

test('PIN-93: a local coding override leaves global coding enabled', () =>
  withHome((home) => {
    install(home, ['claude-code'], 'coding');
    const repo = makeRepo(home);
    assert.equal(cli(home, ['pins', 'off', 'coding', '--repo', repo]).code, 0);
    assert.match(cli(home, ['pins', '--repo', repo]).out, /coding\s+global: on\s+repository: off\s+effective: off/);
    assert.deepEqual(pinIdsIn(claudeMd(home)), ['coding']);
    const other = path.join(home, 'work', 'other');
    fs.mkdirSync(path.join(other, '.git'), { recursive: true });
    assert.match(cli(home, ['pins', '--repo', other]).out, /coding\s+global: on.*effective: on/);
  }));
