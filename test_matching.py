import unittest
from matching import shortlist

class MatchingTests(unittest.TestCase):
    def test_filter(self):
        p = {"name":"Example","currency":"EUR","level":"MSc","annual_fee":100}
        self.assertEqual(shortlist([p],100,"EUR","MSc"),[p])
        self.assertEqual(shortlist([p],99,"EUR","MSc"),[])
        self.assertEqual(shortlist([p],100,"USD","MSc"),[])
        self.assertEqual(shortlist([p],100,"EUR","BSc"),[])
    def test_missing_fee(self):
        self.assertEqual(shortlist([{"currency":"EUR","level":"MSc"}],100,"EUR","MSc"),[])
    def test_invalid_budget(self):
        for value in [-1,"NaN","Infinity","bad"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                shortlist([],value,"EUR","MSc")
