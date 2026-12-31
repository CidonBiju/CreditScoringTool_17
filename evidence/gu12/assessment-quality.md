# Assessment quality checks for #100

Tested against the changes based on `1dd09f7` (PR #99). The original 1,054
tests passed on that revision even with the six defects below. The new
regressions use temporary files and synthetic applicants.

| Scenario | Observed before | Verified after |
| --- | --- | --- |
| £750 on a card with a £0 limit beside two valid cards | The menu showed 0% utilisation, scored 830 and approved the loan. | Entry and assessment stop. Existing scores remain intact. Standalone utilisation can still skip an invalid card, but the profile cannot use that result for scoring. |
| £1,199.90 / £2,000 and £1,799.85 / £3,000 | Both equal 59.995%. One became 60.00%, the other 59.99%. | Both become 60.00%, High Risk, REFER. Income adjustment precedes rounding. |
| Inconsistent dates | A closed date on an open card was accepted. | Contradictory statuses, future dates and invalid date order are rejected. |
| Missing account details | Retrying Add with the same ID was blocked. | Option 5 appends a corrected revision. Cancelling or interrupting an edit leaves the file unchanged. |
| £3,000 income, £300 debt payments, £219.36 proposed repayment | Living expenses were discarded. | £2,480.63 leaves a penny and passes. £2,480.64 and £2,950 fail. DTI stays at 10%. |
| Only NO_PAYMENT_DUE entries | The profile said COMPLETE but scoring failed. | The profile reports PARTIAL. No score is recorded. A usable payment restores the metric. |
| £200.01 outstanding on a £200 card | The overall and individual over-limit counts differed. | Both count one over-limit card even when the displayed percentage rounds to 100.00%. |

## Repeatable checks

Run from the project root with Python and the standard library.

```sh
python -m unittest -v gu12.test.integration.test_assessment_quality
python -m unittest -v gu12.test.integration.test_assessment_boundaries
python -m unittest discover -s gu12 -t . -q
python -m unittest discover -q
```

The boundary tests use integer pence and exact fractions as independent
references. They cover 7,203 payment splits around the strict 40% debt
limit, 30,000 seeded DTI and budget examples across all three income types,
and 550 card percentage examples. These are cases within the tests.

All 1,074 discovered tests passed on Python 3.12.5 and 3.13.2 on macOS,
including 244 gu12 tests. The tests include an updated #12 check for
mixed valid and invalid cards. The invalid baseline is rejected. After
correcting the limit, paying off a zero balance still produces zero change.

## Separate application checks

A scripted run of `main.py` with 120 fictional applicants in temporary
storage returned 51 approvals, 42 rejections and 27 referrals. Each
approval met both affordability tests. Reloading returned one monthly
score per applicant. Other runs checked ID retries, incomplete records,
corrections, interrupted input, restarts, history updates, simulation
without writes and the December–January rollover.

These checks exercise the coursework model and CLI. They do not establish
production suitability or cover every possible input or environment.
