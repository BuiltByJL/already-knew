# Already Knew

**Did the AI predict the market, or remember it?**

An AI that has read the news up to 2023 can look brilliant at "predicting" 2020. Already Knew lets you see the problem for yourself. You get a real market chart with its name and dates blacked out and guess the next month. Then you see what the AI said without the name and dates, and what it said with them.

Behind the game is a test of 2,427 questions, with the plan and pass marks locked before the AI saw any of them. Twelve of those are from December 2023, the cutoff month itself, so they count in neither period. That leaves 2,415 scored.

## Result

**Inconclusive.** The test could not tell whether memory helped this AI.

| Share of months called correctly | Before the cutoff: 2010 to Nov 2023 (1,996 questions) | After it: 2024 to Nov 2026 (419 questions) |
|---|---|---|
| AI, name and dates shown | 52.8% | 44.4% |
| AI, name and dates hidden | 52.8% | 49.6% |
| AI, years removed | 47.2% | 48.2% |
| AI, quiz with no prices | 57.6% | 45.8% |
| Simple rule: last month's direction continues | 57.3% | 57.0% |
| Always say higher | 51.0% | 53.2% |

- **Main number:** +5.3 points, with a 95% range of -2.1 to +11.8. Showing the name and dates changed the AI's score by 0.0 points before the cutoff and by -5.3 points after it, and the main number is the difference between those. The range includes zero, so we can't call it. The +5.3 comes entirely from the AI doing worse with names and dates after the cutoff, not better before it.
- **Safety checks:** both passed. A made-up 2016 cutoff gave -4.4 points (-11.7 to +2.1), and that range includes zero as it should. Charts from 2001 to 2009 under false dates gave -1.4 points (-3.7 to +1.1), so a recent date alone didn't clearly make the AI worse.
- **The quiz:** with no prices at all, the AI did 11.7 points better on months before its cutoff (range +5.2 to +18.5). That fits it knowing something about the past. This was a side check with no safety check of its own, so treat it as a clue.
- **Years only:** comparing the shown version with the no-year version gave +9.3 points (+2.6 to +14.6). But the no-year version scored below the hidden version before the cutoff, so this is also only a clue.
- **Other side checks:** starting the later period in January 2025, after the model's release, gave +6.2 points (-3.3 to +12.9). Leaving out the Treasury yield gave +4.9 points (-2.9 to +11.7). Neither changes the main result.
- **The simple rule won.** It beat all three chart versions in both periods. It also beat the quiz in the later period, while the quiz edged it out in the earlier one.
- The AI leaned heavily toward "lower." With the name and dates shown, it said "higher" only about 20% of the time.

This does not show that the AI has no memory of these markets. The test had too few later months to rule that out.

Gemini reviewed the plan before the run and the result after it. See `GATE0-REVIEW.md`, `REVIEW.md` and `REVIEW-FINDINGS.md`.

## Try it

**[Play it here](https://builtbyjl.github.io/already-knew/app/)**, or open `app/index.html` in a browser. No install, account or key is needed. The AI's answers are saved in the app, so it costs nothing to run.

## How the test works

The AI is Llama 3.3 70B. Its maker, Meta, lists December 2023 as the cutoff for its main training. For 12 monthly series (7 exchange rates, 4 energy prices and the 10-year Treasury yield), we ask if the next month will be higher or lower, in four ways:

| Version | What the AI sees |
|---|---|
| Shown | Name, dates and the last 12 months |
| Hidden | The last 12 months only, rescaled to start at 100 |
| No year | Same as shown, with the years removed |
| Quiz | Name and dates, with no numbers |

If the AI is only reading the chart, the name and dates should help about as much before its cutoff as after it. The main number is how much more they helped before the cutoff. We compare it with two simple rules: "last month's direction continues" and "always higher."

`FROZEN.md` has the full plan, including what would count as a failure.

## Run it yourself

Python 3.9 or newer. Nothing to install for these:

```bash
python3 -m unittest
python3 make_items.py
```

To ask the AI again:

1. Open `scripts/run_on_colab.ipynb` in Google Colab and pick a GPU with at least 80 GB of memory. Our run used a 96 GB one and took about 40 minutes.
2. Run the cells in order. Cell 4 downloads `replies.jsonl`. Cell 5 turns the GPU off.
3. Move your file to `results/replies.jsonl`, and move our `results/FINAL.json` somewhere else. The scoring script refuses to overwrite a saved result.
4. Score it and rebuild the app's data:

```bash
python3 scripts/final.py results/replies.jsonl
python3 make_app_data.py results/replies.jsonl
```

## Limits

- This is one AI model, a compressed version of Llama 3.3 70B (`Q4_K_M`), and 12 monthly series. Other models and individual stocks may differ.
- A gap fits memory but doesn't prove it. An AI also knows more in general about the years it read about. [Zhang and Stadie (2026)](https://doi.org/10.48550/arxiv.2608.02985) explain why a before-and-after test can't separate the two.
- We made the AI answer "higher" or "lower" every time, even when it might have said it didn't know.
- December 2023 is the cutoff for the model's main training. Later tuning, before its December 2024 release, could have added facts from 2024.
- There are only 35 months after the cutoff, so small effects can't be seen. Markets also move together, so twelve series are not twelve independent tests.
- Using monthly averages makes one month's direction tend to carry into the next. You can't trade at a monthly average, and trading costs are not included.

**Education only. This is not investment advice.**

## Credits

- **Earlier work:** researchers documented this problem first. The closest study we found is [Feltrin (2026)](https://doi.org/10.2139/ssrn.7794620). `prior-work-screen/` lists the others. This project also builds on Jayden's earlier study, [Date Label Leak](https://github.com/JLFinance25/date-label-leak).
- **Data:** Board of Governors of the Federal Reserve System (H.10, and H.15 through FRED) and the U.S. Energy Information Administration.
- **Model:** Llama 3.3 by Meta, run with Ollama.
- **AI help:** Claude chose the design and wrote most of the code and text. Gemini reviewed the test plan before the run, and the result and public files after it. Jayden Ling picked the project, did the earlier study it builds on, and is responsible for this entry.

The early search notes that `FROZEN.md` mentions are not all included here. The code is under the MIT License.
