# Campaign allocation agent

For each of the 500 requests in `dataset/marketing_requests.csv`, this program decides which client ads get how much of the remaining budget, in which market, and writes `output.csv` with the evidence behind each decision.

**Models read; code decides.** A model turns sentences into structured constraints, looks at ad creative, and writes explanations. Every dollar is computed by ordinary code.

## Setup

Python 3.11. Place the contents of this archive in a folder named `code/` next to the `dataset/` folder, as in the challenge repository:

```
<checkout>/
  code/        <- this archive
  dataset/     <- supplied inputs (not included here)
```

```bash
cd <checkout>
python -m venv code/.venv
code/.venv/Scripts/python -m pip install -r code/requirements.txt     # macOS/Linux: code/.venv/bin/python
cp code/config.example.env code/.env                                  # then add GEMINI_API_KEY=<your key>
```

`code/.env` is read at start and never printed, logged or packaged.

**If you cloned this from GitHub:**

- `dataset/` is already included at the repository root. "This archive" and "not included here" above refer to the `code.zip` submitted to HackerRank.
- The evaluator needs `output.csv` and `code/traces/`, which are not in git. Generate them first by running the pipeline below, which makes paid Gemini API calls.
- Rerunning overwrites tracked reports: the pipeline rewrites `code/evaluation/usage_report.md`, and the evaluator rewrites `code/evaluation/evaluation.md`.

## Reproduce output.csv

One command, run from `<checkout>`:

```bash
code/.venv/Scripts/python code/main.py --fresh --run-id final2 --max-cost 8
```

It runs the whole pipeline, writes `output.csv` at the repository root and one trace per case in `code/traces/`, and refuses to write the file if the whole-file check fails. `--fresh` ignores every cached answer from other runs, so each model answer behind the file is a call logged under `final2`.

If it stops (daily quota, empty credit, or the cost ceiling) it lists the pending cases in `code/logs/` and prints the resume command. Resuming with the same `--run-id` reuses that run's answers. A rerun will not reproduce the submitted file byte for byte; see Nondeterminism.

The run also writes `code/evaluation/usage_report.md` from the calls logged under its own `run_id`. Then the evaluator, and optionally the model judge (which rewrites `evaluation.md` with its notes):

```bash
code/.venv/Scripts/python code/evaluation/main.py
code/.venv/Scripts/python code/evaluation/main.py --judge --run-id final2-judge --pipeline-run-id final2 --max-cost 3
```

Other modes: `--no-llm` (rules only, no model calls; question constraints and creative requirements are not read), `--ids case_01,case_02` (writes `output.partial.csv`), `--limit 10`, `--max-requests N`.

## The submitted run

- `output.csv` comes from run `final2`: file check passed, 500 rows. Evaluator: 310 PASS, 190 PASS_WITH_ISSUES, 0 FAIL.
- An earlier full run (`final`) was kept as a fallback and is **not** submitted.
- **One evaluator fix was made after the `final2` pipeline run:** `evaluation/rederive.py` crashed on ads with several media files, listed one per line, and now splits on newlines. No pipeline code, prompt or data changed, and `output.csv` is as the pipeline wrote it.
- The check on the 37 labelled samples (37/37 allocations) used model answers cached while the fixes were being tested, with the same code. It is not a fresh second reading of the samples.
- `usage_report.md` covers the `final2` pipeline and judge only ($5.97). Development, rehearsal and fallback-run spend is excluded; the project's total model spend was $20.08 when the run finished (a later check of the packaged code added about $0.11).

## How it works

| Stage | What happens | Who |
|---|---|---|
| Input check | Required fields, types, operator | code |
| Question parsing | Constraints with a word-for-word quote for each; two models, either one's constraint applies, conflicting values hold the case | `gemini-3.1-flash-lite`, `gemini-3.5-flash-lite` |
| Limit notes | The row in force is picked by date; its terms (contribution, whole blocks, creative requirements) are extracted | `gemini-3.5-flash-lite` |
| Evidence | Only records known by `as_of`; latest snapshot wins; every retrieved and excluded record is logged | code |
| Creative gate | An ad with a creative requirement is funded only if two models both say it meets it, each with a citation that exists. Where the requirement is the language of the copy and the ads use different scripts, code decides from the script | `gemini-3.5-flash-lite`, `gemini-3.6-flash` |
| Allocation | Eligibility, secondary limit, caps, shared caps, whole blocks, whole dollars; booking options the request projects itself under a cap in every funded market | code |
| Drafting | Recommendations, comparison findings, proposed tests, explanation; checked, re-asked once, then escalated | `gemini-3.5-flash-lite`, then `gemini-3.6-flash` |
| Text rules | Code writes why nothing or some ad was not booked, test cost, minimum counts, the condition of a conditional test, review date, benchmark ruling, what would change the plan, and what differed between compared ads; model sentences that cover or contradict these are left out (`textrules.py`) | code |
| Checks | Per row, then the whole file | code |

### How comparison results are used

A completed A/B comparison **explains** evidence; it never moves money by itself. Allocation uses each ad's own reported results in each eligible market. For a comparison, code supplies the comparison ID, arms, what was held fixed, and each arm's spend, outcomes and secondary rate; the model writes the finding. What differed between the arms is computed by code from the two ad records (copy, call-to-action label, media, video playback window, destination or edition), and where more than one thing differs no single one gets the credit. Proposed tests are labelled `proposed`, have a null comparison ID and a decision rule, and do not change today's allocation. Their cost is computed by code from the prices in the request and compared with the unallocated budget.

### How the evaluator reviews decisions

`code/evaluation/main.py` writes `code/evaluation/evaluation.md`: one verdict per case (`PASS`, `PASS_WITH_ISSUES`, `FAIL`) with separate Evidence, Reasoning and Decision results, their reasons, and the trace steps.

- `rederive.py` recomputes the case from the database with its own SQL and arithmetic. It shares no code with the allocator.
- It takes from the trace only what the models read, re-checks every quote against the source text, then recomputes metrics, caps, blocks and the allocation.
- `FAIL` means a decision check failed or a cited record is invalid. Soft flags give `PASS_WITH_ISSUES`.
- `--judge` adds a model second reading of flagged cases and a fixed 10% sample. Its notes go in their own section at the end of `evaluation.md`; it is advisory and cannot change a verdict (tested).
- `evaluation/fixtures.py` runs eight edge cases and checks that the evaluator rejects altered rows.

**What it cannot catch:** a constraint that no model read appears in neither the trace nor the re-derivation. Only the judge re-reads the question, and the judge is also a model.

## Costs

Measured on the submitted run (`final2`), from `evaluation/usage_report.md`:

| Part | Calls | Cost (USD) |
|---|---|---|
| Question parsing, two models | 661 | 0.71 |
| Limit notes and requirement classifier | 127 | 0.06 |
| Creative gate, two models | 234 | 0.95 |
| Drafting, `gemini-3.5-flash-lite` | 604 | 2.35 |
| Drafting escalation, `gemini-3.6-flash` | 38 | 0.96 |
| **Pipeline** | **1,664** | **5.04** |
| Evaluator judge (separate run) | 221 | 0.93 |
| **Total** | **1,885** | **5.97** |

About 25 to 30 minutes at the default concurrency of 4, plus 5 minutes for the judge. Prices are in `config.py`. `gemini-3.6-flash` is at an introductory price through 2026-12-31 and doubles on 2027-01-01.

## Nondeterminism

Temperature is 0, but **the models are not repeatable**: the same request can be read differently on a second run.

- Between the two full fresh runs, 17 of 500 allocations differed. Three came from new code rules; 14 from models answering differently, mostly a gate model abstaining or agreeing where it had not before, and a parser reading (or not reading) a sentence as a creative requirement. The 14 split about evenly between better and worse on inspection; `evaluation/compare_runs.py` lists the differing cases.
- Two parsers and two gate judges reduce, but do not remove, the effect.
- Without `--fresh`, cached answers make a rerun identical.
- The allocation is a deterministic function of what the models read, and each trace records that.

## Traces and logs

- `code/traces/<case_id>.jsonl`: every step for the case behind each output row.
- `code/logs/model_calls.jsonl`: every model call with tokens, latency, retries and estimated cost (not packaged).
- `code/dev_traces/`: traces of other runs (not packaged).

## Packaging

```bash
code/.venv/Scripts/python code/package_code.py
```

Builds `code.zip` without `.env`, `.venv`, caches, logs, development traces or the dataset.

## Tests

```bash
code/.venv/Scripts/python -m pytest code/tests -q
```

126 tests. None calls a model.

## Known limits

Allocation:

- **The creative gate holds money when a model abstains.** An ad is funded only if both models say it meets the requirement; "cannot determine" from either holds it, even where the other model and the file support it. In 24 cases of the submitted run an ad is held on an abstention, and some of those holds are wrong (for example case_303, case_376, case_614).
- **A test instruction can be read as a creative requirement.** In case_268 and case_627 "propose a clean next edit that keeps the required screen" was taken as a condition on the ad, neither model could judge it, and nothing is booked.
- **An approved crop is not applied by the gate.** In case_52 and case_638 the request or limit note clears the top 76% of an image, which removes the wrong address, but the gate judges the full image and fails the ads.
- **Worst-case bounds on pending results are not computed** (case_642 and case_643). A pending result is not fundable, even when the request says to spend if the rate passes in its worst case.

Text:

- **Some proposed tests are weak.** In case_113 the "new" copy only adds one word to the current copy.
- **A test can use the wrong ad.** In case_455 the proposed test changes the ad that fails the language requirement.
- **A worked figure in the model's own words can be wrong:** case_643 states a 2% worst case where it is 3%.
- **Sub-questions can go unanswered**, such as what to keep visible, and a recommendation can restate the current headline as a change.
- The text rules and fixed booking options read particular wordings. A stated condition is evaluated only as "only if the current cohort has a settled count of zero", a per-market cap only as "cap in every funded market". A booking or approval claim worded another way can get through.

Checking:

- **The evaluator's blind spot:** it recomputes from the records and from what the models extracted. A rule in the question that no model read, or read wrongly, is wrong on both sides. It passed every one of the cases above. Only the advisory judge re-reads the question, and it is also a model.
- The creative gate can check that a cited moment or image exists, not that what the model says it saw is true.
- Rules that rely on particular words ("only", "each", "stays unchanged") miss other phrasings.
- Many cases are flagged for constraints that turn out to be harmless.
