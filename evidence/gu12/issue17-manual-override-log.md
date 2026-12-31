# Manual Override Log · US-M3-07

[Current scoring results, 31 December 2026](scoring-regression.md) · 207/207 scoring tests and 1,037/1,037 repository tests passed. Earlier runs below are historical snapshots.

[Issue #17](https://github.com/CidonBiju/CreditScoringTool_17/issues/17) · Sprint 3 · gu12

## What the loan officer sees

A raw score of 817 normally falls in the Prime band for the example below.
With an active severity-4 public record the officer needs to know why the
score used for review is lower. The returned message is

> Score capped at 599 due to a severe public record (severity 4).

The coursework rule places the cap one point below the existing 600 risk
boundary. A missed or defaulted payment in the metrics window also triggers
the cap. Both causes together produce two messages in payment-first order
and one reduction. A score of 599 or less cannot be reduced by this rule.

[Module 2](../../metrics/financial_metrics.py) supplies the severe-event count
and maximum severity. Levels 3 and 4 include an IVA or bankruptcy still
within the six-year window. A public record labelled DEFAULT has severity
2. A payment code DEFAULT independently contributes a severe payment event.
A missing section is an error. Treating missing data as zero could silently
clear a flag.

[The function](../../scoring/credit_scoring.py) returns explanations. Its
caller retains the original score, the effective score and the reasons.

```python
from scoring.credit_scoring import SEVERE_SCORE_CAP, flag_score_caps

reasons = flag_score_caps(metrics, raw_score)
effective_score = SEVERE_SCORE_CAP if reasons else raw_score
```

The function never writes applicant data. Passing the reduced score back
to it would lose the original explanation. The decision module determines
the outcome separately. A High Risk classification triggers review and
does not establish that the applicant has been rejected.

## Test record · 30 December 2026

Base `93b7299` includes the merged #16 test fix. On commit `8623f5f` all
55 errors across seven initial test methods and their subtests came from
the original stub raising `NotImplementedError`. After implementation all
seven passed. The first boundary run missed the absent negative-record
section. The minimum-section test now removes each required section in turn.
The final totals are 20/20 for #17, 146/146 for gu12 and 971/971 for the project.

Python 3.12.5 and unittest ran each suite separately. Coverage.py 7.10.7
measured only `flag_score_caps` in branch mode. Counts are test methods,
excluding subtests. Combined coverage divides covered statements plus taken
branches by 42. Radon 6.0.1 measured cyclomatic complexity 13.

| Technique and source | Passed | Statements | Branches | Combined |
|---|---:|---:|---:|---:|
| [Equivalence partitioning](../../gu12/test/blackbox/equivalence_partitioning/test_score_caps.py) | 4/4 | 24/24 | 18/18 | 100% |
| [Boundary values](../../gu12/test/blackbox/boundary_value_analysis/test_score_caps.py) | 4/4 | 24/24 | 18/18 | 100% |
| [Random-based](../../gu12/test/blackbox/random_based/test_score_caps.py) | 2/2 | 24/24 | 18/18 | 100% |
| [Control flow](../../gu12/test/whitebox/control_flow/test_score_caps.py) | 2/2 | 24/24 | 18/18 | 100% |
| [Symbolic execution](../../gu12/test/whitebox/symbolic_execution/test_score_caps.py) | 2/2 | 24/24 | 18/18 | 100% |
| [Concolic](../../gu12/test/whitebox/concolic/test_score_caps.py) | 2/2 | 24/24 | 18/18 | 100% |
| [Integration](../../gu12/test/integration/test_score_caps.py) | 4/4 | 20/24 | 14/18 | 80.95% |

The six technique runs averaged 100%. Including integration gives 97.28%.
Integration omits invalid scores, non-dictionary profiles and bad numeric
counts or severities. The unit suites exercise those exits. Branch coverage
does not establish every possible input combination or prove the chosen rule.

## Expected and observed outcomes

P denotes the payment message. R3 and R4 denote the public-record message
with the indicated level. The [test data](../../gu12/test/score_cap_cases.py)
specify the exact strings independently of the production constant.

| Test focus | Expected | Observed |
|---|---|---|
| EP · distinct causes | No reason, P, R3, both in order | All four matched, inputs unchanged |
| EP · lower score | 510 with both causes stays below the cap | Empty list |
| EP · incomplete profiles | Reject seven missing or malformed profiles | Seven ValueErrors |
| EP · wrong types | Reject Boolean, float, text and None in three fields | All 12 rejected |
| Boundary · score | Reject 299 and 851, first reduction at 600 | All eight valid and two invalid scores matched |
| Boundary · triggers | Counts 0–2 crossed with levels 0–4 | All 15 pairs matched |
| Boundary · invalid at cap | Check data even at 599 | Six rejections |
| Boundary · minimum sections | Accept two valid sections, reject either omission | Empty list and two named errors |
| Random · seed 1701 | Match four-entry decision table | 400 matches |
| Random · seed 1702 | Reject six malformed variants per draw | 720 rejections |
| Control · first invalid guard | First error wins even if later fields are invalid | All six messages matched |
| Control · early exit and appends | Two empty paths and three non-empty paths | Five matches |
| Symbolic · P1–P6 | Fail the first unsatisfied guard | Six field names matched |
| Symbolic · P7–P11 | Solve the cap and reason conditions | Five lists matched |
| Concolic · trigger flips | Empty, both, P, empty, R3 | All five matched |
| Concolic · backtracking | Six earlier validation failures | Each failed at the intended guard |
| Integration · saved record | Raw 817, R4, effective 599, review | Prime changed to High Risk, review required, no second cap |
| Integration · expiry | IVA expires at 72 months, payment cause independent | MISSED and DEFAULT retained P, LATE_90 gave no flag after expiry |
| Integration · absent payments | Reject unavailable payment history | payment_history error |
| Integration · future public record | Reject unknown severity even with DEFAULT | negative_records error |

## Symbolic execution

Use symbolic inputs S (raw score), M (metrics), E (severe payment count)
and R (maximum public-record severity). An integer excludes Booleans.
Let G1 through G6 be the valid predicates below, in execution order.
A failure at Gi requires every earlier guard to hold and Gi to be false.
For example P4 requires a valid S, a dictionary M, a dictionary for payments
and either a non-integer E or E < 0. Missing fields are read as None.

| Exit | Predicate required to continue | Witness for failure and observed ValueError field |
|---|---|---|
| P1 | G1 · integer S and 300 ≤ S ≤ 850 | S = 851 → score |
| P2 | G2 · M is a dictionary | S = 600, M = [] → metrics_profile |
| P3 | G3 · payment_history is a dictionary | S = 600, M = {} → payment_history |
| P4 | G4 · integer E ≥ 0 | S = 600, E = −1, R = 0 → severe_events |
| P5 | G5 · negative_records is a dictionary | S = 600, E = 0, records missing → negative_records |
| P6 | G6 · integer R and 0 ≤ R ≤ 4 | S = 600, E = 0, R = 5 → max_severity |

The following paths all require G1 through G6. P7 returns before constructing
the list. Otherwise initialise an empty list, append P for E > 0, then append
the record reason for R ≥ 3. These decisions are independent.

| Path | Additional constraints | Witness (S, E, R) | Result |
|---|---|---|---|
| P7 | S ≤ 599 | (599, 1, 3) | [] |
| P8 | S > 599, E = 0, R < 3 | (600, 0, 2) | [] |
| P9 | S > 599, E > 0, R < 3 | (600, 1, 2) | [P] |
| P10 | S > 599, E = 0, R ≥ 3 | (600, 0, 3) | [R3] |
| P11 | S > 599, E > 0, R ≥ 3 | (600, 1, 3) | [P, R3] |

## Concolic testing

Conditions were solved by hand and replayed with unittest. Start at P7
with (599, 1, 3). Negating S ≤ 599 gives the smallest feasible integer
600 and takes P11. Negate R ≥ 3 and choose 2 to reach P9. Negate E > 0
while retaining E ≥ 0, which forces E = 0 and reaches P8. Finally choose
R = 3 to reach P10. Both empty outputs matter because P7 bypasses the
append decisions and P8 evaluates both.

Restart from P11 before each backtrack. Negate G6 with R = −1, G5 with
records = None, G4 with E = False, G3 with payments = [], G2 with M = None
and G1 with S = 299. Each replay preserves all earlier guards. The six
observed error fields follow P6 through P1 in reverse order.

## Reproduce in PyCharm

Use the [project setup](../../README.md) and run from the folder containing
`main.py`. The test suites require only Python 3.10+ and the standard library.

```sh
python -m unittest -v gu12.test.blackbox.equivalence_partitioning.test_score_caps
python -m unittest -v gu12.test.blackbox.boundary_value_analysis.test_score_caps
python -m unittest -v gu12.test.blackbox.random_based.test_score_caps
python -m unittest -v gu12.test.whitebox.control_flow.test_score_caps
python -m unittest -v gu12.test.whitebox.symbolic_execution.test_score_caps
python -m unittest -v gu12.test.whitebox.concolic.test_score_caps
python -m unittest -v gu12.test.integration.test_score_caps
python -m unittest discover -s gu12 -t . -p "test_score_caps.py" -v
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -v
```

For optional measurement use coverage.py 7.10.7 and Radon 6.0.1 in a
separate environment. Substitute each module above in the first command.
Read the JSON entry under `files` → `scoring/credit_scoring.py` → `functions`
→ `flag_score_caps` → `summary` before starting the next run.

```sh
python -m coverage run --branch -m unittest gu12.test.whitebox.concolic.test_score_caps
python -m coverage json -o caps-coverage.json scoring/credit_scoring.py
python -m radon cc -s scoring/credit_scoring.py
```

## Application acceptance

The saved-record test used a fictional applicant with five on-time payments,
10% DTI and 10% utilisation. Conservative weighting gives
575 + 110 + 77 + 55 = 817. The test caller applied the 599 cap and passed
the result to Module 4. The current menu offers add, list and find only.
Once the officer view is connected, reopen the example and verify the raw
score, effective score and R4 message. Repeat with a clear record and
confirm 817 remains visible without a cap message. The live menu check and
Charles Wilson lab run remain outstanding.
