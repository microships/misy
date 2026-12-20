import unittest
from onboard import latest


class Releases(unittest.TestCase):
    def test_stable_numeric_and_peeled(self):
        refs = """a refs/tags/v1.9.0
b refs/tags/v1.10.0
c refs/tags/v1.10.0^{}
d refs/tags/v2.0.0-draft
e refs/tags/legacy"""
        self.assertEqual(latest(refs), ("v1.10.0", "c"))

    def test_no_stable(self):
        with self.assertRaises(ValueError):
            latest("a refs/tags/v2.1.0-beta")
