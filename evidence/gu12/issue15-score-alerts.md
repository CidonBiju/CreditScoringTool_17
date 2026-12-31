# Score Alerts · US-M3-05

[Current scoring results, 31 December 2026](scoring-regression.md) · 207/207 scoring tests and 1,037/1,037 repository tests passed. Earlier runs below are historical snapshots.

[Issue #15](https://github.com/CidonBiju/CreditScoringTool_17/issues/15) · Sprint 2 · gu12

An applicant wants to know when a score falls by **more than 20 points in
one month**, so they can check for errors or unfamiliar activity. The
[scoring function](../../scoring/credit_scoring.py) returns a message for
the application to display. It neither sends a notification nor edits data.

## Behaviour and acceptance examples

Use the newest two recorded scores in `CreditApplicant.score_history`. The
caller can check a newly recorded score even if the monthly update arrived
late. The function does not search older pairs for a past warning. Calling it
again on unchanged data returns the same result.

- Both months must be consecutive, including December to January. A gap
  cannot establish when a drop occurred. With a gap or fewer than two valid
  observations, return an empty string.
- Check every inspected row, including a single row. A malformed record is
  an error. Require a list of dictionaries, exact YYYY-MM dates with positive
  years, no future months and integer scores from 300 to 850. Reject equal
  or reversed months. Only the first two records are inspected.
- Compute previous minus latest. Return an empty string for a rise, no
  change or a decrease of up to 20. Include the month labels, scores,
  decrease and a suggested check when the decrease exceeds 20.

For a January 2026 score of 630, the December 2025 scores 649 and 650 both
returned `""`. The observed result for December 651 matched the expected
message exactly.

> Your credit score dropped by 21 points from 651 (2025-12) to 630 (2026-01). Check your credit report for errors or unfamiliar activity.

### Integration with the chart and profile

The integration fixture uses a fictional applicant. Four on-time payments
and one 30-day late record give 90 for payment consistency. Commitments of
1200 + 570 + 30 against income 3000 produce 60% DTI. With a limit of 1000,
balances of 455, 450 and 600 produce utilisation of 45.5%, 45% and 60%.
The [Conservative profile](../../scoring/credit_scoring.py) therefore gives
the following values after rounding.

| Input | Calculation | Expected | Observed |
|---|---|---:|---:|
| December A | 575 + 88 − 19.25 + 6.1875 | 650 | 650 |
| December B | 575 + 88 − 19.25 + 6.875 | 651 | 651 |
| January | 575 + 88 − 19.25 − 13.75 | 630 | 630 |

The #13 chart printed December before January and preserved the newest-first
input for #15. Only case B produced the warning. A separate November 720 to
January 630 example showed a December gap in the chart and no alert.

**Application check pending.** On main at `a82b906`, saving a temporary
fictional applicant succeeded but the serialised JSON omitted `score_history`.
The record reader raised `NotImplementedError`, and `main.py` reported the
[menu placeholder](https://github.com/CidonBiju/CreditScoringTool_17/issues/28).
Once connected, save and reopen each example, select the correct applicant,
verify the displayed text for case B and verify silence for case A and the
gap. Check that a different applicant cannot see that warning. Record the
actual output and revision. The lab run and team video require separate evidence.

## Results by technique

On base `a82b906`, test commit `74adfbb` exercised the stub with 12 test
methods. Counting subtests there were 50 errors, all `NotImplementedError`.
All 12 passed after implementation. Python 3.12.5 and `unittest` ran each
module separately under coverage.py 7.10.7 with branch measurement. Counts
below apply to `check_score_drop_alert` only.

| Technique and test source | Methods passed | Statements | Branches | Combined |
|---|---:|---:|---:|---:|
| [Equivalence partitioning](../../gu12/test/blackbox/equivalence_partitioning/test_score_alerts.py) | 7/7 | 33/33 | 22/22 | 100% |
| [Boundary value analysis](../../gu12/test/blackbox/boundary_value_analysis/test_score_alerts.py) | 5/5 | 33/33 | 22/22 | 100% |
| [Random-based](../../gu12/test/blackbox/random_based/test_score_alerts.py) | 3/3 | 33/33 | 22/22 | 100% |
| [Control flow](../../gu12/test/whitebox/control_flow/test_score_alerts.py) | 3/3 | 33/33 | 22/22 | 100% |
| [Symbolic execution](../../gu12/test/whitebox/symbolic_execution/test_score_alerts.py) | 3/3 | 33/33 | 22/22 | 100% |
| [Concolic](../../gu12/test/whitebox/concolic/test_score_alerts.py) | 3/3 | 33/33 | 22/22 | 100% |
| [Integration](../../gu12/test/integration/test_score_alerts.py) | 3/3 | 26/33 | 15/22 | 74.55% |

Each of the six individual techniques reached 100% statement and branch
coverage. Integration covered 41 of 55 opportunities and omitted the seven
validation errors. The complete story suite passed 27/27, gu12 passed
102/102 and project discovery passed 653/653 on Python 3.12.5 and 3.13.2.
The original main suite had 626 tests. These counts exclude individual subtests.

### Test cases and outcomes

| Technique and case | Expected | Observed |
|---|---|---|
| EP · alert content | 670 to 630 reports 40, labels both months, preserves input | Full text and original list matched |
| EP · small drop, unchanged, rise | Empty string for each | Three empty strings |
| EP · missing history | No warning for zero rows, one row or a gap | All three silent |
| EP · recovery | A prior drop followed by a rise produces no warning | Silent |
| EP · structure | Invalid containers, entries and missing fields rejected | Eight ValueErrors |
| EP · field types | Five invalid months and six invalid scores rejected | Eleven ValueErrors |
| EP · ordering | Equal or reversed months rejected | Both rejected |
| BVA · 19, 20, 21 | Only 21 triggers across New Year | Exact message for 21 only |
| BVA · score range | Drops of 550, 548 and two of 21 allowed, invalid endpoints and types rejected | Four amounts matched, four errors |
| BVA · length | Zero and one silent, third record irrelevant | Matched |
| BVA · spacing | Two-month gap silent, duplicate rejected | Matched |
| BVA · date limits | Reject invalid year, month, future, newline, type and structures | Eight ValueErrors |
| Random · dates and scores | Compare against a calendar generated by subtracting days and the condition new < old − 20 | 250/250 matched, seed 1501 |
| Random · short histories | No alert | 40/40 silent, seed 1502 |
| Random · corrupt data | Reject generated invalid rows | 100/100 rejected, seed 1503 |
| Control · loop | Zero or one iteration silent, two rows alert, third row unread | All matched |
| Control · guards | Invalid structure and fields fail at the intended guard | Nine reasons matched |
| Control · exit order | Reversed dates rejected, gap and 20 silent, 21 alerts | All four matched |
| Symbolic · invalid witnesses | Reach P1–P6 and P8 | All seven error reasons matched |
| Symbolic · silent witnesses | P7, P9, P10 return empty strings | All three matched |
| Symbolic · smallest alert | P11 returns exact 21-point text | Matched |
| Concolic · C1 | Flip drop, gap and ordering predicates | Alert, silence, silence, error |
| Concolic · C2 | Negate second-row field checks | Six error reasons matched after seed |
| Concolic · C3 | Reduce length and negate structural checks | Two silent and two invalid after seed |
| Integration · profile | #13 and #15 agree on 650 vs 651 with latest 630 | Only 651 triggered |
| Integration · gap | Chart reports missing December and no alert | Matched |
| Integration · new applicant | No scores and no alert | Matched |

## Symbolic execution

Fix today at 15 January 2026 for the witnesses. Let C = 12 × 2026 + 1 − 1
= 24312. Map an input month to I = 12 × year + month − 1. A valid row is a
dictionary with an exact YYYY-MM label, month 01–12, year ≥ 1, I ≤ C and
an integer score in [300, 850]. The loop can inspect zero, one or two rows.

Let N be the number inspected, L and P the latest and previous month indices,
and A and B their scores. Define G = L − P and D = B − A. For an error row,
conjoin each preceding guard's passing condition with the first failing
predicate. If the second iteration fails, the first record must be valid.
For P7–P11 the list and all inspected rows have passed validation.

| Path | Constraint | Concrete input, newest first | Observed line and outcome |
|---|---|---|---|
| P1 | Input is not a list | None | 173, list error |
| P2 | First visited row is not a dictionary | [42] | 180, entry error |
| P3 | Month type or pattern fails | 2026-13, 630 | 184, format error |
| P4 | Valid pattern, year = 0 | 0000-01, 630 | 187, year error |
| P5 | Positive year, I > C | 2026-02, 630 | 190, future error |
| P6 | Valid month, score not integer or outside range | January 630, December 851 | 192, score error |
| P7 | N < 2 | January 630 only | 196, silent |
| P8 | N = 2 and G ≤ 0 | January 630 twice | 200, order error |
| P9 | N = 2 and G > 1 | January 630, November 651 | 202, silent |
| P10 | N = 2 and G = 1 and D ≤ 20 | January 630, December 650 | 207, silent |
| P11 | N = 2 and G = 1 and D > 20 | January 630, December 651 | 208, alert |

**Solving P11.** January 2026 maps to 24312 and December 2025 to 24311,
so G = 1. With A = 630, solve B − 630 > 20 for integer B. The possible
previous scores are 651 through 850. B = 651 gives the smallest alert.
B = 650 meets P10 instead. With A ≥ 830 the alert path is infeasible
because even B = 850 gives D ≤ 20. With N below two, neither the interval
nor the score comparison can execute. The table groups paths with the same
exit. Branch coverage alone does not establish every condition combination.

## Concolic execution

Each run begins with concrete January 630 and December 651. Record the
executed conditions, retain the prefix up to a chosen decision, negate that
decision and solve for a new input. The tests replay the manually derived
inputs. A separate `sys.settrace` run recorded the selected statement
events below for all 16 calls. Line 193 records one valid row. Line numbers
refer to this version of [credit_scoring.py](../../scoring/credit_scoring.py).

| Calls | Constraint change and solution | Observed trace |
|---|---|---|
| C1.1 | G = 1, D = 21 | 193 → 193 → 208 |
| C1.2 | Keep G = 1 and require D ≤ 20. Choose B = 650 | 193 → 193 → 207 |
| C1.3 | Restore B = 651. Keep G positive and require G > 1. Use November | 193 → 193 → 202 |
| C1.4 | Require G ≤ 0. Choose January again | 193 → 193 → 200 |
| C2.1 | Restart with the valid pair | 193 → 193 → 208 |
| C2.2–3 | Keep the second month valid, violate the upper bound with 851 or integer type with True | 193 → 192 twice |
| C2.4 | Require I > C in the second row. Choose February 2026 | 193 → 190 |
| C2.5 | Keep the pattern, negate the year guard with 0000-12 | 193 → 187 |
| C2.6–7 | Violate the pattern with 2025-13 or month type with None | 193 → 184 twice |
| C3.1 | Restart with the valid pair | 193 → 193 → 208 |
| C3.2–3 | Require N < 2 by removing the second row and then both | 193 → 196, then 196 |
| C3.4–5 | Supply [None] then None to reverse the entry and list checks | 180, then 173 |

## Reproduction

Radon 6.0.1 measured cyclomatic complexity **14**. There are ten `if`
statements, one bounded loop and two short-circuit `or` operators, plus the
initial path. Coverage.py counts two branch destinations for each of the
eleven decisions. Time and extra storage are constant with respect to
history length because at most two rows are read.

Use the PyCharm terminal at the project root. Run each module separately
to inspect the named methods, then repeat discovery.

```sh
python -m unittest -v gu12.test.blackbox.equivalence_partitioning.test_score_alerts
python -m unittest -v gu12.test.blackbox.boundary_value_analysis.test_score_alerts
python -m unittest -v gu12.test.blackbox.random_based.test_score_alerts
python -m unittest -v gu12.test.whitebox.control_flow.test_score_alerts
python -m unittest -v gu12.test.whitebox.symbolic_execution.test_score_alerts
python -m unittest -v gu12.test.whitebox.concolic.test_score_alerts
python -m unittest -v gu12.test.integration.test_score_alerts
python -m unittest discover -s gu12 -t . -p "test_score_alerts.py" -v
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -v
```

For optional measurement use a separate virtual environment. Replace the
module name in the coverage command with each module above and regenerate
the JSON each time. Select the function entry because the file contains
other user stories.

```sh
python -m pip install coverage==7.10.7 radon==6.0.1
python -m radon cc -s scoring/credit_scoring.py
python -m coverage run --branch -m unittest gu12.test.whitebox.concolic.test_score_alerts
python -m coverage json -o alerts-coverage.json scoring/credit_scoring.py
python -c "import json; print(json.load(open('alerts-coverage.json'))['files']['scoring/credit_scoring.py']['functions']['check_score_drop_alert']['summary'])"
```

### Additional check over the full integer score domain

For each latest score from 300 to 829, there are 850 − (latest + 21) + 1
possible previous scores that should trigger. Summing 530 down to 1 gives
140,715 alerts. The other 162,886 pairs should be silent. Both counts
matched across the year boundary. A two-month gap suppressed all 303,601
pairs. This separate experiment is outside the 27 test methods. Reproduce
in the PyCharm Python console with assertions enabled.

```python
from itertools import product
from scoring.credit_scoring import check_score_drop_alert

alerts = 0
for old, new in product(range(300, 851), repeat=2):
    pair = [{"month": "2026-01", "score": new}, {"month": "2025-12", "score": old}]
    text = check_score_drop_alert(pair)
    assert bool(text) == (old >= new + 21), (old, new)
    if text:
        assert f"{old - new} points from {old} (2025-12) to {new} (2026-01)" in text
        alerts += 1
    pair[1]["month"] = "2025-11"
    assert check_score_drop_alert(pair) == ""
print(alerts, 551**2 - alerts, 551**2)
```
