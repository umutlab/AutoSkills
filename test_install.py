import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from install import install, update, START, END


class Tests(unittest.TestCase):
    def test_round_trip(self):
        for old in (b'', b'hello', 'Türkçe\r\n'.encode()):
            new = update(old)
            self.assertIn(b'Apply this procedure', new)
            self.assertEqual(update(new), new)
            self.assertEqual(update(new, True), old)

    def test_invalid(self):
        for bad in (START, END, END+START, (START+END)*2):
            with self.assertRaises(ValueError):
                update(bad)

    def test_targets(self):
        with TemporaryDirectory() as root:
            self.assertEqual(install(root, 'all', preview=True), 2)
            self.assertFalse(list(Path(root).iterdir()))
            self.assertEqual(install(root, 'shared'), 1)
            self.assertFalse((Path(root)/'CLAUDE.md').exists())
            self.assertEqual(install(root, 'all'), 1)
            self.assertEqual(install(root, 'all'), 0)
            self.assertEqual(install(root, 'all', remove=True), 2)

    def test_preflight(self):
        with TemporaryDirectory() as root:
            (Path(root)/'CLAUDE.md').write_bytes(START)
            with self.assertRaises(ValueError):
                install(root, 'all')
            self.assertFalse((Path(root)/'AGENTS.md').exists())
