"""Pack the locked questions and scripts/ask.py into one Colab notebook. Run again after either file changes."""
import base64, hashlib, json, textwrap, zlib
from pathlib import Path

ROOT, MODEL = Path(__file__).parent, "llama3.3:70b-instruct-q4_K_M"
items, ask = (ROOT / "items.json").read_bytes(), (ROOT / "scripts" / "ask.py").read_text()
sha = hashlib.sha256(items).hexdigest()
packed = "\n".join(textwrap.wrap(base64.b64encode(zlib.compress(items, 9)).decode(), 120))
cells = [f'''# 1. Write the locked questions and the script (no AI yet)
import zlib, base64, hashlib, json
data = zlib.decompress(base64.b64decode("""{packed}"""))
assert hashlib.sha256(data).hexdigest() == "{sha}", "questions changed"
open("items.json", "wb").write(data)
open("ask.py", "w").write({ask!r})
print(len(json.loads(data)), "questions, file matches the locked one")''',
f'''# 2. GPU and model
!nvidia-smi --query-gpu=name,memory.total --format=csv
!apt-get -qq install -y zstd > /dev/null
!curl -fsSL https://ollama.com/install.sh | sh > install.log 2>&1
import subprocess, os, time
os.environ["OLLAMA_NUM_PARALLEL"] = "8"
subprocess.Popen(["ollama", "serve"], stdout=open("ollama.log", "w"), stderr=subprocess.STDOUT); time.sleep(8)
!ollama pull {MODEL} > pull.log 2>&1; ollama list; ollama --version''',
f'''# 3. Ask every question once
!python ask.py {MODEL} replies.jsonl; wc -l replies.jsonl; sha256sum replies.jsonl; ollama ps''',
'''# 4. Download the replies
from google.colab import files
files.download("replies.jsonl")''',
'''# 5. Release the GPU so it stops using units
from google.colab import runtime
runtime.unassign()''']
nb = {"cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": c.splitlines(True)} for c in cells],
      "metadata": {"accelerator": "GPU", "kernelspec": {"display_name": "Python 3", "name": "python3"}}, "nbformat": 4, "nbformat_minor": 5}
for n, c in enumerate(nb["cells"]):
    c["id"] = f"cell{n + 1}"
(ROOT / "scripts" / "run_on_colab.ipynb").write_text(json.dumps(nb, indent=1))
print("items.json", sha[:16], "cells", len(cells))
