// Feature 10: optional scaffold of AGENTS.md and a one-line CLAUDE.md in a repository.
// Never overwrites or edits an existing path (FR-02, FR-07).
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PACKAGE_ROOT } from './installer.mjs';
import { findRepoRoot } from './pins.mjs';

export const CLAUDE_IMPORT_LINE = '@AGENTS.md';
const IMPORT_RE = /^\s*@(\.\/)?AGENTS\.md\s*$/m;

function lexists(p) {
  try {
    fs.lstatSync(p);
    return true;
  } catch (err) {
    if (err.code === 'ENOENT' || err.code === 'ENOTDIR') return false;
    throw err;
  }
}

function isRegularFile(p) {
  try {
    return fs.lstatSync(p).isFile();
  } catch {
    return false;
  }
}

export function agentsTemplatePath() {
  return path.join(PACKAGE_ROOT, 'templates', 'agents.md');
}

// Returns { root, files: [{ name, action: 'create'|'skip', hint? }] } or null outside a repository.
export function planAgentsScaffold(startDir) {
  const root = findRepoRoot(startDir);
  if (!root) return null;
  const files = ['AGENTS.md', 'CLAUDE.md'].map((name) => {
    const p = path.join(root, name);
    if (!lexists(p)) return { name, action: 'create' };
    const entry = { name, action: 'skip' };
    if (name === 'CLAUDE.md' && isRegularFile(p)) {
      try {
        if (!IMPORT_RE.test(fs.readFileSync(p, 'utf8'))) entry.hint = CLAUDE_IMPORT_LINE;
      } catch {
        // Unreadable: skip it without a hint rather than stop init.
      }
    }
    return entry;
  });
  return { root, files };
}

// The repository's own docs/templates/agents.md replaces the shipped template (FR-01).
function resolveTemplate(plan, templatePath) {
  if (templatePath) return templatePath;
  const own = path.join(plan.root, 'docs', 'templates', 'agents.md');
  return isRegularFile(own) ? own : agentsTemplatePath();
}

// Writes the planned files with an exclusive create; a file that appeared since the plan is skipped.
// A failed write is recorded per file (action 'error') so the caller can report what was created.
export function applyAgentsScaffold(plan, { templatePath } = {}) {
  const results = [];
  const template = plan.files.some((f) => f.name === 'AGENTS.md' && f.action === 'create')
    ? fs.readFileSync(resolveTemplate(plan, templatePath), 'utf8')
    : null;
  for (const f of plan.files) {
    if (f.action !== 'create') {
      results.push({ ...f });
      continue;
    }
    const content = f.name === 'AGENTS.md' ? template : `${CLAUDE_IMPORT_LINE}\n`;
    try {
      fs.writeFileSync(path.join(plan.root, f.name), content, { flag: 'wx' });
      results.push({ name: f.name, action: 'created' });
    } catch (err) {
      if (err.code === 'EEXIST') results.push({ name: f.name, action: 'skip' });
      else results.push({ name: f.name, action: 'error', error: err.message });
    }
  }
  return results;
}
