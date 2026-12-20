"""Write items.json and input-diagnostics.txt. Counts inputs only; prints no accuracy of any rule or model."""
import json
from collections import Counter
from build_data import build, RAW, cells
from already_knew import questions as q

items = q.make(q.load(), "2010-01", "2026-11", "2023-12")
controls = q.controls(q.load())
json.dump(items + controls, open("items.json", "w"))
lines = ["Input counts only. No model was asked anything.", f"Questions {len(items)} of 2436 possible; {2436 - len(items)} exact ties dropped.",
         f"Of these, {sum(i['era'] == 'embargo' for i in items)} are December 2023 and are not scored in either period.",
         f"False-date control charts: {len(controls)} of 1296 possible, each asked under two dates."]
lines += [f"{s}: {n} of 203" for s, n in sorted(Counter(i["series"] for i in items).items())]
import csv, re
for name in ("eurusd", "gbp", "jpy", "audusd", "usdcad", "usdchf", "usdmxn"):
    days = Counter(); holidays = 0
    for c in cells(RAW / f"{name}.html"):
        if len(c) == 2 and (m := re.fullmatch(r"\d{1,2}-([A-Z]{3})-(\d{2})", c[0])) and 9 <= int(m[2]) <= 26:
            if re.match(r"\d", c[1]): days[m[2] + m[1]] += 1
            else: holidays += 1
    full = [n for k, n in days.items() if k != "26DEC"]
    lines.append(f"{name} daily rates: fewest trading days in any month {min(full)}, days marked no data {holidays}")
d = Counter(r["observation_date"][:7] for r in csv.DictReader(open(RAW / "DGS10.csv")) if r["DGS10"] not in ("", ".") and "2009-01" <= r["observation_date"] < "2026-12")
lines.append(f"DGS10 daily yields: fewest trading days in any month {min(d.values())}")
open("input-diagnostics.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
