"""Проверка границ диапазонов при выборе версии npm-пакета."""

import unittest

from depviz.semver import max_satisfying


VERSIONS = (
    "0.0.2", "0.0.3", "0.2.3", "0.2.5", "0.3.0",
    "1.2.3", "1.2.9", "1.3.0", "2.0.0", "2.1.0-beta.1",
)


class SemverTests(unittest.TestCase):
    def check_ranges(self, cases):
        for spec, expected in cases.items():
            with self.subTest(spec=spec):
                self.assertEqual(max_satisfying(VERSIONS, spec), expected)

    def test_caret(self):
        self.check_ranges({
            "^1.2.3": "1.3.0", "^0": "0.3.0", "^0.2.3": "0.2.5",
            "^0.0": "0.0.3", "^0.0.2": "0.0.2",
        })

    def test_tilde_and_wildcards(self):
        self.check_ranges({
            "~1": "1.3.0", "~1.2.3": "1.2.9", "1.2.x": "1.2.9",
            "1.*": "1.3.0", "*": "2.0.0",
        })

    def test_exact_comparisons(self):
        self.check_ranges({
            "=1.2.3": "1.2.3", ">2.0.0": None, "<2.0.0": "1.3.0",
            "<=1.2.3": "1.2.3", ">=2.0.0": "2.0.0",
        })

    def test_partial_comparisons(self):
        self.check_ranges({
            "<=1": "1.3.0", "<=1.2": "1.2.9",
            ">1 <2": None, ">1.2 <1.3.0": None, ">1.2 <2": "1.3.0",
        })

    def test_combined_ranges(self):
        self.check_ranges({
            "1.2.3 - 1.2": "1.2.9", ">= 1.2.3 < 2": "1.3.0",
            "0.2.x || 1.2.3": "1.2.3",
        })

    def test_invalid_or_unavailable_version(self):
        self.check_ranges({"invalid": None, "^9.0.0": None})
