"""Install a marked block of project instructions. Python 3.9+, standard library."""
import argparse
from pathlib import Path

START = b'<!-- autoskills:start -->'
END = b'<!-- autoskills:end -->'
SOURCE = Path(__file__).resolve().parent / 'skills/autoskills/SKILL.md'


def update(old, remove=False):
    if old.count(START) != old.count(END) or old.count(START) > 1:
        raise ValueError("Ambiguous AutoSkills markers")
    body = SOURCE.read_text(encoding='utf8').split('---', 2)[2].strip()
    block = START + b'\n' + body.encode() + b'\n' + END
    if START not in old:
        if remove:
            return old
        return old + (b'\n\n' if old else b'') + block + b'\n'
    left, _, tail = old.partition(START)
    if END not in tail:
        raise ValueError("Reversed AutoSkills markers")
    right = tail.partition(END)[2]
    if remove:
        return left.removesuffix(b'\n\n') + right.removeprefix(b'\n')
    return left + block + right


def install(root, target, remove=False, preview=False):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Expected a project directory")
    names = {'shared': ['AGENTS.md'], 'claude': ['CLAUDE.md'],
             'all': ['AGENTS.md', 'CLAUDE.md']}[target]
    changes = []
    for name in names:
        path = root / name
        if path.is_symlink():
            raise ValueError(f"Refusing symlink: {path}")
        old = path.read_bytes() if path.exists() else b''
        old.decode('utf8')
        new = update(old, remove)
        if old != new:
            changes.append((path, new))
    for path, new in changes:
        print("Would update" if preview else "Updating", path)
        if not preview:
            path.write_bytes(new)
    return len(changes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', metavar='project')
    parser.add_argument('--target', choices=['all', 'shared', 'claude'], default='all')
    parser.add_argument('--remove', action='store_true')
    parser.add_argument('--preview', action='store_true')
    install(**vars(parser.parse_args()))
