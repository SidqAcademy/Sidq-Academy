import io
import os
import unittest
from unittest.mock import patch
from cloud_ai import generate

class CloudTests(unittest.TestCase):
    def test_opt_in(self):
        with self.assertRaises(ValueError):
            generate("gemini","test","example")
    def test_paid_model_rejected(self):
        with self.assertRaises(ValueError):
            generate("openrouter","paid","example",allow_cloud=True)
    @patch.dict(os.environ, {"OPENROUTER_API_KEY":"synthetic"})
    @patch("cloud_ai.urlopen")
    def test_router(self, mock):
        mock.return_value = io.BytesIO(b'{"choices":[{"message":{"content":"ok"}}]}')
        self.assertEqual(generate("openrouter","example:free","synthetic",allow_cloud=True),"ok")
    @patch.dict(os.environ, {"GEMINI_API_KEY":"synthetic"})
    @patch("cloud_ai.urlopen")
    def test_gemini(self, mock):
        mock.return_value = io.BytesIO(b'{"candidates":[{"content":{"parts":[{"text":"ok"}]}}]}')
        self.assertEqual(generate("gemini","example","synthetic",allow_cloud=True),"ok")
