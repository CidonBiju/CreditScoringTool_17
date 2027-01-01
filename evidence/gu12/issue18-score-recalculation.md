# Score Recalculation Request · US-M3-08

[Current scoring results, 31 December 2026](scoring-regression.md) · 207/207 scoring tests and 1,037/1,037 repository tests passed. Earlier runs below are historical snapshots.

[Issue #18](https://github.com/CidonBiju/CreditScoringTool_17/issues/18) · Sprint 3 · gu12

## Officer workflow

After an edit, pass the current `CreditApplicant` to
[`recalculate_score`](../../scoring/credit_scoring.py). If the update was
saved externally, reload and parse the revised file first. The function
builds fresh metrics on each request using today's date. It does not change
the applicant, append to monthly history or write a file.

```python
from scoring.credit_scoring import recalculate_score

result = recalculate_score(applicant, "High Risk")
print(result["profile"], result["raw_score"], result["score"])
for reason in result["cap_flags"]:
    print(reason)
```

The default `Standard` selects Conservative and reports that name. The
other explicit choice is High Risk. The signed `score_breakdown` explains
the weighted `raw_score` from #14. The `score` passed to decisioning
includes the 599 limit from #17 when `cap_flags` contains reasons.
Keep both values visible when a cap applies.

Missing income metrics, payment consistency, usable revolving credit or
public-record severity prevent a reliable result. Report the ValueError to
the officer so the input can be corrected. An unrelated search error alone
does not prevent scoring. Review checks on the full metrics still apply.

## Runnable example

Run `python -m gu12.demo_score_recalculation` from the project root.
The [demo](../../gu12/demo_score_recalculation.py) recalculates the same
fictional applicant after each change. Each row matched the printed result.

| File state | Payment consistency | DTI | Utilisation | Raw | Final | Reason |
|---|---:|---:|---:|---:|---:|---|
| Monthly income £3,000 | 90 | 60% | 60% | 630 | 630 | None |
| Monthly income £6,000 | 90 | 30% | 60% | 688 | 688 | None |
| Payment corrected to DEFAULT | 80 | 30% | 60% | 666 | 599 | Missed or defaulted payment |

The original score is 575 + 88 − 19.25 − 13.75 = 630. The DTI contribution
becomes +38.50 when monthly income doubles, giving 687.75 rounded to 688.
The corrected payment reduces +88 to +66, giving 665.75 rounded to 666.
A single severe event reduces that result to 599.

## Measurements · 30 December 2026

Base `81731af` included #17. Before implementation the first nine test
methods in `276a435` produced 27 NotImplementedError outcomes including
subtests. All nine passed after implementation. Final discovery passed
25/25 for this story, 171/171 for gu12 and 996/996 across the project.

Python 3.12.5 and unittest ran the techniques separately. Coverage.py
7.10.7 measured `recalculate_score` only in branch mode. Counts are methods,
excluding subtests. Combined coverage divides covered statements and taken
branches by 38. Radon 6.0.1 measured cyclomatic complexity 11.

| Technique and source | Passed | Statements | Branches | Combined |
|---|---:|---:|---:|---:|
| [Equivalence partitioning](../../gu12/test/blackbox/equivalence_partitioning/test_score_recalculation.py) | 5/5 | 24/24 | 14/14 | 100% |
| [Boundary values](../../gu12/test/blackbox/boundary_value_analysis/test_score_recalculation.py) | 4/4 | 24/24 | 14/14 | 100% |
| [Random-based](../../gu12/test/blackbox/random_based/test_score_recalculation.py) | 3/3 | 24/24 | 14/14 | 100% |
| [Control flow](../../gu12/test/whitebox/control_flow/test_score_recalculation.py) | 3/3 | 24/24 | 14/14 | 100% |
| [Symbolic execution](../../gu12/test/whitebox/symbolic_execution/test_score_recalculation.py) | 3/3 | 24/24 | 14/14 | 100% |
| [Concolic](../../gu12/test/whitebox/concolic/test_score_recalculation.py) | 2/2 | 24/24 | 14/14 | 100% |
| [Integration](../../gu12/test/integration/test_score_recalculation.py) | 5/5 | 22/24 | 14/14 | 94.74% |

The six technique runs averaged 100%. Including integration gives 99.25%.
Integration missed the two lines that convert a malformed builder input
into a ValueError. Branch counts do not enumerate exception paths, each
short-circuit operand or every combination of profile and financial data.

## Expected and observed results

The [fixture](../../gu12/test/recalculation_cases.py) starts with a previous
monthly score of 501. All scores below come from current details.

| Test focus | Expected | Observed |
|---|---|---|
| EP · profile selection | Standard and Conservative 630, High Risk 685 | All three names, scores and signed contributions matched |
| EP · repeated request | £600 → £400 balance increases the score | 630 → 658, +13.75 utilisation, repeat unchanged |
| EP · missed payment | Preserve 608 and give a reason | Final 599 and one payment message |
| EP · invalid request | Reject five invalid applicant or profile choices | Five ValueErrors |
| EP · unusable inputs | Reject six missing or malformed edits | All six rejected |
| Boundary · cap | Raw 598, 599 and 600 | Final 598, 599 and 599, only 600 flagged |
| Boundary · endpoints | Full scoring range achievable | 300 and 850 matched |
| Boundary · one observation | One on-time record gives 652, no open card or no payments fails | 652 and two errors |
| Boundary · invalid edges | Reject missing applicant, blank choice, zero income, corrupt or empty accounts | Five errors |
| Random · 1801 | Exact fraction oracle for 400 profiles | Raw, effective and flag presence all matched |
| Random · 1802 | Reject 120 invalid edits | All rejected |
| Random · 1803 | Reject two invalid requests in each of 60 trials | All 120 rejected |
| Control · request | Two early exits before metrics | Zero builder calls |
| Control · failed inputs | Five invalid files stop before weighting | Zero weighting calls |
| Control · expiry | Rebuild twice over the IVA expiry date | 599 then 630, two calls |
| Symbolic · P1–P2 | Reject wrong model and profile | Both messages matched |
| Symbolic · P3–P7 | First failed financial condition | Five messages matched |
| Symbolic · P8–P9 | Uncapped and capped results can both equal 599 | Zero then one flag, default 630 |
| Concolic · trigger | Switch profile, introduce MISSED, then restore | 630, 685, 652 reduced to 599, flags cleared |
| Concolic · restarts | Flip each failure condition independently | Seven predicted errors |
| Integration · reload | Two saved revisions score 630 then 688 | Both matched, files and history unchanged, summary showed 688 |
| Integration · two reasons | One reduction and two reasons | 652 → 599, High Risk, correction restored 685 |
| Integration · partial data | Allow search error, reject three missing scoring inputs | 630 and three errors |
| Integration · demo | Three printed revisions and an explanation | All output checks passed |
| Integration · parsing | Reject raw text and unknown choice, accept parsed object | Two errors then 630 |

## Symbolic execution

Let A be the object, N the requested profile, B the balance in pounds and
S the rounded weighted score. Start with a valid applicant unless a row
changes it. Resolve N = Standard to Conservative. An explicit Conservative
or High Risk keeps its name. The table groups branches with identical
outcomes after profile selection. Each row assumes that earlier checks
passed. Since #100, P3 includes an explicit check for malformed account
containers before building metrics. P7 occurs inside #17.

| Path | Condition | Concrete input and observed result |
|---|---|---|
| P1 | A is not a CreditApplicant | {} → CreditApplicant error |
| P2 | N is outside the three accepted names | Balanced → profile error |
| P3 | Invalid account container or handled metrics exception | accounts = [None] → malformed applicant |
| P4 | DTI unavailable | Income 0 → debt-to-income error |
| P5 | Payment metrics absent or consistency unavailable | NO_PAYMENT_DUE alone → payment error |
| P6 | Usage metrics absent or utilisation unavailable | No accounts → utilisation error |
| P7 | Weighted result exists but cap data are invalid | IVA without date → negative_records error |
| P8 | Valid cap data and no flags | DEFAULT, B = 665 → 599, no flags |
| P9 | Valid cap data and one or more flags | DEFAULT, B = 660 → raw 600, final 599, one flag |

For P8 and P9 hold income at £3,000, total commitments at £1,800,
the limit at £1,000 and consistency at 80. With B between 30 and 1,000,
utilisation is B/10 percent. For Conservative weighting,

```text
S = round(575 + 66 − 19.25 + 1.375 × (50 − B/10))
  = round(690.5 − 0.1375 × B)
```

With one DEFAULT, a reduction requires S > 599. At B = 665 the unrounded
value is 599.0625. At B = 660 it is 599.75. The final scores coincide,
so checking the raw value and flag count distinguishes the paths.

## Concolic testing

The test code replays inputs solved by hand. Start from the default
fixture with a late payment. The alias branch gives 630. Negate the alias
test and choose High Risk to obtain 685. Hold that choice and change only
LATE_30 to MISSED. This changes consistency from 90 to 80 and the severe
count from zero to one. The raw value 575 + 99 − 13.75 − 8.25 = 652
exceeds 599 and flips the flag decision. Reversing the change clears
the flags on the very next call.

Restart from a valid file for each earlier exit so that a previous fault
cannot hide the next one. Try an empty record dictionary (P7), no accounts
(P6), no payments (P5), zero income (P4) and a non-account entry (P3).
Then try an empty profile (P2) and no applicant (P1). The tests check
which error was raised as well as its type.

## Reproduce the measurements

Follow the [PyCharm setup](../../README.md) and run each command in the
folder containing `main.py`. Tests and demo use the standard library.

```sh
python -m unittest -v gu12.test.blackbox.equivalence_partitioning.test_score_recalculation
python -m unittest -v gu12.test.blackbox.boundary_value_analysis.test_score_recalculation
python -m unittest -v gu12.test.blackbox.random_based.test_score_recalculation
python -m unittest -v gu12.test.whitebox.control_flow.test_score_recalculation
python -m unittest -v gu12.test.whitebox.symbolic_execution.test_score_recalculation
python -m unittest -v gu12.test.whitebox.concolic.test_score_recalculation
python -m unittest -v gu12.test.integration.test_score_recalculation
python -m unittest discover -s gu12 -t . -p "test_score_recalculation.py" -v
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -v
```

For optional coverage and complexity, use coverage.py 7.10.7 and Radon
6.0.1 in a separate environment. Repeat the first two commands for each
module above. Read `files` → `scoring/credit_scoring.py` → `functions` →
`recalculate_score` → `summary` in each JSON before starting another run.

```sh
python -m coverage run --branch -m unittest gu12.test.whitebox.concolic.test_score_recalculation
python -m coverage json -o recalculation-coverage.json scoring/credit_scoring.py
python -m radon cc -s scoring/credit_scoring.py
```

## Remaining application check

The standalone demo and temporary-file tests exercise the backend.
Once the shared menu supports edits, select the fictional applicant,
change the income, trigger recalculation and compare the displayed
profile and scores with the example above. Verify the payment correction
shows the cap reason and repeated requests leave history unchanged.
The menu check and Charles Wilson lab run remain outstanding.
