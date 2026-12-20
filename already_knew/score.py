"""Compare named and hidden accuracy, before and after the model's training cutoff."""
import json
import random

ARMS = ("named", "hidden", "noyear", "quiz")
EMBARGO = "2023-12"  # its average was only known in January 2024
CTL = ("ctl_before", "ctl_after")
PLACEBO = "2016-12"  # a made-up cutoff inside the period the model could read about


def parse(reply):
    """Replies are forced into {"answer": "HIGHER"} or {"answer": "LOWER"}. Anything else is unclear."""
    try:
        answer = json.loads(reply)["answer"]
    except (ValueError, KeyError, TypeError):
        return None
    return answer if answer in ("HIGHER", "LOWER") else None


def rate(rows, key):
    return sum(r[key] for r in rows) / len(rows) if rows else float("nan")


def grade(items, replies):
    out = []
    for it in items:
        a = {k: parse(replies[it["id"]][k]) for k in ARMS}
        out.append({**it, **{f"{k}_ok": v == it["answer"] for k, v in a.items()}, **{f"{k}_unclear": v is None for k, v in a.items()},
                    **{f"{k}_higher": v == "HIGHER" for k, v in a.items()},
                    "carry_ok": it["carry_on"] == it["answer"], "up_ok": it["answer"] == "HIGHER"})
    return out


def difference(early, late, shown="named", other="hidden"):
    """(shown - other) in the early months minus (shown - other) in the late months."""
    gap = lambda rows: rate(rows, f"{shown}_ok") - (rate(rows, f"{other}_ok") if other else 0)
    return gap(early) - gap(late)


def blocks(rows, size=3):
    """Runs of `size` months in a row, all markets together, so linked months stay linked."""
    by = {}
    for r in rows:
        by.setdefault(r["target"], []).append(r)
    months = sorted(by)
    return [[r for m in months[i:i + size] for r in by[m]] for i in range(len(months) - size + 1)], -(-len(months) // size)


def interval(early, late, draws, seed, **kw):
    rng = random.Random(seed)
    (a, na), (b, nb) = blocks(early), blocks(late)
    sims = sorted(difference(sum(rng.choices(a, k=na), []), sum(rng.choices(b, k=nb), []), **kw) for _ in range(draws))
    return {"value": difference(early, late, **kw), "low": sims[int(.025 * draws)], "high": sims[int(.975 * draws) - 1]}


def one_sample(rows, value, draws, seed):
    """Block bootstrap of one average, for example named minus hidden inside one period."""
    rng = random.Random(seed)
    b, n = blocks(rows)
    sims = sorted(value(sum(rng.choices(b, k=n), [])) for _ in range(draws))
    return {"value": value(rows), "low": sims[int(.025 * draws)], "high": sims[int(.975 * draws) - 1]}


def date_control(items, replies, draws, seed):
    """Same charts, false dates. Above 0 means a recent date alone makes the model read charts worse."""
    rows = [{"target": i["target"], **{k: parse(replies[i["id"]][k]) for k in CTL}, "answer": i["answer"]} for i in items]
    share = lambda rs, k, want=None: sum(r[k] == (want or r["answer"]) for r in rs) / len(rs)
    out = one_sample(rows, lambda rs: share(rs, "ctl_before") - share(rs, "ctl_after"), draws, seed)
    return {**out, "n": len(rows), **{k: {"right": share(rows, k), "said_higher": share(rows, k, "HIGHER"),
                                           "unclear": sum(r[k] is None for r in rows) / len(rows)} for k in CTL}}


def summarize(everything, replies, draws=2000, seed=2029):
    items = [i for i in everything if not i["id"].startswith("control:")]
    rows = grade(items, replies)
    before = [r for r in rows if r["target"] < EMBARGO]
    after = [r for r in rows if r["target"] > EMBARGO]
    go = lambda e, l, **kw: interval(e, l, draws, seed, **kw)
    out = {"gap_memory": go(before, after),
           "control_placebo": go([r for r in before if r["target"] <= PLACEBO], [r for r in before if r["target"] > PLACEBO]),
           "control_false_dates": date_control([i for i in everything if i["id"].startswith("control:")], replies, draws, seed),
           "gap_before": one_sample(before, lambda rs: rate(rs, "named_ok") - rate(rs, "hidden_ok"), draws, seed),
           "check_year_only": go(before, after, other="noyear"),
           "check_after_release": go(before, [r for r in after if r["target"] >= "2025-01"]),
           "check_no_yield": go([r for r in before if r["series"] != "treasury10"], [r for r in after if r["series"] != "treasury10"]),
           "quiz_memory": go(before, after, shown="quiz", other=None)}
    for name, sub in (("before", before), ("after", after)):
        out[name] = {"n": len(sub), "months": len({r["target"] for r in sub}), **{k: rate(sub, f"{k}_ok") for k in ARMS},
                     "unclear": {k: rate(sub, f"{k}_unclear") for k in ARMS},
                     "said_higher": {k: rate(sub, f"{k}_higher") for k in ARMS},
                     "carry_on_rule": rate(sub, "carry_ok"), "always_higher": rate(sub, "up_ok")}
    return out


def verdict(r, strong=.15, promising=.08):
    cells = [r[e]["unclear"][k] for e in ("before", "after") for k in ("named", "hidden")] + [r["control_false_dates"][k]["unclear"] for k in CTL]
    if max(cells) > .05:
        return "BLOCKED: too many unclear replies"
    c, m = r["control_placebo"], r["gap_memory"]
    if c["low"] > 0 or c["high"] < 0 or r["control_false_dates"]["low"] > 0:
        return "CONTROL FIRED"
    if m["high"] < 0:
        return "OPPOSITE: the gap was smaller before the cutoff"
    if m["low"] > 0 and m["value"] >= promising and r["gap_before"]["low"] > 0:
        return "STRONG" if m["value"] >= strong else "PROMISING"
    return "INCONCLUSIVE"
