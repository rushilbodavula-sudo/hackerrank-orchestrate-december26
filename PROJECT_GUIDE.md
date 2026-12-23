# Project guide

For a student who is new to systems that use large language models (LLMs). Last updated 2026-12-13, after `final2` was accepted as the submitted run. The full design is in `SPEC.md`.

## 1. What the project does

There are 500 requests from advertisers. Each says, in effect: "I have $X left. Which of my ads, in which market, should get it?" For each request the program must:

- decide how many dollars go to each ad in each market, and leave unsupported money unspent;
- show the numbers behind the decision and the records they came from;
- answer whatever else was asked (suggest a creative edit, explain a finished A/B test, propose a new one).

The main idea: **the model reads, code decides.** A model is good at reading a sentence or looking at a picture. It is unreliable at arithmetic and rules. So every dollar is calculated by ordinary code, and a model can only tell the code what a sentence says, or stop money from being spent.

## 2. One worked example: case_01

The question (shortened): *"Divide the $180 using the completed Boston comparison and the Seattle reports visible at cutoff. Explain why the pending Seattle text result cannot change today's booking, then propose a single opening-shot test with a timestamp."* The evidence cutoff is 5 June. The quality limit is: no more than 10% of installs uninstalled within seven days.

| Market | Ad | Cost per order | Uninstall rate | Passes? | Cap |
|---|---|---|---|---|---|
| Boston | ad_13 (video) | $6 | 12% | no | |
| Boston | ad_12 (text) | $9 | 4% | yes | $55 for this ad |
| Seattle | ad_13 (video) | $6 | 3.33% | yes | $110 for the market |
| Seattle | ad_12 (text) | $10 | not reported yet | cannot say | |

Steps:

1. **Parse the question** (model): it returns the constraints as structured data, each with the exact words it came from.
2. **Read the notes on spending limits** (model): Boston's text ad has a $55 ceiling.
3. **Fetch evidence** (code): only reports dated 5 June or earlier. Seattle's text uninstall report arrives on 8 June, so it is excluded.
4. **Apply the rules** (code): drop ads that fail or have no result; fill the cheapest remaining options up to their caps.
5. **Result:** $110 to ad_13 in Seattle, $55 to ad_12 in Boston, $15 unspent. This matches the sample answer.
6. **Check the row** (code): caps respected, amounts add up, every cited record exists and predates the cutoff.
7. **Write the text** (model, drafting stage): the comparison finding, the proposed test and the reason.

## 3. What each module is for

All in `code/`.

| File | Purpose |
|---|---|
| `main.py` | Runs the steps for every case, caches results, writes the CSV and a trace per case |
| `store.py` | Loads the databases and briefs |
| `tools.py` | Looks up evidence and does the calculations; decides what was knowable at the cutoff |
| `agent.py` | Calls the model to read the question and the limit notes; caches answers |
| `limits.py` | Picks which limit note is in force (by date) and checks what the model extracted from it |
| `merge.py` | Combines two readings of one question |
| `validate.py` | Checks that every extracted value sits inside a real quote; checks each row and the file |
| `policy.py` | The rules and the allocator: the only place money is decided |
| `creative.py` | Judges whether an ad's picture, video or copy meets a stated requirement |
| `draft.py` | Writes recommendations, comparison findings, tests and the reason; checks them |
| `textrules.py` | Sentences code writes itself (why an ad was not booked, test cost, conditions, what would change the plan, what differed in a comparison) and model sentences it leaves out |
| `booking.py` | Chooses among booking options a request prices itself under a cap in every market |
| `judge.py` | A second model reading of flagged cases; advice only |
| `llm_log.py` | Logs every model call; retries; stops on quota, credit or cost limits |
| `config.py` | Model names, prices, the API key (read, never printed) |
| `schemas.py` | The exact shape of every object, so a malformed model answer is rejected |
| `package_code.py` | Builds `code.zip` without secrets |
| `prompts/` | The instructions given to the model |
| `evaluation/main.py` | The evaluator: one verdict per case |
| `evaluation/rederive.py` | Recomputes each case from the database, sharing no code with the allocator |
| `evaluation/fixtures.py` | Eight difficult situations, plus checks that the evaluator rejects altered rows |
| `evaluation/usage_report.py` | Totals model calls, tokens and cost for a run |
| `evaluation/` (rest) | Sample scoring and analysis scripts |
| `tests/` | Automatic tests; they make no model calls |

## 4. Every heuristic and threshold

A *heuristic* is a rule of thumb that works most of the time. Each one can be wrong, so each is listed with a case it affects.

### Evidence and money rules

| Rule | Why | Case where it changes the outcome |
|---|---|---|
| Use only records dated on or before the cutoff | No knowledge of the future | case_01: the Seattle text report arrives 8 June, so that ad gets nothing |
| The latest report replaces earlier ones, even if lower | Reports are cumulative snapshots | case_308: one ad's count falls from 140 to 70 |
| A rate exactly at the limit passes | "At most 8%" includes 8% | case_38: ad_67 is funded at exactly 8% |
| No result, or a pending one, means no money | Unsupported spend | case_01: Seattle ad_12 |
| Round down to whole dollars; block outcomes round down | Never exceed a cap or overstate | case_59: ad_102 projects 28.998 outcomes and counts as 28 |
| A missing cap means no cap at that level | The data uses absence that way elsewhere | case_70: ad_92 takes the whole $125 |
| A stated minimum number of outcomes applies to every ad | Proof means reaching the minimum | case_87: ad_13 is blocked |
| Ties: more outcomes, then ID order | Results must repeat | case_05 has a tie |
| A block is bought whole or not at all; take the most projected outcomes | The questions say so | case_197: the $142 block (32 outcomes) beats the $69 one (20) |
| Projection = price × past outcomes ÷ past spend, only if the question states it | No invented formulas | case_59 |
| Value per order: the request's column, then the question, then the limit note | Order of authority | case_158: the value is only in the question |
| Which limit note applies is decided by dates alone | A model misjudged it | case_247: a signed block was once skipped as "next cycle" |
| A note can lower a cap, never raise it | Fail safe | no case in the data triggers it |

### Checks on what the model reads

| Rule | Why | Case |
|---|---|---|
| Every value must appear inside a word-for-word quote | Stops invented values | case_02: an invented minimum of 1 is dropped |
| A number next to `%` is a rate, next to `$` is money; only counts are compared with outcomes | A percentage was once read as a count | case_380 (85%), case_91 ($24 per arm) |
| A region restriction needs a word like "only" | Naming a market does not exclude others | case_50: Chicago is funded again |
| "At most one" needs "one" or "single" and not "each" | "Each option once" is different | case_293 books two options |
| Every dollar amount in a limit note must land in a field, or the note is read again | A contribution was missed | case_245 |
| A net-value case with a missing per-order value is asked again once | The model sometimes returns nothing | case_158 |
| A priced block with no extracted method is asked again once | Same | case_63 |
| Two models read each question; a constraint either one quotes applies; conflicting values hold the case | Each misses things | case_452 and case_638 (creative rules), case_207 (shared cap) |
| Restrictions that no field quotes are listed as "not separately checked" | Do not claim a rule was ignored when it was applied | case_282 still lists one that is applied: a known gap |

### The creative gate (pictures, video, copy)

| Rule | Why | Case |
|---|---|---|
| Money needs **both** models to say "meets" | One model is not enough | 24 cases in the submitted run have an ad held on an abstention |
| Every "meets" or "fails" needs a citation that exists (a time inside the video, words that are in the copy) | Blocks vague claims | none failed this so far |
| Code can force "fails" (wrong button, wrong number of images), never "meets" | Cheap, certain facts | case_188: an 8-image ad against "exactly one image"; case_103: button "Learn More" where "Request a demo" is required |
| A sentence gates only if it describes the content | A question to answer once blocked an ad | case_75 |
| "X must stay unchanged" never gates | One version of an ad cannot show it | case_236 |

The gate can check that a citation **exists**, not that what the model says it saw is **true**.

### The drafting stage

| Rule | Why | Case |
|---|---|---|
| Every number in the text must be in the material given to the model | No invented or computed figures | one first answer was rejected for this on the samples |
| Code writes who got how much | A model wrote it backwards | case_01 |
| A sentence saying money went to an unfunded ad (or ad and market) is rejected | Same | case_04 with `3.6-flash` |
| If the question matches a pattern ("propose … test") and the answer has none, ask once more | Catch a forgotten ask; the pattern never decides anything | |
| The reason is at most 600 characters | Output limit | |
| Any model sentence naming an ad or a dollar amount must agree with the allocation; a price per outcome is not an amount booked | A rationale named the wrong ad | case_01, case_04 |
| A sentence saying the budget was all used, with money left over, is rejected | The model claimed it | case_247 |
| An ad the creative gate holds may not be called ready or suitable | The model did both | case_305, case_61 |
| A proposed test changes one element of one existing ad, cites it, lists what stays the same and names both metrics; a comparison of two whole ads credits no element | A test comparing two different ads cannot say what caused a difference | case_182, case_264 |
| Field names such as `unallocated_usd` are rejected from written text | Readers do not know them | case_429 |
| Records named in the request are cited by code | The model cited a different one | case_377 |
| With no completed comparison, an "analysis" is dropped without complaint | The model sometimes invents an entry called "none" | case_23, case_31 |
| One re-ask, then the stronger model, then flag and use a template | Pay for the expensive model only when needed | about 1 case in 37 |

### Operating limits

| Setting | Value | Why |
|---|---|---|
| Retries | 4, waits grow, at most 300 s each | Temporary server errors |
| `--max-requests`, `--max-cost` | chosen per run; ceiling $8 for the full run | No surprise spend |
| Both readings of a question fail | hold the case | Its constraints are unknown (fixture E8) |
| Daily quota or empty credit | stop, list pending cases, print the resume command | Retrying cannot help |
| Temperature | 0 | Less randomness. It does **not** make the model repeatable |

## 5. Who has checked what

**The project owner** reviewed each stage's report and made the design decisions recorded in `SPEC.md`. The owner has said they cannot judge the media disagreements and delegated them. No row-by-row check by the owner is on record.

**The AI assistant (Claude)** has checked:

- the 37 samples match on allocations (37/37) and on all 270 metric rows;
- 29 shared-cap, block and contribution rows recomputed from the raw data by separate code. This shows the code follows the rules, **not that the rules read the questions correctly**;
- the 12 disagreements between the two gate models, by looking at the files (`code/evaluation/creative_adjudication.md`);
- 8 randomly chosen creative passes, all of which held up;
- a 50-case rehearsal: the rows read through, five examined in detail, the judge's claims checked against the data;
- 126 automatic tests, including eight edge cases and six deliberately broken rows that the evaluator must reject;
- that `code.zip`, unpacked into an empty folder next to the data, passes its tests and runs.

The assistant is also a language model. Its reading of an image is another opinion, not ground truth. There is **no correct answer to compare with** for 500 scored cases.

## 6. Known weak spots

- **The model is not repeatable.** The same question can be read differently on a second run.
- **Too many flags.** About 100 cases are flagged for "unhandled constraints" that are mostly harmless.
- **Model-written text can be wrong** in ways no check catches, for example swapping which ad failed.
- **Word-based rules** ("only", "each", "stays unchanged") miss other phrasings.
- **The creative gate trusts two models' eyes.** In the submitted run 24 cases have an ad held because a model abstained, some probably wrongly.
- **A test price was not extracted** in one sample, so its cost could not be computed (case_637).
- **Model-written text is the weakest part.** In the rehearsal the judge questioned 7 of 25 answers it reviewed. Some were its own mistakes; others were a sub-question left unanswered or a muddled sentence.
- **A test instruction can be read as a creative requirement** (cases 268, 627), and an approved image crop is not applied by the gate (cases 52, 638).
- **One kind of question is not handled:** "spend only if the worst-case rate is within the limit" while results are pending (case_642, case_643). The program does not fund the pending ad.

## 7. How the evaluator works

It redoes each case on its own: reads the database with its own queries, recalculates every rate, cap and block, and re-checks every quote the models returned. Then it compares with what the program did.

- **Evidence:** were the right records fetched, and is every cited record real, earlier than the cutoff and from this case?
- **Reasoning:** do the numbers shown match the records?
- **Decision:** is each amount allowed, and would the evaluator have allocated the same?

A case is `FAIL` if a decision is wrong or a citation is invalid, `PASS_WITH_ISSUES` if something is flagged, else `PASS`.

**Its blind spot:** if no model read a constraint in the question, the evaluator does not see it either. It also was written by the same assistant as the pipeline, so both can share a wrong reading of a rule.

## 8. Where things stand

**`final2` is the submitted run.** File check passed, 500 rows. 309 ok, 158 flagged, 33 with insufficient evidence. Evaluator: 310 pass, 190 pass with issues, 0 fail. Judge: 221 cases read; 179 with nothing to report, 25 with an unsupported claim, 28 with an unanswered question. Cost $5.97; project total $20.08. 126 tests pass; the 37 samples match on allocations (scored from answers cached during fix testing).

The first full run, `final`, is kept outside the repository as a fallback and is not submitted. After it, the judge's findings were gone through one by one (54 real faults, 14 judge mistakes, 1 cosmetic), and general fixes were made before `final2`.

One change came after the `final2` pipeline run: the evaluator crashed on ads with several media files, and a one-line fix let it run.

### The 17 allocations that differ between the two runs

| Case | `final` to `final2` | Cause | Which looks right |
|---|---|---|---|
| 442 | $60+$60 to $42+$58 | new booking rule | `final2` |
| 388 | none to ad_216 $120 | new language rule | `final2` |
| 455 | none to ad_217 $120 | new language rule | `final2` |
| 78 | none to ad_219 $125 | gate agreed this time | `final2` (image checked) |
| 579 | none to ad_210 $140 | gate agreed | `final2` (image checked) |
| 572 | none to ad_131 $120 | gate agreed | `final2` (copy checked) |
| 249 | ad_192 to ad_193, $130 | gate agreed | probably `final2` |
| 188 | ad_34 $118 to none | a gate model abstained | `final` (image checked) |
| 638 | ad_188 $150 to none | parser added a requirement; gate ignored the approved crop | `final` (image checked) |
| 268 | ad_203 $130 to none | parser read a test instruction as a requirement | `final` |
| 627 | ad_203 $130 to none | same | `final` |
| 303 | ad_33 $150 to none | a gate model abstained | `final` |
| 376 | ad_205 $140 to none | same | probably `final` |
| 614 | ad_21 $116 to none | same | probably `final` |
| 75 | ad_54 $130 to none | a gate model now says no | unclear |
| 379 | ad_207 $125 to none | same | unclear |
| 581 | ad_67 $145 to none | same | unclear |

7 are better, 7 worse, 3 unclear. Where `final2` is worse it leaves money unspent; the first run had booked an option its request forbids (case 442). "Which looks right" is the assistant's reading, not ground truth.
