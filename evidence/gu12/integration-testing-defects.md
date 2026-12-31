# Assessment integration checks · 31 December 2026

All five defects were reproduced against `7b116a5`. The regression tests drive the
shared menu with scripted keyboard input and temporary applicant files. They use
the project's ingestion, metrics, scoring and decision code. The checks below
were also repeated by launching `main.py` in a temporary directory with fictional
applicants.

| Issue | Input and expected behaviour | Observed after the fix |
| --- | --- | --- |
| #92 | Only blank fields should select the £5,000 and 24-month defaults. Invalid requests should return to the menu without writing a score. | All 13 invalid cases stopped before a decision and left the file unchanged. Blank fields used both defaults. |
| #93 | On £3,000 income with £300 existing commitments, £21,000 over 24 months at 5.5% costs £926.01 a month. Combined payments exceed £1,200, the 40% boundary. | Rejected. The £5,000 default at 5% was approved at £219.36 a month. |
| #93 | With a missing minimum, count 3% of £600. Limit a reported £90 minimum to £50 if only £50 is owed. | The first case produced 10.60% DTI and rejected £20,100. The second approved £19,600 at £864.27 per month. |
| #94 | Save revised income of £6,000 after £3,000 under one ID. The latest revision should drive lookup and scoring. | One listing, £6,000 in search and a score of 688 instead of 630. Earlier rows remained in the file. |
| #95 | Compare £400 reported against open cards owing £400 and £200. Also try saving £100 with no accounts. | The conflict blocked entry. The incomplete record saved with a warning and assessment stopped before pricing. |
| #96 | Reassess after a missed payment in the same month and retain the final Conservative score. | A single monthly entry changed from 817 to 599 after the cap on 773. A repeated assessment with the same score and a simulated payoff left the file unchanged. |

The automated tests also check a December–January rollover, malformed data,
write failures, a zero interest rate, score alerts, history display and peer
comparison. Monthly scores are recorded for completed assessments, including
referrals and rejections. Completing missing account data requires a corrected
saved revision. These checks do not cover a separate menu for editing accounts.

## Reproduce from the project root

```sh
python -m unittest -v gu12.test.integration.test_assessment_workflow
python -m unittest discover -s gu12 -t . -q
python -m unittest discover -q
```

Python 3.12.5 on macOS passed all 15 workflow tests, all 222 gu12 tests and
all 1,052 repository tests. The counts are nested. The earlier
[scoring coverage report](scoring-regression.md) measures the nine scoring
functions separately.
