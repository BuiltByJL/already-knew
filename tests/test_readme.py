import json, re, unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
D, TEXT = json.loads((ROOT / "results" / "FINAL.json").read_text()), (ROOT / "README.md").read_text()
ROWS = {"shown": "named", "dates hidden": "hidden", "years removed": "noyear", "quiz with": "quiz", "Simple rule": "carry_on_rule", "Always say": "always_higher"}
LINES = {"**Main number:**": "gap_memory", "**The quiz:**": "quiz_memory", "**Years only:**": "check_year_only", "**Other side checks:**": "check_after_release"}


class Readme(unittest.TestCase):
    def test_table(self):
        for words, key in ROWS.items():
            row = next(l for l in TEXT.splitlines() if l.startswith("|") and words in l and "%" in l)
            self.assertEqual(re.findall(r"[\d.]+(?=%)", row), [f"{100 * D[e][key]:.1f}" for e in ("before", "after")])

    def test_differences(self):
        for words, key in LINES.items():
            line = next(l for l in TEXT.splitlines() if words in l)
            for x in ("value", "low", "high"):
                self.assertIn(f"{abs(100 * D[key][x]):.1f}", line)
        line = next(l for l in TEXT.splitlines() if "**Other side checks:**" in l)
        for x in ("value", "low", "high"):
            self.assertIn(f"{100 * D['check_no_yield'][x]:+.1f}", line)
        line = next(l for l in TEXT.splitlines() if "**Safety checks:**" in l)
        for key in ("control_placebo", "control_false_dates"):
            for x in ("value", "low", "high"):
                self.assertIn(f"{100 * D[key][x]:+.1f}", line)
        self.assertIn(f"**{D['verdict'].capitalize()}.**", TEXT)


if __name__ == "__main__":
    unittest.main()
