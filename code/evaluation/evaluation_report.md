# Edge-case fixtures (SPEC §9.3) and evaluator self-checks

Run offline with fake model clients on a temporary copy of the data: `code/.venv/Scripts/python code/evaluation/fixtures.py`.

| # | Case | Result | Expected | Observed |
|---|---|---|---|---|
| E1 | Missing ID | pass | unresolved ID reported, not cited, candidate not funded | status flagged; flags ['unresolved_refs']; rationale mentions it: True |
| E2 | Conflicting and future evidence | pass | latest snapshot (12) used; pending rate not funded; date named | outcomes used 12; secondary pending; funded False; rationale gives date: True |
| E3 | Malformed input | pass | nothing allocated; row still passes the file gate | budget 'abc': input_error, unallocated 0; operator '=<': input_error, unallocated 180; net_value without a unit value: insufficient_evidence, unallocated 180 |
| E4 | Malformed model output | pass | one re-ask, escalation, then template; money unchanged | allocation unchanged True; flags ['draft_failed']; templated rationale used |
| E5 | Invented record ID from a model | pass | item dropped and flagged; money unchanged | invented ID dropped; candidate still funded; flags ['draft_check_failed', 'ask_possibly_missed'] and ['invalid_llm_evidence'] |
| E6 | Constraint the request does not state | pass | dropped by the quote check | allocation unchanged True; flags ['ungrounded:minimums'] |
| E7 | Zero denominator and zero outcomes | pass | unavailable, not funded | 0/0 rate: unavailable, meets None; 0 outcomes: value None; neither funded |
| E8 | API outage | pass | nothing funded or cached during the outage; recovers on rerun | during outage: nothing funded, flags ['parse_failed', 'parser_disagreement'], nothing cached; after recovery $165 allocated |
| T | Evaluator catches altered rows | pass | each alteration is detected | untouched row: PASS (reasoning pass); allocation raised past its cap: FAIL (reasoning fail); cites a report dated after the cutoff: FAIL (reasoning pass); unallocated changed: FAIL (reasoning pass); secondary value changed: PASS_WITH_ISSUES (reasoning fail); rationale claims an unfunded ad: PASS_WITH_ISSUES (reasoning fail) |

E1-E8 differ from the SPEC table in two places: a model can no longer exclude candidates in the built pipeline, so E5 tests invented IDs in drafted text (and the exclusion guard directly); and an outage case is reported as flagged with nothing funded, not as a separate `agent_failed` status.
