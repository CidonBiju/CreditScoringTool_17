# Credit Scoring Tool – CO3095 Group 17

A text-based credit scoring tool written in Python. It turns an applicant's
financial data into a credit score (300–850) and a lending decision.
There is no GUI and no database: applicant data is stored in a serialized
text file in `data/`.

## Team and modules

| Module | Code | Owner | User stories |
| --- | --- | --- | --- |
| 1. Data Ingestion & Storage | `ingestion/` | Ashvin (am1485) | US-M1-01 to US-M1-09 |
| 2. Financial Metrics Engine | `metrics/financial_metrics.py` | Himesh (hrm22) | US-M2-01 to US-M2-09 |
| 3. Scoring Algorithm | `scoring/credit_scoring.py` | Gokul (gu12) | US-M3-01 to US-M3-09 |
| 4. Risk Assessment & Decisioning | `decision/risk_decision.py` | Cidon (cb712) | US-M4-01 to US-M4-09 |

Each user story is one function. Every function's docstring starts with
its user story ID, so code can be traced back to its GitHub issue.

## Project structure

```
credit_scoring_tool/
├── main.py                       # entry point
├── ingestion/                    # Module 1
│   ├── credit_applicant.py       # shared CreditApplicant data model
│   ├── applicant_input.py        # US-M1-01 to 04
│   ├── applicant_storage.py      # US-M1-05 to 08
│   └── menu.py                   # US-M1-09
├── metrics/financial_metrics.py  # Module 2
├── scoring/credit_scoring.py     # Module 3
├── decision/risk_decision.py     # Module 4
├── data/applicants.txt           # serialized applicant data
├── evidence/planning_poker/      # Planning Poker screenshots
└── <student_id>/test/            # each member's tests
    ├── blackbox/<technique>/
    └── whitebox/<technique>/
```

## Requirements

- Python 3.10 or newer (standard library only, nothing to install)
- PyCharm

## How to run

1. Unzip the submission and open PyCharm → **Open** → select the
   `credit_scoring_tool` folder.
2. Set the interpreter: bottom-right corner → **Add New Interpreter** →
   **Add Local Interpreter** → **Virtualenv** → **OK**.
3. Right-click `main.py` → **Run 'main'**, or in the PyCharm terminal run:
   `python main.py`

### Correcting and assessing a saved applicant

Use **5. Update financial details and accounts** to correct a record by ID.
Re-enter the financial fields and all accounts. Blank payment history keeps
the previous payment records. Confirm the update to append a new revision.
Earlier rows, score history, searches and public records are retained.

Enter living expenses **excluding** housing, loans and card payments.
Older records without stored living expenses need an update before
assessment. The reported credit limit covers open credit cards, store
cards and overdrafts. The separate card balance covers open credit cards.

Use **4. Assess applicant**. The coursework affordability rule requires
debt payments below 40% of income and a positive balance after living
expenses and all repayments. Manual review still takes priority.

See the [assessment checks](evidence/gu12/assessment-quality.md) for examples.

## How to run the tests

From the project root, in the PyCharm terminal:

```
python -m unittest discover -v
```

One member's tests only:

```
python -m unittest discover -s <student_id> -t . -v
```

### Simplified Summary (#19)

Run the applicant explanation tests for both weighting profiles and all six testing techniques.

```sh
python -m unittest discover -s gu12 -t . -p "test_simplified_summary.py" -v
```

The [testing guide](evidence/gu12/issue19-simplified-summary.md) includes
per-technique commands, coverage instructions, expected outputs and the outstanding menu check.

### Historical Score Tracking (#13)

Extract the entire project into a writable folder. In PyCharm, open the folder
containing `main.py` and select a Python 3.10+ interpreter. Open **View → Tool
Windows → Terminal** at that folder. The chart and tests use the standard library.

```sh
python -m unittest discover -s gu12 -t . -p "test_score_history.py" -v
python -c "from datetime import date; from scoring.credit_scoring import format_score_history; print(format_score_history([dict(month=date.today().strftime('%Y-%m'), score=630)], 3))"
```

The demo shows two missing months and a current score of 630. The default
chart spans 12 calendar months. Supply the applicant's newest-first
`score_history` to `format_score_history` and print its return value.
See the [test results and path conditions](evidence/gu12/issue13-historical-score-tracking.md)
for individual test commands, coverage and the outstanding application check.

### Score Alerts (#15)

Extract the project, open the folder containing `main.py` in PyCharm and
choose a Python 3.10+ interpreter. In **View → Tool Windows → Terminal**,
run these commands from that folder. No extra packages are needed.

```sh
python -m unittest discover -s gu12 -t . -p "test_score_alerts.py" -v
python -c "from scoring.credit_scoring import check_score_drop_alert; print(check_score_drop_alert([dict(month='2026-01', score=630), dict(month='2025-12', score=651)]))"
```

The example reports a 21-point drop. Change 651 to 650 to check that an
exactly 20-point fall gives an empty string. The caller should display the
message only when it is non-empty. See the [acceptance checks and test
results](evidence/gu12/issue15-score-alerts.md) for the menu dependency,
per-technique commands, coverage and path analysis.

### Peer Comparison (#16)

Extract the project, open the folder containing `main.py` in PyCharm,
select Python 3.10+ and open **View → Tool Windows → Terminal** at that
folder. The comparison and tests use the standard library.

```sh
python -m unittest discover -s gu12 -t . -p "test_peer_comparison.py" -v
python -c "from ingestion.credit_applicant import CreditApplicant as A; from scoring.credit_scoring import compare_with_age_bracket as compare; print(compare(630, 25, [A('APP-01', 'One', 25, score_history=[{'score': 630}]), A('APP-02', 'Two', 34, score_history=[{'score': 650}])]))"
```

Expect `{'age_bracket': '25-34', 'bracket_average': 640.0, 'difference': -10.0}`.
The example includes the applicant in the supplied group. Supply the latest
scores from a consistent weighting profile. The comparison leaves the credit
score and lending decision unchanged. See the [test results and path
conditions](evidence/gu12/issue16-peer-comparison.md) for the age bands,
individual runs, coverage and pending menu check.

### Manual Override Log (#17)

Open the extracted folder containing `main.py` in PyCharm, select Python
3.10+ and open **View → Tool Windows → Terminal**. Run both commands
from that folder. The tests need only the standard library.

```sh
python -m unittest discover -s gu12 -t . -p "test_score_caps.py" -v
python -c "from scoring.credit_scoring import flag_score_caps; print(flag_score_caps(dict(payment_history=dict(severe_events=1), negative_records=dict(max_severity=3)), 600))"
```

Expect two messages explaining the 599 limit, payment first. Replace 600
with 599 and expect an empty list. Pass the original score to the function
once and keep its reasons for display. The [test and integration guide](evidence/gu12/issue17-manual-override-log.md)
covers the caller, separate technique runs, coverage and path conditions.

### Score Recalculation Request (#18)

Extract the ZIP, open the folder containing `main.py` in PyCharm, select a
Python 3.10+ interpreter and open **View → Tool Windows → Terminal**.
From that folder run the two commands below. Both use the standard library.

```sh
python -m gu12.demo_score_recalculation
python -m unittest discover -s gu12 -t . -p "test_score_recalculation.py" -v
```

The [demo](gu12/demo_score_recalculation.py) uses a fictional applicant
in memory. Expect 630 initially, 688 after the income update and 599 after
a payment correction, with the raw score 666 and a cap explanation. The
shared menu is separate. See the [test results and officer integration notes](evidence/gu12/issue18-score-recalculation.md)
for handling updates, running each technique and reproducing coverage.

### Score Simulation (#12)

Extract the project, open the folder containing `main.py` in PyCharm and
select Python 3.10+. Run these commands in **View → Tool Windows → Terminal**
from that folder. Both use the standard library.

```sh
python -m gu12.demo_score_simulation
python -m unittest discover -s gu12 -t . -p "test_score_simulation.py" -v
```

The demo compares two separate payoffs from the same fictional applicant.
Expect 630 → 686 for A and 630 → 658 for B, with the original £600 debt
and £30 minimum unchanged. See the [test results and path conditions](evidence/gu12/issue12-score-simulation.md)
for the proportional minimum estimate, menu checks and coverage commands.
