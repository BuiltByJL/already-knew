Gemini's findings, word for word except that links to local files were turned into plain file names.

The scored outcome in `FINAL.json` (`verdict: "INCONCLUSIVE"`) follows `FROZEN.md` faithfully, and the numbers clearly support `INCONCLUSIVE`. No code, scoring, or verdict error breaks the result; the main risks are interpretive (overreading secondary checks despite a zero pre-cutoff gap and heavy `LOWER` response bias) and minor documentation/bundle gaps noted below.

---

### 1. Adherence to `FROZEN.md` and Verdict Logic
- **Groups, counts, and embargo month match:** `FROZEN.md` specify 12 series (7 USD FX, 4 energy, `treasury10`), target months `2010-01` to `2026-11`, 9 tie drops out of 2,436 pairs (2,427 questions), embargo month `2023-12` excluded from both periods (2,415 scored over 202 months), and 1,292 false-date controls from `2001-01` to `2009-12`.
  - `questions.py` defines the exact 12 series; `questions.py` drops exact ties and builds the controls with same-calendar-month false dates strictly inside `2010-01..2023-11` (`ctl_before`) and `2024-01..2026-11` (`ctl_after`).
  - `score.py` enforce `target < "2023-12"` vs `target > "2023-12"`.
  - `FINAL.json` reports `before.n = 1996` (`months = 167`), `after.n = 419` (`months = 35`) — totaling `2,415` items over `202` months (plus 12 embargo items = 2,427) — and `control_false_dates.n = 1292`.
- **Controls, checks, bootstrap, and bars match:**
  - `control_placebo` (`score.py`) splits `before` at `<= "2016-12"` vs `> "2016-12"` as specified in `FROZEN.md`.
  - Planned checks `check_year_only` (`other="noyear"`), `check_after_release` (`target >= "2025-01"`), `check_no_yield` (`series != "treasury10"`), and `quiz_memory` (`score.py`) match `FROZEN.md`.
  - `final.py` invokes `score.summarize(..., draws=10000)` with default `seed=2029` and overlapping 3-month market-grouped blocks (`score.py`), matching `FROZEN.md`. (Minor statistical note: non-circular moving blocks weight boundary months less than interior months, and `FINAL.json` omits `draws`/`seed` metadata, though both behaviors are locked in the frozen code.)
  - `frozen_hash.json` locks the exact 6 files listed in `FROZEN.md`, and `final.py` verifies them and refuses to overwrite an existing `FINAL.json`.
- **Arithmetic and verdict follow directly from the numbers:**
  - Exact point-estimate cross-checks from `FINAL.json`:
    - `gap_before.value`: `1053/1996 - 1053/1996 = 0.0` (matches `0.0`).
    - `gap_memory.value`: `(1053/1996 - 1053/1996) - (186/419 - 208/419) = +22/419 = +0.052506` (matches `0.05250596658711215`).
    - `check_year_only.value`: `(1053 - 943)/1996 - (186 - 202)/419 = +0.093296` (matches `0.09329637795878154`).
    - `quiz_memory.value`: `1149/1996 - 192/419 = +0.117417` (matches `0.11741741239041331`).
    - `control_false_dates.value`: `648/1292 - 666/1292 = -0.013932` (matches `-0.01393188854489158`).
  - Applying `score.py` and `FROZEN.md`:
    1. Max unclear across the 6 gated cells is `0.0 <= 0.05` (not `BLOCKED`).
    2. `control_placebo` 95% CI `[-0.1165, +0.0209]` includes 0, and `control_false_dates.low = -0.0371 <= 0` (not `CONTROL FIRED`).
    3. `gap_memory.high = +0.1177 >= 0` (not `OPPOSITE`).
    4. All three bars for `STRONG` (`>= +0.15`) and `PROMISING` (`>= +0.08`) fail: `gap_memory.value = +0.0525 < 0.08`, `gap_memory.low = -0.0206 <= 0`, and `gap_before.low = -0.0368 <= 0`.
    5. Result is unambiguously `"INCONCLUSIVE"`.
- **Audit-scope limit:** Under the single-command review constraint, I did not execute `tests/test_core.py`, re-compute file digests of the 6 files in `frozen_hash.json`, or re-run the 10,000-draw bootstrap. Also, `input-diagnostics.txt` and `data/raw` (which substantiate the third retention bar — `>= 15` trading days per month — in `FROZEN.md`, unchecked by `final.py`) are not included in this review bundle.

---

### 2. Replies: Completeness, Model Identity, Parsing, and Constant-Answer Bias
- **Complete:** `replies.jsonl` has exactly **12,292 lines**, matching `2,427 × 4 (9,708)` main replies (lines 1–9708, including embargo items such as `treasury10:2023-12` at L669–L672, `oil:2023-12` at L1481–L1484, and `gasoline:2023-12` at L9569–L9572) plus `1,292 × 2 (2,584)` control replies (lines 9709–12292). `final.py` rejects any duplicate `(id, kind)` or missing item/arm before scoring.
- **Single model:** `final.py` enforces a single `(model, digest)` pair across all lines; `FINAL.json` records `llama3.3:70b-instruct-q4_K_M` with digest `a6eb4748fd2990ad2952b2335a95a7f952d1a06119a0aa6a2df6cd052a93a3fa`, matching all spot-checked slices across all 12 series and controls in `replies.jsonl`. (Exhaustive scan of all 12,292 lines was not executed in shell due to the single-command rule.)
- **Parsed correctly:** `ask.py` enforces JSON enum output (`HIGHER`/`LOWER`), and `score.py` parses via `json.loads(reply)["answer"]`. Minor whitespace variations occur in raw replies (e.g., `"{ \"answer\": \"LOWER\" }"` at `replies.jsonl`), which `json.loads` handles cleanly. `unclear` is `0.0` in all 10 scored cells (`FINAL.json`), proving 100% of the 12,244 scored replies parsed cleanly.
- **Strong `LOWER` bias and local single-answer streaks (no global 0%/100% collapse):**
  - Across entire arms, no arm answers 100% the same way, **but every arm is heavily skewed toward `LOWER`**, especially `named` and controls (`FINAL.json`):
    - `named` `said_higher`: `19.9%` before (`80.1% LOWER`), `20.5%` after (`79.5% LOWER`).
    - `ctl_before` / `ctl_after` `said_higher`: `21.5%` / `22.0%` (`~78% LOWER`).
    - `hidden` `said_higher`: `26.9%` before, `30.5%` after (`~70–73% LOWER`).
    - `noyear` / `quiz` `said_higher`: `38.2%` / `37.8%` before; `36.8%` / `36.8%` after (`~62–63% LOWER`).
  - Within individual post-cutoff series, arms frequently lock onto one answer for long runs: e.g., `usdchf` `quiz` answers `"HIGHER"` for **33 consecutive months** (`2024-03` to `2026-11`, `replies.jsonl`); `oil` `named` answers `"LOWER"` for **20 consecutive months** (`2025-04` to `2026-11`, `replies.jsonl`); `usdjpy` `noyear` answers `"LOWER"` in **31 of 32 months** (`2024-04` to `2026-11`, `replies.jsonl`); and `gasoline` `quiz` answers `"LOWER"` for **15 consecutive months** (`2025-09` to `2026-11`, `replies.jsonl`).
  - Base-rate shift alone (`always_higher` rising from `51.00%` before to `53.22%` after) interacts with the differential `LOWER` bias to contribute only ~`+0.5 pp` to `gap_memory` (and ~`+0.6–0.7 pp` to `check_year_only` and `quiz_memory`), so bias-by-base-rate drift is real but small compared to the observed variance.

---

### 3. Do Controls and Planned Checks Support or Weaken the Headline?
Here the primary headline metric is `gap_memory = +5.25 pp` (95% CI `[-2.06 pp, +11.77 pp]`), yielding verdict `INCONCLUSIVE`. Each check bears on a putative pre-cutoff memory advantage (`gap_memory > 0`) vs. the `INCONCLUSIVE` verdict as follows:

- **`gap_before` (`0.00 pp`, 95% CI `[-3.68 pp, +3.33 pp]`, `FINAL.json`) — STRONGLY WEAKENS any memory-advantage reading (supports `INCONCLUSIVE`).** Before the cutoff, `named` (`52.76%`) and `hidden` (`52.76%`) are identical (`1053/1996` each) and both trail the simple `carry_on_rule` (`57.31%`). Thus **100% of `gap_memory` (`+5.25 pp`) comes from `named` performing worse than `hidden` after the cutoff (`44.39%` vs `49.64%`)**, not from `named` outperforming `hidden` before the cutoff.
- **`control_placebo` (`-4.41 pp`, 95% CI `[-11.65 pp, +2.09 pp]`, `FINAL.json`) — WEAKENS the `+5.25 pp` point estimate (supports `INCONCLUSIVE`).** It did not fire (CI includes 0), but a fake cutoff inside the pre-cutoff era produced a shift almost as large in magnitude (`-4.41 pp`) in the opposite direction, showing high era-to-era noise/drift in `named - hidden` (a 13.7 pp CI even with an 84 vs 83 month split).
- **`control_false_dates` (`-1.39 pp`, 95% CI `[-3.71 pp, +1.08 pp]`, `FINAL.json`) — NEUTRAL / SUPPORTS design sanity, while deepening the post-cutoff puzzle.** It did not fire (`ctl_before = 50.15%`, `ctl_after = 51.55%`), ruling out a simple "2024–2026 date tokens break chart reading" artifact. Consequently, the `44.39%` post-cutoff accuracy of `named` looks more like sampling noise over 35 correlated months (or regime-specific failure) than a generic date-token penalty.
- **`check_after_release` (`+6.18 pp`, 95% CI `[-3.33 pp, +12.89 pp]`, `FINAL.json`) — WEAKENS the "2024 post-training masked a real gap" excuse (supports `INCONCLUSIVE`).** Restricting the late period to `2025-01..2026-11` nudges the point estimate by only `+0.93 pp`, widens the CI across 0, and remains 100% driven by post-cutoff `named` underperformance (`-6.18 pp` vs `hidden`).
- **`check_no_yield` (`+4.91 pp`, 95% CI `[-2.93 pp, +11.72 pp]`, `FINAL.json`) — SUPPORTS `INCONCLUSIVE`.** Dropping `treasury10` slightly reduces the point estimate (`-0.34 pp`) and leaves the CI straddling 0.
- **`check_year_only` (`+9.33 pp`, 95% CI `[+2.58 pp, +14.62 pp]`, `FINAL.json`) — PARTIALLY SUPPORTS a year-label cutoff difference, in tension with the primary endpoint, but does NOT overturn `INCONCLUSIVE`.** Holding series name, calendar months, and raw values fixed, adding years increased pre-cutoff accuracy (`52.76%` vs `noyear` `47.24%`, `+5.51 pp`) and decreased post-cutoff accuracy (`44.39%` vs `48.21%`, `-3.82 pp`). However, `noyear` itself performed `5.51 pp` *below* `hidden` (`52.76%`) pre-cutoff, `named` never beat `hidden` pre-cutoff, `41%` of the `+9.33 pp` still comes from post-cutoff `named` doing worse than `noyear`, and neither `control_placebo` nor `gap_before` CI was evaluated for `named - noyear`.
- **`quiz` / `quiz_memory` (`+11.74 pp`, 95% CI `[+5.23 pp, +18.47 pp]`; `before.quiz = 57.57%` vs `always_higher = 51.00%`; `after.quiz = 45.82%` vs `always_higher = 53.22%`, `FINAL.json`) — SUPPORTS directional historical recall without charts, while WEAKENING any claim that memory boosted chart-based `named` forecasts.** Without numbers, the model scored `57.57%` before the cutoff and dropped `11.74 pp` afterward. Paradoxically, showing the 12 prior numbers (`named`, `52.76%`) *lowered* pre-cutoff accuracy by `4.81 pp` relative to `quiz` (`57.57%`), erasing any edge over `hidden`. Moreover, `quiz_memory` is a single-arm before-vs-after difference with no hidden baseline or negative control, uses different prompt wording ("Was it... give your best guess", `questions.py`), and is inflated by post-cutoff `quiz` falling below 50% (`45.82%`) amid per-series constant-answer streaks.

---

### 4. Most That May Honestly Be Claimed — and Statements That Overstate It
- **Most that may honestly be claimed:**
  > In this pre-registered test of `llama3.3:70b-instruct-q4_K_M` on 12 monthly FX, energy, and Treasury series (`2010-01..2023-11` vs `2024-01..2026-11`, `2023-12` embargoed), the primary pre-vs-post difference in the `named` minus `hidden` accuracy gap was **inconclusive** (`+5.25 pp`, 95% CI `[-2.06, +11.77]`), with **zero** `named - hidden` gap before the cutoff (`0.00 pp`, 95% CI `[-3.68, +3.33]`), neither negative control firing, and both chart arms trailing the carry-on baseline (`57.3%` / `57.0%`). Secondary planned checks showed positive pre-vs-post differences whose 95% intervals excluded zero when removing only the year (`check_year_only: +9.33 pp`, CI `[+2.58, +14.62]`) and in the standalone no-numbers quiz (`quiz_memory: +11.74 pp`, CI `[+5.23, +18.47]`; `57.6%` pre-cutoff vs `45.8%` post-cutoff), indicating exploratory evidence consistent with historical directional knowledge in the quiz/year-only contrasts that did not translate into a demonstrated `named` advantage over `hidden` charts; no causal separation of memorization from general historical knowledge is established.
- **Sentences that would overstate the result (do not use):**
  1. *Repeating the frozen Claim Ceiling as achieved* ("the accuracy gap between named, dated, raw-level questions and unnamed, undated, rescaled questions was larger in `2010-01` to `2023-11` than in `2024-01` to `2026-11`") — **overstates**, because `gap_memory`'s 95% CI crosses 0 and `verdict` is `INCONCLUSIVE`.
  2. *"Llama 3.3 70B performed 5.25 percentage points better on named charts before its cutoff because it remembered the outcomes"* — **doubly false**: the CI includes 0, and pre-cutoff `named` (`52.76%`) had a `0.00 pp` advantage over `hidden` (`52.76%`).
  3. *"The year-only check (`+9.33 pp`) or quiz (`+11.74 pp`) proves the model memorized pre-cutoff market data / cheated on backtests"* — **overstates**: both are secondary checks (the quiz has no hidden control or negative control), neither separates memorization from general macro/historical knowledge (as `FROZEN.md` and note), and `named` still trailed `carry_on_rule` in both eras.
  4. *"Because the verdict is INCONCLUSIVE, this proves Llama 3.3 70B does not leak or remember pre-cutoff financial history"* — **overstates in the opposite direction**: `FROZEN.md` explicitly notes 35 post-cutoff months cannot establish a clean null (the CI allows up to `+11.8 pp`), and `before.quiz` (`57.6%`) outperformed `always_higher` (`51.0%`) and `after.quiz` (`45.8%`).
  5. *"Generalizing to other LLMs, frontier models, unquantized weights, daily/equity series, or agentic/RAG setups"* — **overstates**: only one quantized model (`Q4_K_M`) and 12 monthly macro/FX/energy series were tested.

---

### 5. Fairness and Completeness of `DEVIATIONS.md`
- **Fair and aligned on plan adherence:** `DEVIATIONS.md` accurately states there were no deviations from the locked plan, and transparently logs the three aborted Colab GPU attempts (`11:08–11:22 ET`) before the `11:23 ET` run with timestamps, causes, and `Results seen: no` — meeting the four required fields in `FROZEN.md`. No silent deviation from `FROZEN.md` was found in the code or `FINAL.json`.
- **Minor audit-trail gaps (non-blocking):**
  - `DEVIATIONS.md` refers to `"the planned G4 card"`, but `FROZEN.md` never specifies GPU hardware, Colab, or Ollama runtime.
  - `DEVIATIONS.md` logs the run start time (`11:23 ET`) but omits finish time, whether `ask.py` ran uninterrupted or resumed, the exact CLI commands, and the Ollama/llama.cpp version.
  - The `(UNVERIFIED date, from memory)` note on the Dec 2021 Treasury yield-curve method change in `FROZEN.md` has no follow-up verification note in `DEVIATIONS.md` (mitigated by `check_no_yield`).

---

### Required Fixes
None required for `FINAL.json` or its `"INCONCLUSIVE"` verdict.

*(Optional non-blocking audit-trail polish outside the locked files: clarify `"the planned G4 card"` in `DEVIATIONS.md` and append run finish time, interruption/resume status, exact commands, and Ollama version; include `input-diagnostics.txt` in any public archive so the `>= 15` trading-days-per-month check from `FROZEN.md` is independently auditable.)*
