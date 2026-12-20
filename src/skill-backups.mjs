import * as fs from 'node:fs';
import * as path from 'node:path';

const LEGACY_BACKUP = /^faber-[a-z0-9-]+\.bak\.\d+(?:-\d+)?$/;

function entryAt(file) {
  return fs.lstatSync(file, { throwIfNoEntry: false });
}

function contains(root, file) {
  const relative = path.relative(root, file);
  return relative !== '..' && !relative.startsWith(`..${path.sep}`) && !path.isAbsolute(relative);
}

// Resolve existing prefixes, preserving the location of an ordinary dangling target.
// A dangling symlink in the prefix has no verifiable destination.
function resolveLocation(file) {
  try {
    return fs.realpathSync.native(file);
  } catch (error) {
    const name = path.basename(file);
    if (error.code !== 'ENOENT' || entryAt(file) || name === '.' || name === '..') throw error;
    return path.join(resolveLocation(path.dirname(file)), name);
  }
}

function linkText(file) {
  const bytes = fs.readlinkSync(file, { encoding: 'buffer' });
  const text = bytes.toString();
  if (!Buffer.from(text).equals(bytes)) throw new Error(`Cannot preserve non-UTF-8 link text at ${file}`);
  return text;
}

function planLinks(entry, payload, protectedPaths, relocations) {
  // Resolve the parent separately so a symlink at the entry root is not followed.
  const original = path.join(resolveLocation(path.dirname(entry)), path.basename(entry));
  const links = [];

  function visit(file, relative) {
    const stat = fs.lstatSync(file);
    if (!stat.isSymbolicLink()) {
      if (stat.isDirectory()) {
        for (const name of fs.readdirSync(file)) visit(path.join(file, name), path.join(relative, name));
      }
      return;
    }

    const text = linkText(file);
    // Let the filesystem follow symlinks before interpreting '..' components.
    const rawTarget = path.isAbsolute(text) ? text : `${path.dirname(file)}${path.sep}${text}`;
    let target;
    try {
      target = resolveLocation(rawTarget);
    } catch (cause) {
      throw new Error(`Cannot preserve the destination of ${file}: ${cause.message}`, { cause });
    }
    const destination = relative ? path.join(payload, relative) : payload;
    const internal = contains(original, target);
    const relocation = relocations.find(({ from }) => contains(from, target));
    if (!internal && !relocation && protectedPaths.some((root) => contains(root, target))) {
      throw new Error(`Cannot back up ${entry}: ${file} points to ${target}, which the installer replaces or removes. Move the link or its target before retrying.`);
    }
    const migrated = internal
      ? path.join(payload, path.relative(original, target))
      : relocation
        ? path.join(relocation.to, path.relative(relocation.from, target))
        : target;
    const replacement = internal && !path.isAbsolute(text) && process.platform !== 'win32'
      ? path.relative(path.dirname(destination), migrated) || '.'
      : migrated;
    if (text !== replacement) {
      const type = fs.statSync(file, { throwIfNoEntry: false })?.isDirectory() ? 'dir' : 'file';
      links.push({ path: relative, text, replacement, type });
    }
  }

  visit(original, '');
  return links;
}

export function legacySkillBackups(directory) {
  if (!fs.statSync(directory, { throwIfNoEntry: false })?.isDirectory()) return [];
  return fs.readdirSync(directory).filter((name) => LEGACY_BACKUP.test(name)).map((name) => path.join(directory, name));
}

function checkBackupParent(parent) {
  for (const dir of [path.dirname(parent), parent]) {
    const stat = entryAt(dir);
    if (stat && !stat.isDirectory()) {
      throw new Error(`Cannot use ${dir} for skill backups: move the existing link or file before retrying.`);
    }
  }
}

export function planSkillBackup({ entry, parent, discoveryRoots, replaceable, movedStores, uniquePath }) {
  checkBackupParent(parent);
  const realParent = resolveLocation(parent);
  if (discoveryRoots.some((root) => contains(resolveLocation(root), realParent))) {
    throw new Error(`Cannot use ${parent} for skill backups: it resolves inside a tool’s skills directory.`);
  }
  const bundle = uniquePath(path.join(parent, path.basename(entry)));
  const payload = path.join(realParent, path.basename(bundle), 'skill');
  const entryStat = fs.lstatSync(entry);
  const protectedPaths = replaceable.map((file) => path.join(resolveLocation(path.dirname(file)), path.basename(file)));
  const relocations = movedStores.filter(({ from }) => entryAt(from)?.isDirectory()).map(({ from, to }) => ({
    from: resolveLocation(from),
    to: path.join(resolveLocation(path.dirname(to)), path.basename(to)),
  }));
  return {
    entry,
    bundle,
    entryStat,
    links: planLinks(entry, payload, protectedPaths, relocations),
  };
}

// Keep the original symlink entries until publication succeeds so rollback is a rename,
// including on systems where link creation fails. The skill itself is moved without a copy.
export function withSkillBackup(plan, publish, failBackup) {
  const { entry, bundle, entryStat, links } = plan;
  const parent = path.dirname(bundle);
  const payload = path.join(bundle, 'skill');
  const journal = path.join(bundle, '.original-links');
  const staging = path.join(bundle, '.rebased-links');
  checkBackupParent(parent);
  fs.mkdirSync(parent, { recursive: true, mode: 0o700 });
  fs.mkdirSync(bundle, { mode: 0o700 });

  const swapped = [];
  let moved = false;
  try {
    failBackup();
    if (links.length) {
      fs.mkdirSync(journal);
      fs.mkdirSync(staging);
    }
    const record = { originalPath: entry, links: links.map(({ path, text, type }) => ({ path, text, type })) };
    fs.writeFileSync(path.join(bundle, 'recovery.json'), JSON.stringify(record, null, 2) + '\n', { flag: 'wx' });
    for (const [i, link] of links.entries()) {
      fs.symlinkSync(link.replacement, path.join(staging, String(i)), link.type);
    }

    const current = fs.lstatSync(entry);
    if (current.dev !== entryStat.dev || current.ino !== entryStat.ino) {
      throw new Error(`The skill at ${entry} changed during installation. Retry after changes to the skill have finished.`);
    }
    fs.renameSync(entry, payload);
    moved = true;
    for (const [i, link] of links.entries()) {
      const saved = path.join(journal, String(i));
      const file = link.path ? path.join(payload, link.path) : payload;
      if (linkText(file) !== link.text) throw new Error(`A link in ${entry} changed during installation.`);
      fs.renameSync(file, saved);
      swapped.push({ file, saved });
      fs.renameSync(path.join(staging, String(i)), file);
    }
    return publish();
  } catch (cause) {
    try {
      for (const { file, saved } of swapped.reverse()) fs.renameSync(saved, file);
      if (moved) {
        if (entryAt(entry)) throw new Error('another entry now occupies the original path');
        fs.renameSync(payload, entry);
      }
    } catch (rollbackError) {
      throw new Error(`Could not restore ${entry}: ${rollbackError.message}. Recover it using the files at ${bundle}.`, { cause });
    }
    fs.rmSync(bundle, { recursive: true, force: true });
    const detail = moved ? 'The previous skill was restored.' : 'The original skill was left in place.';
    throw new Error(`Could not install ${entry}: ${cause.message}. ${detail}`, { cause });
  }
}
