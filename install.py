"""Install AutoSkills from a local checkout. No network or third-party packages."""
import argparse
import base64
import hashlib
import json
from functools import partial
import os
from pathlib import Path
import stat
import sys
import tempfile
import zipfile

VERSION = '0.11.0'
SOURCE = Path(__file__).resolve().parent / 'skills/autoskills/SKILL.md'
START = b'<!-- autoskills:start -->'
END = b'<!-- autoskills:end -->'
STAMP = b'<!-- autoskills:sha256='
LEGACY = 'd49253d0a3926b98926766646914a63bdde8c4f50003befe0329fc6151d75d27'
HOSTS = ('auto','shared','codex','cursor','antigravity','claude','all')
RULE = b"""## AutoSkills
Before working on any request to build, change, fix, review or check
something, invoke the autoskills skill once and follow it. In Claude Code,
call it with the Skill tool. Skip it for a short explanation, a one-line
answer or a trivial edit such as a typo. If the skill is unavailable, match
the request to the available skills yourself and verify the result. Never
recurse into this rule."""


HOOK_FILES = {
    'codex': '.codex/hooks.json',
    'claude': '.claude/settings.json',
    'cursor': '.cursor/hooks.json',
    'antigravity': '.agents/hooks.json',
}
REMINDER = (
    'AutoSkills: On each request consult autoskills once and use relevant skills. '
    'Work solo on simple or dependent tasks. For complex independent work, '
    'delegate only when allowed by the host and user. Check the combined result.'
)
HOOK_ID = 'autoskills_hook_v1'
# 'sh' and 'powershell' need no Python at hook run time. The python forms are
# the 0.3/0.4 handlers, kept so that updates migrate them and removal finds them.
LAUNCHERS = ('sh', 'powershell', 'python', 'python3')


def default_launcher():
    return 'powershell' if os.name == 'nt' else 'sh'


def hook_entry(host, created, launcher):
    # Use only constant ASCII literals. No prompt, filename or project code is evaluated.
    event = 'UserPromptSubmit'
    payload = {'hookSpecificOutput': {'hookEventName': event, 'additionalContext': REMINDER}}
    if host == 'cursor':
        event = 'sessionStart'
        payload = {'additional_context': REMINDER}
    elif host == 'antigravity':
        event = 'SessionStart'
        payload = {'injectSteps': [{'systemMessage': {'systemMessage': REMINDER}}]}
    tag = f"{HOOK_ID}_{'new' if created else 'merged'}"
    text = json.dumps(payload)
    if launcher == 'sh':
        # Single-quoted for sh, bash and zsh. The payload holds no single quote.
        command = f"printf '%s\\n' '{text}' # {tag}"
    elif launcher == 'powershell':
        # Base64 keeps JSON quotes away from the outer shell, so the same string
        # runs from cmd, PowerShell and Git Bash, whichever the host uses.
        b64 = base64.b64encode(text.encode()).decode()
        command = ('powershell -NoLogo -NoProfile -NonInteractive -Command "'
                   '[Console]::Out.WriteLine([Text.Encoding]::UTF8.GetString('
                   f"[Convert]::FromBase64String('{b64}'))) # {tag}\"")
    else:
        code = f'import json; print(json.dumps({payload!r})) # {tag}'
        command = f'{launcher} -I -S -c "{code}"'
    if host == 'cursor':
        return event, {'command': command}
    handler = {'type': 'command', 'command': command}
    return event, handler if host == 'antigravity' else {'hooks': [handler]}


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('Duplicate JSON keys')
    return obj


def hook_settings(host, old, remove):
    if remove and (old is None or HOOK_ID.encode() not in old):
        return old
    cfg = {} if old is None else json.loads(old.decode('utf-8-sig'), object_pairs_hook=unique_object)
    if not isinstance(cfg, dict):
        raise ValueError('Expected a JSON object')
    if host == 'cursor' and cfg.setdefault('version', 1) != 1:
        raise ValueError('Unsupported Cursor hook version')
    group = 'autoskills' if host == 'antigravity' else 'hooks'
    if host == 'antigravity' and group in cfg and HOOK_ID not in str(cfg[group]):
        raise ValueError('Another Antigravity hook already uses the autoskills name')
    section = cfg.setdefault(group, {})
    if not isinstance(section, dict):
        raise ValueError('Invalid hook configuration')
    launcher = default_launcher()
    event, entry = hook_entry(host, old is None, launcher)
    handlers = section.setdefault(event, [])
    if not isinstance(handlers, list):
        raise ValueError('Expected an array of hook handlers')
    owned = [h for h in handlers if HOOK_ID in str(h)]
    if len(owned) != str(cfg).count(HOOK_ID) or len(owned) > 1:
        raise ValueError('Ambiguous AutoSkills hook')
    if owned:
        match = [(new, exe) for new in (False, True) for exe in LAUNCHERS
                 if owned[0] == hook_entry(host, new, exe)[1]]
        if not match:
            raise ValueError('Modified AutoSkills hook')
        created, exe = match[0]
        if not remove:
            if section.get('enabled') is False or cfg.get('disableAllHooks') is True:
                raise ValueError('Hooks disabled in project settings')
            if exe == launcher:
                return old
            handlers[handlers.index(owned[0])] = hook_entry(host, created, launcher)[1]
        else:
            handlers.remove(owned[0])
            if not handlers:
                del section[event]
            if not section:
                del cfg[group]
            if created and (not cfg or host == 'cursor' and cfg == {'version': 1}):
                return None
    elif not remove:
        if cfg.get('disableAllHooks') is True:
            raise ValueError('Hooks disabled in project settings')
        handlers.append(entry)
    else:
        return old
    return (json.dumps(cfg, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()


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


SIGNALS = {'claude': ('CLAUDECODE','CLAUDE_CODE_ENTRYPOINT'),
           'codex': ('CODEX_THREAD_ID','CODEX_CI'),
           'cursor': ('CURSOR_AGENT','CURSOR_TRACE_ID'),
           'antigravity': ('ANTIGRAVITY_AGENT',)}


def detect(root):
    found = [k for k,v in SIGNALS.items() if any(os.getenv(x) for x in v)]
    if not found:
        found = [k for k in SIGNALS if (root/('.'+k)).is_dir()]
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
            update=False, personal=False, hooks=False):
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
    if hooks and (personal or target == 'shared'):
        raise ValueError('Hooks require a named project target or all')
    if not personal and (hooks or remove):
        for host, filename in HOOK_FILES.items():
            if target in ('all', host) or (remove and target != 'claude' and host != 'claude'):
                paths[root/filename] = partial(hook_settings, host)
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


def status(root, personal=False):
    """Report each managed path without writing anything."""
    root = Path(root).resolve(strict=True)
    print(f'AutoSkills {VERSION} | status | {root}')
    checks = [(root/'.agents/skills/autoskills/SKILL.md', skill, b''),
              (root/'.claude/skills/autoskills/SKILL.md', skill, b'')]
    if not personal:
        checks += [(root/'AGENTS.md', rules, START), (root/'CLAUDE.md', rules, START)]
        checks += [(root/name, partial(hook_settings, host), HOOK_ID.encode())
                   for host, name in HOOK_FILES.items()]
    report = []
    for path, transform, marker in checks:
        try:
            old = read(path, root)
            if old is None:
                state = 'absent'
            elif marker not in old:
                state = 'not installed'
            else:
                state = 'current' if transform(old, False) == old else 'outdated'
        except (OSError, ValueError) as exc:
            state = f'error: {exc}'
        print(f'{state}: {path}')
        report.append((path, state))
    return report


HOOK_EVENTS = {'codex': 'UserPromptSubmit', 'claude': 'UserPromptSubmit',
               'cursor': 'sessionStart', 'antigravity': 'SessionStart'}
HOOK_NAMES = {'codex': 'Codex', 'claude': 'Claude Code', 'cursor': 'Cursor',
              'antigravity': 'Antigravity'}


def hooks_reference():
    """Render references/hooks.md from the same entries the installer writes."""
    out = [
        '# AutoSkills event reminders',
        '',
        'Optional. Use only when the user asks for automatic AutoSkills reminders.',
        'Each hook prints a fixed reminder. It needs no Python and never reads the prompt.',
        '',
        '1. Pick the host and operating system. Use the macOS and Linux command there,',
        '   and the Windows command on Windows (it runs from cmd, PowerShell or Git Bash).',
        '2. Show the user the file and the change, then ask before writing it.',
        '3. If the file exists, add the handler to the event list and keep every other',
        '   setting. If it does not exist, create it with the JSON below.',
        '4. The host may require the user to review or trust the hook, for example',
        '   `/hooks` in Codex. Never bypass that. Start a new session to test it.',
        '5. To remove it, delete the handler whose command contains',
        f'   `{HOOK_ID}`. Leave other handlers in place.',
        '',
        'With a source checkout, `python3 install.py PROJECT --target HOST --hooks`',
        'does the same merge with preview, verification and removal.',
    ]
    for host, path in HOOK_FILES.items():
        out += ['', f'## {HOOK_NAMES[host]}', '',
                f'File: `{path}`. Event: `{HOOK_EVENTS[host]}`.']
        for label, launcher in (('macOS and Linux', 'sh'), ('Windows', 'powershell')):
            cfg = hook_settings_for(host, launcher)
            out += ['', f'{label}:', '', '```json',
                    json.dumps(cfg, indent=2, ensure_ascii=False), '```']
    return '\n'.join(out) + '\n'


def hook_settings_for(host, launcher):
    event, entry = hook_entry(host, False, launcher)
    group = 'autoskills' if host == 'antigravity' else 'hooks'
    cfg = {'version': 1} if host == 'cursor' else {}
    cfg[group] = {event: [entry]}
    return cfg


def skill_files():
    """Files of the source skill folder, with LF endings, sorted by path."""
    files = {'SKILL.md': skill_data()}
    folder = SOURCE.parent
    for path in sorted(folder.rglob('*')):
        name = path.relative_to(folder).as_posix()
        if path.is_file() and name != 'SKILL.md' and '__pycache__' not in name:
            files[name] = lf(path.read_bytes())
    files['LICENSE'] = lf((folder.parent.parent/'LICENSE').read_bytes())
    return files


def package(out, flat=False):
    """Write a reproducible skill ZIP.

    The default layout keeps autoskills/SKILL.md at the top, as Claude uploads
    expect. flat=True puts SKILL.md at the root, as marketplaces such as Agensi
    expect.
    """
    out = Path(out)
    if out.exists():
        raise ValueError(f'Refusing to overwrite {out}')
    prefix = '' if flat else 'autoskills/'
    files = skill_files()
    try:
        with zipfile.ZipFile(out, 'x') as archive:
            for name, data in files.items():
                info = zipfile.ZipInfo(prefix + name, date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                archive.writestr(info, data)
    except FileExistsError as exc:
        raise ValueError(f'Refusing to overwrite {out}') from exc
    except BaseException:
        out.unlink(missing_ok=True)
        raise
    print(f'Packaged {out}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',nargs='?',metavar='project')
    p.add_argument('--version',action='version',version=VERSION)
    t = p.add_mutually_exclusive_group()
    t.add_argument('--target',choices=HOSTS,default='auto')
    t.add_argument('--auto',action='store_const',const='auto',dest='target')
    p.add_argument('--global',action='store_true',dest='personal')
    p.add_argument('--hooks', action='store_true', help='Include project event hooks for the selected host')
    p.add_argument('--preview',action='store_true')
    m = p.add_mutually_exclusive_group()
    m.add_argument('--verify',action='store_true')
    m.add_argument('--update',action='store_true')
    m.add_argument('--uninstall','--remove',action='store_true',dest='remove')
    m.add_argument('--status',action='store_true',
                   help='Report installed, outdated or edited files without writing')
    m.add_argument('--zip',metavar='FILE',
                   help='Write a skill ZIP for Claude web or desktop upload and exit')
    p.add_argument('--flat',action='store_true',
                   help='With --zip, put SKILL.md at the ZIP root for marketplaces')
    args = p.parse_args()
    if args.zip is not None and (not args.zip or args.root or args.personal):
        p.error('--zip takes only a non-empty output file')
    if args.flat and args.zip is None:
        p.error('--flat requires --zip')
    if args.personal and (args.root or args.target == 'all' or
                          args.target == 'auto' and not args.status):
        p.error('--global requires an explicit single target without a project path')
    args.root = Path.home() if args.personal else args.root or Path.cwd()
    options = vars(args)
    report, out, flat = options.pop('status'), options.pop('zip'), options.pop('flat')
    try:
        if out is not None:
            package(out, flat)
        elif report:
            status(args.root, args.personal)
        else:
            install(**options)
    except (ValueError,OSError) as exc:
        sys.exit(f'AutoSkills: {exc}')
