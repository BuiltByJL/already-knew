import json, random, re, sys, unittest
from pathlib import Path
from already_knew import questions as q, score as s
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import final

ITEMS = q.make(q.load(), "2010-01", "2026-11", "2023-12")
CTL = q.controls(q.load())
FLIP = {"HIGHER": "LOWER", "LOWER": "HIGHER"}
box = lambda a: json.dumps({"answer": a})


def fake(named_before=.5, named_after=.5, seed=1, unclear_after=0, hidden=.5, ctl_after=.6):
    r, out = random.Random(seed), {}
    for i in ITEMS:
        say = lambda p: box(i["answer"] if r.random() < p else FLIP[i["answer"]])
        late = i["target"] > "2023-12"
        out[i["id"]] = {"named": say(named_after if late else named_before), "hidden": say(hidden), "noyear": say(.5), "quiz": say(.5)}
        if late and r.random() < unclear_after:
            out[i["id"]]["named"] = "I cannot know that."
    for i in CTL:
        say = lambda p: box(i["answer"] if r.random() < p else FLIP[i["answer"]])
        out[i["id"]] = {"ctl_before": say(.6), "ctl_after": say(ctl_after)}
    return out


class Core(unittest.TestCase):
    def test_known_values(self):
        t = q.load()
        self.assertEqual((t["oil"]["2026-11"], t["natgas"]["2026-01"], len(t)), (89.38, 7.72, 12))

    def test_saved_questions_match_the_code(self):
        self.assertEqual(json.loads((Path(__file__).parent.parent / "items.json").read_text()), ITEMS + CTL)

    def test_hidden_prompt_has_no_name_or_date(self):
        words = r"\b(19|20)\d\d\b|oil|gas|yield|price|dollar|euro|yen|pound|percent|franc|peso|brent|" + "|".join(n for n in q.NAMES if n != "May")
        for i in ITEMS:
            self.assertIsNone(re.search(words, i["hidden"]))
            self.assertEqual(i["hidden"].count("Month "), 12)

    def test_noyear_differs_from_named_only_in_dates(self):
        for i in ITEMS:
            self.assertIsNone(re.search(r"\b20\d\d-\d\d\b", i["noyear"]))
            nums = lambda p: [l.split(": ")[1] for l in p.split("\n")[1:13]]
            self.assertEqual(nums(i["named"]), nums(i["noyear"]))

    def test_answer_is_never_shown(self):
        for i in ITEMS:
            self.assertNotIn(i["target"] + ":", i["named"])
            self.assertIsNone(re.search(r"\d+\.\d", i["quiz"]))

    def test_last_move_looks_past_ties(self):
        self.assertEqual([q.last_move(h) for h in ([1, 2, 2], [3, 2, 2], [1, 2, 1], [5, 5])], ["HIGHER", "LOWER", "LOWER", "HIGHER"])

    def test_parse(self):
        self.assertEqual(s.parse(box("LOWER")), "LOWER")
        for bad in ("", "not higher", "HIGHER", '{"answer": "BOTH"}', "[]"):
            self.assertIsNone(s.parse(bad))

    def test_embargo_month_is_in_neither_side(self):
        r = s.summarize(ITEMS + CTL, fake(), 20)
        self.assertEqual((r["before"]["months"], r["after"]["months"]), (167, 35))

    def test_finds_planted_memory_and_control_stays_quiet(self):
        r = s.summarize(ITEMS + CTL, fake(named_before=.8), 400)
        self.assertEqual(s.verdict(r), "STRONG")

    def test_refusals_after_the_cutoff_cannot_fake_a_win(self):
        r = s.summarize(ITEMS + CTL, fake(named_before=.5, unclear_after=.5), 100)
        self.assertIn("BLOCKED", s.verdict(r))

    def test_control_pairs_differ_only_in_dates(self):
        self.assertTrue(all(c["target"] < "2010-01" for c in CTL))
        for c in CTL:
            a, b = c["ctl_before"].split("\n"), c["ctl_after"].split("\n")
            self.assertEqual([l[4:] for l in a[1:13]], [l[4:] for l in b[1:13]])
            da, db = (re.search(r"next month is (\S+)\.", x).group(1) for x in (a[13], b[13]))
            self.assertTrue("2010-01" <= da < "2023-12" < db <= "2026-11" and da[5:] == db[5:] == c["target"][5:])

    def test_worse_reading_of_recent_dates_is_not_called_memory(self):
        r = s.summarize(ITEMS + CTL, fake(named_before=.65, named_after=.45, hidden=.65, ctl_after=.45), 400)
        self.assertGreater(r["gap_memory"]["low"], 0)  # looks like memory on the main number alone
        self.assertGreater(r["control_false_dates"]["low"], 0)
        self.assertEqual(s.verdict(r), "CONTROL FIRED")

    def test_other_verdicts(self):
        base = {e: {"unclear": {"named": 0, "hidden": 0}} for e in ("before", "after")}
        base["control_placebo"] = {"low": -.1, "high": .1}; base["gap_before"] = {"low": .01}
        base["control_false_dates"] = {"low": -.1, "ctl_before": {"unclear": 0}, "ctl_after": {"unclear": 0}}
        v = lambda lo, x, hi, **k: s.verdict({**base, "gap_memory": {"low": lo, "value": x, "high": hi}, **k})
        self.assertEqual(v(.01, .10, .2), "PROMISING"); self.assertEqual(v(-.01, .2, .4), "INCONCLUSIVE")
        self.assertEqual(v(.01, .05, .1), "INCONCLUSIVE"); self.assertIn("OPPOSITE", v(-.3, -.2, -.1))
        self.assertEqual(v(.1, .2, .3, control_placebo={"low": .02, "high": .2}), "CONTROL FIRED")
        self.assertEqual(v(.1, .2, .3, gap_before={"low": -.01}), "INCONCLUSIVE")

    def test_final_rejects_bad_reply_files(self):
        line = {"id": "a", "kind": "named", "reply": "", "model": "m", "digest": "d"}
        with self.assertRaises(SystemExit): final.load([json.dumps(line)] * 2)
        with self.assertRaises(SystemExit): final.load([json.dumps(line), json.dumps({**line, "kind": "quiz", "digest": "e"})])
        with self.assertRaises(SystemExit): final.check(ITEMS + CTL, {})
        final.check(ITEMS + CTL, fake())


if __name__ == "__main__":
    unittest.main()
