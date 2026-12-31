# Scoring regression results · 31 December 2026

On revision `c4b5550` the **207 scoring tests** and **1,037 repository tests**
all passed. The larger count includes the scoring tests. Python 3.12.5 ran
the suite on macOS. These totals supersede the earlier sprint snapshots.
This run checks the backend. The shared menu and Charles Wilson lab require
separate acceptance checks.

## Coverage by story

Each percentage covers the named story function in
[credit_scoring.py](../../scoring/credit_scoring.py). Coverage.py 7.10.7
counts executed statements and branch outcomes over the total available.
The mean gives equal weight to six techniques. The method counts also
include integration tests, which are excluded from the mean. Radon 6.0.1
reports cyclomatic complexity in the last column.

| Story | Passed | Equivalence | Boundary | Random | Control flow | Symbolic | Concolic | Mean | Complexity |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [#11](issue11-score-transparency.md) | 14/14 | 100.00% | 75.00% | 75.00% | 100.00% | 100.00% | 81.25% | 88.54% | 10 |
| [#12](issue12-score-simulation.md) | 29/29 | 96.88% | 90.62% | 93.75% | 96.88% | 100.00% | 100.00% | 96.35% | 23 |
| [#13](issue13-historical-score-tracking.md) | 26/26 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 17 |
| [#14](issue14-coverage-by-technique.md) | 21/21 | 86.67% | 86.67% | 86.67% | 100.00% | 100.00% | 86.67% | 91.11% | 12 |
| [#15](issue15-score-alerts.md) | 27/27 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 14 |
| [#16](issue16-peer-comparison.md) | 23/23 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 20 |
| [#17](issue17-manual-override-log.md) | 20/20 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 13 |
| [#18](issue18-score-recalculation.md) | 25/25 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 11 |
| [#19](issue19-simplified-summary.md) | 22/22 | 96.30% | 85.19% | 96.30% | 100.00% | 100.00% | 100.00% | 96.30% | 20 |

Running the whole scoring suite together covered 290/290 statements and
178/178 branch outcomes in the scoring module. This measures visited code.
It does not prove that every combination of inputs or paths was tested.

## Reproduce from the repository root

```sh
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -v
```

In a virtual environment with coverage.py 7.10.7 and Radon 6.0.1 installed,
run the following for the combined figures and complexity.

```sh
python -m coverage run --branch --source=scoring -m unittest discover -s gu12 -t . -q
python -m coverage report -m scoring/credit_scoring.py
python -m radon cc -s scoring/credit_scoring.py
```

For a single cell, run its test module in a fresh coverage run and inspect
the function summary. The following checks #16 equivalence partitioning.

```sh
python -m coverage run --branch --source=scoring -m unittest gu12.test.blackbox.equivalence_partitioning.test_peer_comparison
python -m coverage json -o scoring-coverage.json
python -c "import json; print(json.load(open('scoring-coverage.json'))['files']['scoring/credit_scoring.py']['functions']['compare_with_age_bracket']['summary'])"
```

The linked story reports give the individual inputs, expected results and
observations. For #14 boundary analysis, run both the payment consistency
and weighting profile modules in the same invocation.
