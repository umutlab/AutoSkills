import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import install as a


class Hooks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / '.codex/hooks.json'

    def test_profiles(self):
        for host, file, event in [
            ('codex', '.codex/hooks.json', 'UserPromptSubmit'),
            ('claude', '.claude/settings.json', 'UserPromptSubmit'),
            ('cursor', '.cursor/hooks.json', 'sessionStart'),
            ('antigravity', '.agents/hooks.json', 'SessionStart'),
        ]:
            with self.subTest(host=host):
                a.install(self.root, host, hooks=True, preview=True)
                path = self.root / file
                self.assertFalse(path.exists())
                a.install(self.root, host, hooks=True)
                cfg = json.loads(path.read_bytes())
                if host == 'cursor':
                    self.assertEqual(cfg['version'], 1)
                    handler = cfg['hooks'][event][0]
                elif host == 'antigravity':
                    handler = cfg['autoskills'][event][0]
                else:
                    handler = cfg['hooks'][event][0]['hooks'][0]
                # Only execute the fixed command emitted into this new temp project.
                out = subprocess.run(handler['command'], shell=True, timeout=10,
                                     input=b'{"prompt":"SENSITIVE_TEST"}',
                                     capture_output=True, check=True)
                data = json.loads(out.stdout)
                self.assertNotIn('SENSITIVE_TEST', str(data))
                if host == 'cursor':
                    context = data['additional_context']
                elif host == 'antigravity':
                    context = data['injectSteps'][0]['systemMessage']['systemMessage']
                else:
                    self.assertEqual(data['hookSpecificOutput']['hookEventName'], event)
                    context = data['hookSpecificOutput']['additionalContext']
                self.assertIn('AutoSkills', context)
                self.assertEqual(a.install(self.root, host, hooks=True, verify=True), 0)
                a.install(self.root, host, remove=True)
                self.assertFalse(path.exists())

    def test_merge(self):
        self.path.parent.mkdir()
        original = {'custom': 11, 'hooks': {'UserPromptSubmit': [
            {'hooks': [{'type': 'command', 'command': 'other'}]}]}}
        self.path.write_text(json.dumps(original))
        a.install(self.root, 'codex', hooks=True)
        self.assertEqual(a.install(self.root, 'codex', hooks=True), 0)
        a.install(self.root, 'codex', remove=True)
        self.assertEqual(json.loads(self.path.read_bytes()), original)

    def test_bad_settings(self):
        self.path.parent.mkdir()
        for raw in (b'{', b'{"hooks":false}', b'{"x":1,"x":2}', b'{"hooks":{"UserPromptSubmit":null}}'):
            self.path.write_bytes(raw)
            with self.assertRaises(ValueError):
                a.install(self.root, 'codex', hooks=True)
            self.assertFalse((self.root/'AGENTS.md').exists())
            self.assertEqual(self.path.read_bytes(), raw)

    def test_opt_in(self):
        a.install(self.root, 'codex')
        self.assertFalse(self.path.exists())
        with self.assertRaises(ValueError):
            a.install(self.root, 'codex', hooks=True, verify=True)
        with self.assertRaises(ValueError):
            a.install(self.root, 'codex', hooks=True, personal=True)

    def test_blocked_and_edited(self):
        self.path.parent.mkdir()
        self.path.write_text('{"disableAllHooks":true}')
        with self.assertRaises(ValueError):
            a.install(self.root, 'codex', hooks=True)
        self.path.unlink()
        a.install(self.root, 'codex', hooks=True)
        # Edit the command itself; the reminder text may be base64 encoded.
        changed = self.path.read_bytes().replace(b' # autoskills_hook', b' ; echo edited # autoskills_hook')
        self.assertNotEqual(changed, self.path.read_bytes())
        self.path.write_bytes(changed)
        with self.assertRaises(ValueError):
            a.install(self.root, 'codex', remove=True)
        self.assertEqual(self.path.read_bytes(), changed)
        self.assertTrue((self.root/'AGENTS.md').exists())

    def test_all_and_shared_uninstall(self):
        a.install(self.root, 'all', hooks=True)
        a.install(self.root, 'shared', remove=True)
        for host, file in a.HOOK_FILES.items():
            self.assertEqual((self.root/file).exists(), host == 'claude')
        a.install(self.root, 'claude', remove=True)
        self.assertFalse((self.root/'.claude/settings.json').exists())


class PythonFree(unittest.TestCase):
    """0.5.0 hooks print their reminder without Python at run time."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def handler(self, host, cfg):
        if host == 'cursor':
            return cfg['hooks']['sessionStart'][0]
        if host == 'antigravity':
            return cfg['autoskills']['SessionStart'][0]
        return cfg['hooks']['UserPromptSubmit'][0]['hooks'][0]

    def test_default_commands_avoid_python(self):
        for host, file in a.HOOK_FILES.items():
            a.install(self.root, host, hooks=True)
            command = self.handler(host, json.loads((self.root/file).read_bytes()))['command']
            self.assertNotIn('python', command)
            self.assertTrue(command.startswith('powershell ' if os.name == 'nt' else 'printf '))
            a.install(self.root, host, remove=True)

    def test_legacy_python_hook_migrates_and_removes(self):
        for host, file in a.HOOK_FILES.items():
            with self.subTest(host=host):
                path = self.root/file
                path.parent.mkdir(exist_ok=True)
                with patch.object(a, 'default_launcher', lambda: 'python3'):
                    a.install(self.root, host, hooks=True)
                legacy = path.read_bytes()
                self.assertIn(b'python3 -I -S -c', legacy)
                self.assertEqual(a.install(self.root, host, hooks=True, update=True), 1)
                self.assertNotIn(b'python', path.read_bytes())
                a.install(self.root, host, hooks=True, verify=True)
                path.write_bytes(legacy)
                a.install(self.root, host, remove=True)
                self.assertFalse(path.exists())

    def run_in(self, shell, command):
        exe = shutil.which(shell)
        if not exe:
            self.skipTest(f'{shell} unavailable')
        flag = {'bash': '-c', 'sh': '-c', 'powershell': '-Command'}[shell]
        args = [exe, '-NoProfile', flag, command] if shell == 'powershell' else [exe, flag, command]
        return json.loads(subprocess.run(args, capture_output=True, timeout=30, check=True).stdout)

    def test_commands_print_json_in_each_shell(self):
        for launcher, shells in (('sh', ('sh', 'bash')),
                                 ('powershell', ('bash', 'powershell'))):
            command = a.hook_entry('claude', True, launcher)[1]['hooks'][0]['command']
            for shell in shells:
                with self.subTest(launcher=launcher, shell=shell):
                    if launcher == 'powershell' and not shutil.which('powershell'):
                        self.skipTest('Windows PowerShell unavailable')
                    if os.name == 'nt' and shell in ('sh', 'bash') and launcher == 'sh' \
                            and 'system32' in (shutil.which(shell) or '').lower():
                        self.skipTest('WSL bash is not a host shell')
                    data = self.run_in(shell, command)
                    self.assertIn('AutoSkills', data['hookSpecificOutput']['additionalContext'])
