# Deviations from FROZEN.md

None from the plan itself. Run notes, for the record:
- 2026-12-20, about 11:08 to 11:12 ET: two Colab GPU sessions ended before any question was asked. The first was a GPU too small for the model. The second was released by a misplaced click. No replies existed. Results seen: no.
- 2026-12-20, about 11:13 to 11:22 ET: an A100 with 40 GB was tried. The model did not fit fully on it and no request had finished after more than a minute (it may still have been warming up), so the session was released. No reply was seen or saved. Results seen: no.
- 2026-12-20, 11:23 ET: the run started on a G4 card (96 GB, NVIDIA RTX PRO 6000) with the same model file, questions and settings.
- 2026-12-20, about 12:02 ET: the run finished without a restart. Ollama 0.40.25. Commands: `ollama pull llama3.3:70b-instruct-q4_K_M`, `python ask.py llama3.3:70b-instruct-q4_K_M replies.jsonl`, then `python3 scripts/final.py results/replies.jsonl` once, on Python 3.14.4.
