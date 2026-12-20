# FROZEN plan: Already Knew, version 3

Written 2026-12-20 10:54 ET, before any outcome was computed. Do not edit after the freeze. Changes go in DEVIATIONS.md (date, what, why, results seen yes/no).
SHA-256 of this file, items.json, already_knew/questions.py, already_knew/score.py, scripts/ask.py and scripts/final.py is saved to results/frozen_hash.json before the first real run.

## Claim Ceiling
- Design type: descriptive

On whether the next monthly average is higher or lower (ties excluded) for 7 US dollar exchange rates, 4 energy prices and the 10-year US Treasury yield, the accuracy gap between named, dated, raw-level questions and unnamed, undated, rescaled questions was larger for Llama 3.3 70B (Q4_K_M) in 2010-01 to 2023-11 than in 2024-01 to 2026-11; this fits memory but does not separate it from general knowledge of those years, and no cause is claimed.

## Question
When one language model is asked whether the next monthly average will be higher or lower, is the gap between named-and-dated and hidden questions larger before its training cutoff than after it?

## Reader
- Reader (named person or office): SEC Office of Investor Education and Advocacy, joint author of the investor alert below
- Reader contact (public link): https://www.finra.org/investors/insights/artificial-intelligence-and-investment-fraud
- Decision this result would change for them: whether investor education material should tell people to ask if an AI track record covers months the AI could have read about
- Proof of need (link or file in this folder): https://www.finra.org/investors/insights/artificial-intelligence-and-investment-fraud
- Proof of need date: 2024-01-25
- What they use today (incumbent): general written warnings about AI claims, with no hands-on test; the numeric reference here is the carry-on rule, which repeats the last direction
- Who does what (AI vs Jayden): Claude chose the design and wrote the code and tests, and Gemini reviewed the plan; Jayden approved the idea, published the earlier date-label-leak study it builds on, and will review and submit

## Prior-work screen
- Screen file: prior-work-screen/PRIOR-WORK-SCREEN.md
- Closest prior work (DOI): Feltrin 2026, 10.2139/ssrn.7794620
- What is new: only the application: 12 public monthly series, a no-year arm, a no-numbers memory quiz, a false-date control, and an app anyone can replay. The phenomenon and the before or after by named or hidden design are already published
- Any 'same' row?: no
- Own earlier work: date-label-leak (public, by Jayden) overlaps in part. It used made-up numbers, economic output and a different model, with no cutoff comparison
- Key limit from prior work: Zhang and Stadie 2026 (10.48550/arxiv.2608.02985) argue that a before or after cutoff comparison cannot by itself separate leakage from honest knowledge of recent times. The Claim Ceiling says so
- Crowding scan, last 60 days (file): crowd-scan.txt
- Crowding scan date: 2026-12-20
- Crowding scan note: it covers the closest public tool, because this project's own repo does not exist yet

## Already seen
- Seen: the 12 series including values after the cutoff, question counts, the 9 tie drops, trading-day counts, made-up-reply simulations, the published results of date-label-leak, and sample app screens filled with made-up replies. Those sample screens also showed the real accuracy of the carry-on and always-higher rules
- Not seen: any reply from any model to any of these questions

## Data
- Source and exact dataset IDs: Federal Reserve H.10 country pages dat00_eu, uk, ja, al, ca, sz, mx; FRED DGS10; EIA RWTC, RBRTE, RNGWHHD, EMM_EPMR_PTE_NUS_DPG. Saved Dec 20, 2026 in data/raw
- Years, rows, filters: target months 2010-01 to 2026-11, 2,427 questions, of which 12 are December 2023 and are scored in neither period (2,415 scored over 202 months). The false-date control adds 1,292 charts with target months 2001-01 to 2009-12, each asked under two dates. Daily series are averaged over every day with a value; EIA series are published monthly averages
- Filters and joins: each question uses the 12 months before the target. A target exactly equal to the previous month in data/monthly.csv is dropped (9 of 2,436)
- Minimum retention after filters (kill bar, inputs only): at least 98% of 2,436 questions, at least 95% of 203 per series, and at least 15 trading days in every month of a daily series. input-diagnostics.txt shows 99.6%, 97.5% and 18
- External benchmarks used in bars: none

## Field definitions
- `H.10 rate`: "The data are noon buying rates in New York for cable transfers payable in the listed currencies." Source: https://www.federalreserve.gov/releases/h10/about.htm
- `DGS10`: "are interpolated by the U.S. Treasury from the daily yield curve for non-inflation-indexed Treasury securities" Source: https://www.federalreserve.gov/releases/h15/
- `EIA spot price (RWTC, RBRTE, RNGWHHD)`: "The price for a one-time open market transaction for immediate delivery of a specific quantity of product at a specific location" Source: https://www.eia.gov/dnav/pet/TblDefs/pet_pri_spt_tbldef2.asp
- `EIA retail gasoline (EMM_EPMR_PTE_NUS_DPG)`: "The reported price includes all taxes and is the cash pump price paid by a consumer as of 8:00 a.m. Monday." Source: https://www.eia.gov/dnav/pet/TblDefs/pet_pri_gnd_tbldef2.asp
- `training cutoff`: "The pretraining data has a cutoff of December 2023" Source: https://github.com/meta-llama/llama-models/blob/main/models/llama3_3/MODEL_CARD.md
- Definition changes across the study years: EIA changed its retail gasoline method in May 2018, see https://www.eia.gov/dnav/pet/TblDefs/pet_pri_gnd_tbldef2.asp (one of 12 series, inside the before period). Treasury changed its yield curve method in December 2021 (UNVERIFIED date, from memory); the check without the yield series covers it. None found on the H.10 or EIA spot pages in sources/definitions.txt

## Time order / leakage

| Item | Role (outcome / feature / matching) | When it is recorded | Known before the prediction or comparison time? |
|---|---|---|---|
| target month direction | outcome | after the target month ends | no, it is the answer and never appears in a question |
| 12 prior monthly averages | feature | published from days to about two weeks after each month; current December 2026 vintage | yes, they describe earlier months only |
| series name, month and year labels | feature | fixed labels | yes; what the model links them to is what is being measured |
| carry-on rule | feature | same 12 numbers, last non-zero move | yes |
| quiz question | feature | name and two month labels, no numbers | yes |
| false dates in the control | feature | drawn with seed 2029 | yes, they are made up and hold no outcome |
| before or after side | matching | fixed by the published cutoff | yes |

- Embargo or gap between training outcomes and the test period: a 31-day gap. The early side's last outcome finishes 2023-11-30 and the later side starts 2024-01-01, so December 2023 is in neither side. Nothing is trained here. The model card dates pretraining only; later tuning could hold facts from 2024, which would shrink the measured gap. Starting the later side at 2025-01, after the December 2024 release, is a planned check
- Tie drop: it uses the outcome, so it is not known beforehand. It removes the same 9 questions from every arm
- Vintage: values are the December 2026 versions, so small later revisions are possible. They are the same in every arm. November 2026 is complete for all sources (H.10 release of December 14, EIA release of December 15)

## Negative control
- Control: false dates. 1,292 real charts from 2001 to 2009 are shown with the real market name and two false dates, one in 2010-01 to 2023-11 and one in 2024-01 to 2026-11, with the same calendar month. Numbers and right answer are identical. The score is accuracy under the early date minus accuracy under the late date. Second control: a placebo cutoff at 2016-12, comparing 2010-01 to 2016-12 with 2017-01 to 2023-11
- Expected if the finding is real: false dates near 0 or below 0 (a model that trusts memory over the chart could do worse under early dates); placebo near 0 with a 95% interval that includes 0
- What it means if it fires: false dates fire when the 95% lower limit is above 0, meaning a recent date alone makes the model read charts worse. The placebo fires when its interval excludes 0, meaning the gap moves with the calendar for other reasons. Either one makes the verdict CONTROL FIRED and no cutoff claim is made

## Method and baselines
- Arms: named (name, dates, raw values), hidden (no name or dates, first month set to 100), noyear (same as named with the years removed), quiz (name and dates, no numbers). One reply each, asked for and forced into JSON with HIGHER or LOWER, temperature 0, seed 2029
- Trivial baseline: always answer HIGHER
- Strongest simple baseline: the carry-on rule on the same 12 numbers. Both rules are shown beside the accuracies for context. They see no names, so their gap is 0 by construction and they are not part of the pass rule
- Main method: (named minus hidden accuracy, 2010-01 to 2023-11) minus (named minus hidden accuracy, 2024-01 to 2026-11), in already_knew/score.py
- Planned checks, one change each, reported whatever they show: hidden swapped for noyear; later side starting 2025-01; treasury10 left out. The quiz is reported on its own, beside the always-higher rate of each period, as a test of whether the model knows the history
- Also reported whatever they show: how often each arm says HIGHER in each period, and the named minus hidden gap before the cutoff with its own interval
- Validation matches the headline (population and weighting): every number uses the same questions with equal weight
- Uncertainty (CI method, reps, seed): percentile bootstrap of runs of 3 months in a row with all markets kept together, separately for each side, 10,000 draws, seed 2029, because markets move together and months run on
- Dev result file: not applicable because nothing is tuned and there is no dev stage
- Dev point gain (main minus strongest baseline): Not applicable because nothing is tuned and there is no dev stage
- Success bar value (same units): 15
- Headroom ratio (dev point gain / success bar): Not applicable because there is no dev stage

## Held-out data
- Held-out set: the model's replies to all 2,427 questions and 1,292 control charts in items.json, built by make_items.py
- Status: untouched, because the replies do not exist yet. Market directions are already known. Scored once by scripts/final.py after Gate 0 PASS. It refuses to run if a locked file changed or results/FINAL.json exists

## Expected result
- Chance of passing (0 to 1): 0.35
- Expected verdict: INCONCLUSIVE or PROMISING, because related papers report gaps from near zero to large
- Equivalence margin and its source: not an equivalence test

## Power check
- Test window and resampling unit: 35 months after the cutoff and 167 before it, in runs of 3 months
- Expected 95% interval half-width and how it was estimated: 9.5 points, the harsher case in power-sim.txt (a monthly push shared by all markets, 15 points in size, correlation 0.5 from month to month, 1,500 repeats)
- Critical value t of that interval: 1.96
- Success bar in the half-width's units: 15
- Simulated pass chance when the true gain equals the bar: 0.48
- Simulation note: power-sim.txt includes the stricter pass rule

## Success bar
- STRONG: the gap difference is at least +15 points, its 95% lower limit is above 0, and the named minus hidden gap before the cutoff also has a 95% lower limit above 0

## Promising bar
- PROMISING: the gap difference is at least +8 and below +15 points, its 95% lower limit is above 0, and the named minus hidden gap before the cutoff also has a 95% lower limit above 0

## Clean null bar
- Not applicable because 35 later months cannot show a difference is near zero. Anything that misses the bars above is INCONCLUSIVE

## Kill bar
- Either control fires, or unclear replies pass 5% in any of the four named or hidden cells or either control cell, or retention is below the Data bar. A 95% upper limit below 0 is reported as OPPOSITE. Any other result under +8 points, or with an interval that includes 0, is INCONCLUSIVE
