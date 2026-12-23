# Money-moving S2 fields: gemini-3.1-flash-lite vs gemini-3.5-flash-lite, all 500 cases

Effect = allocation when only that field is replaced by the 3.5 value. S2b and everything else held fixed.

## required_creative_element: 9 cases, 2 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|
| case_75 | True | False | [] | same |
| case_86 | True | False | [] | same |
| case_93 | True | False | [] | same |
| case_268 | False | True | [] | same |
| case_397 | True | False | [] | same |
| case_452 | True | False | [] | [('ad_71', 150)] |
| case_454 | True | False | [] | same |
| case_627 | False | True | [] | same |
| case_638 | False | True | [('ad_188', 150)] | [] |

## shared_caps: 9 cases, 6 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|
| case_143 | [(('ad_113', 'ad_114'), (), 145.0, '2026-02-03'), (('ad_113', 'ad_114'), (), 153.0, '2026-01-28')] | [] | [('ad_113', 82), ('ad_114', 63)] | same |
| case_207 | [(('ad_131', 'ad_132'), (), 105.0, '2026-08-24'), (('ad_131', 'ad_132'), (), 128.0, '2026-08-18')] | [] | [('ad_131', 70), ('ad_132', 35)] | [('ad_131', 70), ('ad_132', 50)] |
| case_221 | [(('ad_139', 'ad_140'), (), 115.0, '2026-11-10'), (('ad_139', 'ad_140'), (), 138.0, '2026-11-04')] | [] | [('ad_139', 75), ('ad_140', 40)] | [('ad_139', 75), ('ad_140', 55)] |
| case_333 | [(('ad_71', 'ad_72'), (), 135.0, '2026-05-18'), (('ad_71', 'ad_72'), (), 158.0, '2026-05-12')] | [] | [('ad_71', 50), ('ad_72', 85)] | [('ad_71', 65), ('ad_72', 85)] |
| case_375 | [(('ad_113', 'ad_114'), (), 130.0, '2026-02-03'), (('ad_113', 'ad_114'), (), 153.0, '2026-01-28')] | [] | [('ad_113', 82), ('ad_114', 48)] | [('ad_113', 82), ('ad_114', 63)] |
| case_386 | [(('ad_107', 'ad_108'), (), 140.0, '2026-10-20'), (('ad_107', 'ad_108'), (), 148.0, '2026-10-14')] | [] | [('ad_107', 80), ('ad_108', 60)] | same |
| case_392 | [(('ad_24', 'ad_25'), (), 125.0, '2026-02-17'), (('ad_24', 'ad_25'), (), 148.0, '2026-02-11')] | [] | [('ad_24', 80), ('ad_25', 45)] | [('ad_24', 80), ('ad_25', 60)] |
| case_416 | [(('ad_107', 'ad_108'), (), 125.0, '2026-10-20'), (('ad_107', 'ad_108'), (), 148.0, '2026-10-14')] | [] | [('ad_107', 80), ('ad_108', 45)] | [('ad_107', 80), ('ad_108', 60)] |
| case_515 | [(('ad_71', 'ad_72'), (), 150.0, '2026-05-18'), (('ad_71', 'ad_72'), (), 158.0, '2026-05-12')] | [] | [('ad_71', 65), ('ad_72', 85)] | same |

## projection_method: 6 cases, 6 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|
| case_307 | ('historical_outcomes_per_spend', 'down') | None | [('ad_42', 151)] | [] |
| case_308 | ('historical_outcomes_per_spend', 'down') | None | [('ad_131', 112)] | [] |
| case_440 | ('historical_outcomes_per_spend', 'down') | None | [('ad_29', 138)] | [] |
| case_477 | ('historical_outcomes_per_spend', 'down') | None | [('ad_12', 116)] | [] |
| case_520 | ('historical_outcomes_per_spend', 'down') | None | [('ad_13', 123)] | [] |
| case_586 | ('historical_outcomes_per_spend', 'down') | None | [('ad_75', 139)] | [] |

## blocks: 0 cases, 0 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|

## minimums: 9 cases, 0 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|
| case_76 | [(88.0, 'percent', 'all')] | [] | [('ad_23', 135)] | same |
| case_91 | [(24.0, 'usd', 'all')] | [] | [('ad_58', 83), ('ad_61', 64)] | same |
| case_113 | [(24.0, 'usd', 'all')] | [] | [('ad_58', 45), ('ad_61', 64)] | same |
| case_122 | [(27.0, 'usd', 'all')] | [] | [('ad_101', 71), ('ad_102', 68)] | same |
| case_209 | [(80.0, 'percent', 'all')] | [] | [('ad_55', 130)] | same |
| case_380 | [(85.0, 'percent', 'all')] | [] | [('ad_21', 135)] | same |
| case_429 | [(94.0, 'percent', 'all')] | [] | [] | same |
| case_431 | [(84.0, 'percent', 'all')] | [] | [('ad_24', 140)] | same |
| case_446 | [(27.0, 'usd', 'all')] | [] | [('ad_101', 71), ('ad_102', 51)] | same |

## signed_terms: 0 cases, 0 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|

## closed_regions: 0 cases, 0 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|

## restrict_to_regions: 1 cases, 0 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|
| case_63 | ['Dallas–Fort Worth'] | [] | [('ad_28', 131)] | same |

## block_exclusivity: 22 cases, 0 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|
| case_36 | one_overall | None | [('ad_09', 125)] | same |
| case_63 | one_overall | None | [('ad_28', 131)] | same |
| case_145 | None | one_overall | [('ad_92', 125)] | same |
| case_158 | one_overall | None | [('ad_123', 155)] | same |
| case_197 | one_overall | None | [('ad_76', 142)] | same |
| case_247 | one_overall | None | [('ad_132', 107)] | same |
| case_282 | None | one_overall | [('ad_34', 150)] | same |
| case_291 | None | one_overall | [('ad_128', 160)] | same |
| case_296 | one_overall | None | [('ad_124', 155)] | same |
| case_307 | one_overall | None | [('ad_42', 151)] | same |
| case_308 | one_overall | None | [('ad_131', 112)] | same |
| case_343 | None | one_overall | [('ad_82', 160)] | same |
| case_346 | None | one_overall | [('ad_93', 125)] | same |
| case_440 | one_overall | None | [('ad_29', 138)] | same |
| case_470 | None | one_overall | [] | same |
| case_477 | one_overall | None | [('ad_12', 116)] | same |
| case_518 | None | one_overall | [('ad_127', 160)] | same |
| case_520 | one_overall | None | [('ad_13', 123)] | same |
| case_532 | one_overall | None | [('ad_11', 125)] | same |
| case_569 | one_overall | None | [('ad_51', 125)] | same |
| case_586 | one_overall | None | [('ad_75', 139)] | same |
| case_626 | None | one_overall | [('ad_81', 160)] | same |

## full_budget_alternatives: 2 cases, 0 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|
| case_59 | True | False | [('ad_101', 135)] | same |
| case_245 | True | False | [('ad_33', 150)] | same |

## blocks_no_partial: 7 cases, 0 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|
| case_63 | True | False | [('ad_28', 131)] | same |
| case_197 | True | False | [('ad_76', 142)] | same |
| case_247 | True | False | [('ad_132', 107)] | same |
| case_440 | True | False | [('ad_29', 138)] | same |
| case_477 | True | False | [('ad_12', 116)] | same |
| case_520 | True | False | [('ad_13', 123)] | same |
| case_586 | True | False | [('ad_75', 139)] | same |

## question_caps: 3 cases, 0 move money

| case | 3.1 | 3.5 | allocation with 3.1 | with this field from 3.5 |
|---|---|---|---|---|
| case_164 | [('None', 'New York City', 'None', 120.0)] | [] | [('ad_01', 120)] | same |
| case_323 | [('None', 'New York City', 'None', 120.0)] | [] | [('ad_01', 120)] | same |
| case_569 | [] | [('None', 'Barnes & Noble', 'None', 125.0)] | [('ad_51', 125)] | same |
