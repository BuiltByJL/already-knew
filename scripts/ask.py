"""Ask one Ollama model every question and save each raw reply. Safe to stop and restart.
Replies are forced to be HIGHER or LOWER, so the model cannot dodge. Usage: python ask.py MODEL OUTFILE"""
import json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "http://localhost:11434"
ARMS = ("named", "hidden", "noyear", "quiz", "ctl_before", "ctl_after")
FORMAT = {"type": "object", "properties": {"answer": {"type": "string", "enum": ["HIGHER", "LOWER"]}}, "required": ["answer"], "additionalProperties": False}


def post(path, body):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)


def ask(model, prompt):
    d = post("/api/chat", {"model": model, "stream": False, "format": FORMAT, "messages": [{"role": "user", "content": prompt}],
                           "options": {"temperature": 0, "seed": 2029, "num_predict": 40, "num_ctx": 2048}})
    return d["message"]["content"], d.get("done_reason")


def digest(model):
    with urllib.request.urlopen(BASE + "/api/tags", timeout=60) as r:
        return next(m["digest"] for m in json.load(r)["models"] if m["name"] == model)


def main(model, out, items, workers=8):
    out, dig = Path(out), digest(model)
    done = {(r["id"], r["kind"]) for r in map(json.loads, out.read_text().splitlines())} if out.exists() else set()
    todo = [(i["id"], k, i[k]) for i in items for k in ARMS if k in i and (i["id"], k) not in done]
    with out.open("a") as f, ThreadPoolExecutor(workers) as pool:
        for n, ((id_, kind, _), (reply, why)) in enumerate(zip(todo, pool.map(lambda t: ask(model, t[2]), todo)), 1):
            f.write(json.dumps({"id": id_, "kind": kind, "model": model, "digest": dig, "reply": reply, "done": why}) + "\n")
            if n % 500 == 0:
                f.flush(); print(n, "of", len(todo), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], json.loads(Path("items.json").read_text()))
