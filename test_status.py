import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

import install as a


class Status(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory(prefix='status ')
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()

    def states(self, **kw):
        return {path.relative_to(self.root).as_posix(): state
                for path, state in a.status(self.root, **kw)}

    def test_empty_project(self):
        self.assertEqual(set(self.states().values()), {'absent'})
        self.assertEqual(list(self.root.iterdir()), [])

    def test_installed_and_outdated(self):
        a.install(self.root, 'codex', hooks=True)
        states = self.states()
        self.assertEqual(states['AGENTS.md'], 'current')
        self.assertEqual(states['.agents/skills/autoskills/SKILL.md'], 'current')
        self.assertEqual(states['.codex/hooks.json'], 'current')
        self.assertEqual(states['CLAUDE.md'], 'absent')
        with patch.object(a, 'RULE', b'New rules'):
            self.assertEqual(self.states()['AGENTS.md'], 'outdated')

    def test_not_installed_and_edited(self):
        (self.root/'CLAUDE.md').write_text('mine')
        a.install(self.root, 'shared')
        skill = self.root/'.agents/skills/autoskills/SKILL.md'
        skill.write_bytes(skill.read_bytes().replace(b'AutoSkills', b'EDIT'))
        states = self.states()
        self.assertEqual(states['CLAUDE.md'], 'not installed')
        self.assertTrue(states['.agents/skills/autoskills/SKILL.md'].startswith('error:'))

    def test_status_never_writes(self):
        a.install(self.root, 'all', hooks=True)
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        with patch.object(a, 'RULE', b'New rules'):
            a.status(self.root)
        after = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def test_personal_scope(self):
        states = self.states(personal=True)
        self.assertEqual(set(states), {'.agents/skills/autoskills/SKILL.md',
                                       '.claude/skills/autoskills/SKILL.md'})

    def test_cli(self):
        a.install(self.root, 'claude')
        env = {k: v for k, v in os.environ.items()
               if k not in {x for names in a.SIGNALS.values() for x in names}}
        r = subprocess.run([sys.executable, str(a.__file__), str(self.root), '--status'],
                           env=env, capture_output=True, check=True)
        out = r.stdout.decode()
        self.assertIn('current: ', out)
        self.assertIn('CLAUDE.md', out)
        r = subprocess.run([sys.executable, str(a.__file__), '--status', '--verify'],
                           capture_output=True)
        self.assertNotEqual(r.returncode, 0)


class Package(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = Path(d.name)

    def test_zip_layout(self):
        out = self.dir/'autoskills.zip'
        a.package(out)
        with zipfile.ZipFile(out) as z:
            self.assertEqual(z.namelist(), ['autoskills/SKILL.md'])
            data = z.read('autoskills/SKILL.md')
        self.assertEqual(data, a.skill_data())
        self.assertNotIn(a.STAMP, data)

    def test_zip_reproducible(self):
        first, second = self.dir/'one.zip', self.dir/'two.zip'
        a.package(first)
        a.package(second)
        self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_zip_refuses_overwrite(self):
        out = self.dir/'existing.zip'
        out.write_bytes(b'keep')
        with self.assertRaises(ValueError):
            a.package(out)
        self.assertEqual(out.read_bytes(), b'keep')

    def test_zip_cli(self):
        out = self.dir/'cli.zip'
        subprocess.run([sys.executable, str(a.__file__), '--zip', str(out)],
                       capture_output=True, check=True)
        self.assertTrue(zipfile.is_zipfile(out))

    def test_empty_zip_path_never_installs(self):
        r = subprocess.run([sys.executable, str(a.__file__), '--zip', '', '--target', 'codex'],
                           cwd=self.dir, capture_output=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(list(self.dir.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
