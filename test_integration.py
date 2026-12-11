import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent

class CliTests(unittest.TestCase):
    def run_inventory(self, data, lang='en'):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'inventory.json'
            path.write_text(json.dumps(data), encoding='utf-8')
            return subprocess.run([sys.executable, str(ROOT / 'checklist.py'), str(path), '--lang', lang], capture_output=True, text=True)
    def test_complete(self):
        self.assertEqual(self.run_inventory({'required':['a'],'available':['a']}).returncode, 0)
    def test_missing_uz(self):
        result = self.run_inventory({'required':['a'],'available':[]}, 'uz')
        self.assertEqual(result.returncode, 1)
        self.assertIn('Yetishmayotgan', result.stdout)
    def test_invalid(self):
        self.assertEqual(self.run_inventory({}).returncode, 2)
