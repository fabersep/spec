import test from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { execFileSync } from 'node:child_process';
import {
  PACKAGE_ROOT,
  getCanonicalRoot,
  getPackageVersion,
  installEngines,
} from '../src/installer.mjs';
import {
  RULE_ID_REGEX,
  loadStandardsCatalog,
  parseStandardFile,
  resolveStandards,
} from '../skills/faber-standards/resolve.mjs';

const CLI = path.join(PACKAGE_ROOT, 'src', 'cli.mjs');
const RESOLVE_BIN = path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'resolve.mjs');
const STANDARDS_DIR = path.join(PACKAGE_ROOT, 'standards');

function makeTempDir(prefix = 'faber-standards-test-') {
  return fs.mkdtempSync(path.join(os.tmpdir(), prefix));
}

function runResolveCli(args, { cwd, env } = {}) {
  try {
    const stdout = execFileSync(process.execPath, [RESOLVE_BIN, ...args], {
      cwd,
      env: { ...process.env, ...env },
      encoding: 'utf8',
      stdio: 'pipe',
    });
    return { code: 0, stdout, stderr: '' };
  } catch (err) {
    return {
      code: err.status ?? 1,
      stdout: err.stdout ? String(err.stdout) : '',
      stderr: err.stderr ? String(err.stderr) : '',
    };
  }
}

function writeFile(filePath, content) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true });
  fs.writeFileSync(filePath, content, 'utf8');
}

function makeFixtureStandards() {
  const dir = makeTempDir('faber-std-catalog-');
  fs.copyFileSync(path.join(STANDARDS_DIR, 'universal.md'), path.join(dir, 'universal.md'));
  fs.cpSync(path.join(STANDARDS_DIR, 'stacks'), path.join(dir, 'stacks'), { recursive: true });
  writeFile(
    path.join(dir, 'stacks', 'flutter.md'),
    `---
id: standard.stack.flutter
type: standard
tier: stack
applies_to: ["flutter", "dart"]
detect: [["pubspec.yaml"]]
version: ${getPackageVersion()}
summary: Fixture Flutter stack pack for resolver tests.
---

# Flutter Coding Standards

### FLUTTER-01 — Dispose controllers and subscriptions in widget lifecycle
- **Violation:** A stateful widget allocates a controller or stream subscription without disposing it.

### FLUTTER-02 — Avoid heavy synchronous work on the UI isolate
- **Violation:** Large JSON parsing or image processing runs directly on the main UI isolate.
`,
  );
  writeFile(
    path.join(dir, 'topics', 'caching.md'),
    `---
id: standard.topic.caching
type: standard
tier: topic
applies_to: ["caching", "cache"]
version: ${getPackageVersion()}
summary: Fixture caching topic pack for resolver tests.
---

# Caching Standards

### CACHE-01 — Set an explicit TTL and invalidation rule on every cache entry
- **Violation:** Cached entries live indefinitely with no expiration or mutation invalidation.
`,
  );
  return dir;
}

test('AC-01: universal.md is <= 8 KB, has 35-50 rules across all 7 domains, stable IDs, and passes stack-agnostic denylist', () => {
  const universalPath = path.join(STANDARDS_DIR, 'universal.md');
  const raw = fs.readFileSync(universalPath, 'utf8');
  const byteSize = Buffer.byteLength(raw, 'utf8');
  assert.ok(byteSize <= 8192, `universal.md is ${byteSize} bytes; must be <= 8192 bytes (8 KB)`);

  const parsed = parseStandardFile(universalPath);
  assert.ok(
    parsed.rules.length >= 35 && parsed.rules.length <= 50,
    `expected 35-50 rules in universal.md, got ${parsed.rules.length}`,
  );

  const requiredDomains = ['DATA', 'ERR', 'SEC', 'ARCH', 'CODE', 'API', 'TEST'];
  const seenDomains = new Set();
  const seenIds = new Set();
  const widthByPrefix = new Map();

  for (const rule of parsed.rules) {
    assert.match(rule.id, RULE_ID_REGEX, `invalid rule ID: ${rule.id}`);
    assert.equal(seenIds.has(rule.id), false, `duplicate rule ID: ${rule.id}`);
    seenIds.add(rule.id);

    const [prefix, num] = rule.id.split('-');
    seenDomains.add(prefix);
    if (widthByPrefix.has(prefix)) {
      assert.equal(num.length, widthByPrefix.get(prefix), `inconsistent digit width for ${prefix}`);
    } else {
      widthByPrefix.set(prefix, num.length);
    }

    assert.ok(rule.statement.length > 5, `empty statement for ${rule.id}`);
    assert.ok(rule.violation && rule.violation.length > 5, `missing Violation signal for ${rule.id}`);
  }

  for (const domain of requiredDomains) {
    assert.ok(seenDomains.has(domain), `missing domain ${domain} in universal.md`);
  }

  // Framework/ORM/vendor/language denylist check
  const denylist = [
    /\btsoa\b/i,
    /\bzod\b/i,
    /\bmongodb\b/i,
    /\bmongoose\b/i,
    /\bprisma\b/i,
    /\bsequelize\b/i,
    /\bef core\b/i,
    /\briverpod\b/i,
    /\bflutter\b/i,
    /\breact\b/i,
    /\bexpress\b/i,
    /\bnextjs\b/i,
    /\bnext\.js\b/i,
    /\btypescript\b/i,
    /\bpython\b/i,
    /\bdjango\b/i,
    /\bfastapi\b/i,
    /\brails\b/i,
    /\bpostgres\b/i,
    /\bredis\b/i,
    /\baws\b/i,
    /\bgcp\b/i,
    /\bazure\b/i,
  ];
  for (const pattern of denylist) {
    assert.doesNotMatch(raw, pattern, `universal.md must not mention stack/vendor term ${pattern}`);
  }
});

test('AC-02: package.json files and staged store include standards/universal.md without touching cwd or fixture repo', () => {
  const pkg = JSON.parse(fs.readFileSync(path.join(PACKAGE_ROOT, 'package.json'), 'utf8'));
  assert.ok(pkg.files.includes('standards'), 'package.json files must include "standards"');

  const home = makeTempDir('faber-ac02-home-');
  const fixtureRepo = makeTempDir('faber-ac02-repo-');
  try {
    fs.mkdirSync(path.join(home, '.claude'), { recursive: true });
    fs.mkdirSync(path.join(fixtureRepo, '.git'), { recursive: true });
    writeFile(path.join(fixtureRepo, 'README.md'), '# Fixture\n');

    const beforeEntries = fs.readdirSync(fixtureRepo).sort();
    execFileSync(process.execPath, [CLI, 'init', '--yes'], {
      cwd: fixtureRepo,
      env: { ...process.env, FABER_USER_HOME: home, NO_COLOR: '1' },
      encoding: 'utf8',
    });

    const canonical = getCanonicalRoot(home);
    assert.ok(fs.existsSync(path.join(canonical, 'standards', 'universal.md')));
    for (const pack of ['javascript', 'typescript', 'node']) {
      assert.ok(fs.existsSync(path.join(canonical, 'standards', 'stacks', pack + '.md')));
    }
    assert.ok(fs.existsSync(path.join(canonical, 'skills', 'faber-standards', 'SKILL.md')));
    assert.ok(fs.existsSync(path.join(canonical, 'skills', 'faber-standards', 'resolve.mjs')));

    const afterEntries = fs.readdirSync(fixtureRepo).sort();
    assert.deepEqual(afterEntries, beforeEntries, 'init must not create files in cwd / fixture repo');
    assert.equal(fs.readFileSync(path.join(fixtureRepo, 'README.md'), 'utf8'), '# Fixture\n');
  } finally {
    fs.rmSync(home, { recursive: true, force: true });
    fs.rmSync(fixtureRepo, { recursive: true, force: true });
  }
});

test('AC-03: default init writes zero coding-standard rulebook content to global rules files and rules/ has no always_on', () => {
  const home = makeTempDir('faber-ac03-home-');
  try {
    fs.mkdirSync(path.join(home, '.claude'), { recursive: true });
    fs.mkdirSync(path.join(home, '.gemini'), { recursive: true });
    fs.mkdirSync(path.join(home, '.codex'), { recursive: true });

    execFileSync(process.execPath, [CLI, 'init', '--yes'], {
      env: { ...process.env, FABER_USER_HOME: home, NO_COLOR: '1' },
      encoding: 'utf8',
    });

    // A default install writes only the short default-on pins block (06 FR-11); never full rulebooks.
    for (const rel of [['.claude', 'CLAUDE.md'], ['.gemini', 'GEMINI.md'], ['.codex', 'AGENTS.md']]) {
      const file = path.join(home, ...rel);
      const text = fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : '';
      assert.doesNotMatch(text, /\b(DATA|ERR|SEC|ARCH|CODE|API|TEST)-\d\d\b/, rel.join('/'));
    }

    for (const file of fs.readdirSync(path.join(PACKAGE_ROOT, 'rules')).filter((f) => f.endsWith('.md'))) {
      const content = fs.readFileSync(path.join(PACKAGE_ROOT, 'rules', file), 'utf8');
      assert.doesNotMatch(content, /^trigger:\s*always_on/m);
    }
  } finally {
    fs.rmSync(home, { recursive: true, force: true });
  }
});

test('AC-35: init --yes --pins none writes no pins block (including no [standards] pin) to global rules files', () => {
  const home = makeTempDir('faber-ac35-home-');
  try {
    fs.mkdirSync(path.join(home, '.claude'), { recursive: true });
    fs.mkdirSync(path.join(home, '.gemini'), { recursive: true });
    fs.mkdirSync(path.join(home, '.codex'), { recursive: true });

    execFileSync(process.execPath, [CLI, 'init', '--yes', '--pins', 'none'], {
      env: { ...process.env, FABER_USER_HOME: home, NO_COLOR: '1' },
      encoding: 'utf8',
    });

    for (const rel of [['.claude', 'CLAUDE.md'], ['.gemini', 'GEMINI.md'], ['.codex', 'AGENTS.md']]) {
      const file = path.join(home, ...rel);
      const text = fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : '';
      assert.doesNotMatch(text, /faber-spec:pins:start/, rel.join('/'));
      assert.doesNotMatch(text, /\[standards\]/, rel.join('/'));
    }
  } finally {
    fs.rmSync(home, { recursive: true, force: true });
  }
});

test('AC-15: resolve.mjs works in staged and --link installs and loads matching stack pack only', () => {
  const homeStaged = makeTempDir('faber-ac15-staged-');
  const homeLinked = makeTempDir('faber-ac15-linked-');
  const fixtureStandards = makeFixtureStandards();
  const repo = makeTempDir('faber-ac15-repo-');
  try {
    writeFile(path.join(repo, 'pubspec.yaml'), 'name: sample_app\n');
    writeFile(path.join(repo, 'lib', 'main.dart'), 'void main() {}\n');

    // Verify staged install lookup via symlinked Codex skill
    installEngines({ engines: ['codex'], userHome: homeStaged });
    const stagedResolve = path.join(homeStaged, '.codex', 'skills', 'faber-standards', 'resolve.mjs');
    const stagedOut = execFileSync(process.execPath, [stagedResolve, '--root', repo, 'lib/main.dart'], {
      env: { ...process.env, FABER_USER_HOME: homeStaged },
      encoding: 'utf8',
    });
    const stagedJson = JSON.parse(stagedOut);
    assert.equal(
      fs.realpathSync(stagedJson.standards_root),
      fs.realpathSync(path.join(getCanonicalRoot(homeStaged), 'standards')),
    );

    // Verify --link install lookup via symlinked Codex skill
    installEngines({ engines: ['codex'], userHome: homeLinked, linkDev: true });
    const linkedResolve = path.join(homeLinked, '.codex', 'skills', 'faber-standards', 'resolve.mjs');
    const linkedOut = execFileSync(process.execPath, [linkedResolve, '--root', repo, 'lib/main.dart'], {
      env: { ...process.env, FABER_USER_HOME: homeLinked },
      encoding: 'utf8',
    });
    const linkedJson = JSON.parse(linkedOut);
    assert.equal(fs.realpathSync(linkedJson.standards_root), fs.realpathSync(STANDARDS_DIR));

    // Verify matching stack pack only (only the Flutter fixture matches)
    const res = resolveStandards({
      root: repo,
      targets: ['lib/main.dart'],
      standardsRoot: fixtureStandards,
    });
    const packIds = res.packs.map((p) => p.id);
    assert.deepEqual(packIds, ['standard.universal', 'standard.stack.flutter']);
    assert.ok(res.active_ids.includes('FLUTTER-01'));
    assert.equal(res.active_ids.includes('NODE-01'), false);
  } finally {
    fs.rmSync(homeStaged, { recursive: true, force: true });
    fs.rmSync(homeLinked, { recursive: true, force: true });
    fs.rmSync(fixtureStandards, { recursive: true, force: true });
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-16: explicit topic pack loads alongside universal standards', () => {
  const fixtureStandards = makeFixtureStandards();
  const repo = makeTempDir('faber-ac16-repo-');
  try {
    writeFile(path.join(repo, 'docs', 'architecture.md'), '# Architecture\n');
    const res = resolveStandards({
      root: repo,
      topics: ['caching'],
      standardsRoot: fixtureStandards,
    });
    assert.deepEqual(
      res.packs.map((p) => p.id),
      ['standard.universal', 'standard.topic.caching'],
    );
    assert.ok(res.active_ids.includes('CACHE-01'));
    assert.equal(res.warnings.length, 0);
  } finally {
    fs.rmSync(fixtureStandards, { recursive: true, force: true });
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-17: faber-new-feature includes closing handoff note pointing to faber-standards', () => {
  const content = fs.readFileSync(
    path.join(PACKAGE_ROOT, 'skills', 'faber-new-feature', 'SKILL.md'),
    'utf8',
  );
  assert.match(content, /faber-standards/);
});

test('AC-18: normative Coding Standard Exceptions table in repo-root docs/architecture.md honors matching scope', () => {
  const repo = makeTempDir('faber-ac18-repo-');
  try {
    writeFile(
      path.join(repo, 'docs', 'architecture.md'),
      `# Sample Architecture

## Coding Standard Exceptions

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| \`DATA-03\` | \`scripts/**\` | Backfill scripts intentionally scan full tables in batches. |
`,
    );

    const res = resolveStandards({
      root: repo,
      targets: ['scripts/migrate/backfill.mjs'],
      standardsRoot: STANDARDS_DIR,
    });
    assert.equal(res.exceptions.length, 1);
    assert.equal(res.exceptions[0].id, 'DATA-03');
    assert.equal(res.exceptions[0].scope, 'scripts/**');
    assert.match(res.exceptions[0].reason, /Backfill scripts/);
    assert.deepEqual(res.exceptions[0].matched_paths, ['scripts/migrate/backfill.mjs']);
    assert.equal(res.active_ids.includes('DATA-03'), false);
    assert.equal(res.warnings.length, 0);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-42: a directory exception scope matches the directory itself as a target', () => {
  const repo = makeTempDir('faber-ac42-repo-');
  try {
    writeFile(
      path.join(repo, 'docs', 'architecture.md'),
      `# Sample Architecture

## Coding Standard Exceptions

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| \`DATA-04\` | \`src/\` | Source tree uses an approved batch pattern. |
`,
    );
    fs.mkdirSync(path.join(repo, 'src', 'invoices'), { recursive: true });
    fs.mkdirSync(path.join(repo, 'srcx'), { recursive: true });

    for (const target of ['src', 'src/', 'src/invoices/routes.ts']) {
      const res = resolveStandards({ root: repo, targets: [target], standardsRoot: STANDARDS_DIR });
      assert.equal(res.exceptions.length, 1, `exception expected for target ${target}`);
      assert.equal(res.exceptions[0].id, 'DATA-04');
      assert.equal(res.exceptions[0].scope, 'src/');
      assert.equal(res.active_ids.includes('DATA-04'), false, `DATA-04 excepted for ${target}`);
      assert.equal(res.warnings.length, 0);
    }

    for (const target of ['srcx', 'srcx/file.ts']) {
      const res = resolveStandards({ root: repo, targets: [target], standardsRoot: STANDARDS_DIR });
      assert.equal(res.exceptions.length, 0, `no exception expected for sibling ${target}`);
      assert.equal(res.active_ids.includes('DATA-04'), true);
    }
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-42: a directory exception scope skips a regular file of the same name and the repository root', () => {
  const repo = makeTempDir('faber-ac42-edges-');
  try {
    writeFile(
      path.join(repo, 'docs', 'architecture.md'),
      `# Sample Architecture

## Coding Standard Exceptions

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| \`DATA-04\` | \`src/\` | Source tree uses an approved batch pattern. |
| \`DATA-03\` | \`*/\` | Every top-level directory scans in batches. |
`,
    );
    writeFile(path.join(repo, 'src'), 'a regular file, not a directory\n');
    fs.mkdirSync(path.join(repo, 'lib'), { recursive: true });

    const fileRes = resolveStandards({ root: repo, targets: ['src'], standardsRoot: STANDARDS_DIR });
    assert.equal(fileRes.exceptions.some((e) => e.id === 'DATA-04'), false);
    assert.equal(fileRes.active_ids.includes('DATA-04'), true);

    const rootRes = resolveStandards({ root: repo, targets: [], standardsRoot: STANDARDS_DIR });
    assert.equal(rootRes.exceptions.length, 0);
    assert.equal(rootRes.active_ids.includes('DATA-03'), true);

    const dirRes = resolveStandards({ root: repo, targets: ['lib'], standardsRoot: STANDARDS_DIR });
    assert.deepEqual(dirRes.exceptions.map((e) => e.id), ['DATA-03']);
    assert.equal(dirRes.active_ids.includes('DATA-03'), false);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-18: the architecture template preserves the resolver-visible Coding Standard Exceptions heading', () => {
  const repo = makeTempDir('faber-template-exceptions-');
  try {
    const template = fs.readFileSync(path.join(PACKAGE_ROOT, 'templates', 'architecture.md'), 'utf8');
    assert.match(template, /^## 12\.[^\n]*\n[\s\S]*?\[See Coding Standard Exceptions\]\(#coding-standard-exceptions\)\.\n\n## Coding Standard Exceptions\n[\s\S]*?^## Further Concerns$/m);
    const placeholder = '| [Rule ID] | [Scope glob] | [Reason for the exception] |';
    assert.ok(template.includes(placeholder));
    writeFile(
      path.join(repo, 'docs', 'architecture.md'),
      template.replace(placeholder, '| `DATA-03` | `scripts/**` | Backfills run in batches. |'),
    );
    const res = resolveStandards({
      root: repo,
      targets: ['scripts/backfill.mjs', 'src/main.mjs'],
      standardsRoot: STANDARDS_DIR,
    });
    assert.deepEqual(res.exceptions.map(({ id, matched_paths }) => [id, matched_paths]), [
      ['DATA-03', ['scripts/backfill.mjs']],
    ]);
    assert.deepEqual(res.warnings, []);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-19: every shipped standard file passes frontmatter, rule-ID regex/width, grammar, version, and global uniqueness validation', () => {
  const pkgVersion = getPackageVersion();
  const catalog = loadStandardsCatalog(STANDARDS_DIR);
  const allPacks = [catalog.universal, ...catalog.stacks, ...catalog.topics];
  assert.equal(catalog.stacks.length, 3);

  const globalIds = new Set();
  const widthByPrefix = new Map();

  for (const pack of allPacks) {
    const fm = pack.frontmatter;
    assert.ok(fm, `${pack.relFile} must have YAML frontmatter`);
    assert.ok(typeof fm.id === 'string' && fm.id.length > 0, `${pack.relFile} missing id`);
    assert.equal(fm.type, 'standard', `${pack.relFile} type must be "standard"`);
    assert.ok(['universal', 'stack', 'topic'].includes(fm.tier), `${pack.relFile} invalid tier`);
    assert.ok(Array.isArray(fm.applies_to) && fm.applies_to.length > 0, `${pack.relFile} missing applies_to`);
    assert.equal(fm.version, pkgVersion, `${pack.relFile} version must match package.json (${pkgVersion})`);
    assert.ok(typeof fm.summary === 'string' && fm.summary.length > 0, `${pack.relFile} missing summary`);

    if (fm.tier === 'stack') {
      assert.ok(
        Array.isArray(fm.detect) && fm.detect.length > 0 && fm.detect.every((alt) => Array.isArray(alt) && alt.length > 0),
        `${pack.relFile} stack pack must define non-empty detect alternatives`,
      );
    } else {
      assert.equal(fm.detect, undefined, `${pack.relFile} non-stack pack must omit detect`);
    }

    assert.ok(pack.rules.length > 0, `${pack.relFile} must contain rules`);
    for (const rule of pack.rules) {
      assert.match(rule.id, RULE_ID_REGEX, `invalid rule ID ${rule.id} in ${pack.relFile}`);
      assert.equal(globalIds.has(rule.id), false, `duplicate global rule ID ${rule.id}`);
      globalIds.add(rule.id);

      const [prefix, num] = rule.id.split('-');
      if (widthByPrefix.has(prefix)) {
        assert.equal(num.length, widthByPrefix.get(prefix), `inconsistent digit width for ${prefix}`);
      } else {
        widthByPrefix.set(prefix, num.length);
      }
      assert.ok(rule.violation && rule.violation.length > 0, `missing Violation line for ${rule.id}`);
    }
  }
});

test('AC-20: deprecated rules parse cleanly, stay reserved, and are omitted from active_ids', () => {
  const stdDir = makeFixtureStandards();
  const repo = makeTempDir('faber-ac20-repo-');
  try {
    fs.appendFileSync(
      path.join(stdDir, 'universal.md'),
      `\n### DATA-09 — Legacy rule kept reserved\n- **Violation:** Legacy pattern.\n- **Deprecated:** true\n`,
      'utf8',
    );
    const res = resolveStandards({ root: repo, standardsRoot: stdDir });
    assert.ok(res.deprecated_ids.includes('DATA-09'));
    assert.equal(res.active_ids.includes('DATA-09'), false);
  } finally {
    fs.rmSync(stdDir, { recursive: true, force: true });
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-21: resolve.mjs CLI outputs fixed JSON schema and exits 0 even with warnings', () => {
  const repo = makeTempDir('faber-ac21-repo-');
  try {
    fs.mkdirSync(path.join(repo, '.git'), { recursive: true });
    writeFile(path.join(repo, 'package.json'), '{"name":"demo"}\n');
    writeFile(path.join(repo, 'tsconfig.json'), '{"compilerOptions":{"strict":true}}\n');
    writeFile(
      path.join(repo, 'docs', 'architecture.md'),
      `# Demo

## Coding Standard Exceptions

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| FAKE-99 | ** | Unknown rule to trigger warning. |
`,
    );

    const out = runResolveCli(['--root', repo, 'src/index.ts']);
    assert.equal(out.code, 0);
    const json = JSON.parse(out.stdout);
    assert.deepEqual(
      Object.keys(json).sort(),
      ['active_ids', 'deprecated_ids', 'exceptions', 'packs', 'standards_root', 'warnings'],
    );
    assert.deepEqual(json.packs.map((p) => p.id), [
      'standard.universal', 'standard.stack.javascript', 'standard.stack.node', 'standard.stack.typescript',
    ]);
    for (const pack of json.packs) {
      assert.deepEqual(Object.keys(pack).sort(), ['file', 'id', 'scopes']);
    }
    assert.ok(json.warnings.length === 1);
    assert.match(json.warnings[0], /FAKE-99/);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-23: graceful fallback with universal core alone when no stack pack matches (e.g. Rust Cargo.toml)', () => {
  const repo = makeTempDir('faber-ac23-repo-');
  try {
    writeFile(path.join(repo, 'Cargo.toml'), '[package]\nname = "demo"\n');
    writeFile(path.join(repo, 'docs', 'architecture.md'), '# Architecture\n');
    const res = resolveStandards({ root: repo, targets: ['src/main.rs'], standardsRoot: STANDARDS_DIR });
    assert.deepEqual(
      res.packs.map((p) => p.id),
      ['standard.universal'],
    );
    assert.equal(res.warnings.length, 0);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-36: invalid explicit roots fail with no checklist JSON', () => {
  const repo = makeTempDir('faber-ac36-repo-');
  try {
    const file = path.join(repo, 'root.txt');
    writeFile(file, 'not a directory');
    for (const root of [path.join(repo, 'missing'), file]) {
      const out = runResolveCli(['--root', root, 'planned/file.ts']);
      assert.equal(out.code, 1);
      assert.equal(out.stdout, '');
      assert.ok(out.stderr.includes(root));
    }
    const empty = runResolveCli(['--root=']);
    assert.equal(empty.code, 1);
    assert.equal(empty.stdout, '');
    assert.match(empty.stderr, /empty/);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-38: missing or unreadable exception source still returns applicable packs', () => {
  const repo = makeTempDir('faber-ac38-repo-');
  try {
    const arch = path.join(repo, 'docs', 'architecture.md');
    for (const create of [() => {}, () => fs.mkdirSync(arch, { recursive: true })]) {
      create();
      const out = runResolveCli(['--root', repo, 'planned/file.ts']);
      assert.equal(out.code, 0);
      const resolved = JSON.parse(out.stdout);
      assert.deepEqual(resolved.packs.map(({ id }) => id), ['standard.universal']);
      assert.deepEqual(resolved.exceptions, []);
      assert.equal(resolved.warnings.length, 1);
      assert.ok(resolved.warnings[0].includes(arch));
      assert.match(resolved.warnings[0], /could not check/i);
    }
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-24 & AC-25: faber-standards SKILL.md documents no-shell fallback label and advisory archetype N/A filtering', () => {
  const skillMd = fs.readFileSync(
    path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'SKILL.md'),
    'utf8',
  );
  assert.match(skillMd, /resolved manually \(not verified\)/);
  assert.match(skillMd, /N\/A/);
  assert.match(skillMd, /npx @fabersep\/spec init/);
});

test('AC-26: valid exception for an inactive stack pack produces zero warnings', () => {
  const stdDir = makeFixtureStandards();
  const repo = makeTempDir('faber-ac26-repo-');
  try {
    writeFile(path.join(repo, 'api', 'package.json'), '{}\n');
    writeFile(
      path.join(repo, 'docs', 'architecture.md'),
      `# Monorepo Architecture

## Coding Standard Exceptions

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| NODE-01 | api/** | Legacy typing boundary. |
`,
    );

    const res = resolveStandards({
      root: repo,
      targets: ['api/src/index.js'],
      standardsRoot: stdDir,
    });
    assert.deepEqual(
      res.packs.map((p) => p.id),
      ['standard.universal', 'standard.stack.javascript', 'standard.stack.node'],
    );
    assert.deepEqual(res.warnings, []);
    assert.deepEqual(res.exceptions, []);
  } finally {
    fs.rmSync(stdDir, { recursive: true, force: true });
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-27: plain JS repo (package.json without tsconfig.json) selects JavaScript and Node candidates without TypeScript', () => {
  const repo = makeTempDir('faber-ac27-repo-');
  try {
    writeFile(path.join(repo, 'package.json'), '{"name":"plain-js"}\n');
    const res = resolveStandards({ root: repo, targets: ['src/index.js'], standardsRoot: STANDARDS_DIR });
    assert.deepEqual(
      res.packs.map((p) => p.id),
      ['standard.universal', 'standard.stack.javascript', 'standard.stack.node'],
    );
    assert.equal(res.active_ids.includes('NODE-01'), false);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-28: single-area monorepo stops at nearest matching ancestor without adding parent pack', () => {
  const stdDir = makeFixtureStandards();
  const repo = makeTempDir('faber-ac28-repo-');
  try {
    writeFile(path.join(repo, 'package.json'), '{}\n');
    writeFile(path.join(repo, 'tsconfig.json'), '{}\n');
    writeFile(path.join(repo, 'mobile', 'pubspec.yaml'), 'name: app\n');

    const res = resolveStandards({
      root: repo,
      targets: ['mobile/lib/app.dart'],
      standardsRoot: stdDir,
    });
    assert.deepEqual(
      res.packs.map((p) => ({ id: p.id, scopes: p.scopes })),
      [
        { id: 'standard.universal', scopes: ['.'] },
        { id: 'standard.stack.flutter', scopes: ['mobile/'] },
      ],
    );
  } finally {
    fs.rmSync(stdDir, { recursive: true, force: true });
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-29: multi-area monorepo diff loads all matched stack packs tagged with path prefixes', () => {
  const stdDir = makeFixtureStandards();
  const repo = makeTempDir('faber-ac29-repo-');
  try {
    writeFile(path.join(repo, 'mobile', 'pubspec.yaml'), 'name: app\n');
    writeFile(path.join(repo, 'api', 'package.json'), '{}\n');
    writeFile(path.join(repo, 'api', 'tsconfig.json'), '{}\n');

    const res = resolveStandards({
      root: repo,
      targets: ['mobile/lib/app.dart', 'api/src/index.ts'],
      standardsRoot: stdDir,
    });
    assert.deepEqual(
      res.packs.map((p) => ({ id: p.id, scopes: p.scopes })),
      [
        { id: 'standard.universal', scopes: ['.'] },
        { id: 'standard.stack.flutter', scopes: ['mobile/'] },
        { id: 'standard.stack.javascript', scopes: ['api/'] },
        { id: 'standard.stack.node', scopes: ['api/'] },
        { id: 'standard.stack.typescript', scopes: ['api/'] },
      ],
    );
  } finally {
    fs.rmSync(stdDir, { recursive: true, force: true });
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-33: missing standards across all lookup paths exits non-zero with recovery guidance', () => {
  const emptyHome = makeTempDir('faber-ac33-home-');
  const isolatedSkillDir = makeTempDir('faber-ac33-skill-');
  try {
    const copiedResolve = path.join(isolatedSkillDir, 'resolve.mjs');
    fs.copyFileSync(RESOLVE_BIN, copiedResolve);

    let exitCode = 0;
    let stderr = '';
    try {
      execFileSync(process.execPath, [copiedResolve, '--root', emptyHome], {
        env: { ...process.env, FABER_USER_HOME: emptyHome },
        encoding: 'utf8',
        stdio: 'pipe',
      });
    } catch (err) {
      exitCode = err.status ?? 1;
      stderr = String(err.stderr || '');
    }
    assert.notEqual(exitCode, 0);
    assert.match(stderr, /npx @fabersep\/spec init/);
  } finally {
    fs.rmSync(emptyHome, { recursive: true, force: true });
    fs.rmSync(isolatedSkillDir, { recursive: true, force: true });
  }
});

test('AC-34: unknown rule IDs or malformed rows in Coding Standard Exceptions emit warnings and are ignored', () => {
  const repo = makeTempDir('faber-ac34-repo-');
  try {
    writeFile(
      path.join(repo, 'docs', 'architecture.md'),
      `# Demo

## Coding Standard Exceptions

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| FAKE-99 | ** | Unknown rule ID |
| DATA-03 | scripts/** | |
| DATA-01 | scripts/** | Valid exception |
`,
    );

    const res = resolveStandards({
      root: repo,
      targets: ['scripts/job.mjs'],
      standardsRoot: STANDARDS_DIR,
    });
    assert.equal(res.warnings.length, 2);
    assert.ok(res.warnings.some((w) => w.includes('FAKE-99')));
    assert.ok(res.warnings.some((w) => w.includes('Malformed row')));
    assert.equal(res.exceptions.length, 1);
    assert.equal(res.exceptions[0].id, 'DATA-01');
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

const references = path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'references');
const readText = (file) => fs.readFileSync(file, 'utf8');

function shippedRules() {
  const { universal, stacks, topics } = loadStandardsCatalog(STANDARDS_DIR);
  return [universal, ...stacks, ...topics].flatMap((pack) => pack.rules.filter((r) => !r.deprecated));
}

test('AC-78: the original 50 IDs and nine additions have exactly one home', () => {
  const counts = { DATA: 7, ERR: 7, SEC: 9, ARCH: 6, CODE: 7, API: 6, TEST: 7 };
  const core = Object.entries(counts).flatMap(([prefix, count]) =>
    Array.from({ length: count }, (_, i) => prefix + '-0' + (i + 1)));
  const catalog = loadStandardsCatalog(STANDARDS_DIR);
  assert.deepEqual(catalog.universal.rules.map((r) => r.id).sort(), core.sort());
  assert.deepEqual(Object.fromEntries(catalog.stacks.map((pack) =>
    [pack.relFile, pack.rules.map((r) => r.id).sort()])), {
    'stacks/javascript.md': ['NODE-04', 'NODE-06', 'NODE-10'],
    'stacks/typescript.md': ['NODE-01', 'NODE-02', 'NODE-03', 'NODE-07'],
    'stacks/node.md': ['NODE-05', 'NODE-08', 'NODE-09'],
  });
  assert.equal(shippedRules().length, 59);
});

test('AC-53, AC-54, AC-62: the task index links to the current rule and worked checks', () => {
  const index = readText(path.join(references, 'README.md'));
  assert.match(index, /\[List[^\]]*\]\(DATA-03\.md\)/);
  assert.match(index, /\[Bug fix\]\(TEST-04\.md\)/);
  const ids = [...index.matchAll(/^\| \[([A-Z]+-\d+)\]\(([^)]+)\) \| ([^|]+) \|/gm)];
  assert.deepEqual(ids.map((m) => m[1]).sort(), shippedRules().map((r) => r.id).sort());
  for (const { id, statement, violation } of shippedRules()) {
    const [, , file, cue] = ids.find((m) => m[1] === id);
    assert.equal(file, id + '.md');
    assert.ok(cue.trim().length > 4, id);
    const page = readText(path.join(references, file));
    assert.ok(page.startsWith('# ' + id + ' — ' + statement + '\n\n- **Violation:** ' + violation + '\n'), id);
    assert.match(page, /## Incorrect example\n[^]+## Correct example\n[^]+## How to check\n[^]+/, id);
  }
});

test('AC-79: each rule has a source entry and local links resolve', () => {
  const guide = path.join(PACKAGE_ROOT, 'docs/standards/SOURCES.md');
  const rows = [...readText(guide).matchAll(/^\| \[([A-Z]+-\d+)\]\(([^)]+)\) · ([^|]+)\| ([^|]+)\| ([^|]+)\|$/gm)];
  assert.deepEqual(rows.map((m) => m[1]).sort(), shippedRules().map((r) => r.id).sort());
  for (const [, id, file, , source, interpretation] of rows) {
    assert.equal(path.resolve(path.dirname(guide), file), path.join(references, id + '.md'));
    assert.match(source, /https:\/\//);
    assert.ok(interpretation.trim().length > 0);
  }
  for (const file of [guide, ...fs.readdirSync(references).map((name) => path.join(references, name))]) {
    for (const [, target] of readText(file).matchAll(/\]\(([^)#]+)(?:#[^)]*)?\)/g)) {
      if (!target.startsWith('https://')) assert.ok(fs.statSync(path.resolve(path.dirname(file), target)).isFile());
    }
  }
});

test('AC-77: release automation tracks all shipped packs and the coding rule', () => {
  const config = JSON.parse(readText(path.join(PACKAGE_ROOT, 'release-please-config.json')));
  const paths = config.packages['.']['extra-files'].map((file) => file.path);
  const { stacks } = loadStandardsCatalog(STANDARDS_DIR);
  assert.deepEqual(paths.filter((p) => p.startsWith('standards/stacks/')).sort(),
    stacks.map((pack) => 'standards/' + pack.relFile).sort());
  assert.ok(paths.includes('rules/coding.md'));
});

test('AC-70, AC-72: TypeScript config alone selects shared and typed rules with scoped exceptions', (t) => {
  const root = makeTempDir();
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  writeFile(path.join(root, 'tsconfig.app.json'), '{}');
  writeFile(path.join(root, 'docs/architecture.md'), [
    '## Coding Standard Exceptions', '| Rule ID | Scope | Reason |',
    '| --- | --- | --- |', '| NODE-01 | legacy/ | Legacy types. |',
  ].join('\n'));
  const result = resolveStandards({ root, targets: ['legacy/a.ts', 'src/b.ts'], standardsRoot: STANDARDS_DIR });
  assert.deepEqual(result.packs.map((p) => p.id),
    ['standard.universal', 'standard.stack.javascript', 'standard.stack.typescript']);
  assert.deepEqual(result.exceptions.map((e) => [e.id, e.matched_paths]), [['NODE-01', ['legacy/a.ts']]]);
  assert.ok(result.active_ids.includes('NODE-01'));
});

test('AC-73, AC-76: an upgrade removes the combined pack while keeping local files', (t) => {
  const userHome = makeTempDir();
  t.after(() => fs.rmSync(userHome, { recursive: true, force: true }));
  const install = () => installEngines({ engines: ['codex'], userHome });
  install();
  const root = path.join(getCanonicalRoot(userHome), 'standards');
  const stacks = path.join(root, 'stacks');
  const old = path.join(stacks, 'node-typescript.md');
  const original = fs.readdirSync(stacks).map((name) => readText(path.join(stacks, name)));
  fs.rmSync(stacks, { recursive: true });
  writeFile(old, original.join('\n'));
  const custom = path.join(stacks, 'local.md');
  const fixture = makeFixtureStandards();
  t.after(() => fs.rmSync(fixture, { recursive: true, force: true }));
  const contents = readText(path.join(fixture, 'stacks/flutter.md'));
  writeFile(custom, contents);
  writeFile(path.join(stacks, 'javascript.md'), 'Local pack with a newly reserved name');
  install();
  assert.equal(fs.existsSync(old), false);
  assert.equal(readText(custom), contents);
  const backup = fs.readdirSync(stacks).find((name) => name.startsWith('javascript.md.bak.'));
  assert.ok(backup);
  assert.equal(readText(path.join(stacks, backup)), 'Local pack with a newly reserved name');
  const ids = loadStandardsCatalog(root).stacks.flatMap((pack) => pack.rules.map((rule) => rule.id));
  assert.deepEqual(ids.filter((id) => id.startsWith('NODE-')).sort(),
    shippedRules().map((r) => r.id).filter((id) => id.startsWith('NODE-')).sort());
});

test('AC-63, AC-55: offline pages open through both installs and resolution works without pages', (t) => {
  for (const linkDev of [false, true]) {
    const userHome = makeTempDir();
    t.after(() => fs.rmSync(userHome, { recursive: true, force: true }));
    installEngines({ engines: ['codex'], userHome, linkDev });
    const skill = path.join(userHome, '.codex/skills/faber-standards');
    const dir = path.join(skill, 'references');
    const index = readText(path.join(dir, 'README.md'));
    for (const [, id, file] of index.matchAll(/\[([A-Z]+-\d+)\]\(([^)]+)\)/g)) {
      assert.ok(readText(path.join(dir, file)).startsWith('# ' + id + ' — '));
    }
    const resolve = () => JSON.parse(execFileSync(process.execPath, [
      path.join(skill, 'resolve.mjs'), '--root', userHome, 'app.ts',
    ], { encoding: 'utf8', env: { ...process.env, FABER_USER_HOME: userHome } }));
    writeFile(path.join(userHome, 'tsconfig.json'), '{}');
    writeFile(path.join(userHome, 'package.json'), '{}');
    const before = resolve();
    assert.equal(before.active_ids.length, 59);
    if (!linkDev) {
      // Per-skill tools read the skill from the manifest-free tree (feature 02 FR-02).
      assert.equal(fs.realpathSync(dir), fs.realpathSync(path.join(userHome, '.faber/spec-skills/skills/faber-standards/references')));
      fs.renameSync(dir, dir + '.offline');
      assert.deepEqual(resolve(), before);
    }
  }
});

test('AC-26, AC-72: a nested JavaScript component neither receives nor reactivates typed exceptions', (t) => {
  const root = makeTempDir();
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  writeFile(path.join(root, 'tsconfig.json'), '{}');
  writeFile(path.join(root, 'legacy/browser/package.json'), '{}');
  writeFile(path.join(root, 'docs/architecture.md'), [
    '## Coding Standard Exceptions', '| Rule ID | Scope | Reason |',
    '| --- | --- | --- |', '| NODE-01 | legacy/ | Legacy types. |',
  ].join('\n'));
  const result = resolveStandards({
    root, targets: ['legacy/a.ts', 'legacy/browser/b.js'], standardsRoot: STANDARDS_DIR,
  });
  assert.deepEqual(result.exceptions.map((e) => e.matched_paths), [['legacy/a.ts']]);
  assert.ok(!result.active_ids.includes('NODE-01'));
  assert.ok(result.active_ids.includes('NODE-02'));
  assert.deepEqual(result.warnings, []);
});

test('AC-87: the installed failure cue points to diagnostic architecture rows without setup', (t) => {
  const userHome = makeTempDir();
  t.after(() => fs.rmSync(userHome, { recursive: true, force: true }));
  installEngines({ engines: ['codex'], userHome });
  const skill = path.join(userHome, '.codex/skills/faber-standards');
  const guide = readText(path.join(skill, 'references/README.md'));
  assert.match(guide, /Failure, retry or diagnostics .*ERR-07.*ARC-49–52/);
  assert.match(guide, /Optional architecture hints/);
  const architecture = readText(path.join(getCanonicalRoot(userHome), 'templates/architecture.md'));
  for (const id of [22, 34, 35, 40, 43, 44, 45, 49, 50, 51, 52, 61, 62, 63, 66]) {
    assert.ok(architecture.includes('ARC-' + id));
  }
});

test('AC-122: the skill traces reused code and verifies outcomes where they must hold', () => {
  const skill = readText(path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'SKILL.md'));
  const plan = skill.slice(skill.indexOf('## Step 4'), skill.indexOf('## Step 5'));
  const verify = skill.slice(skill.indexOf('## Step 5'), skill.indexOf('## Definition of Done'));
  assert.match(plan, /state the decision, expected outcome and observable check/);
  assert.match(plan, /When relying on existing code, trace the relevant path until you find how it enforces that outcome or identify the gap\./);
  assert.match(verify, /Verify each planned outcome where it must hold\./);
  assert.match(verify, /how much data the source reads/);
  assert.match(verify, /Run relevant tests and project gates\./);
  assert.match(verify, /Cite the source of any claimed project restriction and distinguish it from an environment limitation\./);
});

test('FR-06, FR-10, FR-12, FR-13: outbound call guidance scopes active rules, bounds stalled transports, preserves retry contracts, and cleans up timers', () => {
  const skillPath = path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'SKILL.md');
  const skill = readText(skillPath);
  const plan = skill.slice(skill.indexOf('## Step 4'), skill.indexOf('## Step 5'));
  const index = readText(path.join(references, 'README.md'));
  const err03 = readText(path.join(references, 'ERR-03.md'));
  const node06 = readText(path.join(references, 'NODE-06.md'));

  assert.match(plan, /applicable outbound call.*active and unexcepted/);
  assert.match(plan, /\[ERR-03\]\(references\/ERR-03\.md\)/);
  assert.match(plan, /\[NODE-06\]\(references\/NODE-06\.md\)/);
  assert.ok(fs.statSync(path.resolve(path.dirname(skillPath), 'references/ERR-03.md')).isFile());
  assert.ok(fs.statSync(path.resolve(path.dirname(skillPath), 'references/NODE-06.md')).isFile());
  assert.match(plan, /retry and failure contract/);
  assert.match(plan, /bounded timeout.*release owned timers on every exit/);

  assert.match(index, /\[External call or integration\]\(ERR-03\.md\)/);
  assert.match(index, /retry and failure contract.*stalled call/);

  assert.match(err03, /wire that signal to the deadline while preserving any caller cancellation/);
  assert.match(err03, /also bound the caller's wait with a timeout/);
  assert.match(err03, /\[NODE-06\]\(NODE-06\.md\)/);
  assert.match(err03, /existing retry and failure contract/);
  assert.match(err03, /never settles.*deadline/i);

  const incorrect = err03.slice(err03.indexOf('## Incorrect example'), err03.indexOf('## Correct example'));
  const correct = err03.slice(err03.indexOf('## Correct example'), err03.indexOf('## How to check'));
  assert.match(incorrect, /catch timeout/);
  assert.match(correct, /catch timeout/);

  assert.match(node06, /\[ERR-03\]\(ERR-03\.md\)/);
  assert.match(node06, /clear any fallback timeout timer in `finally`/);

  for (const [name, content] of [
    ['SKILL.md', skill],
    ['resolve.mjs', readText(RESOLVE_BIN)],
    ['references/README.md', index],
    ['references/ERR-03.md', err03],
    ['references/NODE-06.md', node06],
  ]) {
    assert.doesNotMatch(content, /WebhookTransport|webhook\.test/i, `${name} must not embed fixture-specific identifiers`);
  }
});

test('AC-143: --for-implementation returns the extended JSON contract', () => {
  const repo = makeTempDir('faber-spec-ac143-');
  try {
    fs.mkdirSync(path.join(repo, '.git'));
    fs.mkdirSync(path.join(repo, 'src'), { recursive: true });
    fs.writeFileSync(path.join(repo, 'package.json'), '{"name":"demo"}\n');
    fs.writeFileSync(path.join(repo, 'tsconfig.json'), '{}\n');
    fs.writeFileSync(path.join(repo, 'src', 'index.ts'), 'export {};\n');

    const implRun = runResolveCli(['--root', repo, '--for-implementation', 'src/index.ts']);
    assert.equal(implRun.code, 0, implRun.stderr);
    const implJson = JSON.parse(implRun.stdout);
    assert.deepEqual(
      Object.keys(implJson).sort(),
      [
        'active_ids',
        'deprecated_ids',
        'exceptions',
        'implementation_checks',
        'packs',
        'references_index',
        'standards_root',
        'warnings',
      ],
    );

    assert.equal(
      implJson.references_index,
      path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'references', 'README.md'),
    );
    assert.ok(fs.statSync(implJson.references_index).isFile());
    assert.match(implJson.implementation_checks.next_step, /does not load rule text or verify code/i);
    assert.match(implJson.implementation_checks.next_step, /trace reused helpers/i);
    assert.match(implJson.implementation_checks.next_step, /unrelated passing test suite/i);

    const byId = new Map(implJson.implementation_checks.critical_checks.map((c) => [c.id, c]));
    assert.deepEqual([...byId.keys()].sort(), ['DATA-03', 'ERR-03']);

    const err03 = byId.get('ERR-03');
    assert.equal(err03.page, path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'references', 'ERR-03.md'));
    assert.deepEqual(err03.also_read, [
      {
        id: 'NODE-06',
        page: path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'references', 'NODE-06.md'),
      },
    ]);
    assert.match(err03.check, /trace reused helpers to the real transport/i);
    assert.match(err03.check, /bounded timeout/i);
    assert.match(err03.check, /release owned timers on every exit/i);
    assert.match(err03.check, /retry and failure contract/i);
    assert.match(err03.check, /never settles/i);

    const data03 = byId.get('DATA-03');
    assert.equal(data03.page, path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'references', 'DATA-03.md'));
    assert.match(data03.check, /trace source reads through reused helpers/i);
    assert.match(data03.check, /default and maximum cap/i);

    const skill = readText(path.join(PACKAGE_ROOT, 'skills', 'faber-standards', 'SKILL.md'));
    assert.match(skill, /resolve\.mjs --root <repo-root> \[--for-implementation\]/);
    assert.match(skill, /Do not edit code until Steps 3 and 4 are complete\./);
    assert.match(skill, /Reusing an existing helper does not inherit an unchecked guarantee/);
    assert.match(skill, /Distinguish reusing a helper or passing an existing test suite from observed evidence/);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-144: --for-implementation omits a fully excepted rule', () => {
  const repo = makeTempDir('faber-spec-ac144-');
  try {
    fs.mkdirSync(path.join(repo, 'docs'));
    fs.writeFileSync(
      path.join(repo, 'docs', 'architecture.md'),
      [
        '# Architecture',
        '',
        '## Coding Standard Exceptions',
        '',
        '| Rule ID | Scope | Reason |',
        '| :--- | :--- | :--- |',
        '| ERR-03 | src/ | Local CLI with no outbound transport |',
        '',
      ].join('\n'),
    );

    const run = runResolveCli(['--root', repo, '--for-implementation', 'src/main.rs']);
    assert.equal(run.code, 0, run.stderr);
    const result = JSON.parse(run.stdout);
    assert.deepEqual(
      result.implementation_checks.critical_checks.map((check) => check.id),
      ['DATA-03'],
    );
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-145: --for-implementation omits an inactive companion link', () => {
  const repo = makeTempDir('faber-spec-ac145-');
  try {
    const run = runResolveCli(['--root', repo, '--for-implementation', 'src/main.rs']);
    assert.equal(run.code, 0, run.stderr);
    const result = JSON.parse(run.stdout);
    const err03 = result.implementation_checks.critical_checks.find((check) => check.id === 'ERR-03');
    assert.ok(err03);
    assert.equal('also_read' in err03, false);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-146: --for-implementation returns a null index when local references are unavailable', () => {
  const repo = makeTempDir('faber-spec-ac146-');
  try {
    const copiedResolver = path.join(repo, 'resolve.mjs');
    fs.copyFileSync(RESOLVE_BIN, copiedResolver);
    const stdout = execFileSync(
      process.execPath,
      [copiedResolver, '--root', repo, '--standards', STANDARDS_DIR, '--for-implementation'],
      { encoding: 'utf8' },
    );
    const result = JSON.parse(stdout);
    assert.equal(result.references_index, null);
    assert.deepEqual(
      result.implementation_checks.critical_checks.map(({ id, page }) => ({ id, page })),
      [{ id: 'DATA-03', page: null }, { id: 'ERR-03', page: null }],
    );
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('AC-147: --for-implementation omits a companion link without a common unexcepted target', () => {
  const repo = makeTempDir('faber-spec-ac147-');
  try {
    fs.mkdirSync(path.join(repo, 'api'));
    fs.writeFileSync(path.join(repo, 'api', 'package.json'), '{"name":"api"}\n');
    fs.mkdirSync(path.join(repo, 'docs'));
    fs.writeFileSync(
      path.join(repo, 'docs', 'architecture.md'),
      [
        '# Architecture',
        '',
        '## Coding Standard Exceptions',
        '',
        '| Rule ID | Scope | Reason |',
        '| :--- | :--- | :--- |',
        '| ERR-03 | api/ | The host owns outbound deadlines |',
        '',
      ].join('\n'),
    );

    const run = runResolveCli([
      '--root', repo, '--for-implementation', 'api/index.js', 'cli/main.rs',
    ]);
    assert.equal(run.code, 0, run.stderr);
    const result = JSON.parse(run.stdout);
    assert.ok(result.active_ids.includes('NODE-06'));
    const err03 = result.implementation_checks.critical_checks.find((check) => check.id === 'ERR-03');
    assert.ok(err03);
    assert.equal('also_read' in err03, false);
  } finally {
    fs.rmSync(repo, { recursive: true, force: true });
  }
});
