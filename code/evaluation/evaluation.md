# Evaluation: one verdict per scored case

Evaluated `output.csv`: 500 cases. Deterministic re-derivation (`evaluation/rederive.py`), which shares no code with the allocator.

## Summary

| Verdict | Cases |
|---|---|
| PASS | 310 |
| PASS_WITH_ISSUES | 190 |
| FAIL | 0 |

| Dimension | pass | issue | fail |
|---|---|---|---|
| Evidence | 500 | 0 | 0 |
| Reasoning | 500 | 0 | 0 |
| Decision | 500 | 0 | 0 |

## Most frequent reasons

| Reason | Cases |
|---|---|
| re-derived plan  matches; all  cited records are valid | 310 |
| flag: unhandled_constraints | 104 |
| flag: parser_disagreement | 43 |
| flag: creative_held | 32 |
| flag: uncapped_scope | 22 |
| flag: unrecognised_limit_term | 15 |
| flag: ungrounded:restrict_to_regions | 12 |
| flag: requirement_not_gating | 10 |
| flag: usd_minimum_not_applied | 8 |
| flag: conditional_note | 8 |
| flag: draft_check_failed | 4 |
| flag: ungrounded:blocks | 3 |
| flag: ungrounded:minimums | 3 |
| flag: ask_possibly_missed | 1 |
| flag: creative_unverified | 1 |

## Model judge (advisory: it never changes a verdict)

Judged 221 cases (every flagged case and a fixed-seed 10% sample). It questioned 42.

## Cases

Every verdict and reason in this section is deterministic. The model judge's notes are in their own section at the end and are not used to reach any verdict.

### case_36: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_1379 $125} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_37: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_38: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_41: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_147@scope_140 $135} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_43: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_41@scope_333 $160} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_44: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_46: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_58@scope_1082 $135} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_47: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_162@scope_177 $135} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_48: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_160@scope_173 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_49: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_72@scope_666 $150} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_50: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_52: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_54: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: ungrounded:blocks
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_55: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_57: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_28@scope_1085 $145} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_58: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_59: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: ungrounded:blocks
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_60: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_71@scope_343 $150} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_61: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_62: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_136@scope_675 $62} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_63: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_64: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_65: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_58@scope_347 $135} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_67: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_124@scope_349 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_68: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_92@scope_1092 $125} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_70: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_71: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_201@scope_1094 $150} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_72: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_85@scope_1097 $120} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_73: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_135@scope_1100 $125} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_74: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_75: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: creative_held
- flag: requirement_not_gating
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_76: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_77: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_158@scope_167 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_78: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_80: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_178@scope_221 $140} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_81: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_123@scope_355 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_82: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_135@scope_1381 $72, ad_136@scope_1382 $38} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_83: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_85: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_97@scope_213 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_86: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_87: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_12@scope_360 $65} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_88: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_89: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_33@scope_154 $150} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_90: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_683 $125} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_91: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_93: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_94: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_71@scope_692 $150} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_99: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_67@scope_1111 $145} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_100: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_127@scope_1383 $95, ad_128@scope_1384 $65} matches; all 14 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_101: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_102@scope_1113 $135} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_102: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_13@scope_361 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_103: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_55@scope_1115 $108} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_106: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_117@scope_1118 $150} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_107: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_109: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_111: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_140@scope_370 $130} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_112: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_172@scope_204 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_113: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_114: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_81@scope_372 $160} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_115: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_704 $125} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_116: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_117: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_21@scope_706 $135} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_118: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_38@scope_376 $77} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_119: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_121: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_122: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: usd_minimum_not_applied
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_123: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_176@scope_217 $135} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_124: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: conditional_note
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_126: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_199@scope_1120 $145} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_127: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_128: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_133 $125} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_129: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_25@scope_383 $70} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_131: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_1125 $125} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_132: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_1127 $125} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_133: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_54@scope_1130 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_134: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_148@scope_142 $135} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_135: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_61@scope_384 $135} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_138: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_139: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_42@scope_386 $80} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_140: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_113@scope_1133 $145} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_141: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_101@scope_387 $135} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_142: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_127@scope_1136 $160} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_143: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_113@scope_1385 $82, ad_114@scope_1386 $63} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_145: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: ungrounded:blocks
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_147: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_55@scope_391 $130} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_148: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_47@scope_722 $60} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_149: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_131@scope_393 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_150: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_151: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_124@scope_394 $155} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_152: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_33@scope_1139 $150} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_153: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_155: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_123@scope_398 $155} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_156: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_725 $62, ad_11@scope_726 $35} matches; all 14 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_157: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_158: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_160: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_21@scope_1144 $135} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_161: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_92@scope_208 $125} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_162: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_164: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_01@scope_400 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_165: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_135@scope_1388 $72, ad_136@scope_1389 $53} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_166: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_179@scope_223 $145} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_168: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: conditional_note
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_169: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_47@scope_733 $120} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_170: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_107@scope_1149 $140} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_171: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_172: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_173: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_68@scope_736 $145} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_175: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_140@scope_742 $130} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_176: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_41@scope_1154 $160} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_177: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_178: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_46@scope_744 $120} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_179: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_180: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_50@scope_411 $125} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_182: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_183: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_50@scope_749 $125} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_184: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_169@scope_196 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_188: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_189: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_190: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_102@scope_1159 $135} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_191: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_118@scope_757 $75} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_192: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_201@scope_1161 $150} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_193: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_102@scope_1164 $135} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_195: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_127@scope_1390 $60, ad_128@scope_1391 $90} matches; all 15 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_196: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_170@scope_198 $160} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_197: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_76@scope_417 $142} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_198: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_81@scope_1167 $160} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_199: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_51@scope_419 $125} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_200: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_81@scope_200 $160} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_201: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_202: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_421 $125} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_205: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_63@scope_1392 $85, ad_64@scope_1393 $55} matches; all 16 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_207: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_131@scope_1394 $70, ad_132@scope_1395 $35} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_208: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_28@scope_766 $145} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_209: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_210: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: conditional_note
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_211: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_51@scope_770 $125} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_212: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_123@scope_772 $77, ad_124@scope_773 $35} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_213: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_58@scope_774 $135} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_214: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_86@scope_778 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_215: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_82@scope_781 $160} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_216: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_195@scope_1169 $160} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_217: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_131@scope_1172 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_218: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_81@scope_429 $160} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_219: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_221: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_139@scope_1396 $75, ad_140@scope_1397 $40} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_222: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_50@scope_171 $125} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_224: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_97@scope_1398 $45, ad_98@scope_1399 $75} matches; all 14 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_225: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_71@scope_432 $75} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_226: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_76@scope_433 $155} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_227: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_124@scope_435 $77} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_228: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: requirement_not_gating
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_229: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_21@scope_1177 $135} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_231: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_232: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_233: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: usd_minimum_not_applied
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_234: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_114@scope_788 $145} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_235: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_236: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: creative_held
- flag: requirement_not_gating
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_237: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_238: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_97@scope_444 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_240: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_135@scope_1184 $125} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_241: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: requirement_not_gating
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_242: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_243: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_123@scope_447 $155} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_244: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_150@scope_146 $140} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_245: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_246: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: requirement_not_gating
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_247: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_249: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: requirement_not_gating
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_250: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_161@scope_175 $130} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_251: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_183@scope_235 $160} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_253: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_67@scope_453 $145} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_254: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_128@scope_454 $80} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_255: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_61@scope_798 $135} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_256: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_257: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_258: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_260: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_261: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_263: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_264: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_24@scope_1400 $80, ad_25@scope_1401 $60} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_265: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_266: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_54@scope_810 $65, ad_55@scope_811 $35} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_267: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_47@scope_1194 $120} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_268: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: parser_disagreement
- flag: creative_held
- flag: requirement_not_gating
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_270: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_102@scope_812 $135} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_272: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_11@scope_463 $125} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_273: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_50@scope_1199 $125} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_274: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_01@scope_1202 $120} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_275: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_76@scope_257 $130} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_276: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_277: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_139@scope_1207 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_281: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: conditional_note
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_282: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_283: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_41@scope_1210 $160} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_285: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_123@scope_1213 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_287: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_72@scope_1216 $150} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_288: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_28@scope_1220 $145} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_289: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_136@scope_822 $125} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_290: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_128@scope_825 $80} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_291: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_293: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_13@scope_291 $60, ad_12@scope_292 $60} matches; all 14 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_294: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_152@scope_150 $145} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_295: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_01@scope_828 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_296: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_297: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_127@scope_831 $160} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_298: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_34@scope_477 $75} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_299: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_135@scope_478 $125} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_300: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_107@scope_1223 $140} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_302: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_117@scope_229 $150} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_303: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_304: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_124@scope_1227 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_305: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: requirement_not_gating
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_306: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_63@scope_1232 $140} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_307: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_308: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_309: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_38@scope_484 $155} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_311: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_132@scope_486 $60} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_312: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_67@scope_838 $145} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_313: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_81@scope_1403 $95, ad_82@scope_1404 $65} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_314: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_139@scope_1235 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_315: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_316: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_25@scope_843 $140} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_317: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_151@scope_148 $145} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_318: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_154@scope_156 $155} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_319: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_37@scope_1405 $92, ad_38@scope_1406 $63} matches; all 15 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_320: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_117@scope_1407 $55, ad_118@scope_1408 $85} matches; all 16 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_322: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_102@scope_488 $135} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_323: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_01@scope_490 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_325: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_46@scope_1238 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_326: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_327: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_328: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_117@scope_1409 $90, ad_118@scope_1410 $60} matches; all 14 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_329: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_330: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_21@scope_848 $67, ad_23@scope_849 $35} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_331: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_85@scope_1243 $120} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_332: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_46@scope_1411 $70, ad_47@scope_1412 $35} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_333: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_72@scope_1413 $85, ad_71@scope_1414 $50} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_334: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: draft_check_failed
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_335: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_34@scope_853 $75} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_336: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_63@scope_1246 $140} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_337: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_149@scope_144 $140} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_339: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_50@scope_498 $125} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_340: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_113@scope_854 $145} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_342: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_101@scope_860 $135} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_343: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_346: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_347: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_155@scope_158 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_348: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_349: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_350: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_81@scope_1249 $160} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_351: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_38@scope_865 $155} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_352: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: usd_minimum_not_applied
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_353: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_354: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_54@scope_1252 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_355: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_187@scope_248 $130} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_358: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: ungrounded:minimums
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_359: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_117@scope_1255 $150} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_360: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_361: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_85@scope_513 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_362: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_37@scope_874 $155} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_364: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_123@scope_1258 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_365: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_127@scope_877 $160} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_366: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: conditional_note
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_367: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_12@scope_880 $65} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_370: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_42@scope_884 $80} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_371: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_75@scope_1261 $155} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_372: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_118@scope_886 $150} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_374: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: usd_minimum_not_applied
- flag: parser_disagreement
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_375: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_113@scope_1415 $82, ad_114@scope_1416 $48} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_376: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_377: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_13@scope_1266 $130} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_378: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_175@scope_215 $135} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_379: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_380: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_382: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_383: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_85@scope_1417 $70, ad_86@scope_1418 $50} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_384: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_92@scope_1271 $125} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_385: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_98@scope_891 $65} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_386: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_387: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_81@scope_892 $160} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_388: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_216@scope_1273 $120} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_389: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: ungrounded:minimums
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_390: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_391: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_392: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_24@scope_1421 $80, ad_25@scope_1422 $45} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_393: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_144@scope_129 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_394: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_395: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_86@scope_530 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_396: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_397: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_398: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_135@scope_900 $125} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_399: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_123@scope_233 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_400: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_46@scope_902 $120} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_401: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_46@scope_1423 $70, ad_47@scope_1424 $50} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_402: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_67@scope_1425 $52, ad_68@scope_1426 $83} matches; all 14 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_404: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: draft_check_failed
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_406: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: conditional_note
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_407: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_408: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_409: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_212@scope_1281 $120} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_411: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_171@scope_202 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_412: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: draft_check_failed
- flag: ask_possibly_missed
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_413: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_127@scope_1284 $160} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_414: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_415: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_166@scope_185 $145} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_416: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_417: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_418: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_72@scope_542 $150} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_419: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_421: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_24@scope_546 $140} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_422: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_423: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_64@scope_909 $70} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_424: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_157@scope_165 $120} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_425: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_97@scope_1287 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_426: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_21@scope_297 $58, ad_23@scope_298 $77} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_427: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_185@scope_244 $125} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_429: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_430: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_431: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_432: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: conditional_note
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_433: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_434: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_64@scope_918 $140} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_435: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_436: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_68@scope_920 $72} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_437: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_127@scope_237 $160} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_438: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_163@scope_179 $135} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_440: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_441: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_442: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_443: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_63@scope_923 $140} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_444: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_446: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: usd_minimum_not_applied
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_447: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_05@scope_930 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_448: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_97@scope_1292 $130} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_449: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_173@scope_206 $125} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_450: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_128@scope_933 $160} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_451: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- flag: draft_check_failed
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_452: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_72@scope_1297 $150} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_453: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_454: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_455: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_217@scope_1301 $120} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_456: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_195@scope_1303 $160} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_457: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_458: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_159@scope_169 $125} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_459: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_460: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_123@scope_935 $155} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_461: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_462: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_11@scope_939 $62} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_463: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_464: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_11@scope_943 $125} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_465: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_37@scope_1431 $57, ad_38@scope_1432 $88} matches; all 14 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_466: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_467: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_13@scope_945 $130} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_468: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_123@scope_947 $155} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_469: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_37@scope_1309 $155} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_470: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_471: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_153@scope_152 $150} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_472: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_473: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_38@scope_952 $77} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_474: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_182@scope_231 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_477: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_479: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_181@scope_227 $150} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_480: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_58@scope_955 $135} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_481: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_482: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_483: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_67@scope_1312 $145} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_484: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_63@scope_957 $140} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_485: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_46@scope_1315 $120} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_486: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_165@scope_183 $140} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_487: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_05@scope_576 $60} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_488: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_75@scope_961 $155} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_490: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: usd_minimum_not_applied
- flag: parser_disagreement
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_491: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_132@scope_964 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_492: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_124@scope_967 $77} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_494: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_1318 $125} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_495: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_131@scope_1433 $70, ad_132@scope_1434 $50} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_497: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_498: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_68@scope_583 $72} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_499: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_41@scope_970 $160} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_500: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_139@scope_1435 $75, ad_140@scope_1436 $55} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_501: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_164@scope_181 $140} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_502: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_01@scope_1321 $120} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_503: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_186@scope_246 $125} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_505: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_507: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_37@scope_586 $155} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_510: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_132@scope_590 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_512: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_11@scope_980 $62, ad_11@scope_981 $35} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_513: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_unverified
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_514: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_93@scope_983 $62} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_515: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_72@scope_1437 $85, ad_71@scope_1438 $65} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_516: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_11@scope_1325 $125} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_517: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_33@scope_1328 $150} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_518: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_519: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_24@scope_984 $140} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_520: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_521: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_75@scope_598 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_522: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_93@scope_600 $62} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_523: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_85@scope_1439 $70, ad_86@scope_1440 $35} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_525: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_526: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_528: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_174@scope_211 $130} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_529: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_531: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_177@scope_219 $140} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_532: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_533: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_41@scope_1442 $60, ad_42@scope_1443 $90} matches; all 14 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_534: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_131@scope_1331 $120} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_535: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_63@scope_605 $140} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_536: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_537: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_55@scope_996 $65, ad_55@scope_997 $35} matches; all 13 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_538: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_23@scope_999 $135} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_539: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_143@scope_127 $120} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_541: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_139@scope_250 $130} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_542: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_543: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_85@scope_1003 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_544: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_117@scope_1006 $150} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_545: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_98@scope_608 $65} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_546: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_547: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_124@scope_1011 $155} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_548: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_550: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_145@scope_131 $125} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_551: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_136@scope_613 $125} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_552: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_553: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_139@scope_615 $130} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_554: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_555: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_64@scope_619 $70} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_556: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_557: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_51@scope_1018 $62} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_559: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_561: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_67@scope_187 $145} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_562: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_54@scope_623 $130} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_565: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_567: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_37@scope_1025 $155} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_568: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_09@scope_627 $125} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_569: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_570: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_12@scope_1335 $130} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_571: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: conditional_note
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_572: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_573: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_113@scope_1340 $145} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_574: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_33@scope_1027 $150} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_575: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_576: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_61@scope_1032 $67} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_577: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_51@scope_630 $125} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_578: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_579: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_580: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_82@scope_634 $160} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_581: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_582: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_72@scope_1347 $150} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_584: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_585: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_586: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_75@scope_638 $139} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_587: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_58@scope_1351 $135} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_588: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_589: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_50@scope_1037 $125} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_590: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_131@scope_640 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_591: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_124@scope_1039 $77, ad_124@scope_1040 $35} matches; all 15 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_592: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: usd_minimum_not_applied
- flag: parser_disagreement
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_593: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_139@scope_1041 $130} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_595: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_596: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_597: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_11@scope_642 $62} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_598: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: usd_minimum_not_applied
- flag: parser_disagreement
- flag: ungrounded:restrict_to_regions
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_599: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_600: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_63@scope_1445 $50, ad_64@scope_1446 $80} matches; all 15 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_601: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_13@scope_1361 $130} matches; all 11 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_602: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_131@scope_1047 $120} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_603: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_67@scope_1050 $145} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_604: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_605: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_606: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_50@scope_1364 $125} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_607: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_37@scope_1367 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_608: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_29@scope_1056 $145} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_609: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_610: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_611: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_135@scope_1058 $125} matches; all 12 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_612: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_613: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_180@scope_225 $145} matches; all 9 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_614: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: creative_held
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_617: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_92@scope_1066 $125} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_618: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_41@scope_1447 $95, ad_42@scope_1448 $65} matches; all 15 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_619: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_82@scope_647 $80} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_620: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_621: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_622: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_97@scope_1070 $130} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_624: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_117@scope_1074 $150} matches; all 7 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_625: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: requirement_not_gating
- flag: ungrounded:minimums
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_626: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_627: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: parser_disagreement
- flag: creative_held
- flag: requirement_not_gating
- flag: unrecognised_limit_term
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_628: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_81@scope_1449 $60, ad_82@scope_1450 $90} matches; all 16 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_629: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_76@scope_1078 $77} matches; all 10 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_631: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_97@scope_1451 $80, ad_98@scope_1452 $50} matches; all 14 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_632: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_168@scope_194 $155} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_634: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: uncapped_scope
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_635: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_638: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- flag: parser_disagreement
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_639: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_640: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_189@scope_1458 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_641: PASS
Evidence pass · Reasoning pass · Decision pass
- re-derived plan {ad_190@scope_1460 $120} matches; all 8 cited records are valid
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_642: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

### case_643: PASS_WITH_ISSUES
Evidence pass · Reasoning pass · Decision pass
- flag: unhandled_constraints
- steps: S2_parse, S2_second_parser, S2b_limits, S4_creative_gate, S4_draft, S5_policy, S7_row_checks (see the case trace)

## Judge notes (advisory, from a model; separate from the verdicts above)

- case_106 (gemini-3.6-flash): claims supported True, asks answered True
- case_107 (gemini-3.6-flash): claims supported True, asks answered True
- case_109 (gemini-3.6-flash): claims supported False, asks answered True; The creative recommendation and comparison cite specific ad copy details that are not present in any cited evidence record.
- case_111 (gemini-3.6-flash): claims supported True, asks answered True
- case_113 (gemini-3.6-flash): claims supported True, asks answered True
- case_116 (gemini-3.6-flash): claims supported True, asks answered True
- case_118 (gemini-3.6-flash): claims supported True, asks answered True
- case_119 (gemini-3.6-flash): claims supported True, asks answered True
- case_121 (gemini-3.6-flash): claims supported True, asks answered True
- case_122 (gemini-3.6-flash): claims supported True, asks answered True
- case_124 (gemini-3.6-flash): claims supported True, asks answered True
- case_127 (gemini-3.6-flash): claims supported True, asks answered False; The answer does not compare what the two delivered cuts actually show or cite a specific timestamp, image detail, or line of copy.
- case_134 (gemini-3.6-flash): claims supported True, asks answered True
- case_138 (gemini-3.6-flash): claims supported True, asks answered False; The request asks to price the London video experiment from the signed production note and state whether both arms can settle by December 13, which is not addressed in the answer.
- case_145 (gemini-3.6-flash): claims supported True, asks answered False; The request asks to compare the signed per-order contribution, the expected retained mix, and the incentive, but no comparisons were provided in comparisons_json.
- case_147 (gemini-3.6-flash): claims supported True, asks answered True
- case_150 (gemini-3.6-flash): claims supported True, asks answered True
- case_152 (gemini-3.6-flash): claims supported True, asks answered True
- case_153 (gemini-3.6-flash): claims supported True, asks answered True
- case_157 (gemini-3.6-flash): claims supported True, asks answered True
- case_158 (gemini-3.6-flash): claims supported True, asks answered True
- case_162 (gemini-3.6-flash): claims supported True, asks answered True
- case_164 (gemini-3.6-flash): claims supported True, asks answered True
- case_166 (gemini-3.6-flash): claims supported True, asks answered True
- case_168 (gemini-3.6-flash): claims supported True, asks answered True
- case_171 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_172 (gemini-3.6-flash): claims supported True, asks answered True
- case_177 (gemini-3.6-flash): claims supported True, asks answered True
- case_179 (gemini-3.6-flash): claims supported True, asks answered True
- case_182 (gemini-3.6-flash): claims supported True, asks answered True
- case_188 (gemini-3.6-flash): claims supported True, asks answered True
- case_189 (gemini-3.6-flash): claims supported True, asks answered True
- case_197 (gemini-3.6-flash): claims supported True, asks answered True
- case_201 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_205 (gemini-3.6-flash): claims supported True, asks answered True
- case_207 (gemini-3.6-flash): claims supported False, asks answered False; The recommended creative comparison does not address the draft creative question about whether the draft-to-publish step should appear before the high-level benefit.
- case_209 (gemini-3.6-flash): claims supported True, asks answered True
- case_210 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_212 (gemini-3.6-flash): claims supported True, asks answered True
- case_218 (gemini-3.6-flash): claims supported True, asks answered True
- case_219 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_228 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_231 (gemini-3.6-flash): claims supported True, asks answered True
- case_232 (gemini-3.6-flash): claims supported True, asks answered True
- case_233 (gemini-3.6-flash): claims supported True, asks answered True
- case_235 (gemini-3.6-flash): claims supported True, asks answered True
- case_236 (gemini-3.6-flash): claims supported False, asks answered True; The creative recommendation claims video segment retention performance for 00:00–00:03 based on delivery_2097, but the cited evidence contains no segment retention data or timestamp metrics.
- case_237 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_241 (gemini-3.5-flash-lite): claims supported False, asks answered True; The rationale and creative recommendations propose launching ad_211 despite ad_210 having a better cost per outcome (6.07 USD vs 8.21 USD), but the evidence and metrics show ad_210 failed the creative requirement for the general engineering audience.
- case_242 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_245 (gemini-3.6-flash): claims supported False, asks answered True; The rationale claims ad_33 has a projected qualifying outcome count of 20, which is not stated in the metric rows or evidence references.
- case_246 (gemini-3.5-flash-lite): claims supported False, asks answered False; The answer allocates $125 to ad_206 while the comparative findings show ad_207 has a lower cost per outcome ($11.27 vs $15.26), yet the request asks to book the winning promo based on performance and ad_207 met the secondary limit.; The creative recommendation deploys ad_206 live despite its higher cost per outcome compared to ad_207.
- case_247 (gemini-3.6-flash): claims supported True, asks answered True
- case_249 (gemini-3.6-flash): claims supported True, asks answered True
- case_256 (gemini-3.6-flash): claims supported True, asks answered True
- case_257 (gemini-3.6-flash): claims supported True, asks answered True
- case_258 (gemini-3.6-flash): claims supported True, asks answered True
- case_260 (gemini-3.6-flash): claims supported True, asks answered True
- case_261 (gemini-3.6-flash): claims supported True, asks answered True
- case_263 (gemini-3.6-flash): claims supported True, asks answered True
- case_265 (gemini-3.6-flash): claims supported True, asks answered True
- case_268 (gemini-3.6-flash): claims supported True, asks answered False; The answer fails to reconcile the served cut with the live brief and does not cite a specific timestamp, image detail, or line of copy as requested.
- case_276 (gemini-3.6-flash): claims supported True, asks answered True
- case_281 (gemini-3.6-flash): claims supported True, asks answered False; The creative recommendations array is empty despite the request requiring a follow-up creative test recommendation for ad_135 when its settled count is zero.
- case_282 (gemini-3.6-flash): claims supported True, asks answered True
- case_291 (gemini-3.6-flash): claims supported True, asks answered True
- case_296 (gemini-3.6-flash): claims supported True, asks answered True
- case_302 (gemini-3.6-flash): claims supported False, asks answered True; The creative recommendation identifies the changed element as headline, which contradicts the comparison finding and rationale stating the edit was to body copy.
- case_303 (gemini-3.6-flash): claims supported True, asks answered False; The answer fails to state whether we can use the existing gallery or only the in-hand shot for the Mumbai slot.
- case_305 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_307 (gemini-3.6-flash): claims supported True, asks answered True
- case_308 (gemini-3.6-flash): claims supported True, asks answered False; The request asks to compare the whole bookings, but comparisons_json is empty.
- case_315 (gemini-3.6-flash): claims supported True, asks answered True
- case_318 (gemini-3.6-flash): claims supported True, asks answered True
- case_326 (gemini-3.6-flash): claims supported False, asks answered False; The spend and primary cost_per_outcome metrics for ad_58 in decision_metrics_json are unsupported by any cited delivery evidence.; The specific question asking whether the instruction should point to the preview and both publishing statuses was not addressed.
- case_327 (gemini-3.6-flash): claims supported True, asks answered True
- case_329 (gemini-3.6-flash): claims supported True, asks answered False; The request asks why parlour directions taps and the final result disagree, but the answer does not address this question.
- case_334 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_343 (gemini-3.6-flash): claims supported True, asks answered True
- case_346 (gemini-3.6-flash): claims supported True, asks answered True
- case_348 (gemini-3.6-flash): claims supported True, asks answered True
- case_349 (gemini-3.6-flash): claims supported True, asks answered True
- case_352 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_353 (gemini-3.6-flash): claims supported True, asks answered True
- case_358 (gemini-3.6-flash): claims supported True, asks answered True
- case_359 (gemini-3.6-flash): claims supported True, asks answered True
- case_360 (gemini-3.6-flash): claims supported True, asks answered True
- case_366 (gemini-3.6-flash): claims supported True, asks answered True
- case_367 (gemini-3.6-flash): claims supported True, asks answered True
- case_37 (gemini-3.6-flash): claims supported True, asks answered True
- case_370 (gemini-3.6-flash): claims supported False, asks answered True; The rationale incorrectly states that ad_42 delivered 120 qualifying outcomes with 80.00 USD spent, whereas the decision metrics show $679.84 in spend delivered those 120 outcomes.
- case_374 (gemini-3.6-flash): claims supported True, asks answered True
- case_376 (gemini-3.5-flash-lite): claims supported False, asks answered False; The evidence refs state that ad_204 uses CTA label Learn More and ad_205 uses Sign Up, but the creative recommendations state ad_205 used Sign Up and proposes changing it to Learn More, contradicting its own cited evidence.; The request asks to decide what can go live today and cite the specific timestamp, image detail, or line of copy, but the answer decides nothing can go live and cites no timestamp, image detail, or line of copy.
- case_379 (gemini-3.5-flash-lite): claims supported False, asks answered False; Claims neither ad can go live today and leaves budget unallocated, but ad_207 has a lower cost per outcome and meets all secondary limits within the budget cap.; Fails to decide what can go live today based on the provided metrics and evidence.
- case_38 (gemini-3.6-flash): claims supported True, asks answered True
- case_380 (gemini-3.6-flash): claims supported True, asks answered True
- case_382 (gemini-3.6-flash): claims supported True, asks answered True
- case_386 (gemini-3.6-flash): claims supported True, asks answered True
- case_389 (gemini-3.6-flash): claims supported True, asks answered True
- case_390 (gemini-3.6-flash): claims supported True, asks answered True
- case_391 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_394 (gemini-3.6-flash): claims supported True, asks answered False; The answer fails to cite a specific timestamp, image detail, or line of copy for the creative chosen to go live today.
- case_396 (gemini-3.6-flash): claims supported True, asks answered True
- case_397 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_400 (gemini-3.6-flash): claims supported True, asks answered True
- case_404 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_406 (gemini-3.6-flash): claims supported False, asks answered True; The rationale contains contradictory claims regarding whether a follow-up creative test for ad_113 is proposed.
- case_407 (gemini-3.6-flash): claims supported True, asks answered True
- case_408 (gemini-3.6-flash): claims supported True, asks answered True
- case_412 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_414 (gemini-3.6-flash): claims supported True, asks answered True
- case_416 (gemini-3.6-flash): claims supported True, asks answered True
- case_417 (gemini-3.6-flash): claims supported True, asks answered True
- case_419 (gemini-3.6-flash): claims supported True, asks answered True
- case_422 (gemini-3.6-flash): claims supported True, asks answered True
- case_425 (gemini-3.6-flash): claims supported True, asks answered True
- case_427 (gemini-3.6-flash): claims supported False, asks answered True; The creative recommendation misidentifies the modified element as headline instead of body copy.
- case_429 (gemini-3.6-flash): claims supported False, asks answered False; The rationale incorrectly describes ad_107 and ad_108 as being 'over' the limit when they fell below the 94% minimum threshold.; The rationale claims that bringing ad_107 to 94% would change the allocation decision, ignoring the second safety check requirement.; The answer fails to address or evaluate the required live-mode misroutes safety check.
- case_430 (gemini-3.6-flash): claims supported True, asks answered True
- case_431 (gemini-3.6-flash): claims supported True, asks answered True
- case_432 (gemini-3.6-flash): claims supported True, asks answered True
- case_433 (gemini-3.6-flash): claims supported True, asks answered True
- case_435 (gemini-3.6-flash): claims supported True, asks answered False; The answer fails to cite a specific timestamp, image detail, or line of copy from the playback windows or handoff to support the decision on what can go live today.
- case_436 (gemini-3.6-flash): claims supported True, asks answered True
- case_438 (gemini-3.6-flash): claims supported True, asks answered True
- case_44 (gemini-3.6-flash): claims supported True, asks answered True
- case_440 (gemini-3.6-flash): claims supported True, asks answered True
- case_441 (gemini-3.6-flash): claims supported True, asks answered True
- case_442 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_444 (gemini-3.6-flash): claims supported True, asks answered True
- case_446 (gemini-3.6-flash): claims supported True, asks answered True
- case_451 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_453 (gemini-3.6-flash): claims supported True, asks answered True
- case_454 (gemini-3.6-flash): claims supported True, asks answered False; The decision on what can go live today fails to cite the required timestamp, image detail, or line of copy.
- case_457 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_459 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_461 (gemini-3.6-flash): claims supported True, asks answered True
- case_463 (gemini-3.6-flash): claims supported True, asks answered True
- case_466 (gemini-3.6-flash): claims supported True, asks answered True
- case_470 (gemini-3.6-flash): claims supported True, asks answered True
- case_472 (gemini-3.6-flash): claims supported True, asks answered True
- case_477 (gemini-3.6-flash): claims supported True, asks answered True
- case_481 (gemini-3.6-flash): claims supported True, asks answered True
- case_482 (gemini-3.6-flash): claims supported True, asks answered True
- case_490 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_491 (gemini-3.6-flash): claims supported True, asks answered False; The request asks to explain which breakdown matters, but the answer does not provide this explanation.
- case_497 (gemini-3.6-flash): claims supported True, asks answered True
- case_50 (gemini-3.6-flash): claims supported True, asks answered False; The request asks to price the test using the signed New York placement quote and decide whether both arms can report by January 31, but the answer does not address this.
- case_505 (gemini-3.6-flash): claims supported True, asks answered True
- case_513 (gemini-3.6-flash): claims supported False, asks answered True; The creative recommendation to preserve tiramisu-teas-1-1714832280077078-01.jpg is not supported by the cited evidence requirements.
- case_518 (gemini-3.6-flash): claims supported True, asks answered True
- case_52 (gemini-3.6-flash): claims supported False, asks answered False; The comparison finding references assignment audit details, countertop QR lists, and repeat shopper keys that do not appear in the metric rows or evidence references.; The answer does not state what can be credited to the new opening line after reconciliation, nor does it specify the top 76% height render constraint required by the storefront artwork clearance.
- case_520 (gemini-3.6-flash): claims supported True, asks answered True
- case_525 (gemini-3.6-flash): claims supported True, asks answered True
- case_526 (gemini-3.6-flash): claims supported True, asks answered True
- case_529 (gemini-3.6-flash): claims supported True, asks answered True
- case_532 (gemini-3.6-flash): claims supported True, asks answered True
- case_534 (gemini-3.6-flash): claims supported True, asks answered True
- case_536 (gemini-3.6-flash): claims supported False, asks answered False; The request to compare video viewers received with current account clearance is not addressed.; The creative recommendation proposes changing ad_205's call-to-action label to 'Sign Up', which contradicts the comparison finding that ad_205 already used 'Sign Up'.
- case_538 (gemini-3.6-flash): claims supported False, asks answered False; The request asks to explain which breakdown matters, which is not addressed in the rationale or text.; The rationale claims a facebook feed placement which is not supported by any cited evidence.
- case_54 (gemini-3.6-flash): claims supported True, asks answered True
- case_542 (gemini-3.6-flash): claims supported True, asks answered True
- case_546 (gemini-3.6-flash): claims supported True, asks answered True
- case_548 (gemini-3.6-flash): claims supported True, asks answered True
- case_55 (gemini-3.6-flash): claims supported True, asks answered True
- case_552 (gemini-3.6-flash): claims supported True, asks answered True
- case_554 (gemini-3.6-flash): claims supported True, asks answered False; The answer does not address why starter projects created and the final result disagree as requested by the client.
- case_556 (gemini-3.6-flash): claims supported True, asks answered True
- case_559 (gemini-3.6-flash): claims supported True, asks answered True
- case_565 (gemini-3.6-flash): claims supported True, asks answered False; The answer fails to explain how to revise the comparison or what to wait for if the edit is not ready, as requested.
- case_569 (gemini-3.6-flash): claims supported True, asks answered True
- case_571 (gemini-3.6-flash): claims supported True, asks answered True
- case_572 (gemini-3.6-flash): claims supported True, asks answered True
- case_575 (gemini-3.6-flash): claims supported True, asks answered True
- case_578 (gemini-3.6-flash): claims supported True, asks answered True
- case_579 (gemini-3.6-flash): claims supported True, asks answered True
- case_58 (gemini-3.6-flash): claims supported True, asks answered True
- case_581 (gemini-3.6-flash): claims supported False, asks answered True; The timestamps and creative details in the creative recommendations are not supported by any cited evidence.
- case_582 (gemini-3.6-flash): claims supported True, asks answered True
- case_584 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_585 (gemini-3.6-flash): claims supported True, asks answered True
- case_588 (gemini-3.6-flash): claims supported True, asks answered True
- case_59 (gemini-3.6-flash): claims supported True, asks answered True
- case_591 (gemini-3.6-flash): claims supported True, asks answered True
- case_592 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_596 (gemini-3.5-flash-lite): claims supported False, asks answered True; Comparison finding states treatment arm_02 (ad_156) achieved a cost per outcome of $3.47 while decision metrics show ad_156 cost per outcome is $8.74 and ad_41 is $7.28.; Creative recommendation reason claims cost per retained eligible fold8 switcher order was reduced from $7.28 to $3.47, which contradicts the decision metric table values for ad_41 and ad_156.
- case_598 (gemini-3.6-flash): claims supported True, asks answered True
- case_599 (gemini-3.6-flash): claims supported False, asks answered False; The creative recommendation cites text that is not supported by any provided evidence.; The request asks what should remain visible and whether instructions should point to the preview and both publishing statuses, which is not answered.
- case_604 (gemini-3.6-flash): claims supported True, asks answered True
- case_605 (gemini-3.6-flash): claims supported True, asks answered True
- case_609 (gemini-3.6-flash): claims supported True, asks answered True
- case_61 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_610 (gemini-3.6-flash): claims supported True, asks answered True
- case_612 (gemini-3.6-flash): claims supported True, asks answered True
- case_614 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_618 (gemini-3.6-flash): claims supported True, asks answered True
- case_620 (gemini-3.6-flash): claims supported True, asks answered True
- case_621 (gemini-3.6-flash): claims supported False, asks answered True; The rationale incorrectly claims ad_86 fell short of the 11-outcome threshold despite reporting 13 qualifying outcomes.
- case_625 (gemini-3.6-flash): claims supported True, asks answered False; The request asks to compare the copy and artwork of both units to the signed conditions, but comparisons_json is empty and no comparison of both units' copy and artwork is provided.
- case_626 (gemini-3.6-flash): claims supported True, asks answered True
- case_627 (gemini-3.6-flash): claims supported True, asks answered True
- case_63 (gemini-3.6-flash): claims supported True, asks answered True
- case_634 (gemini-3.6-flash): claims supported True, asks answered True
- case_635 (gemini-3.6-flash): claims supported True, asks answered True
- case_638 (gemini-3.6-flash): claims supported False, asks answered True; The rationale incorrectly states that a compliant version of ad_71 would change the booking decision, despite ad_188 having the lower cost per outcome (4.28 USD vs 7.23 USD for ad_71).
- case_639 (gemini-3.6-flash): claims supported True, asks answered True
- case_64 (gemini-3.6-flash): claims supported True, asks answered False; The request asks whether the draft-to-publish step should appear before the high-level benefit, but this is not addressed in the response.
- case_642 (gemini-3.6-flash): claims supported True, asks answered True
- case_643 (gemini-3.5-flash-lite): claims supported False, asks answered False; The rationale incorrectly applies cohort math and worst-case limits to ad_107 instead of the Spanish variant / ad_191.; The answer fails to report the specific best- and worst-case rates requested for the Spanish delivery cohort.
- case_70 (gemini-3.6-flash): claims supported True, asks answered True
- case_73 (gemini-3.6-flash): claims supported True, asks answered True
- case_74 (gemini-3.6-flash): claims supported True, asks answered True
- case_75 (gemini-3.5-flash-lite): claims supported True, asks answered True
- case_76 (gemini-3.6-flash): claims supported True, asks answered True
- case_78 (gemini-3.6-flash): claims supported True, asks answered True
- case_82 (gemini-3.6-flash): claims supported True, asks answered True
- case_83 (gemini-3.6-flash): claims supported True, asks answered True
- case_86 (gemini-3.6-flash): claims supported True, asks answered True
- case_88 (gemini-3.6-flash): claims supported True, asks answered True
- case_91 (gemini-3.6-flash): claims supported True, asks answered True
- case_93 (gemini-3.6-flash): claims supported False, asks answered True; The creative recommendation claims the active inventory requirement requires a white phone image, which contradicts the cited ad limit evidence requiring a dark device hero.
