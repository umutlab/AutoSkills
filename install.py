"""Install AutoSkills from a local checkout. No network or third-party packages."""
import argparse
import hashlib
import os
from pathlib import Path
import stat
import sys
import tempfile

VERSION = '0.2.0'
SOURCE = Path(__file__).resolve().parent / 'skills/autoskills/SKILL.md'
START = b'<!-- autoskills:start -->'
END = b'<!-- autoskills:end -->'
STAMP = b'<!-- autoskills:sha256='
LEGACY = 'd49253d0a3926b98926766646914a63bdde8c4f50003befe0329fc6151d75d27'
HOSTS = ('auto','shared','codex','cursor','antigravity','claude','all')
RULE = b"""## AutoSkills
For each user request, consult the enabled autoskills skill once before
substantive work. Match requirements to available skills, apply relevant
workflows and verify results. If autoskills is unavailable, follow this
routine directly. Skip unrelated skills and never recurse into this rule."""


def lf(data):
    return data.replace(b'\r\n', b'\n')


def digest(data):
    return hashlib.sha256(lf(data)).hexdigest().encode()


def skill_data():
    raw = lf(SOURCE.read_bytes())
    raw.decode('utf8')
    if not raw.startswith(b'---\nname: autoskills\n') or b'\n---\n' not in raw[4:]:
        raise ValueError('Invalid source SKILL.md')
    if STAMP in raw:
        raise ValueError('Use the original source checkout')
    return raw.rstrip() + b'\n'


def skill(old, remove):
    if old is not None:
        body, marker, stamp = lf(old).rpartition(STAMP)
        if not marker or stamp != digest(body) + b' -->\n':
            raise ValueError('Existing skill is unmanaged or edited')
    if remove:
        return None
    body = skill_data()
    new = body + STAMP + digest(body) + b' -->\n'
    return old if old and lf(old) == new else new


def rules(old, remove):
    raw = old or b''
    raw.decode('utf8')
    if raw.count(START) != raw.count(END) or raw.count(START) > 1:
        raise ValueError('Ambiguous AutoSkills markers')
    nl = b'\r\n' if b'\r\n' in raw else b'\n'
    mode = b'new' if old is None else b'append' if raw else b'empty'
    left, right = raw, b''
    if START in raw:
        left, _, rest = raw.partition(START)
        middle, end, right = rest.partition(END)
        if not end:
            raise ValueError('Reversed markers')
        # A trailing CR in user text can form a new CRLF with our separator.
        # Keep the block's own line endings stable across repeated installs.
        nl = b'\r\n' if middle.startswith(b'\r\n') else b'\n'
        block = START + middle + END
        if digest(block).decode() == LEGACY:
            mode = b'append' if left else b'empty'
        else:
            header, _, body = lf(middle).removeprefix(b'\n').partition(b'\n')
            mode = header.split(b" ")[2:3]
            if mode not in ([b'new'],[b'append'],[b'empty']):
                raise ValueError('Unrecognized rule block')
            mode = mode[0]
            if header != STAMP + digest(mode + body) + b' ' + mode + b' -->':
                raise ValueError('Edited rule block')
        if remove:
            if mode == b'append':
                for separator in (b'\r\n\r\n', b'\n\n'):
                    if left.endswith(separator):
                        left = left[:-len(separator)]
                        break
            right = right.removeprefix(b'\r\n' if right.startswith(b'\r\n') else b'\n')
            if left and right and not left.endswith((b'\n',b'\r')):
                left += nl
            return (left + right) or (None if mode == b'new' else b'')
    elif remove:
        return old
    else:
        if raw:
            left += nl*2
        right = nl
    body = RULE + b'\n'
    header = STAMP + digest(mode + body) + b' ' + mode + b' -->'
    return left + (START+b'\n'+header+b'\n'+body+END).replace(b'\n',nl) + right


def detect(root):
    signals = {'claude': ('CLAUDECODE','CLAUDE_CODE_ENTRYPOINT'),
               'codex': ('CODEX_THREAD_ID','CODEX_CI'),
               'cursor': ('CURSOR_AGENT','CURSOR_TRACE_ID'),
               'antigravity': ('ANTIGRAVITY_AGENT',)}
    found = [k for k,v in signals.items() if any(os.getenv(x) for x in v)]
    if not found:
        found = [k for k in signals if (root/('.'+k)).is_dir()]
        if not found:
            found = [host for host, filename in [('shared','AGENTS.md'),('claude','CLAUDE.md')]
                     if (root/filename).is_file()]
    if len(found) != 1:
        raise ValueError('Cannot identify one host. Select --target explicitly.')
    return found[0]


def read(path, root):
    for item in (path, *path.parents):
        if item == root:
            break
        if item.is_symlink() or (os.name == 'nt' and item.exists() and
                item.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError(f'Refusing linked path: {item}')
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError(f'Expected an unlinked regular file: {path}')
    return path.read_bytes()


def write(path, data):
    if data is None:
        path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            out.write(data)
            out.flush()
        except BaseException:
            out.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        if path.exists():
            tmp.chmod(stat.S_IMODE(path.stat().st_mode))
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)


def apply(root, changes):
    done, created = [], []
    try:
        for path, old, new in changes:
            if read(path, root) != old:
                raise ValueError(f'File changed during installation: {path}')
            for folder in reversed(path.relative_to(root).parents):
                parent = root/folder
                if not parent.exists():
                    parent.mkdir()
                    created.append(parent)
            write(path,new)
            done.append((path,old,new))
        for path, _, new in changes:
            if read(path,root) != new:
                raise OSError(f'Write verification failed: {path}')
    except BaseException as error:
        failures = []
        for path, old, new in reversed(done):
            try:
                if read(path,root) != new:
                    raise ValueError('concurrent edit')
                write(path,old)
            except (OSError, ValueError):
                failures.append(str(path))
        for folder in reversed(created):
            try:
                folder.rmdir()
            except OSError:
                pass
        if failures:
            raise OSError(f'Rollback incomplete: {failures}') from error
        raise


def install(root, target='auto', remove=False, preview=False, verify=False,
            update=False, personal=False):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Expected a project directory')
    if target == 'auto':
        target = detect(root)
    print(f'AutoSkills {VERSION} | {target} | {root}')
    paths = {}
    if target != 'claude':
        paths[root/'.agents/skills/autoskills/SKILL.md'] = skill
        if not personal:
            if target in ('codex','shared','all') and not remove and read(root/'AGENTS.override.md',root):
                raise ValueError('AGENTS.override.md shadows AGENTS.md. Resolve it first.')
            paths[root/'AGENTS.md'] = rules
    if target in ('all','claude'):
        paths[root/'.claude/skills/autoskills/SKILL.md'] = skill
        if not personal:
            paths[root/'CLAUDE.md'] = rules
    changes = []
    found = False
    for path, transform in paths.items():
        old = read(path,root)
        found |= old is not None and (transform is skill or START in old)
        try:
            new = transform(old,remove)
        except ValueError as exc:
            raise ValueError(f'{path}: {exc}. Preserve edits separately before retrying.') from exc
        if old != new:
            if not verify and old is not None and not path.stat().st_mode & 0o222:
                raise ValueError(f'Read-only file: {path}')
            changes.append((path,old,new))
    if update and not found:
        raise ValueError('No installation to update')
    for path,old,new in changes:
        action = 'delete' if new is None else 'create' if old is None else 'modify'
        print(f'{action}: {path}')
    if verify and changes:
        raise ValueError('Missing or outdated files')
    if not preview and not verify:
        apply(root,changes)
    print('Verified files' if verify else 'Preview only' if preview else 'Done')
    return len(changes)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',nargs='?',metavar='project')
    p.add_argument('--version',action='version',version=VERSION)
    t = p.add_mutually_exclusive_group()
    t.add_argument('--target',choices=HOSTS,default='auto')
    t.add_argument('--auto',action='store_const',const='auto',dest='target')
    p.add_argument('--global',action='store_true',dest='personal')
    p.add_argument('--preview',action='store_true')
    m = p.add_mutually_exclusive_group()
    m.add_argument('--verify',action='store_true')
    m.add_argument('--update',action='store_true')
    m.add_argument('--uninstall','--remove',action='store_true',dest='remove')
    args = p.parse_args()
    if args.personal and (args.root or args.target in ('auto','all')):
        p.error('--global requires an explicit single target without a project path')
    args.root = Path.home() if args.personal else args.root or Path.cwd()
    try:
        install(**vars(args))
    except (ValueError,OSError) as exc:
        sys.exit(f'AutoSkills: {exc}')
