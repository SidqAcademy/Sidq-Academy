import io
import json
import unittest
from unittest.mock import patch
from local_ai import generate

class LocalAITests(unittest.TestCase):
    @patch("local_ai.urlopen")
    def test_generate(self, mock):
        mock.return_value = io.BytesIO(b'{"response":"hello"}')
        self.assertEqual(generate("synthetic example", "test"), "hello")
        req = mock.call_args.args[0]
        self.assertEqual(req.full_url, "http://127.0.0.1:11434/api/generate")
        self.assertFalse(json.loads(req.data)["stream"])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            generate("", "test")
