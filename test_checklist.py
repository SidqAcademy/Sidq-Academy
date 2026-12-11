import unittest
from checklist import missing_documents

class ChecklistTests(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(missing_documents(["passport", "transcript"], ["Passport"]), ["transcript"])
    def test_complete(self):
        self.assertEqual(missing_documents(["passport"], [" passport "]), [])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            missing_documents("passport", [])
    def test_duplicate(self):
        self.assertEqual(missing_documents(["transcript", "transcript"], []), ["transcript"])

if __name__ == "__main__":
    unittest.main()
