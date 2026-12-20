"""Turn the saved government files in data/raw into one monthly table, data/monthly.csv."""
import csv, html, re
from collections import defaultdict
from pathlib import Path

RAW = Path(__file__).parent / "data" / "raw"
LAST = "2026-11"  # last complete month when the files were saved (Dec 20, 2026)
MON = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}


def cells(path):
    text = path.read_text(errors="replace")
    for row in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", text):
        yield [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
               for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", row)]


def average(daily):
    groups = defaultdict(list)
    for month, value in daily:
        groups[month].append(value)
    return {m: sum(v) / len(v) for m, v in groups.items()}


def fed_fx(name):
    out = []
    for c in cells(RAW / name):
        if len(c) == 2 and (m := re.fullmatch(r"(\d{1,2})-([A-Z]{3})-(\d{2})", c[0])):
            try:
                out.append((f"20{m[3]}-{MON[m[2]]:02d}", float(c[1])))
            except ValueError:
                pass  # "ND" marks a holiday
    return average(out)


def fred_daily(name):
    with open(RAW / name) as f:
        return average([(d[:7], float(v)) for d, v in list(csv.reader(f))[1:] if v not in ("", ".")])


def eia_monthly(name):
    out = {}
    for c in cells(RAW / name):
        if len(c) == 13 and re.fullmatch(r"\d{4}", c[0]):
            for i, v in enumerate(c[1:], 1):
                if re.fullmatch(r"\d+(\.\d+)?", v):
                    out[f"{c[0]}-{i:02d}"] = float(v)
    return out


def build():
    return {"treasury10": fred_daily("DGS10.csv"), "oil": eia_monthly("wti.html"),
            "natgas": eia_monthly("natgas.html"), "eurusd": fed_fx("eurusd.html"),
            "usdjpy": fed_fx("jpy.html"), "gbpusd": fed_fx("gbp.html"),
            "audusd": fed_fx("audusd.html"), "usdcad": fed_fx("usdcad.html"), "usdchf": fed_fx("usdchf.html"),
            "usdmxn": fed_fx("usdmxn.html"), "brent": eia_monthly("brent.html"), "gasoline": eia_monthly("gasoline.html")}


if __name__ == "__main__":
    with open(RAW.parent / "monthly.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["series", "month", "value"])
        for name, table in build().items():
            for month in sorted(table):
                if "2000-01" <= month <= LAST:
                    w.writerow([name, month, round(table[month], 4)])
