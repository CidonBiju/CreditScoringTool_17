# Historical Score Tracking · US-M3-03

[Current scoring results, 31 December 2026](scoring-regression.md) · 207/207 scoring tests and 1,037/1,037 repository tests passed. Earlier runs below are historical snapshots.

[Issue #13](https://github.com/CidonBiju/CreditScoringTool_17/issues/13) · Sprint 2 · gu12

A loan officer needs to see how one applicant's credit score has changed over
the past year. The [formatter](../../scoring/credit_scoring.py) returns a text
bar chart. It neither writes scores nor changes the applicant's list.

## Acceptance checks

The issue specifies 12 months. The following choices make the display and
validation rules testable.

- End at the local calendar month, even if the latest score is older. A shorter
  window of 1–12 months is optional. Read the entire newest-first input and
  print the selected months from oldest to newest.
- Use one integer score from 300 to 850 per recorded month. Reject invalid
  rows, future dates, duplicates and reversed input with `ValueError`.
  The month format is exactly `YYYY-MM` with a positive year.
- Print the exact score. Each full 10 points above 300 adds one `#`.
  Bar lengths range from 0 to 55. A score of 300 still has a numeric label.
- Preserve gaps as `No score`. Return `No scores in this period.` when the
  window has no observations. A missing month must never appear as a zero.

**Observed on 24 December 2026.** A four-month call gave the following output.

```text
Credit score history (each # = 10 points above 300)
2026-09 | 700 | ########################################
2026-10 | No score
2026-11 | 651 | ###################################
2026-12 | 630 | #################################
```

**Integration.** The automated example fixes the clock at January 2026 and
uses a fictional `CreditApplicant`. Four on-time payments and one 30-day late
payment give 90 for consistency. The monthly commitments are 1200 + 570 + 30
against income of 3000, giving DTI 60%. With a 1000 limit, balances of 450
and 600 give utilisation of 45% and 60%. Applying #14's Conservative profile
gives round(575 + 88 − 19.25 + 6.875) = 651 and
round(575 + 88 − 19.25 − 13.75) = 630. The chart showed December 651 then
January 630, with ten earlier gaps. The original list still held 630 first.

**Pending application check.** The test supplies the calculated scores in
memory. The current serialiser omits `score_history`, and running `main.py`
reports the [menu placeholder](https://github.com/CidonBiju/CreditScoringTool_17/issues/28).
Once storage and the loan-officer route support history, save and reopen an
applicant with two known scores, a gap and an older thirteenth month. Select
that applicant, compare the chart with the stored values and check a second
applicant has a different history. Record the displayed output and revision.
The lab-machine run and video also need separate evidence.

## Test results

On the stub at `b66eb33` the 13 initial methods in commit `972de7b` produced
58 errors counting subtests. Every error was the expected `NotImplementedError`.
All 13 passed once implemented. The final run used Python 3.12.5 and
`unittest`. Each module below ran separately under coverage.py 7.10.7 with
branch measurement enabled. Counts refer only to `format_score_history`.

| Test module under gu12/test | Methods passed | Statements | Branches | Combined |
|---|---:|---:|---:|---:|
| [Equivalence partitioning](../../gu12/test/blackbox/equivalence_partitioning/test_score_history.py) | 8/8 | 41/41 | 26/26 | 100% |
| [Boundary value analysis](../../gu12/test/blackbox/boundary_value_analysis/test_score_history.py) | 5/5 | 41/41 | 26/26 | 100% |
| [Random-based](../../gu12/test/blackbox/random_based/test_score_history.py) | 2/2 | 41/41 | 26/26 | 100% |
| [Control flow](../../gu12/test/whitebox/control_flow/test_score_history.py) | 3/3 | 41/41 | 26/26 | 100% |
| [Symbolic execution](../../gu12/test/whitebox/symbolic_execution/test_score_history.py) | 2/2 | 41/41 | 26/26 | 100% |
| [Concolic](../../gu12/test/whitebox/concolic/test_score_history.py) | 4/4 | 41/41 | 26/26 | 100% |
| [Integration](../../gu12/test/integration/test_score_history.py) | 2/2 | 33/41 | 17/26 | 74.63% |

The mean for the six testing techniques is 100%. Including integration the
unweighted mean is 96.38%. Across all 26 methods together the function reached
41/41 statements and 26/26 branches. Integration exercises valid histories and
omits the eight error exits. The individual suite passed 75/75. Clean project
discovery passed 616/616 on Python 3.12.5 and 3.13.2. These are method counts.
Subtests and random examples are included within them.

### Expected and observed outcomes

Each row identifies a method by its distinguishing name. The tests assert
the expected result, including the exception type for rejected inputs.

| Technique and case | Expected | Observed |
|---|---|---|
| EP · complete period | January 651 before February 630, unchanged input | Exact chart and input matched |
| EP · gap | December 320, January gap, February 300 | Two marks, gap, empty bar with 300 |
| EP · empty or expired | No scores message | Both matched |
| EP · containers and missing fields | Reject all six | Six ValueErrors |
| EP · non-integer scores | Reject Boolean, float, string and None | Four ValueErrors |
| EP · invalid months | Reject invalid types, formats, year zero and future | Six ValueErrors |
| EP · duplicate or unordered | Reject both | Two ValueErrors |
| EP · invalid windows | Reject non-integers and widths outside 1–12 | Five ValueErrors |
| BVA · default window | Include February 2025, exclude January 2025 | 12 rows and ten gaps |
| BVA · window limits | Accept 1, 2, 11, 12 and reject 0, 13, False, 1.0 | All eight matched |
| BVA · just inside and outside | December absent at width 1 and visible at 2 | Matched, January gap preserved |
| BVA · endpoints and steps | 300, 301, 309, 310, 311, 849, 850 give widths 0, 0, 0, 1, 1, 54, 55 | All widths matched, five invalid values rejected |
| BVA · calendar and shapes | Reject invalid month edges, types and duplicates | Nine ValueErrors |
| Random · sparse and dense | Match independently generated calendar rows and bar widths | 150/150 matched, seed 1301 |
| Random · mutations | Reject corrupted inputs | 100/100 rejected, seed 1302 |
| Control · iterations | Empty, single and multiple iterations with gaps and expired rows | All three matched |
| Control · entry guards | Stop at first violated outer or ordering guard | Six reasons matched |
| Control · field guards | Reject a malformed second record even outside the display window | Seven reasons matched |
| Symbolic · invalid inputs | P1–P8 reach the predicted guards | All eight matched |
| Symbolic · membership | P9–P11 distinguish empty, full and sparse displays | All four examples matched |
| Concolic · C1 | Narrow the window, then fill the gap | Sparse, empty, full |
| Concolic · C2 | Move a predecessor to the same month, then the future | Ordering and future errors |
| Concolic · C3 | Reverse score, year and format constraints | Six reasons matched |
| Concolic · C4 | Remove the entry, then violate outer guards | Empty message and five expected errors |
| Integration · two scores | 12 rows ending in 651 then 630 | Matched with newest-first source preserved |
| Integration · new applicant | No scores message | Matched |

The random calendar oracle walks to the preceding month by subtracting a day
from its first day. It counts score thresholds from 310 through the given
score. This checks the production month arithmetic and integer division using
different operations.

## Symbolic path conditions

The analysis treats the window, list, record fields and current date as
symbolic inputs. The witnesses below fix today at 15 January 2026. Let W be
the width, C the current month index, F = C − W + 1, I the input month index,
P the preceding index and S the score. The month index is 12 × year + month − 1.
Initially P = C + 1. For W = 2, C = 24312 and F = 24311.

For each rejecting path, conjoin the passing predicates for all preceding
guards with the listed failing predicate. Each previous record must already
have passed those guards. A valid row updates P to I even if I < F, so a
duplicate in older data cannot pass unnoticed. Only I ≥ F adds a score to the
window. Each output iteration checks membership in the retained months.

| Path | Condition at the decision | Witness | Observed exit or rows |
|---|---|---|---|
| P1 | W is not an integer or W outside [1,12] | W = 13, empty list | Width error, line 68 |
| P2 | Valid W and input is not a list | W = 1, None | List error, 70 |
| P3 | Next item is not a dictionary | [42] | Entry error, 80 |
| P4 | Month is not a string or fails the year-month pattern | 2026-00 | Format error, 84 |
| P5 | Pattern matches and year = 0 | 0000-01 | Year error, 87 |
| P6 | I > C | 2026-02, I = 24313 | Future error, 90 |
| P7 | I ≤ C and I ≥ P | January 320 twice, I = P = 24312 | Order error, 92 |
| P8 | I < P and S is not an integer or is out of range | January 851 | Score error, 94 |
| P9 | Loop ends with no retained scores | Empty list or November 740 alone at W = 2 | No scores, 100 |
| P10 | At least one retained score and all displayed months present | January 320, December 310, November 740 | December 310 and January 320, 109 → 112 |
| P11 | Retained scores with a missing month | January 320 and November 740 | December gap then January 320, 111 → 109 → 112 |

For P11 the first row satisfies 24311 ≤ 24312 < 24313 and is retained. The
second satisfies 24310 < 24312 but 24310 < F, so it is omitted. At output
index 24311 the dictionary has no entry. At 24312 it contains 320, producing
(320 − 300) div 10 = 2 marks. A future date cannot reach the ordering guard
because the future guard exits first. The ordering error is infeasible on the
first valid month since I ≤ C < C + 1. The second row makes it reachable.

These paths group equivalent exits and representative loop counts. Full
branch coverage does not exhaust every history length or predicate combination.

## Concolic testing

Start with a concrete December 2025 score of 310 and W = 2. Record the path,
keep the constraints up to one decision and negate that decision. Solve by
hand for a new input and replay it in `unittest`. Each group restarts from
a valid seed. The following line numbers came from a separate Python
`sys.settrace` replay of the 20 calls in the four concolic methods. Only
selected statement events in the formatter are listed.

| Run | Negated constraint and solution | Observed statements |
|---|---|---|
| C1.1 | Seed I = 24311 = F, January missing | 95, 97, 109, 111, 112 |
| C1.2 | Require I < F. With I = C − 1, W < 2 gives W = 1 | 95, 100 |
| C1.3 | Restore W = 2 and require January present. Prepend January 320 | 95, 97 twice, then 109 twice, 112 |
| C2.1 | Seed January 320 then December 310, second I < P | Both rows displayed |
| C2.2 | Require I ≥ P and I ≤ C. With P = C, only I = C works | 95, 97, 92 |
| C2.3 | Require I > C. Set I = C + 1 | 95, 97, 90 |
| C3 | From the valid seed violate the score range or type, then year or format independently | 299, 851, True → 94. Year 0000 → 87. Month 13 and None → 84 |
| C4 | Remove the item, corrupt the item, replace the list, then vary W | Empty → 100. [None] → 80. None → 70. 0, 13 and True → 68 |

### Complexity and reproducibility

Radon 6.0.1 reported cyclomatic complexity **17**. Count one starting path,
11 `if` statements, two loops and the three short-circuit `or` operators.
Coverage.py measures the two exits of each of the 13 decisions. The two
tools count different things. The formatter scans N records and prints W
rows in O(N + W) time, retaining at most W scores.

From the project root run the following in PyCharm. Each module can also be
run on its own using the green test icon in its file.

```sh
python -m unittest -v gu12.test.blackbox.equivalence_partitioning.test_score_history
python -m unittest -v gu12.test.blackbox.boundary_value_analysis.test_score_history
python -m unittest -v gu12.test.blackbox.random_based.test_score_history
python -m unittest -v gu12.test.whitebox.control_flow.test_score_history
python -m unittest -v gu12.test.whitebox.symbolic_execution.test_score_history
python -m unittest -v gu12.test.whitebox.concolic.test_score_history
python -m unittest -v gu12.test.integration.test_score_history
python -m unittest discover -s gu12 -t . -p "test_score_history.py" -v
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -v
```

Optional measurement in a separate virtual environment uses the commands
below. For each technique substitute its module from the list above. Each
run starts a new coverage measurement. Read the function section of the JSON
because the same source file contains other stories.

```sh
python -m pip install coverage==7.10.7 radon==6.0.1
python -m radon cc -s scoring/credit_scoring.py
python -m coverage run --branch -m unittest gu12.test.whitebox.concolic.test_score_history
python -m coverage json -o history-coverage.json scoring/credit_scoring.py
python -c "import json; print(json.load(open('history-coverage.json'))['files']['scoring/credit_scoring.py']['functions']['format_score_history']['summary'])"
```
