# Peer Comparison · US-M3-06

[Current scoring results, 31 December 2026](scoring-regression.md) · 207/207 scoring tests and 1,037/1,037 repository tests passed. Earlier runs below are historical snapshots.

[Issue #16](https://github.com/CidonBiju/CreditScoringTool_17/issues/16) · Sprint 2 · gu12 · [Implementation](../../scoring/credit_scoring.py)

An applicant can compare a score with the latest recorded scores in their age group.
For example, 630 in a group scoring 630 and 650 is **10 points below** the mean of 640.
The result is descriptive. No scores or decisions change.

## Comparison rules

The issue leaves the group boundaries and membership open. These are the conventions
used in this branch, subject to team review.

- Ages are whole years from 18 to 120, following Module 1. Use 18–24, 25–34,
  35–44, 45–54, 55–64 and 65+. A cut-off belongs to the higher band.
- Compare with the supplied population, including the subject if present.
  The signature has no target ID. The caller controls membership and should
  supply comparable scores from the same weighting profile. A one-person mean
  is defined and may just be the subject's own score.
- Read only the first score in each matching newest-first history, as specified
  by the shared model. The caller is responsible for ordering. Empty histories
  and other brackets contribute neither points nor an observation. Reject malformed
  inspected values and repeated scored IDs after trimming and uppercasing.
- Use integer scores 300–850. Round the decimal mean once to two decimal places,
  ties to even. Subtract that mean from the target. Return only the bracket,
  mean and signed difference. Raise `ValueError` if there is no data to compare.

## Results

On base `ed3b353`, test commit `99f4f04` exercised the original stub. All 123
errors across 11 methods and their subtests were `NotImplementedError`. The same
11 methods passed after implementation. Counts below are methods, excluding subtests.
Each run measured only `compare_with_age_bracket` with Python 3.12.5,
`unittest` and coverage.py 7.10.7 in branch mode.

| Technique and source | Passed | Statements | Branches | Combined |
|---|---:|---:|---:|---:|
| [Equivalence partitioning](../../gu12/test/blackbox/equivalence_partitioning/test_peer_comparison.py) | 6/6 | 39/39 | 28/28 | 100% |
| [Boundary values](../../gu12/test/blackbox/boundary_value_analysis/test_peer_comparison.py) | 5/5 | 39/39 | 28/28 | 100% |
| [Random-based](../../gu12/test/blackbox/random_based/test_peer_comparison.py) | 2/2 | 39/39 | 28/28 | 100% |
| [Control flow](../../gu12/test/whitebox/control_flow/test_peer_comparison.py) | 3/3 | 39/39 | 28/28 | 100% |
| [Symbolic execution](../../gu12/test/whitebox/symbolic_execution/test_peer_comparison.py) | 3/3 | 39/39 | 28/28 | 100% |
| [Concolic](../../gu12/test/whitebox/concolic/test_peer_comparison.py) | 2/2 | 39/39 | 28/28 | 100% |
| [Integration](../../gu12/test/integration/test_peer_comparison.py) | 2/2 | 29/39 | 18/28 | 70.15% |

The six technique runs averaged 100%. Integration exercises the normal flow and
empty group, leaving ten validation exits to the other tests. Across all seven
runs the unweighted mean was 95.74%. These figures concern this function alone.
The full story passed 23/23, gu12 passed 207/207 and project discovery passed 1,037/1,037.

Before the regression fix on 31 December, equivalence partitioning reached
38/39 statements and 27/28 branch outcomes (97.01%). Construction converts
a supplied iterable into a list. Assigning a malformed history after
construction exercised the previously missed container check. It raised
the expected ValueError, taking the rerun to 39/39 and 28/28.

### Expected and observed results by test

| Test focus | Expected | Observed |
|---|---|---|
| EP · above, level, below | Mean 630, input unchanged | +55, 0, −30 and unchanged records |
| EP · fractional mean | Reversing records preserves 600.67 | Both differences −0.67 |
| EP · no observations | No scores error | Raised in all three groups |
| EP · invalid request | Reject Boolean, decimal age and tuple | All raised ValueError |
| EP · malformed member | Reject invalid rows even after a valid one | All rejected |
| EP · identity | Reject missing and duplicate IDs | All rejected |
| BVA · band endpoints | Include both ends, exclude neighbours | All six means 575 |
| BVA · invalid edges | Reject 17, 121, 299, 851 | Both request and member checks passed |
| BVA · group size | Zero fails, one and two have defined differences | Error, 550, 549.5 |
| BVA · ties | Round 600.125 down and 600.375 up | 600.12 and 600.38 |
| BVA · first missing field | Empty list skips, malformed field fails | Zero difference and expected errors |
| Random · seed 1601 | Match rational arithmetic or no-data error | 250 populations matched |
| Random · seed 1602 | Reject seven invalid variants per trial | 560 rejections in 80 trials |
| Control · request | Stop before loop | Three distinct guard errors |
| Control · skips | Zero entries fail, two eligible average 625 | No-data errors and +5 |
| Control · late errors | Reject corrupt member after valid member | Seven exits confirmed |
| Symbolic · P1–P3 | Reject first invalid request field | All three messages matched |
| Symbolic · P4–P10 | Reject first invalid member field or duplicate | All seven messages matched |
| Symbolic · P11–P13 | Empty, single and mixed outcomes | Error, +20, −10 |
| Concolic · request | Seed −20, flip four predicates | −20 and four errors |
| Concolic · member | Change membership and validity | −20, +10, −20, no data and six errors |
| Integration · profile | Mean 640, chart 630, alert drop 21 | All matched, difference −10 |
| Integration · new applicant | No alert or comparison data | Empty message and no-scores error |

## Manual symbolic execution

Let S and A be the target score and age. V(x) means an integer in [300,850],
Y(x) an integer in [18,120], excluding Booleans. B(x) counts the cut-offs
25, 35, 45, 55 and 65 that are ≤ x. Let M be the map of accepted IDs to
scores, initially empty. The request prefix R requires V(S), Y(A) and a list.

Each row assumes the preceding guards on its path succeeded. On each iteration
first require a CreditApplicant with Y(member.age). If B(member.age) differs
from B(A), continue unchanged. Otherwise require a list H. An empty H also
continues unchanged. For a non-empty H require a dictionary H[0] with valid
score X and a nonblank string ID K. Normalise K, require K outside M, and
set M[K] = X. A skipped member never changes the divisor.

| Path | Condition at exit or failed guard | Concrete witness and result |
|---|---|---|
| P1 | ¬V(S) | 851 → score error |
| P2 | V(S) and ¬Y(A) | 300, 121 → age error |
| P3 | V(S), Y(A), non-list | 300, 35, {} → list error |
| P4 | R, wrong member type | None → applicant error |
| P5 | Member with invalid age | 17 → member age error |
| P6 | Same band, H not a list | Age 35, {} → history error |
| P7 | H nonempty, first item not a dict | [0] → entry error |
| P8 | ¬V(X) | Age 44, 299 → latest score error |
| P9 | V(X), invalid K | 300, empty ID → missing ID |
| P10 | Normalised K already in M | Repeat A after A scored 600 → duplicate |
| P11 | End, size(M) = 0 | Ages 45 and 44 with second history empty, A=35 → no scores |
| P12 | End, size(M) = 1 | S=600, X=580 → +20 |
| P13 | End, size(M) = 2 | S=600, scores 580 and 640 → −10 |

For P13 solve 600 − (x + y)/2 = −10, so x + y = 1220. Choose x = 580,
y = 640. The mixed test inserts an empty and an out-of-band history between
them. The sum stays 1220 and the divisor stays two. These are representative
loop paths. Branch coverage does not enumerate every list length or combination.
Counting each of 13 if statements and the loop once gives complexity 1 + 14 = 15
before counting short-circuit Boolean operators separately.

## Manual concolic replay

1. Run S=630, A=34, one member aged 34 scoring 650. R holds, the member
   contributes and 630 − 650 = −20. Restart with S=299, then separately
   A=17, a tuple, and a non-applicant. Each change reaches its predicted guard.
2. Append a second member aged 35 scoring 590. The trace skips that member.
   Negate B(age) ≠ B(34) and solve 25 ≤ age ≤ 34 with 34. Run again.
   The mean becomes (650 + 590)/2 = 620 and the difference becomes +10.
3. Negate the second non-empty history check by supplying []. The difference
   returns to −20. Remove the first member to force size(M)=0 and the no-data exit.
4. Restart from the two-member trace before each mutation. Set the second age
   to 121, H to {}, H[0] to False, X to 851, K to None, or K to " a " with
   A already stored as an ID. Each replay preserves the earlier constraints
   and checks the specific error. The symbolic and concolic suites replay
   manually derived inputs with unittest.

## Reproduce in PyCharm

Follow the [README](../../README.md) from the extracted project root. Run each
command independently. For coverage, use Run with Coverage for each module or,
in an environment with coverage.py 7.10.7, repeat the last two commands for
each module. Read the function entry under `files` → `scoring/credit_scoring.py`
→ `functions` → `compare_with_age_bracket` in the JSON before the next run.

```sh
python -m unittest -v gu12.test.blackbox.equivalence_partitioning.test_peer_comparison
python -m unittest -v gu12.test.blackbox.boundary_value_analysis.test_peer_comparison
python -m unittest -v gu12.test.blackbox.random_based.test_peer_comparison
python -m unittest -v gu12.test.whitebox.control_flow.test_peer_comparison
python -m unittest -v gu12.test.whitebox.symbolic_execution.test_peer_comparison
python -m unittest -v gu12.test.whitebox.concolic.test_peer_comparison
python -m unittest -v gu12.test.integration.test_peer_comparison
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -v
python -m coverage run --branch -m unittest gu12.test.whitebox.concolic.test_peer_comparison
python -m coverage json -o peer-coverage.json scoring/credit_scoring.py
```

## Application acceptance still pending

On the #16 branch based on `ed3b353`, the in-memory test validated three
fictional applicants aged 25, 34 and 35. With the same Conservative profile,
90 payment consistency, 60% DTI and utilisation of 60%, 45.5% and 45%, the
scores were 630, 650 and 651. The first two counted, the third did not.
The 25-year-old's older score of 651 still triggered the January alert.

In a separate temporary-file check all three saves succeeded, but serialisation
omitted score_history. [Loading](https://github.com/CidonBiju/CreditScoringTool_17/issues/26)
raised NotImplementedError and [the menu](https://github.com/CidonBiju/CreditScoringTool_17/issues/28)
printed its placeholder. Once persistence preserves histories and the menu
is connected, save and reopen the examples, select the 25-year-old, verify
25-34, 640.0 and −10.0, then check the no-data message for an empty group.
Confirm that no other applicant's identifying data appears. Record the actual
output and revision. The lab demonstration and student-drawn symbolic tree
remain separate coursework tasks.
