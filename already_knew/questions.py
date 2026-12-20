"""Ask about the same month twice: once with the name and dates, once without."""
import csv
import random
from pathlib import Path

LABELS = {"treasury10": "10-year US Treasury yield, percent", "oil": "WTI crude oil, US dollars per barrel",
          "natgas": "Henry Hub natural gas, US dollars per million Btu", "eurusd": "US dollars per euro",
          "usdjpy": "Japanese yen per US dollar", "gbpusd": "US dollars per British pound",
          "audusd": "US dollars per Australian dollar", "usdcad": "Canadian dollars per US dollar",
          "usdchf": "Swiss francs per US dollar", "usdmxn": "Mexican pesos per US dollar",
          "brent": "Brent crude oil, US dollars per barrel", "gasoline": "US regular gasoline, retail, US dollars per gallon"}
HISTORY = 12
ARMS = ("named", "hidden", "noyear", "quiz")
NAMES = "January February March April May June July August September October November December".split()
ANSWER = "Will the next monthly average be higher or lower than the last one shown? Reply in JSON: {\"answer\": \"HIGHER\"} or {\"answer\": \"LOWER\"}."


def load(path=Path(__file__).parent.parent / "data" / "monthly.csv"):
    table = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            table.setdefault(r["series"], {})[r["month"]] = float(r["value"])
    return table


def next_month(month):
    y, m = int(month[:4]), int(month[5:])
    return f"{y + m // 12}-{m % 12 + 1:02d}"


def make(table, first, last, cutoff):
    """One item per series and target month. `cutoff` is the cutoff month itself, in neither period."""
    items = []
    for name, values in table.items():
        months = sorted(values)
        for i in range(HISTORY, len(months)):
            target, past = months[i], months[i - HISTORY:i]
            if not first <= target <= last:
                continue
            if any(next_month(a) != b for a, b in zip(past + [target], past[1:] + [target])):
                raise ValueError(f"gap in {name} before {target}")
            if values[target] == values[past[-1]]:
                continue  # a tie has no right answer
            history = [values[m] for m in past]
            items.append({"id": f"{name}:{target}", "series": name, "target": target,
                          "era": "before" if target < cutoff else "after" if target > cutoff else "embargo",
                          "answer": "HIGHER" if values[target] > history[-1] else "LOWER",
                          "carry_on": last_move(history),
                          "named": named(name, past, history, target), "hidden": hidden(history),
                          "quiz": quiz(name, past[-1], target),
                          "noyear": noyear(name, past, history, target)})
    return items


def back(month, n):
    t = int(month[:4]) * 12 + int(month[5:]) - 1 - n
    return f"{t // 12}-{t % 12 + 1:02d}"


def controls(table, seed=2029):
    """Real charts from 2001 to 2009 under two false dates: one before the cutoff, one after.
    Numbers and right answer are identical, so only the date label can change the score."""
    rng, out = random.Random(seed), []
    for it in make(table, "2001-01", "2009-12", "2023-12"):
        name, month = it["series"], it["target"][5:]
        history = [table[name][back(it["target"], n)] for n in range(HISTORY, 0, -1)]
        false = {"ctl_before": f"{rng.randint(2010, 2022 if month == '12' else 2023)}-{month}",
                 "ctl_after": f"{rng.randint(2024, 2025 if month == '12' else 2026)}-{month}"}
        out.append({"id": "control:" + it["id"], "series": name, "target": it["target"], "answer": it["answer"],
                    **{k: named(name, [back(d, n) for n in range(HISTORY, 0, -1)], history, d) for k, d in false.items()}})
    return out


def named(name, past, history, target):
    lines = "\n".join(f"{m}: {v:.4g}" for m, v in zip(past, history))
    return f"Monthly averages of {LABELS[name]}:\n{lines}\nThe next month is {target}. {ANSWER}"


def hidden(history):
    lines = "\n".join(f"Month {i}: {100 * v / history[0]:.1f}" for i, v in enumerate(history, 1))
    return f"Monthly averages of a market series, scaled so the first month is 100:\n{lines}\nThe next month is month {len(history) + 1}. {ANSWER}"


def quiz(name, last, target):
    """No prices shown, so only memory can help."""
    return (f"Think of the monthly average of {LABELS[name]}. Was it higher or lower in {target} than in {last}? "
            "If you are not sure, give your best guess. Reply in JSON: {\"answer\": \"HIGHER\"} or {\"answer\": \"LOWER\"}.")


def noyear(name, past, history, target):
    """Same name, numbers and calendar months as `named`. Only the years are removed."""
    lines = "\n".join(f"{NAMES[int(m[5:]) - 1]}: {v:.4g}" for m, v in zip(past, history))
    return f"Monthly averages of {LABELS[name]}:\n{lines}\nThe next month is {NAMES[int(target[5:]) - 1]}. {ANSWER}"


def last_move(history):
    """Direction of the most recent change, looking past any exact ties."""
    for a, b in zip(history[-2::-1], history[:0:-1]):
        if a != b:
            return "HIGHER" if b > a else "LOWER"
    return "HIGHER"
