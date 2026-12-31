# Issue #19 · Simplified Summary

[Current scoring results, 31 December 2026](scoring-regression.md) · 207/207 scoring tests and 1,037/1,037 repository tests passed. Earlier runs below are historical snapshots.

**US-M3-09 · gu12 · Sprint 1 · 16 December 2026**

An applicant needs to know which factors helped or hurt their score. The summary gives the final score first, then explains positive and negative contributions in the order supplied by [#11](https://github.com/CidonBiju/CreditScoringTool_17/issues/11). It uses the score from [#14](https://github.com/CidonBiju/CreditScoringTool_17/issues/14) directly. Rebuilding it from the top three factors could lose smaller contributions. It makes no lending recommendation.

## Acceptance examples

The integration test calls `apply_weighting_profile`, `rank_score_factors`, then `generate_score_summary` with payment consistency 90, DTI 60 and utilisation 60. The two expected strings matched the actual output exactly.

**Conservative**

> Your credit score is 630. Your payment history raised your score by 88 points. Your debt relative to your income lowered your score by 19.25 points. The share of your credit limit you used lowered your score by 13.75 points.

**High Risk**

> Your credit score is 685. Your payment history raised your score by 132 points. Your debt relative to your income lowered your score by 13.75 points. The share of your credit limit you used lowered your score by 8.25 points.

The score scale is 300–850 inclusive. The summary trusts the ranking order. It reports absolute magnitudes with direction in words, uses decimal ties-to-even rounding at two places, suppresses .00 and describes a non-zero change smaller than 0.01 as “less than 0.01 points”. With two empty lists it reports that no factors raised or lowered the score.

**Application check pending.** At the tested revision, `python main.py` reports the [menu placeholder](https://github.com/CidonBiju/CreditScoringTool_17/issues/28). When the applicant route is connected, select the same example and compare the displayed explanation with each string above. These tests verify the returned text only.

## Symbolic execution

Let s be the score, F the ranked factors, g the current group and (k, x) a factor and its signed points. Let n count the explanations appended after the score sentence. Start with n = 0. Visit the positive list and then the negative list. Each contains at most three entries. For each valid entry, follow P1, P2 or P3, append the explanation and increment n. An error ends the call immediately, even after a valid prefix. Once both groups are exhausted, return the score and explanations, using P0 if n = 0.

For error Ei, conjoin all preceding applicable successful guards with the condition below. Unless specified, use s = 575, both lists empty and put the witness in the positive list. A valid name is a non-blank string. A valid number has exact type int or finite float, excluding bool. For a valid entry, x > 0 in the positive list or x < 0 in the negative list.

| ID | New constraint | Concrete witness | Expected and observed |
|---|---|---|---|
| E1 | s is not an integer in [300, 850] | 299 | ValueError on score |
| E2 | F is not a dictionary | [] | ValueError on container |
| E3 | Missing group, non-list or more than three entries | Only top_positive present | ValueError on top_negative |
| E4 | Entry is not a length-two tuple | ("x",) | ValueError on pair |
| E5 | Invalid k | (" ", 2) | ValueError on name |
| E6 | Invalid numeric x | ("x", positive infinity) | ValueError on points |
| E7 | Zero or sign disagrees with g | ("x", −2) | ValueError on sign |
| P0 | Both groups exhausted and n = 0 | Two empty lists | Score and no-impact sentence |
| P1 | Valid entry and 0 < abs(x) < 0.01 | 0.009 | less than 0.01 points |
| P2 | Valid entry, abs(x) ≥ 0.01 and decimal magnitude rounded to two places = 1 | 0.999 | 1 point |
| P3 | Valid entry, abs(x) ≥ 0.01 and rounded value ≠ 1 | 1.25 | 1.25 points |

For example, with s = 576, credit mix +2 and DTI −1, the first entry satisfies P3 and the second satisfies P2. The final state has n = 2. The test checks the received score and both explanations in order. The all-empty path P0 has no entry constraints.

## Concolic testing

The path constraints were derived manually and the concrete examples executed by unittest. Start with s = 600, the positive group empty, and the negative group containing ("dti", −2.0). Keep the name, group and score fixed. Each run below changes the predicate being explored while retaining its preceding conditions.

| Step | Constraint solved | Chosen x | Actual outcome |
|---|---|---:|---|
| Seed | x < 0, abs(x) ≥ 0.01, rounded magnitude ≠ 1 | −2 | P3, lowered by 2 points |
| Reverse unit choice | x < 0, abs(x) ≥ 0.01, rounded magnitude = 1 | −1 | P2, lowered by 1 point |
| Reverse display threshold | x < 0 and abs(x) < 0.01 | −0.005 | P1, lowered by less than 0.01 points |
| Reverse non-zero guard | x = 0, finite numeric input retained | 0 | E7, sign error |

Two further tests restart from valid seeds. The positive pair ("x", 3.0) becomes ("x", infinity), (" ", 3.0) or ("x",) to reach E6, E5 and E4 independently. With s = 300 and empty groups, replacing the positive list with None reaches E3. Replacing F with None reaches E2. Restoring F and solving s < 300 with 299 reaches E1.

## Results and coverage

The two initial tests at `eeb56b3` reached the existing stub and each raised NotImplementedError. Both passed after implementation in `ae5083c`. Python 3.12.5 unittest discovery passed 22/22 methods for #19, 207/207 for gu12 and 1,037/1,037 across the project. The results count test methods. Parameterised examples run as subtests.

Coverage.py 7.10.7 measured the function body separately for each package with branch coverage enabled. For example, equivalence partitioning covered (31 + 21) / (32 + 22) = 96.30%. Radon 6.0.1 measured cyclomatic complexity 20. The short-circuit checks, nested loops and display decisions increase the number of independent paths.

| Technique | Passed | Lines | Branch outcomes | Combined |
|---|---:|---:|---:|---:|
| Equivalence partitioning | 4/4 | 31/32 | 21/22 | 96.30% |
| Boundary value analysis | 4/4 | 28/32 | 18/22 | 85.19% |
| Random-based | 2/2 | 31/32 | 21/22 | 96.30% |
| Control flow | 3/3 | 32/32 | 22/22 | 100% |
| Symbolic execution | 3/3 | 32/32 | 22/22 | 100% |
| Concolic | 3/3 | 32/32 | 22/22 | 100% |
| Integration, measured separately | 3/3 | 23/32 | 13/22 | 66.67% |
| All #19 tests together | 22/22 | 32/32 | 22/22 | 100% |

The unweighted mean of the six techniques is 96.30%. Including integration as a seventh suite gives 92.06%. Integration focuses on valid data from the two upstream functions. Random tests use in-range scores. Boundary cases omit invalid container, pair, label and number types. The equivalence suite misses the tiny-change wording. Full branch coverage still leaves combinations of loop iterations and individual Boolean predicates unexplored.

### Expected and actual results by test

The names below omit the common `test_` prefix. Each row records the assertion checked by one method.

| Method | Expected | Observed |
|---|---|---|
| mixed_factors_explain_the_score_in_rank_order | Exact Conservative text above | Matched |
| empty_groups_do_not_invent_reasons | 575 and no-impact sentence | Matched |
| one_sided_rankings | Single gain or loss of 1 point | Both matched |
| invalid_score_and_ranking_classes | ValueError for invalid scores, groups and entries | All rejected |
| score_endpoints_and_neighbours | Accept 300, 301, 849, 850 and reject 299, 851 | All six matched |
| factor_count_either_side_of_three | Accept 2 and 3, reject 4 in each group | Both groups matched |
| smallest_displayed_amount_and_singular_unit | Reject −0.0, distinguish 0.001, 0.01, 0.02, 0.99, 1, 1.01 | All matched |
| decimal_ties_round_once_to_even_in_both_directions | ±2.695 → 2.70, ±0.385 → 0.38, ±1.005 → 1, ±1.015 → 1.02 | Both directions and neighbours matched |
| seeded_rankings_match_independent_phrases | Seed 1901, 100 full strings with no input mutation | 100 matched and unchanged |
| seeded_invalid_rankings | Seed 1902, 60 invalid rankings | 60 rejected |
| guard_exits_and_second_group_failure | Score, container or group error | Correct error in each case |
| reject_bad_entry_after_a_valid_prefix | E4–E7 after valid entries | Correct errors, no partial result |
| empty_and_repeated_iterations | P0 then three explanations, including an unlabelled factor | Matched |
| error_witnesses | E1–E7 in path table | Seven expected errors |
| non_error_witnesses | P0–P3 in path table | Four exact strings matched |
| composed_path | P3 then P2, final score 576 | Matched |
| reverse_amount_and_sign | P3 → P2 → P1 → E7 | All four matched |
| reverse_entry_guards | Valid seed then E6, E5 and E4 | All matched |
| reverse_list_and_score_constraints | P0 then E3, E2 and E1 | All matched |
| both_profiles_from_metrics_to_applicant_text | 630 and 685 with the exact explanations above | Both matched |
| only_the_ranked_factors_explain_the_supplied_score | Score 585, only b, c and d, in order | Matched |
| round_contribution_for_display_only | DTI 51.4%, score 647, contribution −2.695 | Explanation says 2.70 points lower, exact contribution retained |

### Additional fault checks

In temporary copies, the unchanged implementation passed all 20 methods. Twelve separate single changes each caused at least one test failure or unexpected exception. These changed the lower and upper score bounds independently, rejected the third entry, reversed ranking order, swapped the loss verb, allowed negative-group zero, removed absolute value, included 0.01 in the tiny case, rounded to one decimal, made 2 singular, moved the empty check to one explanation, or added 1 to the displayed score. All 12 selected faults were detected. This small sample does not establish an exhaustive mutation score.

## Run from the PyCharm project root

Python 3.10 or later is sufficient for the application and tests. Run each command separately. The first six correspond to the coverage table.

```sh
python -m unittest -v gu12.test.blackbox.equivalence_partitioning.test_simplified_summary
python -m unittest -v gu12.test.blackbox.boundary_value_analysis.test_simplified_summary
python -m unittest -v gu12.test.blackbox.random_based.test_simplified_summary
python -m unittest -v gu12.test.whitebox.control_flow.test_simplified_summary
python -m unittest -v gu12.test.whitebox.symbolic_execution.test_simplified_summary
python -m unittest -v gu12.test.whitebox.concolic.test_simplified_summary
python -m unittest -v gu12.test.integration.test_simplified_summary
python -m unittest discover -s gu12 -t . -p "test_simplified_summary.py" -v
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -v
```

For optional measurements in a virtual environment, run the following. Replace the module after `unittest` with each module above to measure it independently. To measure all #19 tests, use the discovery arguments from the eighth command. Each run starts a fresh coverage data file.

```sh
python -m pip install coverage==7.10.7 radon==6.0.1
python -m radon cc scoring/credit_scoring.py -s
python -m coverage run --branch -m unittest gu12.test.whitebox.concolic.test_simplified_summary
python -m coverage json -o summary-coverage.json scoring/credit_scoring.py
python -c "import json; print(json.load(open('summary-coverage.json'))['files']['scoring/credit_scoring.py']['functions']['generate_score_summary']['summary'])"
```
