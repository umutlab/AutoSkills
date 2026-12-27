import json
import re
import unittest
from pathlib import Path

import install

ROOT = Path(__file__).resolve().parent
MANIFESTS = (
    '.claude-plugin/plugin.json',
    '.claude-plugin/marketplace.json',
    '.codex-plugin/plugin.json',
    '.agents/plugins/marketplace.json',
    '.cursor-plugin/plugin.json',
    '.antigravity-plugin/plugin.json',
    'gemini-extension.json',
)


def load(rel):
    with open(ROOT / rel, encoding='utf-8') as f:
        return json.load(f)


class Manifests(unittest.TestCase):
    def test_every_manifest_parses_and_names_autoskills(self):
        for rel in MANIFESTS:
            with self.subTest(rel=rel):
                data = load(rel)
                self.assertEqual(data['name'], 'autoskills')
                for plugin in data.get('plugins', []):
                    self.assertEqual(plugin['name'], 'autoskills')

    def test_versions_match_the_installer(self):
        for rel in MANIFESTS:
            data = load(rel)
            versions = [data.get('version')] + [p.get('version') for p in data.get('plugins', [])]
            for v in versions:
                if v is not None:
                    with self.subTest(rel=rel):
                        self.assertEqual(v, install.VERSION)
        self.assertIn(f'## {install.VERSION} ', (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'))

    def test_marketplaces_point_at_the_repository_root(self):
        self.assertEqual(load('.claude-plugin/marketplace.json')['plugins'][0]['source'], './')
        self.assertEqual(load('.agents/plugins/marketplace.json')['plugins'][0]['source']['url'], './')

    def test_skill_paths_exist(self):
        for rel in ('.codex-plugin/plugin.json', '.cursor-plugin/plugin.json'):
            skills = ROOT / load(rel)['skills']
            self.assertTrue((skills / 'autoskills' / 'SKILL.md').is_file(), rel)
        context = load('gemini-extension.json')['contextFileName']
        imports = re.findall(r'^@(\S+)', (ROOT / context).read_text(encoding='utf-8'), re.M)
        self.assertTrue(imports)
        for path in imports:
            self.assertTrue((ROOT / path).is_file(), path)

    def test_claude_module_and_readme_carry_the_installer_rule(self):
        rule = ' '.join(install.RULE.decode().split('\n')[1:])
        self.assertIn(f"'{rule}'", (ROOT / 'hooks' / 'register.tsx').read_text(encoding='utf-8'))
        self.assertIn(install.RULE.decode(), (ROOT / 'README.md').read_text(encoding='utf-8'))

    def test_plugin_files_stay_out_of_the_upload_zip(self):
        names = set(install.skill_files())
        self.assertEqual(names, {'SKILL.md', 'references/hooks.md', 'LICENSE'})


if __name__ == '__main__':
    unittest.main()
