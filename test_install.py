import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import install as a


class Tests(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory(prefix='Türkçe proje ')
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()
        self.rules = self.root/'AGENTS.md'
        self.skill = self.root/'.agents/skills/autoskills/SKILL.md'

    def cli(self, *args, ok=True, **env):
        # Drop host hints inherited from the agent running the tests.
        base = {k: v for k, v in os.environ.items()
                if k not in {x for names in a.SIGNALS.values() for x in names}}
        r = subprocess.run([sys.executable, str(a.__file__), *args], cwd=self.root,
                           env=dict(base, **env), capture_output=True)
        self.assertEqual(r.returncode == 0, ok, r.stderr)
        return r.stdout

    def test_cli(self):
        self.cli('--auto', '--preview', CODEX_THREAD_ID='x')
        self.assertFalse(list(self.root.iterdir()))
        self.cli('--target', 'codex', '--verify', ok=False)
        self.cli('--target', 'codex')
        self.assertTrue(self.skill.is_file())
        self.assertFalse((self.root/'CLAUDE.md').exists())
        self.cli('--target', 'codex', '--verify')
        self.cli('--target', 'codex', '--update')
        self.cli('--target', 'codex', '--uninstall')
        self.assertFalse(self.rules.exists())
        self.assertFalse(self.skill.exists())

    def test_targets(self):
        for host in ['codex','cursor','antigravity','shared','claude','all']:
            a.install(self.root, host)
            self.assertEqual(self.skill.exists(), host != 'claude')
            self.assertEqual((self.root/'.claude/skills/autoskills/SKILL.md').exists(), host in ('all','claude'))
            self.assertEqual(a.install(self.root, host), 0)
            a.install(self.root, host, remove=True)

    def test_preserve(self):
        for data in [b'', b'hello', b'hello\n\n', 'Türkçe\r\n'.encode(), b'\xef\xbb\xbfok']:
            self.rules.write_bytes(data)
            a.install(self.root, 'shared')
            if b'\r\n' in data:
                self.assertNotIn(b'\n',self.rules.read_bytes().replace(b'\r\n',b''))
            a.install(self.root, 'shared', remove=True)
            self.assertEqual(self.rules.read_bytes(),data)

    def test_protect_edits(self):
        a.install(self.root,'shared')
        for file in [self.rules,self.skill]:
            old = file.read_bytes()
            file.write_bytes(old.replace(b'AutoSkills',b'EDIT'))
            for remove in (True, False):
                with self.assertRaises(ValueError):
                    a.install(self.root,'shared',remove=remove)
            self.assertTrue(self.skill.exists())
            file.write_bytes(old)

    def test_rollback(self):
        self.rules.write_bytes(b'keep')
        original = os.replace
        count = 0
        def fail_once(*args):
            nonlocal count
            count += 1
            if count == 3:
                raise OSError('injected failure')
            return original(*args)
        with patch('os.replace',fail_once), self.assertRaises(OSError):
            a.install(self.root,'all')
        self.assertEqual(self.rules.read_bytes(),b'keep')
        self.assertEqual(list(self.root.rglob('*')),[self.rules])

    def test_global(self):
        home = self.root/'home'
        home.mkdir()
        self.cli('--global','--target','claude',HOME=str(home),USERPROFILE=str(home))
        self.assertTrue((home/'.claude/skills/autoskills/SKILL.md').is_file())
        self.assertFalse((home/'CLAUDE.md').exists())

    def test_invalid(self):
        for bad in (a.START,a.END,a.END+a.START,(a.START+a.END)*2,b'\xff'):
            self.rules.write_bytes(bad)
            with self.assertRaises(ValueError):
                a.install(self.root,'all')
            self.assertFalse(self.skill.exists())

    def test_collision(self):
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text('mine')
        with self.assertRaises(ValueError):
            a.install(self.root,'shared')
        self.assertFalse(self.rules.exists())

    def test_symlink(self):
        try:
            (self.root/'.agents').symlink_to(self.root,target_is_directory=True)
        except OSError:
            self.skipTest('Symlinks unavailable')
        with self.assertRaises(ValueError):
            a.install(self.root,'shared')

    def test_override(self):
        (self.root/'AGENTS.override.md').write_text('override')
        self.cli('--target','codex',ok=False)
        self.assertFalse(self.rules.exists())

    def test_uninstall_preserves_following_text(self):
        self.rules.write_bytes(b'keep')
        a.install(self.root,'shared')
        with self.rules.open('ab') as f:
            f.write(b'after')
        a.install(self.root,'shared',remove=True)
        self.assertEqual(self.rules.read_bytes(),b'keep\nafter')

    def test_detect(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaises(ValueError):
                a.detect(self.root)
            for host,name in [('codex','CODEX_THREAD_ID'),('claude','CLAUDECODE'),
                              ('cursor','CURSOR_AGENT'),('antigravity','ANTIGRAVITY_AGENT')]:
                with patch.dict(os.environ,{name:'1'}):
                    self.assertEqual(a.detect(self.root),host)
            with patch.dict(os.environ,{'CLAUDECODE':'1','CODEX_THREAD_ID':'x'}):
                with self.assertRaises(ValueError):
                    a.detect(self.root)

    def test_readonly(self):
        self.rules.write_bytes(b'mine')
        self.rules.chmod(0o444)
        try:
            with self.assertRaises(ValueError):
                a.install(self.root,'shared')
            self.assertFalse(self.skill.exists())
        finally:
            self.rules.chmod(0o644)

    def test_windows_checkout(self):
        a.install(self.root,'shared')
        for path in (self.rules,self.skill):
            path.write_bytes(path.read_bytes().replace(b'\n',b'\r\n'))
        a.install(self.root,'shared',verify=True)
        a.install(self.root,'shared',remove=True)
        self.assertFalse(self.rules.exists())

    def test_update_version(self):
        self.cli('--target','codex','--update',ok=False)
        a.install(self.root,'codex')
        with patch.object(a,'RULE',b'New rules'):
            with self.assertRaises(ValueError):
                a.install(self.root,'codex',verify=True)
            self.assertEqual(a.install(self.root,'codex',update=True),1)
            a.install(self.root,'codex',verify=True)

    def test_legacy(self):
        original = b'old user text\r\n'
        self.rules.write_bytes(original+b'\n\n'+(Path(__file__).parent/'tests/legacy.txt').read_bytes())
        a.install(self.root,'shared',update=True)
        a.install(self.root,'shared',verify=True)
        a.install(self.root,'shared',remove=True)
        self.assertEqual(self.rules.read_bytes(),original)

    def test_global_requires_target(self):
        # A temporary home, so a broken check cannot install into the real one.
        env = dict(HOME=str(self.root),USERPROFILE=str(self.root))
        self.cli('--global',ok=False,**env)
        self.cli('--global','--target','all',ok=False,**env)
        self.cli('--global','--target','codex','.',ok=False,**env)

    def test_global_shared(self):
        for host in ('antigravity','codex','cursor'):
            home = self.root/host
            home.mkdir()
            env = dict(HOME=str(home),USERPROFILE=str(home))
            self.cli('--global','--target',host,**env)
            self.cli('--global','--target',host,'--verify',**env)
            self.assertTrue((home/'.agents/skills/autoskills/SKILL.md').exists())
            self.assertFalse((home/'AGENTS.md').exists())
            self.cli('--global','--target',host,'--remove',**env)

    def test_ambiguous_project(self):
        self.rules.touch()
        (self.root/'CLAUDE.md').touch()
        with patch.dict(os.environ,{},clear=True), self.assertRaises(ValueError):
            a.detect(self.root)

    def test_mixed_line_endings(self):
        for original in (b'keep\r', b'a\nb\r', b'a\r\nb\r'):
            installed = a.rules(original,False)
            self.assertEqual(a.rules(installed,False),installed)
            self.assertEqual(a.rules(installed,True),original)
