"""Build app/data.js from the questions and saved replies.
python3 make_app_data.py results/replies.jsonl     real replies (needs results/FINAL.json)
python3 make_app_data.py --sample                  made-up replies, marked SAMPLE on every screen"""
import json, random, sys
from pathlib import Path
from already_knew import questions as q, score

ROOT = Path(__file__).parent
SHORT = {"treasury10": "10-year Treasury yield", "oil": "US crude oil", "natgas": "Natural gas", "eurusd": "Euro", "usdjpy": "Yen per dollar",
         "gbpusd": "British pound", "audusd": "Australian dollar", "usdcad": "Canadian dollars per dollar", "usdchf": "Swiss francs per dollar",
         "usdmxn": "Pesos per dollar", "brent": "Brent crude oil", "gasoline": "US gasoline"}


def main(source):
    everything = json.loads((ROOT / "items.json").read_text())
    items = [i for i in everything if not i["id"].startswith("control:")]
    table, sample = q.load(), source == "--sample"
    replies = {}
    if sample:
        r, flip = random.Random(7), {"HIGHER": "LOWER", "LOWER": "HIGHER"}
        for i in items:
            odds = {"named": .66 if i["era"] != "after" else .52, "hidden": .53, "noyear": .55, "quiz": .7 if i["era"] == "before" else .5}
            replies[i["id"]] = {k: json.dumps({"answer": i["answer"] if r.random() < p else flip[i["answer"]]}) for k, p in odds.items()}
        for i in everything[len(items):]:
            replies[i["id"]] = {k: json.dumps({"answer": i["answer"] if r.random() < .55 else flip[i["answer"]]}) for k in score.CTL}
        result = score.summarize(everything, replies, 400); result["verdict"] = score.verdict(result)
    else:
        for line in Path(source).read_text().splitlines():
            d = json.loads(line); replies.setdefault(d["id"], {})[d["kind"]] = d["reply"]
        result = json.loads((ROOT / "results" / "FINAL.json").read_text())
    rows = []
    for i in items:
        if i["target"] == score.EMBARGO:
            continue
        months = sorted(m for m in table[i["series"]] if m <= i["target"])[-13:]
        a = {k: (score.parse(replies[i["id"]][k]) or "?")[0] for k in ("named", "hidden", "quiz")}
        rows.append([i["series"], i["target"], [table[i["series"]][m] for m in months], i["answer"][0], i["carry_on"][0], a["hidden"], a["named"], a["quiz"]])
    data = {"sample": sample, "cutoff": "2023-12", "names": SHORT, "units": q.LABELS, "result": result, "rows": rows}
    (ROOT / "app" / "data.js").write_text("const DATA = " + json.dumps(data, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    main(sys.argv[1])
