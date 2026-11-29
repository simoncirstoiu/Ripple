"""docs/ARCHITECTURE.md lists every file of the integration, so nobody has to guess what a file does."""
import os
import unittest

ROOT = os.path.join(os.path.dirname(__file__), '..')
PKG = os.path.join(ROOT, 'custom_components', 'ripple_presence')
SKIP_DIRS = {'__pycache__', 'brand', 'translations', 'firmware'}
SKIP_FILES = {'__init__.py'}  # z2m/__init__.py is empty; the package __init__.py is checked by name below


class ArchitectureDocTests(unittest.TestCase):
    def test_every_file_is_documented(self):
        with open(os.path.join(ROOT, 'docs', 'ARCHITECTURE.md'), encoding='utf-8') as f:
            doc = f.read()
        missing = []
        for folder, dirs, files in os.walk(PKG):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            rel = os.path.relpath(folder, PKG)
            for name in files:
                if name.endswith('.pyc') or (name in SKIP_FILES and rel != '.'):
                    continue
                path = name if rel == '.' else f'{rel}/{name}'
                if f'`{path}`' not in doc:
                    missing.append(path)
        self.assertEqual(missing, [], 'add these files to docs/ARCHITECTURE.md')

    def test_folders_are_documented(self):
        with open(os.path.join(ROOT, 'docs', 'ARCHITECTURE.md'), encoding='utf-8') as f:
            doc = f.read()
        for name in ('brand/', 'translations/en.json', 'firmware/Ripple-vX.Y.Z.bin'):
            self.assertIn(f'`{name}', doc)
