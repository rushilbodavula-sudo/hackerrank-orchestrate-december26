# Campaign Budget Allocation Agent

This is my solution to **HackerRank Orchestrate (December 12–13, 2026): "Are the Campaigns Working?"**. It is a Python pipeline that decides which ads to fund, where, and with how much budget, for 500 budget requests across 30 clients, and it includes an evaluator that re-derives every plan.

## Snapshot

| Measure | Result |
| --- | --- |
| Reference plans matched (allocations on the labelled samples) | [37 / 37](./code/README.md#the-submitted-run) |
| Scored requests processed | 500 / 500 |
| Evaluator: plan re-derived, no flags (`PASS`) | 310 |
| Evaluator: plan re-derived, with warnings to review (`PASS_WITH_ISSUES`) | 190 |
| Evaluator: failed a decision or evidence check (`FAIL`) | 0 |
| Average pipeline model cost | about 1 cent per request ($0.0101) |
| Cases with an ad held because a model abstained | [24 of 500](./code/README.md#known-limits) |

These are my own checks, not the official HackerRank score.

**Reports and code**

- [`evaluation.md`](./code/evaluation/evaluation.md): the 500-case evaluation, one verdict per request
- [`evaluation_report.md`](./code/evaluation/evaluation_report.md): edge-case tests, including whether the evaluator catches altered rows
- [`usage_report.md`](./code/evaluation/usage_report.md): cost and token breakdown by model and stage
- [`code/README.md`](./code/README.md): how it works, exact commands, and known limits
- [`code/`](./code): the full source

## Architecture: the model reads, the code decides

1. **Extract constraints with quotes.** Gemini turns each request and spending-limit note into structured constraints. Each one needs a word-for-word quote from the source text, or code rejects it.
   [`agent.py`](./code/agent.py), [`limits.py`](./code/limits.py), [`validate.py`](./code/validate.py)
2. **Use two models where a misreading costs money.** Two models read each request: a quoted rule from either applies, and conflicting values hold the case. Creative checks on images, video, and copy are stricter: both models must say the ad meets the requirement, or it is not funded.
   [`merge.py`](./code/merge.py), [`creative.py`](./code/creative.py)
3. **Allocate in plain Python.** Deterministic code applies eligibility, the secondary-metric limit, caps, and whole-block rules, then computes every dollar. No model sets an amount.
   [`policy.py`](./code/policy.py), [`booking.py`](./code/booking.py)
4. **Re-derive the plan independently.** The evaluator shares no code with the allocator and recomputes each plan with its own SQL and arithmetic. It does start from the model-extracted constraints saved in the traces. It re-checks their quotes, but a rule that both models missed or misread is wrong on both sides.
   [`rederive.py`](./code/evaluation/rederive.py), [`verdicts.py`](./code/evaluation/verdicts.py), [`evaluation/main.py`](./code/evaluation/main.py)

[`main.py`](./code/main.py) runs the pipeline from start to finish.

## Two real cases

```text
case_36   FUNDED   (PASS)
  request   one $125 block; maximize net contribution within a service limit
  result    ad_09 gets $125
  evaluator re-derived the same plan; all 9 cited records valid

case_303  HELD     (PASS_WITH_ISSUES, flag: creative_held)
  request   $150 budget; the ad must meet a creative requirement
  earlier   ad_33 gets $150 in a previous full run
  submitted ad_33 gets $0 because one creative model abstained
  reading   likely a false hold
```

`case_303` shows the cost of the safety rule: the evaluator confirmed that the rule was followed, not that holding the ad was right. Sources: [`evaluation.md`](./code/evaluation/evaluation.md), [`code/README.md`](./code/README.md#known-limits), and the run comparison in [`PROJECT_GUIDE.md`](./PROJECT_GUIDE.md).

## Post-mortem: what held the score back

1. **Passing 37/37 samples wasn't real coverage.** Harder edge cases outside the samples drove the scoring spread.
2. **I didn't measure the cost of safety.** In 24 cases, an ad was held because at least one model couldn't decide. The evaluator found zero rule violations, but I never measured over-caution.
3. **I kept the model too far from decisions.** I now think a bounded agent that proposes plans for deterministic code to verify would be just as safe and more capable.
4. **Explanation length mattered.** My rationales ran about 2.5x longer than the reference ones, when the brief asked for concise ones.
5. **I built faster than I understood.** AI coding tools made it easy to ship ahead of full ownership. I caught that right before the interview.

## Quickstart

Requires Python 3.11 and a Gemini API key.

```bash
git clone https://github.com/rushilbodavula-sudo/hackerrank-orchestrate-december26.git
cd hackerrank-orchestrate-december26
python -m venv code/.venv

# Windows
code/.venv/Scripts/python -m pip install -r code/requirements.txt
# macOS/Linux
code/.venv/bin/python -m pip install -r code/requirements.txt

cp code/config.example.env code/.env    # then set GEMINI_API_KEY=<your key> in code/.env
```

See [`code/README.md`](./code/README.md) for the exact [run](./code/README.md#reproduce-outputcsv), [test](./code/README.md#tests), and evaluator commands. A full run makes paid API calls, and model answers can vary between runs.

- **Not tracked in git:** the generated `output.csv`, per-case traces, model-call logs, development transcripts, and submission ZIPs. The pipeline creates the output, traces, and logs locally.

## Repo layout

| Path | Contents |
| --- | --- |
| [`code/`](./code) | Pipeline, prompts, evaluator, tests, and reports |
| [`SPEC.md`](./SPEC.md) | Design spec and decision log |
| [`PROJECT_GUIDE.md`](./PROJECT_GUIDE.md) | Guided explanation of the project |
| [`dataset/`](./dataset) | HackerRank's challenge data, unchanged from the [starter repo](https://github.com/interviewstreet/hackerrank-orchestrate-december26) |
| [`problem_statement.md`](./problem_statement.md), [`AGENTS.md`](./AGENTS.md), [`SUBMISSION.md`](./SUBMISSION.md), [`agent_trace_instructions.md`](./agent_trace_instructions.md) | HackerRank's challenge documents |

## License

My work is under the [MIT License](./LICENSE): `code/`, `SPEC.md`, and `PROJECT_GUIDE.md`.

HackerRank owns the challenge documents (`problem_statement.md`, `AGENTS.md`, `SUBMISSION.md`, `agent_trace_instructions.md`), the original challenge brief below, and `dataset/`. The MIT License does not cover them.

---

<details>
<summary>Original Challenge Brief & Dataset Reference</summary>

# HackerRank Orchestrate - December 2026

## Are the Campaigns Working?

Build an agent that tells a marketing agency where to spend its clients’ remaining campaign budgets.

Across 30 client campaigns, decide which ads to fund, where to run them, and how much to spend. Use each client’s goal, the metric they need to protect, and the evidence available at the decision date.

Inspect the copy, image, or video when it could change your recommendation. Use completed A/B comparisons to explain what the evidence supports, or propose a future test when the client needs more evidence.

Read [`problem_statement.md`](./problem_statement.md) for the complete challenge contract.

---

## Dataset

The supplied performance figures are synthetic. Each request is a separate client decision from the campaign archive. Use `case_id` to find the evidence for that request and `campaign_id` to find the shared brief.

| File or folder | Contents |
| --- | --- |
| [`marketing_requests.csv`](./dataset/marketing_requests.csv) | 500 scored requests with decision dates, budgets, and metric rules |
| [`sample_marketing_requests.csv`](./dataset/sample_marketing_requests.csv) | 37 sample requests |
| [`sample_output.csv`](./dataset/sample_output.csv) | 37 worked plans matched to the sample requests by `case_id` |
| [`campaign_briefs/`](./dataset/campaign_briefs/) | Goals, target audiences, success criteria, budgets, and deadlines for 30 campaigns |
| [`ads.sqlite`](./dataset/ads.sqlite) | Client and competitor ad copy, call-to-action labels, and media paths |
| [`media/`](./dataset/media/) | Creative assets referenced in the ad catalog |
| [`case_scopes.sqlite`](./dataset/case_scopes.sqlite) | Markets, audiences, placements, eligibility, and scope caps |
| [`delivery_report.sqlite`](./dataset/delivery_report.sqlite) | Ads that ran, delivery dates, impressions, engagement, and spend |
| [`outcome_reports.sqlite`](./dataset/outcome_reports.sqlite) | Funnel counts and qualifying outcomes by reporting date |
| [`secondary_reports.sqlite`](./dataset/secondary_reports.sqlite) | Secondary metric counts, denominators, and observation windows |
| [`ad_limits.sqlite`](./dataset/ad_limits.sqlite) | Ad-specific spending and fulfillment limits |
| [`ab_tests.sqlite`](./dataset/ab_tests.sqlite) | Completed A/B comparisons and the deliveries assigned to each arm |
| [`video_segment_metrics.sqlite`](./dataset/video_segment_metrics.sqlite) | Playback and CTA engagement by timestamp range for selected videos |
| [`output.csv`](./dataset/output.csv) | Blank submission template |

See the [problem statement](problem_statement.md#input) for how to use the request fields and reporting cutoff.

---

## Output

Write `output.csv` with these columns in this exact order.

```text
case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale
```

Include exactly 500 data rows, one per scored `case_id`. Each plan gives the recommended ad variants, scopes, and amounts, plus the unallocated budget, supporting metrics and citations, and a brief rationale. Include a creative recommendation or A/B comparison where the request calls for one.

Each `_json` column holds a JSON array of objects. Use `[]` for an empty array, `null` for a pending or undefined value, and `0` for a measured zero. Use the [JSON field guide](./dataset/output_json.md) as references.

---

## Evaluation

Scoring considers whether each plan uses eligible ads and placements, reconciles to the request budget, and supports the client’s objective and secondary limit. It also considers whether the metrics, creative recommendations, comparison findings or test proposals, citations, and rationale follow from the evidence available by `as_of`.

Build and run an evaluator on your agent’s full scored run. Check how the agent retrieved evidence, reasoned about the available results, and reached its final decision. Include the following files in `code.zip`.

```text
evaluation/evaluation.md
evaluation/usage_report.md
```

</details>
