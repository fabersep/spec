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

// Walk prefixes in filesystem order, including links reached through another link.
// Missing components can describe a directory that backup creation would activate.
function traceLocation(file, visit, active = new Set()) {
  const parent = path.dirname(file);
  if (parent === file) return resolveLocation(file);
  const location = path.join(traceLocation(parent, visit, active), path.basename(file));
  visit(location);
  if (!entryAt(location)?.isSymbolicLink()) return location;
  if (active.has(location)) throw new Error(`Cannot resolve a symlink cycle at ${location}`);
  active.add(location);
  const text = linkText(location);
  const resolved = traceLocation(absoluteLinkTarget(path.dirname(location), text), visit, active);
  active.delete(location);
  return resolved;
}

function absoluteLinkTarget(parent, text) {
  return path.isAbsolute(text) ? text : `${parent}${path.sep}${text}`;
}

function rebasingCandidate(parent, text) {
  if (path.isAbsolute(text)) return text;
  // The link's parent is already physical, so its leading dots can be rebased
  // without folding a later '..' that follows a symlink.
  const parts = text.split(process.platform === 'win32' ? /[\\/]/ : '/');
  while (parts[0] === '.' || parts[0] === '..') {
    if (parts.shift() === '..') parent = path.dirname(parent);
  }
  return parts.length ? absoluteLinkTarget(parent, parts.join(path.sep)) : parent;
}

function discoveryContains(root, realParent) {
  try {
    const stat = fs.statSync(root, { throwIfNoEntry: false });
    if (stat) return stat.isDirectory() && contains(resolveLocation(root), realParent);
    return contains(traceLocation(root, () => {}), realParent);
  } catch (error) {
    if (error.code === 'ENOTDIR') return false;
    throw error;
  }
}

function planLinks(entry, payload, protectedPaths, changingPaths, relocations) {
  // Resolve the parent separately so a symlink at the entry root is not followed.
  const original = path.join(resolveLocation(path.dirname(entry)), path.basename(entry));
  const links = [];
  let dependsOnMovedStore = false;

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
    const rawTarget = absoluteLinkTarget(path.dirname(file), text);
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
    const candidate = rebasingCandidate(path.dirname(file), text);
    let stable = true;
    traceLocation(candidate, (location) => {
      if (contains(original, location) || protectedPaths.some((root) => contains(root, location))) stable = false;
      if (relocations.some(({ from }) => contains(from, location))) {
        dependsOnMovedStore = true;
      } else if (!contains(original, location) && changingPaths.some((root) => contains(root, location))) {
        // Rebasing can save the backup's link but cannot restore an original
        // path through content changed outside its rollback.
        throw new Error(`Cannot back up ${entry}: ${file} points through ${location}, which the installer replaces or removes. Move the link or its target before retrying.`);
      }
    });
    const migrated = internal
      ? path.join(payload, path.relative(original, target))
      : relocation
        ? path.join(relocation.to, path.relative(relocation.from, target))
        : stable ? candidate : target;
    const replacement = internal && !path.isAbsolute(text) && process.platform !== 'win32'
      ? path.relative(path.dirname(destination), migrated) || '.'
      : migrated;
    if (text !== replacement) {
      const type = fs.statSync(file, { throwIfNoEntry: false })?.isDirectory() ? 'dir' : 'file';
      links.push({ path: relative, text, replacement, type });
    }
  }

  visit(original, '');
  return { links, dependsOnMovedStore };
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

export function planSkillBackup({ entry, parent, discoveryRoots, replaceable, changing, movedStores, uniquePath }) {
  checkBackupParent(parent);
  const realParent = resolveLocation(parent);
  if (discoveryRoots.some((root) => discoveryContains(root, realParent))) {
    throw new Error(`Cannot use ${parent} for skill backups: it resolves inside a tool’s skills directory.`);
  }
  const bundle = uniquePath(path.join(parent, path.basename(entry)));
  const payload = path.join(realParent, path.basename(bundle), 'skill');
  const entryStat = fs.lstatSync(entry);
  const physicalEntry = (file) => path.join(resolveLocation(path.dirname(file)), path.basename(file));
  const protectedPaths = replaceable.map(physicalEntry);
  const changingPaths = changing.map(physicalEntry);
  const relocations = movedStores.filter(({ from }) => entryAt(from)?.isDirectory()).map(({ from, to }) => ({
    from: resolveLocation(from),
    to: path.join(resolveLocation(path.dirname(to)), path.basename(to)),
  }));
  return {
    entry,
    bundle,
    entryStat,
    ...planLinks(entry, payload, protectedPaths, changingPaths, relocations),
  };
}

// Keep the original symlink entries until publication succeeds so rollback is a rename,
// including on systems where link creation fails. The skill itself is moved without a copy.
function prepareSkillBackup(plan, failBackup, rollbacks) {
  const { entry, bundle, entryStat, links } = plan;
  const parent = path.dirname(bundle);
  const payload = path.join(bundle, 'skill');
  const journal = path.join(bundle, '.original-links');
  const staging = path.join(bundle, '.rebased-links');
  checkBackupParent(parent);
  const createdParent = fs.mkdirSync(parent, { recursive: true, mode: 0o700 });
  if (createdParent) {
    rollbacks.push(() => {
      for (let dir = parent; contains(createdParent, dir); dir = path.dirname(dir)) {
        try {
          fs.rmdirSync(dir);
        } catch (error) {
          if (error.code === 'ENOTEMPTY' || error.code === 'EEXIST') break;
          if (error.code !== 'ENOENT') throw error;
        }
      }
    });
  }
  fs.mkdirSync(bundle, { mode: 0o700 });

  const swapped = [];
  let moved = false;
  rollbacks.push(() => {
    try {
      for (const { file, saved } of swapped.reverse()) fs.renameSync(saved, file);
      if (moved) {
        if (entryAt(entry)) throw new Error('another entry now occupies the original path');
        fs.renameSync(payload, entry);
      }
    } catch (error) {
      throw new Error(`Could not restore ${entry}: ${error.message}. Recover it using the files at ${bundle}.`);
    }
    fs.rmSync(bundle, { recursive: true, force: true });
    return moved;
  });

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
}

export function withSkillBackups(plans, publish, failBackup) {
  const rollbacks = [];
  let entry = plans[0].entry;
  try {
    for (const plan of plans) {
      entry = plan.entry;
      prepareSkillBackup(plan, failBackup, rollbacks);
    }
    return publish((rollback) => rollbacks.push(rollback));
  } catch (cause) {
    const failures = [];
    let restored = false;
    for (const rollback of rollbacks.reverse()) {
      try {
        if (rollback()) restored = true;
      } catch (error) {
        failures.push(error.message);
      }
    }
    const detail = failures.length ? failures.join(' ')
      : restored ? 'The previous skill was restored.' : 'The original skill was left in place.';
    throw new Error(`Could not install ${entry}: ${cause.message}. ${detail}`, { cause });
  }
}
