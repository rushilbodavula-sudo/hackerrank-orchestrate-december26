# Model usage report

Provider: gemini. Scored requests: 500. Built from the model-call log. Costs are estimates from the published prices in `config.py`; output tokens include thinking tokens.

## Pipeline run (produced output.csv)

Run ids: `final2`.

| Measure | Total | Per request |
|---|---|---|
| Model calls | 1,664 | 3.33 |
| Input tokens | 8,339,565 | 16,679.1 |
| Output tokens | 830,252 | 1,660.5 |
| Total tokens | 9,169,817 | 18,339.6 |
| Estimated cost (USD) | 5.0387 | 0.01008 |

## By model

| | Calls | Failed | Retries | Input tokens | Output tokens | Total tokens | Est. cost (USD) |
|---|---|---|---|---|---|---|---|
| gemini-3.1-flash-lite | 342 | 0 | 0 | 854,342 | 55,686 | 910,028 | 0.1723 |
| gemini-3.5-flash-lite | 1,167 | 0 | 0 | 6,736,055 | 459,434 | 7,195,489 | 3.1283 |
| gemini-3.6-flash | 155 | 0 | 0 | 749,168 | 315,132 | 1,064,300 | 1.7382 |

## By stage and model

| | Calls | Failed | Retries | Input tokens | Output tokens | Total tokens | Est. cost (USD) |
|---|---|---|---|---|---|---|---|
| Creative gate · gemini-3.5-flash-lite | 117 | 0 | 0 | 379,664 | 23,411 | 403,075 | 0.1724 |
| Creative gate · gemini-3.6-flash | 117 | 0 | 0 | 379,664 | 132,123 | 511,787 | 0.7802 |
| Drafting (and cascade) · gemini-3.5-flash-lite | 604 | 0 | 0 | 5,450,573 | 299,535 | 5,750,108 | 2.3529 |
| Drafting (and cascade) · gemini-3.6-flash | 38 | 0 | 0 | 369,504 | 183,009 | 552,513 | 0.9580 |
| Requirement classifier · gemini-3.1-flash-lite | 11 | 0 | 0 | 4,325 | 113 | 4,438 | 0.0013 |
| Requirement classifier · gemini-3.5-flash-lite | 99 | 0 | 0 | 39,207 | 1,253 | 40,460 | 0.0149 |
| S2 question parsing · gemini-3.1-flash-lite | 331 | 0 | 0 | 850,017 | 55,573 | 905,590 | 0.1710 |
| S2 question parsing · gemini-3.5-flash-lite | 330 | 0 | 0 | 847,336 | 118,997 | 966,333 | 0.5416 |
| S2b limit notes · gemini-3.5-flash-lite | 17 | 0 | 0 | 19,275 | 16,238 | 35,513 | 0.0464 |

## Evaluator judge run (advisory)

Run ids: `final2-judge`.

| Measure | Total | Per request |
|---|---|---|
| Model calls | 221 | 0.44 |
| Input tokens | 310,365 | 620.7 |
| Output tokens | 191,150 | 382.3 |
| Total tokens | 501,515 | 1,003.0 |
| Estimated cost (USD) | 0.9265 | 0.00185 |

## By model

| | Calls | Failed | Retries | Input tokens | Output tokens | Total tokens | Est. cost (USD) |
|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | 30 | 0 | 0 | 47,749 | 1,248 | 48,997 | 0.0174 |
| gemini-3.6-flash | 191 | 0 | 0 | 262,616 | 189,902 | 452,518 | 0.9091 |

## By stage and model

| | Calls | Failed | Retries | Input tokens | Output tokens | Total tokens | Est. cost (USD) |
|---|---|---|---|---|---|---|---|
| Evaluator judge · gemini-3.5-flash-lite | 30 | 0 | 0 | 47,749 | 1,248 | 48,997 | 0.0174 |
| Evaluator judge · gemini-3.6-flash | 191 | 0 | 0 | 262,616 | 189,902 | 452,518 | 0.9091 |

## Combined total (pipeline and judge)

| Measure | Total | Per request |
|---|---|---|
| Model calls | 1,885 | 3.77 |
| Input tokens | 8,649,930 | 17,299.9 |
| Output tokens | 1,021,402 | 2,042.8 |
| Total tokens | 9,671,332 | 19,342.7 |
| Estimated cost (USD) | 5.9652 | 0.01193 |

## What is not included

Development and rehearsal calls are not part of the figures above.
The project's total model spend to date, across every run in the log, is **$20.08** over 8,111 logged calls (about ten early calls were not logged; under one cent).
