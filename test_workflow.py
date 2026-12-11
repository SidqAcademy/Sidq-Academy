import unittest
from workflow import plan

class WorkflowTests(unittest.TestCase):
    def test_order(self):
        self.assertEqual(plan({"review": ["collect"], "collect": []}), ["collect", "review"])
    def test_cycle(self):
        with self.assertRaises(ValueError):
            plan({"a": ["b"], "b": ["a"]})
    def test_unknown(self):
        with self.assertRaises(ValueError):
            plan({"a": ["b"]})
    def test_empty(self):
        self.assertEqual(plan({}), [])
    def test_shared(self):
        self.assertEqual(plan({"a": ["c"], "b": ["c"], "c": []}), ["c", "a", "b"])
