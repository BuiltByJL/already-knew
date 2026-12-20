"""Score the saved replies once and write results/FINAL.json. Refuses to run twice or on changed files."""
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from already_knew import score


def load(lines):
    replies, models = {}, set()
    for line in lines:
        r = json.loads(line)
        if r["kind"] in replies.setdefault(r["id"], {}):
            sys.exit(f"two replies for {r['id']} {r['kind']}")
        replies[r["id"]][r["kind"]] = r["reply"]; models.add((r["model"], r["digest"]))
    if len(models) != 1:
        sys.exit("replies come from more than one model")
    return replies, models.pop()


def check(items, replies):
    if {i["id"] for i in items} != set(replies) or any(set(v) != set(score.CTL if k.startswith("control:") else score.ARMS) for k, v in replies.items()):
        sys.exit("questions and replies do not match")
    items = [i for i in items if not i["id"].startswith("control:")]
    counts = {}
    for i in items:
        counts[i["series"]] = counts.get(i["series"], 0) + 1
    if len(items) < .98 * 2436 or min(counts.values()) < .95 * 203 or len(counts) != 12:
        sys.exit("KILL: too many questions were dropped")


if __name__ == "__main__":
    locked = json.loads((ROOT / "results" / "frozen_hash.json").read_text())
    if set(locked) != {"FROZEN.md", "items.json", "already_knew/questions.py", "already_knew/score.py", "scripts/ask.py", "scripts/final.py"}:
        sys.exit("the lock file is incomplete")
    for name, want in locked.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != want:
            sys.exit(f"{name} changed since the plan was locked")
    target = ROOT / "results" / "FINAL.json"
    if target.exists():
        sys.exit("already scored once")
    items = json.loads((ROOT / "items.json").read_text())
    replies, (model, digest) = load(Path(sys.argv[1]).read_text().splitlines())
    check(items, replies)
    out = score.summarize(items, replies, draws=10000)
    out.update(model=model, digest=digest, verdict=score.verdict(out))
    target.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
