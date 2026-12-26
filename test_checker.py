"""Run: python -m unittest -v"""
import json
import unittest
from pathlib import Path

from checker import check
from evaluate import measure


class CheckerTest(unittest.TestCase):
    def errors(self, text):
        return [f["type"] for f in check(text) if f["level"] == "error"]

    def test_same_letter_two_meanings(self):
        self.assertEqual(self.errors(r"A block of mass $2m$ rests on a rod $2\,\text{m}$ long."), [])
        self.assertEqual(self.errors(r"The rod is $2\,m$ long."), ["unit_italic"])
        self.assertEqual([f["level"] for f in check("The rod is $2m$ long.")], ["check"])

    def test_charge_and_oxidation_number(self):
        self.assertEqual(self.errors(r"$\text{Fe}^{+3}$"), ["charge_order"])
        self.assertEqual(self.errors(r"Iron is in the +3 state in $\text{Fe}^{3+}$."), [])

    def test_unit_powers_are_not_charges(self):
        self.assertEqual(check(r"$9.8\,\text{m}\,\text{s}^{-2}$ and $4\,\text{W}\,\text{K}^{-1}$"), [])

    def test_strange_input(self):
        for text in ("", "$", "$$", "Price is \\$5", "$\\text{$", "\u20b9500", "$" * 7, "(" * 200 + "H2"):
            check(text)

    def test_published_results_are_true(self):
        saved = json.loads((Path(__file__).parent / "results.json").read_text(encoding="utf-8"))
        n, _, _ = measure("exam")
        for key in ("texts", "faults", "found", "asked", "missed", "false_errors"):
            self.assertEqual(saved[key], n[key], key)


if __name__ == "__main__":
    unittest.main()
