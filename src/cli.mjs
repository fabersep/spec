#!/usr/bin/env node
import {
  getPackageVersion,
  getStatus,
  installEngines,
  uninstallEngines,
  validateEngineIds,
} from './installer.mjs';
import { promptMultiSelect } from './prompt.mjs';
import {
  PINS_HINT,
  REPO_RESET_HINT,
  applyInitPins,
  hasGlobalPinsTool,
  parseInitPins,
  promptPins,
  runPins,
  staleWarnings,
  statusPinsLine,
} from './pins-cli.mjs';
import { applyAgentsScaffold, planAgentsScaffold } from './scaffold.mjs';
import { bold, dim, green, red, yellow } from './term.mjs';

function printHelp() {
  const version = getPackageVersion();
  console.log(`${bold(`FaberSEP Spec v${version}`)} — Spec-driven templates & faber-* skills for AI coding agents

${bold('Usage:')}
  faber-spec init [options]       Detect installed AI tools and install faber-* skills
  faber-spec status               Show installed version, skills, and connected tools
  faber-spec uninstall [options]  Remove FaberSEP Spec links/files from AI tools
  faber-spec pins [options]       List skills and their pins (short always-on rules)
  faber-spec pins on|off <id…|all> [--repo <path>]
                                  Turn pins on or off globally, or for one repository
  faber-spec pins reset <id…|all> --repo <path>
                                  Remove a repository's own pin entries

${bold('Init options:')}
  -y, --yes                  Skip interactive prompt and install into all detected tools
  --engine <list>            Comma-separated tools: antigravity,claude-code,codex,cursor
  --preview, --dry-run       Show what would change without modifying disk
  --apply                    Accepted for compatibility; init applies by default
  --link                     Link directly to this local checkout (for contributors)
  --pins <ids|all|none>      Global pins to turn on (default: default-on pins on first install; keep current on upgrade, plus new default-on pins once)
  --scaffold-agents          Also create AGENTS.md and a one-line CLAUDE.md (@AGENTS.md) in the current Git repository; never overwrites a file
  --undo                     Alias for uninstall

${bold('Pins options:')}
  --engine <list>            Only these tools' global instruction files
  --repo <path>              The repository's AGENTS.md instead of the global files
  --json                     Print the list as JSON
  --preview, --dry-run       Show the block lines that would change without writing

${bold('Examples:')}
  faber-spec init
  faber-spec init --yes
  faber-spec init --engine antigravity,claude-code
  faber-spec init --preview
  faber-spec status
  faber-spec pins
  faber-spec pins on docs release
  faber-spec pins off standards --repo .
  faber-spec uninstall
`);
}

function parseArgs(argv) {
  const args = argv.slice(2);
  let command = null;
  const positionals = [];
  const flags = {
    json: false,
    repo: null,
    pins: null,
    yes: false,
    dryRun: false,
    link: false,
    scaffoldAgents: false,
    undo: false,
    help: false,
    version: false,
    engines: null,
  };

  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    if (arg === '-h' || arg === '--help') {
      flags.help = true;
    } else if (arg === '-v' || arg === '--version') {
      flags.version = true;
    } else if (arg === '-y' || arg === '--yes') {
      flags.yes = true;
    } else if (arg === '--dry-run' || arg === '--preview') {
      flags.dryRun = true;
    } else if (arg === '--apply') {
      // Backwards-compatible alias: init applies by default.
    } else if (arg === '--link') {
      flags.link = true;
    } else if (arg === '--scaffold-agents') {
      flags.scaffoldAgents = true;
    } else if (arg === '--undo') {
      flags.undo = true;
    } else if (arg === '--engine' || arg === '--engines') {
      const val = args[++i];
      if (!val) throw new Error(`${arg} requires a comma-separated list of engines`);
      flags.engines = val
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
    } else if (arg.startsWith('--engine=')) {
      flags.engines = arg
        .slice('--engine='.length)
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
    } else if (arg === '--json') {
      flags.json = true;
    } else if (arg === '--repo') {
      const val = args[++i];
      if (!val) throw new Error('--repo requires a path');
      flags.repo = val;
    } else if (arg.startsWith('--repo=')) {
      flags.repo = arg.slice('--repo='.length);
    } else if (arg === '--pins') {
      const val = args[++i];
      if (val === undefined) throw new Error('--pins requires pin IDs, all or none');
      flags.pins = val;
    } else if (arg.startsWith('--pins=')) {
      flags.pins = arg.slice('--pins='.length);
    } else if (!arg.startsWith('-') && !command) {
      command = arg;
    } else if (!arg.startsWith('-') && command === 'pins') {
      positionals.push(arg);
    } else {
      throw new Error(`Unknown argument: ${arg}`);
    }
  }

  if (flags.engines && flags.engines.length === 0) {
    throw new Error(
      'the tool list is empty. Supported tools: antigravity, claude-code, codex, cursor',
    );
  }

  return { command, flags, positionals };
}

const CANCELLED = 'Cancelled. Nothing was modified.';

// Feature 02 FR-02: a plugin manifest the user keeps above ~/.faber/spec-skills/ can make
// Codex prefix the skill names again; say where it is.
function manifestWarning(manifest) {
  return `${manifest} sits above the per-skill tree, so Codex may still show the skills as <name>:faber-*. Move that .claude-plugin folder to get plain names.`;
}

async function runInit(flags) {
  if (flags.undo) {
    return runUninstall(flags);
  }

  if (flags.scaffoldAgents && !planAgentsScaffold(process.cwd())) {
    console.error(red('Error: --scaffold-agents needs the current folder to be inside a Git repository. Nothing was installed or written.'));
    return 1;
  }
  const version = getPackageVersion();
  const pinSelection = parseInitPins(flags.pins);
  if (flags.engines) validateEngineIds(flags.engines);
  const statusBefore = getStatus();
  const installedBefore = statusBefore.engines.filter((e) => e.installed).map((e) => e.id);
  // Read before init restages, per tool: the upgrade adds default-on pins shipped after it
  // (FR-11). A linked tool's pins come from the checkout, not from an older staged store.
  const previousVersion = Object.fromEntries(
    statusBefore.engines.map((e) => [e.id, e.linked ? statusBefore.linkedPinsVersion : statusBefore.installedPinsVersion]),
  );
  const detectedList = statusBefore.engines;
  const availableList = detectedList.filter((e) => e.detected || e.installed);
  // --yes, --preview and a non-terminal stdin skip both screens (feature 02 FR-01).
  const interactive = !flags.yes && !flags.dryRun && Boolean(process.stdin.isTTY);
  let selectedIds = flags.engines;
  let deselectedIds = [];

  // Both screens are answered before anything on disk changes, so cancelling either one
  // leaves everything as it was (feature 02 FR-01).
  if (!selectedIds) {
    if (!interactive) {
      selectedIds = detectedList.filter((e) => e.detected).map((e) => e.id);
      if (selectedIds.length === 0) {
        console.log(
          yellow(
            'No supported AI coding tools were auto-detected (~/.gemini, ~/.claude, ~/.codex, ~/.cursor).',
          ),
        );
        console.log(
          'Specify targets explicitly, e.g.: faber-spec init --engine claude-code,antigravity',
        );
        return 1;
      }
    } else {
      const promptList = availableList.length > 0 ? availableList : detectedList;
      console.log('');
      selectedIds = await promptMultiSelect({
        title: `FaberSEP Spec v${version} — Select AI coding tools to install into:`,
        subtitle:
          availableList.length > 0
            ? 'Detected tools are pre-selected. Uncheck any tool to skip or remove it, then press Enter.'
            : 'No AI coding tools were auto-detected. Select any tool to install into, then press Enter.',
        items: promptList.map((e) => ({
          id: e.id,
          label: e.label,
          hint: e.installed
            ? `(installed: ${e.detectHint})`
            : e.detected
              ? `(detected: ${e.detectHint})`
              : `(${e.detectHint})`,
          checked: e.detected || e.installed,
        })),
      });

      if (selectedIds === null) {
        console.log(dim(CANCELLED));
        return 0;
      }

      const selectedSet = new Set(selectedIds);
      deselectedIds = promptList
        .filter((e) => e.installed && !selectedSet.has(e.id))
        .map((e) => e.id);

      if (selectedIds.length === 0 && deselectedIds.length === 0) {
        console.log(yellow('No tools selected. Nothing was installed.'));
        return 0;
      }
    }
  }

  const remainingIds = installedBefore.filter((id) => !deselectedIds.includes(id));
  let selection = pinSelection;
  if (selection === null && interactive && selectedIds.length > 0 && hasGlobalPinsTool(selectedIds)) {
    const answer = await promptPins(selectedIds, { installedBefore, previousVersion, remainingIds });
    if (answer.cancelled) {
      console.log(dim(CANCELLED));
      return 0;
    }
    selection = answer.selection;
  }

  // The scaffold item is answered with the other screens, before anything changes (feature 10 FR-02).
  let scaffoldAgents = flags.scaffoldAgents;
  if (!scaffoldAgents && interactive && selectedIds.length > 0) {
    const plan = planAgentsScaffold(process.cwd());
    if (plan && plan.files.some((f) => f.action === 'create')) {
      const answer = await promptMultiSelect({
        title: 'Optional: create the agent entry files in this repository',
        subtitle: 'Creates only the missing ones and never overwrites. Press Space to choose, then Enter.',
        items: [{ id: 'scaffold', label: 'AGENTS.md + CLAUDE.md', hint: `(${plan.root})`, checked: false }],
      });
      if (answer === null) {
        console.log(dim(CANCELLED));
        return 0;
      }
      scaffoldAgents = answer.includes('scaffold');
    }
  }

  // Plans (and refuses, if a path cannot be kept safe) before the first change.
  const summary = installEngines({
    engines: selectedIds,
    linkDev: flags.link,
    dryRun: true,
  });

  if (deselectedIds.length > 0) {
    const removed = uninstallEngines({
      engines: deselectedIds,
      // The store stays when other tools are being installed in this run, and the per-skill
      // tree stays when a per-skill tool is (feature 02 FR-03).
      removeCanonical: selectedIds.length === 0,
      keepSkillsTree: summary.skillsTree !== null && summary.results.some((r) => r.mode === 'skills'),
      dryRun: flags.dryRun,
    });
    const prefix = flags.dryRun ? '[dry-run] Would remove' : 'Removed';
    for (const item of removed.removed) {
      console.log(`  ${green('✓')} ${prefix} (${item.label}): ${item.path}`);
    }
    if (removed.removedSkillsTree) {
      console.log(`  ${green('✓')} ${prefix} per-skill tree: ${removed.removedSkillsTree}`);
    }
    if (removed.removedCanonical) {
      console.log(`  ${green('✓')} ${prefix} canonical store: ${removed.canonicalRoot}`);
    }
    if (selectedIds.length === 0) {
      console.log(dim('\nProject docs/ folders, AGENTS.md and CLAUDE.md in your repositories were not touched.'));
      return 0;
    }
  }

  if (flags.dryRun) {
    console.log(bold(`[dry-run] Would install FaberSEP Spec v${summary.version}`));
    console.log(`  Canonical store: ${summary.canonicalRoot}`);
    if (summary.skillsTree) {
      console.log(`  Per-skill tree (Codex, Cursor): ${summary.skillsTree.root} (would ${summary.skillsTree.action})`);
      if (summary.skillsTree.manifestAbove) console.log(yellow(`  ! ${manifestWarning(summary.skillsTree.manifestAbove)}`));
    }
    console.log(`  Skills (${summary.skills.length}): ${summary.skills.join(', ')}`);
    for (const b of summary.storeBackups) {
      console.log(yellow(`  would back up ${b.from} -> ${b.to} (not created by FaberSEP Spec)`));
    }
    for (const r of summary.results) {
      console.log(`  • ${r.label}: ${r.targets.join(', ')}`);
      for (const b of r.backups) console.log(yellow(`    would back up ${b.from} -> ${b.to} (not created by FaberSEP Spec)`));
      reportLegacyBackups(r.legacyBackups);
      if (r.relinked.length > 0) console.log(`    would relink ${r.relinked.length} skills made by an earlier version into the per-skill tree`);
      for (const stale of r.staleRemoved || []) {
        console.log(`    would remove skill no longer shipped: ${stale}`);
      }
    }
    const pinsPreview = applyInitPins({ selectedIds, installedBefore, selection, dryRun: true, previousVersion, remainingIds });
    const dryPlan = scaffoldAgents && !pinsPreview.failed ? planAgentsScaffold(process.cwd()) : null;
    if (dryPlan) {
      const plan = dryPlan;
      for (const f of plan.files) console.log(`  [dry-run] ${f.action === 'create' ? 'Would create' : 'Would skip (already there)'} ${plan.root}/${f.name}`);
    }
    return pinsPreview.failed ? 1 : 0;
  }

  for (const r of summary.results) reportLegacyBackups(r.legacyBackups);
  const done = installEngines({
    engines: selectedIds,
    linkDev: flags.link,
    onSkillBackup: (b) => console.log(yellow(`  backed up ${b.from} (not created by FaberSEP Spec) to: ${b.to}`)),
  });

  console.log(green(`✓ Installed FaberSEP Spec v${done.version}`));
  console.log(dim(`  Source: ${done.canonicalRoot}`));
  if (done.skillsTree) {
    const shared = done.skillsTree.shared === 'copy' ? ' (rules, templates and standards copied: links are not allowed here)' : '';
    console.log(dim(`  Per-skill tree (Codex, Cursor): ${done.skillsTree.root}${shared}`));
    if (done.skillsTree.manifestAbove) console.log(yellow(`  ! ${manifestWarning(done.skillsTree.manifestAbove)}`));
  }
  for (const p of done.leftovers) console.log(yellow(`  ! Could not remove the previous copy at ${p}; delete it when convenient.`));
  console.log(dim(`  Skills (${done.skills.length}): ${done.skills.join(', ')}`));
  for (const b of done.storeBackups) console.log(yellow(`  backed up ${b.from} (not created by FaberSEP Spec) to: ${b.to}`));
  console.log('');
  for (const r of done.results) {
    const targetSummary =
      r.mode === 'plugin' ? r.targets[0] : `${r.targets.length} skills -> ${r.targets[0].replace(/\/faber-[^/]+$/, '')}`;
    console.log(`  ${green('✓')} ${bold(r.label.padEnd(22))} ${targetSummary} ${dim(`(${r.method})`)}`);
    if (r.mode === 'plugin') {
      for (const b of r.backups) console.log(yellow(`    backed up ${b.from} (not created by FaberSEP Spec) to: ${b.to}`));
    }
    if (r.relinked.length > 0) console.log(dim(`    relinked ${r.relinked.length} skills made by an earlier version into the per-skill tree`));
    for (const stale of r.staleRemoved || []) {
      console.log(dim(`    removed skill no longer shipped: ${stale}`));
    }
  }
  const pinsResult = applyInitPins({ selectedIds, installedBefore, selection, dryRun: false, previousVersion, remainingIds });
  if (pinsResult.failed) {
    // Skills are linked, but at least one pins block was left as it was (06 FR-06).
    console.log('');
    console.error(
      yellow(
        `FaberSEP Spec was installed only partially: the pins block in ${pinsResult.failedFiles.join(', ')} was not changed because its markers are malformed. Fix or remove that block, then run init again.`,
      ),
    );
    return 1;
  }
  let scaffoldFailed = false;
  if (scaffoldAgents) scaffoldFailed = !runScaffold();
  if (installedBefore.length === 0 && !pinsResult.anyOn) {
    console.log('');
    console.log(PINS_HINT);
  }
  for (const w of staleWarnings()) console.log(yellow(`  ! ${w}`));
  console.log('');
  console.log(bold('Next step:'));
  console.log('  Open any project in your AI coding tool and ask:');
  console.log(dim('  "Run faber-init-arch to document this repository\'s architecture."'));
  console.log('');
  return scaffoldFailed ? 1 : 0;
}

// Feature 10: writes the missing entry files; returns false when a write failed.
function runScaffold() {
  try {
    const plan = planAgentsScaffold(process.cwd());
    if (!plan) throw new Error('the current folder is no longer inside a Git repository');
    let ok = true;
    for (const r of applyAgentsScaffold(plan)) {
      if (r.action === 'error') {
        ok = false;
        console.error(red(`  ✗ Could not create ${plan.root}/${r.name}: ${r.error}`));
      } else if (r.action === 'created') console.log(`  ${green('✓')} Created ${plan.root}/${r.name}`);
      else console.log(`  ${dim('-')} Skipped ${plan.root}/${r.name} (already there, left as it is)`);
      if (r.hint) console.log(yellow(`    ${r.name} does not import AGENTS.md. Add this line to it:\n    @AGENTS.md`));
    }
    return ok;
  } catch (err) {
    console.error(red(`  ✗ Could not scaffold AGENTS.md and CLAUDE.md: ${err.message}`));
    return false;
  }
}

function reportLegacyBackups(backups = []) {
  for (const backup of backups) {
    console.log(yellow(`  ! Possible skill discovery conflict: ${backup}. See the manual recovery guide: https://github.com/fabersep/spec/blob/main/docs/guide.md#recovering-a-skill-backup`));
  }
}

function runStatus() {
  const st = getStatus();
  console.log(bold(`FaberSEP Spec Status`));
  if (st.canonicalExists || !st.linkedRoot) {
    console.log(
      `  Canonical store: ${st.canonicalRoot} ${
        st.canonicalExists
          ? green(`(v${st.installedVersion || '?'})`)
          : st.canonicalUnmanaged
            ? yellow('(not managed: holds files FaberSEP Spec did not create; init backs them up)')
            : yellow('(not installed)')
      }`,
    );
  }
  if (st.linkedRoot) {
    console.log(`  Linked checkout: ${st.linkedRoot} ${green(`(v${st.linkedVersion || '?'})`)}`);
  }
  if (st.skillsTreeState !== 'absent' || st.engines.some((e) => e.mode === 'skills' && e.installed)) {
    const treeState = {
      managed: green('(managed)'),
      unowned: yellow('(not managed: holds files FaberSEP Spec did not create; init for Codex or Cursor backs them up)'),
      absent: dim('(absent)'),
    }[st.skillsTreeState];
    console.log(`  Per-skill tree:  ${st.skillsTreeRoot} ${treeState}`);
    if (st.skillsTreeManifestAbove) console.log(yellow(`  ! ${manifestWarning(st.skillsTreeManifestAbove)}`));
  }
  console.log(`  Skills (${st.skills.length}): ${st.skills.join(', ')}`);
  console.log('');
  for (const e of st.engines) {
    const state = e.installed
      ? green('installed')
      : e.unmanaged
        ? yellow('not managed (not ours)')
        : e.detected
        ? yellow('detected (not linked)')
        : dim('not detected');
    const detail = e.installed
      ? e.mode === 'plugin'
        ? e.targetHint
        : `${e.installedSkills.length}/${st.skills.length} skills in ${e.targetHint}`
      : e.unmanaged
        ? `${e.targetHint} holds files FaberSEP Spec did not create; init backs them up`
        : e.detectHint;
    console.log(`  ${e.label.padEnd(23)} ${state.padEnd(28)} ${dim(detail)}`);
    if (e.installed && e.unmanagedSkills.length > 0) {
      console.log(`  ${''.padEnd(23)} ${yellow(`not managed: ${e.unmanagedSkills.join(', ')} (FaberSEP Spec did not create these; init backs them up)`)}`);
    }
    reportLegacyBackups(e.legacyBackups);
    if (e.installed) console.log(`  ${''.padEnd(23)} ${dim(statusPinsLine(e.id))}`);
  }
  const warnings = staleWarnings(st);
  if (warnings.length > 0) console.log('');
  for (const w of warnings) console.log(yellow(`  ! ${w}`));
  return 0;
}

function runUninstall(flags) {
  const res = uninstallEngines({
    engines: flags.engines || undefined,
    dryRun: flags.dryRun,
  });

  const keptNotes = [res.keptUnownedStore, res.keptUnownedSkillsTree]
    .filter(Boolean)
    .map((p) => `Kept ${p}: it holds files FaberSEP Spec did not create.`);
  if (
    res.removed.length === 0 &&
    !res.removedCanonical &&
    !res.removedTemplates &&
    !res.removedSkillsTree &&
    res.blocks.length === 0
  ) {
    console.log(dim('Nothing to uninstall — FaberSEP Spec was not installed.'));
    for (const note of keptNotes) console.log(dim(note));
    return 0;
  }

  const prefix = flags.dryRun ? '[dry-run] Would remove' : 'Removed';
  for (const b of res.blocks.filter((x) => !x.error)) {
    console.log(`  ${green('✓')} ${prefix} pins block (${b.label}): ${b.file}`);
  }
  for (const b of res.blockErrors) {
    console.error(red(`  ✗ Could not remove the pins block in ${b.file} (malformed markers); kept ${res.canonicalRoot}. Fix the file and run uninstall again.`));
  }
  for (const item of res.removed) {
    console.log(`  ${green('✓')} ${prefix} (${item.label}): ${item.path}`);
  }
  if (res.removedSkillsTree) {
    console.log(`  ${green('✓')} ${prefix} per-skill tree: ${res.removedSkillsTree}`);
  }
  if (res.removedCanonical) {
    console.log(`  ${green('✓')} ${prefix} canonical store: ${res.canonicalRoot}`);
  }
  if (res.removedTemplates) {
    console.log(`  ${green('✓')} ${prefix} linked templates: ${res.removedTemplates}`);
  }
  for (const note of keptNotes) console.log(yellow(`  ${note}`));
  console.log(dim('\nProject docs/ folders, AGENTS.md and CLAUDE.md in your repositories were not touched.'));
  console.log(dim(REPO_RESET_HINT));
  return res.blockErrors.length > 0 ? 1 : 0;
}

async function main() {
  try {
    const { command, flags, positionals } = parseArgs(process.argv);
    if (flags.version) {
      console.log(getPackageVersion());
      return 0;
    }
    if (flags.help || !command) {
      printHelp();
      return 0;
    }
    if (command === 'init') {
      return await runInit(flags);
    }
    if (command === 'pins') {
      return await runPins(flags, positionals);
    }
    if (command === 'status') {
      return runStatus();
    }
    if (command === 'uninstall' || command === 'remove') {
      return runUninstall(flags);
    }
    console.error(red(`Unknown command: ${command}`));
    printHelp();
    return 1;
  } catch (err) {
    console.error(red(`Error: ${err.message}`));
    return 1;
  }
}

process.exitCode = await main();
