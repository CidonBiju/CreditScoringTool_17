# Credit Scoring Tool · Group 17

**CO3095 Software Measurement and Quality Assurance · University of Leicester · 2026–27**

[Public GitHub repository](https://github.com/CidonBiju/CreditScoringTool_17) · [User stories](https://github.com/CidonBiju/CreditScoringTool_17/issues?q=is%3Aissue) · [Projects](https://github.com/CidonBiju/CreditScoringTool_17/projects) · [Merged pull requests](https://github.com/CidonBiju/CreditScoringTool_17/pulls?q=is%3Apr+is%3Amerged) · [Commit history](https://github.com/CidonBiju/CreditScoringTool_17/commits/main/)

This Python console application takes an applicant’s financial details, calculates a credit score from 300 to 850 and explains a lending decision. The same applicant can receive different decisions for different loan requests. The [worked example](#worked-example) shows how to reproduce an approval, a rejection and a referral.

[Lab setup](#lab-setup) · [Worked example](#worked-example) · [Functions by user story](#functions-by-user-story) · [Running the tests](#running-the-tests) · [Coverage](#coverage) · [Evidence](#evidence) · [Troubleshooting](#troubleshooting)

| Owner | Module | Source | Test directory |
| --- | --- | --- | --- |
| Ashvin | Applicant input and storage | [ingestion](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/ingestion/) | [am1485](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/) |
| Himesh | Financial metrics | [metrics](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/metrics/financial_metrics.py) | [hrm22](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/) |
| Gokul | Credit scoring | [scoring](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/scoring/credit_scoring.py) | [gu12](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/) |
| Cidon | Risk and lending decisions | [decision](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/decision/risk_decision.py) | [239061722_cidon](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/239061722_cidon/test/) |

## Lab setup

### Open the submission in PyCharm at the Charles Wilson laboratory

1. Copy the submission ZIP to a writable folder in your user area. Alternatively, select **Code → Download ZIP** on the public repository.
2. Use **Extract All** on Windows or the archive manager’s **Extract** action on Linux. On macOS, double-click the ZIP. Open the extracted folder and locate the directory containing `main.py`, `ingestion`, `metrics`, `scoring` and `decision`. A submission ZIP may have an extra outer folder.
3. In PyCharm, choose **File → Open** and select that directory. Keep the four test packages, `data` and `evidence` alongside the source folders.
4. Select a local Python 3.10+ interpreter in PyCharm. Python 3.12 is recommended for reproducing the checks below. If necessary, choose **Add Interpreter → Add Local Interpreter** and create a virtual environment with the installed Python. The application and tests use only the standard library.
5. Open **View → Tool Windows → Terminal**. Check that the terminal uses the selected interpreter and that the working directory contains `main.py`. Run all commands below from this directory.

```sh
python --version
python -c "import os, sys; print(sys.executable); print(os.getcwd())"
```

If the lab uses `python3` or the Windows `py` launcher, use the command that selects the same interpreter throughout.

### Compile and run

Python compiles modules automatically. To check all application and test files before starting, run the first command below. A successful quiet compilation produces no output.

```sh
python -m compileall -q main.py ingestion metrics scoring decision am1485 hrm22 gu12 239061722_cidon
python main.py
```

Alternatively, right-click `main.py` in PyCharm, select **Run 'main'** and enter responses in the Run console. Choose **0** to exit before running the tests.

| Option | Action |
| --- | --- |
| 1 | Add an applicant, finances, accounts and payment records. |
| 2 | List the latest saved applicants. |
| 3 | Find an applicant by ID. |
| 4 | Assess an applicant for a specified loan amount and term. |
| 5 | Update financial details and accounts, then confirm or cancel the revision. |
| 0 | Exit the application. |

## Worked example

Use a fresh extraction and fictional data. Choose **1**. Enter each value at its own prompt, without currency symbols or thousands separators.

| Prompts in order | Enter in order |
| --- | --- |
| Full name, ID, age | `Example Person`, `APP-9001`, `35` |
| Monthly income, income type | `3000`, `salaried` |
| Housing, loan payments, other living expenses | `270`, `0`, `450` |
| Existing debt, total revolving limit, credit card balance, minimum card payment | `100`, `1000`, `100`, `30` |

Enter these accounts one row at a time.

| Name | Type | Limit | Balance | Opened | Closed | Status |
| --- | --- | ---: | ---: | --- | --- | --- |
| First Card | credit_card | 600 | 100 | 2020-01-01 | none | open |
| Second Card | credit_card | 300 | 0 | 2020-01-01 | none | open |
| Third Card | credit_card | 100 | 0 | 2020-01-01 | none | open |

Type `done` at the next account name. Enter `ON_TIME` at each of the first five payment prompts, newest first, then `done`. Select **2** to list the record and **3** to look up `APP-9001`.

| Check | Action | Expected and observed result |
| --- | --- | --- |
| Approval | Choose **4**, enter `APP-9001` and press Enter twice for £5,000 over 24 months. | **APPROVE** · Prime · 817 · 5.00% annual interest · £219.36 per month |
| Rejection | Choose **4** again for the same ID. Enter `21000` and `24`. | **REJECT** · Prime · 817. The score stays the same as the request changes. |
| Referral | Choose **5** for the same ID. Repeat the finances and accounts above. Enter four `ON_TIME` payments, then `MISSED`, then `done`. Confirm with `yes`. Repeat **4** with the defaults. | **REFER** · High Risk · raw score 773 capped at 599 because of the missed payment |

**Checking the approval by hand.** Monthly commitments are £270 + £0 + £30 = £300, giving a debt-to-income ratio (DTI) of 10%. The cards use £100 of £1,000, also 10%. Five on-time payments give 100% payment consistency. The Conservative score is 575 + 110 + 77 + 55 = **817**.

### How the modules work together

- **Input and storage.** The menu builds a `CreditApplicant`. The application appends one JSON object per line to `data/applicants.txt` and loads the latest readable revision per ID. Use fictional records only. The file is plain text.
- **Metrics.** Housing, loans and card payments count once. Enter other living expenses separately. For a positive card balance with a zero minimum, the calculation uses 3% of the balance. The payment counted cannot exceed the balance.
- **Scoring.** Option **4** uses the Conservative profile. A missed or defaulted payment or a public record of severity 3–4 can cap the score at 599. The menu records one final score per calendar month. A changed score replaces that month’s value in the latest revision.
- **Decision.** The tool includes interest in equal monthly instalments. Existing commitments plus the proposed repayment must be below 40% of monthly income, with money left after living expenses. Loan limits also apply. A manual review takes priority.

The **High Risk** risk category in the example is separate from the **High Risk** weighting profile. Profile selection, payoff simulation, history charts, drop alerts and peer comparisons are available through the scoring code and tests. The menu uses `Standard` as an alias for Conservative. Public records and searches can be supplied through the data model.

### Scoring demonstrations

```sh
python -m gu12.demo_score_simulation
python -m gu12.demo_score_recalculation
```

The simulation compares a starting score of 630 with two independent card payoffs, giving 686 and 658. It leaves the original applicant unchanged. Recalculation shows 630, then 688, then a raw 666 capped at 599.

## Functions by user story

Each of the 36 story IDs links to its GitHub issue. Function names open the corresponding lines in the tested revision. The module headings identify the owner and actual test directory. Shared integration changes can be traced through the pull requests.

### M1 · Applicant input and storage · Ashvin

[Source](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/ingestion/) · [Tests in `am1485`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/)

| Story | Function | Purpose |
| --- | --- | --- |
| [US-M1-01 · #20](https://github.com/CidonBiju/CreditScoringTool_17/issues/20) | [`create_applicant_profile`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/ingestion/applicant_input.py#L36) | Capture name, ID and age and prevent duplicate IDs. |
| [US-M1-02 · #21](https://github.com/CidonBiju/CreditScoringTool_17/issues/21) | [`validate_personal_info`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/ingestion/applicant_input.py#L103) | Check the name, ID format and age. |
| [US-M1-03 · #22](https://github.com/CidonBiju/CreditScoringTool_17/issues/22) | [`input_financial_data`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/ingestion/applicant_input.py#L269) | Collect finances, accounts and payment records. |
| [US-M1-04 · #23](https://github.com/CidonBiju/CreditScoringTool_17/issues/23) | [`validate_financial_data`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/ingestion/applicant_input.py#L410) | Check financial fields and reconcile account totals. |
| [US-M1-05 · #24](https://github.com/CidonBiju/CreditScoringTool_17/issues/24) | [`serialize_applicant`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/ingestion/applicant_storage.py#L92) | Convert an applicant to a JSON record. |
| [US-M1-06 · #25](https://github.com/CidonBiju/CreditScoringTool_17/issues/25) | [`save_applicant_record`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/ingestion/applicant_storage.py#L151) | Append a revision to the text file. |
| [US-M1-07 · #26](https://github.com/CidonBiju/CreditScoringTool_17/issues/26) | [`load_applicant_records`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/ingestion/applicant_storage.py#L205) | Read raw records from storage. |
| [US-M1-08 · #27](https://github.com/CidonBiju/CreditScoringTool_17/issues/27) | [`parse_applicant_records`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/ingestion/applicant_storage.py#L237) | Load the latest readable revision for each ID. |
| [US-M1-09 · #28](https://github.com/CidonBiju/CreditScoringTool_17/issues/28) | [`run_ingestion_menu`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/ingestion/menu.py#L505) | Route menu choices to the application workflows. |

### M2 · Financial metrics · Himesh

[Source](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/metrics/) · [Tests in `hrm22`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/)

| Story | Function | Purpose |
| --- | --- | --- |
| [US-M2-01 · #29](https://github.com/CidonBiju/CreditScoringTool_17/issues/29) | [`calculate_dti`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/metrics/financial_metrics.py#L40) | Calculate existing monthly debt as a percentage of income. |
| [US-M2-02 · #30](https://github.com/CidonBiju/CreditScoringTool_17/issues/30) | [`calculate_overall_utilisation`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/metrics/financial_metrics.py#L76) | Measure use of open revolving credit. |
| [US-M2-03 · #31](https://github.com/CidonBiju/CreditScoringTool_17/issues/31) | [`evaluate_payment_history`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/metrics/financial_metrics.py#L114) | Weight payment consistency and count severe events. |
| [US-M2-04 · #32](https://github.com/CidonBiju/CreditScoringTool_17/issues/32) | [`calculate_credit_history_age`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/metrics/financial_metrics.py#L151) | Calculate oldest and mean account age in months. |
| [US-M2-05 · #33](https://github.com/CidonBiju/CreditScoringTool_17/issues/33) | [`analyse_card_utilisation`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/metrics/financial_metrics.py#L183) | Compare individual cards and identify the most heavily used. |
| [US-M2-06 · #34](https://github.com/CidonBiju/CreditScoringTool_17/issues/34) | [`detect_delinquency_patterns`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/metrics/financial_metrics.py#L226) | Detect late payment streaks and recent arrears. |
| [US-M2-07 · #35](https://github.com/CidonBiju/CreditScoringTool_17/issues/35) | [`assess_negative_records`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/metrics/financial_metrics.py#L266) | Count relevant public records and determine severity. |
| [US-M2-08 · #36](https://github.com/CidonBiju/CreditScoringTool_17/issues/36) | [`calculate_recent_credit_activity`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/metrics/financial_metrics.py#L307) | Count recent hard searches and new accounts. |
| [US-M2-09 · #37](https://github.com/CidonBiju/CreditScoringTool_17/issues/37) | [`build_metrics_profile`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/metrics/financial_metrics.py#L343) | Combine all eight measures into one profile. |

### M3 · Credit scoring · Gokul

[Source](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/scoring/) · [Tests in `gu12`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/)

| Story | Function | Purpose |
| --- | --- | --- |
| [US-M3-01 · #11](https://github.com/CidonBiju/CreditScoringTool_17/issues/11) | [`rank_score_factors`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/scoring/credit_scoring.py#L21) | Rank up to three positive and three negative contributions. |
| [US-M3-02 · #12](https://github.com/CidonBiju/CreditScoringTool_17/issues/12) | [`simulate_card_payoff`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/scoring/credit_scoring.py#L51) | Estimate a card payoff without changing the saved applicant. |
| [US-M3-03 · #13](https://github.com/CidonBiju/CreditScoringTool_17/issues/13) | [`format_score_history`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/scoring/credit_scoring.py#L111) | Draw a monthly text chart with gaps for missing months. |
| [US-M3-04 · #14](https://github.com/CidonBiju/CreditScoringTool_17/issues/14) | [`apply_weighting_profile`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/scoring/credit_scoring.py#L166) | Calculate a score and signed factors for Conservative or High Risk. |
| [US-M3-05 · #15](https://github.com/CidonBiju/CreditScoringTool_17/issues/15) | [`check_score_drop_alert`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/scoring/credit_scoring.py#L221) | Flag a fall of more than 20 points between the latest monthly pair. |
| [US-M3-06 · #16](https://github.com/CidonBiju/CreditScoringTool_17/issues/16) | [`compare_with_age_bracket`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/scoring/credit_scoring.py#L270) | Compare a score with the supplied age group’s mean. |
| [US-M3-07 · #17](https://github.com/CidonBiju/CreditScoringTool_17/issues/17) | [`flag_score_caps`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/scoring/credit_scoring.py#L332) | Explain each applicable reason for the 599 cap. |
| [US-M3-08 · #18](https://github.com/CidonBiju/CreditScoringTool_17/issues/18) | [`recalculate_score`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/scoring/credit_scoring.py#L369) | Rebuild the metrics, raw score and capped score from current data. |
| [US-M3-09 · #19](https://github.com/CidonBiju/CreditScoringTool_17/issues/19) | [`generate_score_summary`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/scoring/credit_scoring.py#L413) | Explain the score and ranked factors in plain language. |

### M4 · Risk and lending decisions · Cidon

[Source](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/decision/) · [Tests in `239061722_cidon`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/239061722_cidon/test/)

| Story | Function | Purpose |
| --- | --- | --- |
| [US-M4-01 · #2](https://github.com/CidonBiju/CreditScoringTool_17/issues/2) | [`classify_risk_category`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/decision/risk_decision.py#L11) | Determine the risk category from the score and metrics. |
| [US-M4-02 · #3](https://github.com/CidonBiju/CreditScoringTool_17/issues/3) | [`validate_application`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/decision/risk_decision.py#L64) | Check the score and loan request. |
| [US-M4-03 · #4](https://github.com/CidonBiju/CreditScoringTool_17/issues/4) | [`requires_manual_review`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/decision/risk_decision.py#L102) | Flag applications requiring human review. |
| [US-M4-04 · #5](https://github.com/CidonBiju/CreditScoringTool_17/issues/5) | [`calculate_max_loan_amount`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/decision/risk_decision.py#L157) | Calculate a borrowing limit from risk, income and DTI. |
| [US-M4-05 · #6](https://github.com/CidonBiju/CreditScoringTool_17/issues/6) | [`recommend_interest_rate`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/decision/risk_decision.py#L201) | Recommend an annual rate for the category, amount and term. |
| [US-M4-06 · #7](https://github.com/CidonBiju/CreditScoringTool_17/issues/7) | [`assess_repayment_affordability`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/decision/risk_decision.py#L267) | Check the repayment and existing commitments against income. |
| [US-M4-07 · #8](https://github.com/CidonBiju/CreditScoringTool_17/issues/8) | [`assess_loan_request_suitability`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/decision/risk_decision.py#L330) | Compare the request with borrowing and affordability limits. |
| [US-M4-08 · #9](https://github.com/CidonBiju/CreditScoringTool_17/issues/9) | [`make_lending_decision`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/decision/risk_decision.py#L375) | Return APPROVE, REJECT or REFER. |
| [US-M4-09 · #10](https://github.com/CidonBiju/CreditScoringTool_17/issues/10) | [`generate_decision_summary`](https://github.com/CidonBiju/CreditScoringTool_17/blob/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b/decision/risk_decision.py#L416) | Explain the outcome and show terms for an approval. |

<details>
<summary>Entry point, shared model and supporting functions</summary>

The application starts in `main()`, which calls `run_main_menu()` and then `run_ingestion_menu()`. The table lists supporting definitions alongside the story functions above.

| Source | Other definitions |
| --- | --- |
| [`main.py`](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/main.py) | `main` |
| [`ingestion/applicant_input.py`](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/ingestion/applicant_input.py) | `_prompt_amount`, `_prompt_iso_date`, `_prompt_choice`, `_prompt_payment_records`, `_parse_iso_date_strict`, `_validate_non_negative_number`, `check_card_total` |
| [`ingestion/applicant_storage.py`](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/ingestion/applicant_storage.py) | `_safe_str`, `_safe_int`, `_safe_float`, `_optional_amount`, `_serialize_accounts` |
| [`ingestion/credit_applicant.py`](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/ingestion/credit_applicant.py) | `check_account_details`, `CreditApplicant.__init__` |
| [`ingestion/menu.py`](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/ingestion/menu.py) | `_format_plain_value`, `_pick_metric`, `_load_existing_applicants`, `_map_accounts_to_model`, `_handle_add_applicant`, `_handle_update_applicant`, `_save_finances`, `_handle_list_applicants`, `_handle_find_applicant`, `_prompt_optional_loan_request`, `_record_monthly_score`, `_handle_assess_applicant`, `run_main_menu` |
| [`metrics/financial_metrics.py`](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/metrics/financial_metrics.py) | `_to_date`, `_months_between`, `monthly_debt_payments`, `_rounded_percentage` |
| [`decision/risk_decision.py`](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/decision/risk_decision.py) | `calculate_monthly_repayment`, `assess_monthly_budget` |

</details>

## Running the tests

The project uses Python’s `unittest`. Run the full suite from the directory containing `main.py`. Verbose mode lists individual cases. Some tests print menu output, so check the `Ran ... tests` line and the final `OK`, `FAIL` or `ERROR` status in the test summary.

```sh
python -m unittest discover -v
```

### Verified results

The following results were reproduced from a freshly extracted ZIP of [main at 8d0f9a9](https://github.com/CidonBiju/CreditScoringTool_17/commit/8d0f9a9c02e16b7989afac74ca9805ea4b52c12b) on macOS with Python 3.12.5. The counts group tests by their location in the repository. Integration tests exercise multiple modules.

| Test package | Black-box | White-box | Integration | Passed / run |
| --- | ---: | ---: | ---: | ---: |
| Ashvin · `am1485` | 49 | 81 | 0 | 130 / 130 |
| Himesh · `hrm22` | 184 | 435 | 0 | 619 / 619 |
| Gokul · `gu12` | 109 | 74 | 61 | 244 / 244 |
| Cidon · `239061722_cidon` | 52 | 29 | 0 | 81 / 81 |
| **Total** | **394** | **619** | **61** | **1,074 / 1,074** |

### Run one package or the integration checks

Choose one command. Keep `-t .` so Python resolves imports from the project root. Cidon’s university username is `cb712`. His test folder on disk is `239061722_cidon`, so use the exact path below.

```sh
python -m unittest discover -s am1485 -t . -v
python -m unittest discover -s hrm22 -t . -v
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -s 239061722_cidon -t . -v
python -m unittest discover -s gu12/test/integration -t . -v
```

### Run by testing technique

Expand a module below and copy the relevant command. The first two commands run the black-box and white-box groups. The others isolate one technique, including symbolic execution and concolic testing. To run one story across techniques, use a filename filter. For example, to check the weighting profiles, run

```sh
python -m unittest discover -s gu12 -t . -p "test_weighting_profiles.py" -v
```

This runs 19 tests. For payment consistency of 90%, DTI of 60% and utilisation of 60%, the [profile test](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/gu12/test/blackbox/equivalence_partitioning/test_weighting_profiles.py) expects **630** for Conservative and **685** for High Risk.

Each table gives the number of passing tests and the combined statement and branch coverage for that technique alone over the named source package. The [coverage commands](#coverage) explain the scope.

<details>
<summary>Ashvin · Applicant input and storage · commands and results</summary>

```sh
python -m unittest discover -s am1485/test/blackbox -t . -v
python -m unittest discover -s am1485/test/whitebox -t . -v
python -m unittest discover -s am1485/test/blackbox/boundary_value -t . -v
python -m unittest discover -s am1485/test/blackbox/equivalence_partitioning -t . -v
python -m unittest discover -s am1485/test/blackbox/random_based -t . -v
python -m unittest discover -s am1485/test/whitebox/concolic -t . -v
python -m unittest discover -s am1485/test/whitebox/condition_testing -t . -v
python -m unittest discover -s am1485/test/whitebox/loop_testing -t . -v
python -m unittest discover -s am1485/test/whitebox/mutation -t . -v
python -m unittest discover -s am1485/test/whitebox/statement_branch -t . -v
python -m unittest discover -s am1485/test/whitebox/symbolic_execution -t . -v
```

| Group | Test directory | Passed | Coverage of `ingestion` |
| --- | --- | ---: | ---: |
| Black-box | [`boundary_value`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/blackbox/boundary_value/) | 20 | 39.3% |
| Black-box | [`equivalence_partitioning`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/blackbox/equivalence_partitioning/) | 19 | 50.9% |
| Black-box | [`random_based`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/blackbox/random_based/) | 10 | 37.2% |
| White-box | [`concolic`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/whitebox/concolic/) | 24 | 43.8% |
| White-box | [`condition_testing`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/whitebox/condition_testing/) | 12 | 38.1% |
| White-box | [`loop_testing`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/whitebox/loop_testing/) | 10 | 40.6% |
| White-box | [`mutation`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/whitebox/mutation/) | 10 | 36.8% |
| White-box | [`statement_branch`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/whitebox/statement_branch/) | 16 | 59.1% |
| White-box | [`symbolic_execution`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/am1485/test/whitebox/symbolic_execution/) | 9 | 35.5% |

</details>

<details>
<summary>Himesh · Financial metrics · commands and results</summary>

```sh
python -m unittest discover -s hrm22/test/blackbox -t . -v
python -m unittest discover -s hrm22/test/whitebox -t . -v
python -m unittest discover -s hrm22/test/blackbox/category_partition -t . -v
python -m unittest discover -s hrm22/test/blackbox/random_based -t . -v
python -m unittest discover -s hrm22/test/whitebox/concolic -t . -v
python -m unittest discover -s hrm22/test/whitebox/condition_testing -t . -v
python -m unittest discover -s hrm22/test/whitebox/loop_testing -t . -v
python -m unittest discover -s hrm22/test/whitebox/mutation -t . -v
python -m unittest discover -s hrm22/test/whitebox/statement_branch -t . -v
python -m unittest discover -s hrm22/test/whitebox/symbolic_execution -t . -v
```

| Group | Test directory | Passed | Coverage of `metrics` |
| --- | --- | ---: | ---: |
| Black-box | [`category_partition`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/blackbox/category_partition/) | 139 | 98.4% |
| Black-box | [`random_based`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/blackbox/random_based/) | 45 | 93.6% |
| White-box | [`concolic`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/whitebox/concolic/) | 17 | 97.9% |
| White-box | [`condition_testing`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/whitebox/condition_testing/) | 149 | 98.1% |
| White-box | [`loop_testing`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/whitebox/loop_testing/) | 60 | 77.0% |
| White-box | [`mutation`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/whitebox/mutation/) | 149 | 95.3% |
| White-box | [`statement_branch`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/whitebox/statement_branch/) | 43 | 97.9% |
| White-box | [`symbolic_execution`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/whitebox/symbolic_execution/) | 17 | 98.1% |

</details>

<details>
<summary>Gokul · Credit scoring · commands and results</summary>

```sh
python -m unittest discover -s gu12/test/blackbox -t . -v
python -m unittest discover -s gu12/test/whitebox -t . -v
python -m unittest discover -s gu12/test/blackbox/boundary_value_analysis -t . -v
python -m unittest discover -s gu12/test/blackbox/equivalence_partitioning -t . -v
python -m unittest discover -s gu12/test/blackbox/random_based -t . -v
python -m unittest discover -s gu12/test/whitebox/concolic -t . -v
python -m unittest discover -s gu12/test/whitebox/control_flow -t . -v
python -m unittest discover -s gu12/test/whitebox/symbolic_execution -t . -v
```

| Group | Test directory | Passed | Coverage of `scoring` |
| --- | --- | ---: | ---: |
| Black-box | [`boundary_value_analysis`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/blackbox/boundary_value_analysis/) | 39 | 93.6% |
| Black-box | [`equivalence_partitioning`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/blackbox/equivalence_partitioning/) | 51 | 97.3% |
| Black-box | [`random_based`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/blackbox/random_based/) | 19 | 95.2% |
| White-box | [`concolic`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/whitebox/concolic/) | 22 | 96.9% |
| White-box | [`control_flow`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/whitebox/control_flow/) | 28 | 98.5% |
| White-box | [`symbolic_execution`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/whitebox/symbolic_execution/) | 24 | 99.0% |

</details>

<details>
<summary>Cidon · Risk and lending decisions · commands and results</summary>

```sh
python -m unittest discover -s 239061722_cidon/test/blackbox -t . -v
python -m unittest discover -s 239061722_cidon/test/whitebox -t . -v
python -m unittest discover -s 239061722_cidon/test/blackbox/boundary_value -t . -v
python -m unittest discover -s 239061722_cidon/test/blackbox/random_based -t . -v
python -m unittest discover -s 239061722_cidon/test/blackbox/specification -t . -v
python -m unittest discover -s 239061722_cidon/test/whitebox/concolic -t . -v
python -m unittest discover -s 239061722_cidon/test/whitebox/control_flow -t . -v
python -m unittest discover -s 239061722_cidon/test/whitebox/symbolic_execution -t . -v
```

| Group | Test directory | Passed | Coverage of `decision` |
| --- | --- | ---: | ---: |
| Black-box | [`boundary_value`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/239061722_cidon/test/blackbox/boundary_value/) | 23 | 78.2% |
| Black-box | [`random_based`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/239061722_cidon/test/blackbox/random_based/) | 9 | 73.5% |
| Black-box | [`specification`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/239061722_cidon/test/blackbox/specification/) | 20 | 83.0% |
| White-box | [`concolic`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/239061722_cidon/test/whitebox/concolic/) | 9 | 13.8% |
| White-box | [`control_flow`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/239061722_cidon/test/whitebox/control_flow/) | 10 | 92.2% |
| White-box | [`symbolic_execution`](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/239061722_cidon/test/whitebox/symbolic_execution/) | 10 | 75.7% |

</details>

## Coverage

**Pass rate** counts successful tests. **Coverage** measures which statements and branches ran. A passing test can exercise only one path.

The measurements use coverage.py 6.5.0 with branch measurement enabled. In the selected interpreter, check availability with `python -m coverage --version`. If needed and permitted, install the optional tool in a virtual environment with `python -m pip install coverage`. The normal application and test runs need no installation.

### Measure all four source packages

```sh
python -m coverage run --branch --source=ingestion,metrics,scoring,decision -m unittest discover -q
python -m coverage report -m --precision=2
python -m coverage html
```

Open `htmlcov/index.html` to inspect missed lines and partial branches. The scope includes the menu and shared model in `ingestion`. It excludes the entry point `main.py`, tests and demonstration scripts.

| Package | Statements covered | Branches covered | Combined |
| --- | ---: | ---: | ---: |
| `ingestion` | 766 / 813 | 344 / 384 | 92.73% |
| `metrics` | 301 / 301 | 184 / 185 | 99.79% |
| `scoring` | 292 / 292 | 186 / 189 | 99.38% |
| `decision` | 233 / 237 | 171 / 175 | 98.06% |
| **All four packages** | **1,592 / 1,643** | **885 / 933** | **96.16%** |

The combined figure divides 2,477 covered statements and branch outcomes by 2,576 possible ones. It weights each opportunity equally. Individual techniques and functions have different scopes and results.

### Measure a technique independently

For example, to measure only Gokul’s concolic tests against the scoring package, run

```sh
python -m coverage run --branch --source=scoring -m unittest discover -s gu12/test/whitebox/concolic -t . -v
python -m coverage report -m --precision=1
```

For another technique, copy the directory after `-s` from the relevant command above and change `--source` to the module’s source package. Record each report before the next run replaces the data. The summary includes unexercised functions in that package. For a single function, inspect its lines and branches separately.

Cidon also provides function-level measurement scripts. Run the following for US-M4-01 and substitute `02` through `09` for the other decision stories. These scripts use their own statement and branch counts.

```sh
python -m 239061722_cidon.test.measure_us_m4_01
```

## Evidence

Use the linked tests for individual inputs and assertions. For symbolic and concolic checks, follow the chosen path, identify the condition that changes, then compare the concrete input and expected result against the verbose run. Earlier evidence files describe particular revisions and may have different test counts.

| Area | Evidence and reproducible checks |
| --- | --- |
| Ashvin · ingestion | [Symbolic and concolic analysis](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/evidence/am1485/symbolic_concolic_research.md) · [Concolic results](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/evidence/am1485/concolic_tests.txt) · [Mutation](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/evidence/am1485/mutation.txt) · [Coverage](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/evidence/am1485/coverage.txt) |
| Himesh · metrics | [Category partition specifications and tests](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/blackbox/category_partition/) · [Symbolic tests](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/whitebox/symbolic_execution/) · [Concolic tests](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/hrm22/test/whitebox/concolic/) |
| Gokul · scoring | [Story evidence and available trees](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/evidence/gu12/) · [Symbolic tests](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/whitebox/symbolic_execution/) · [Concolic tests](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/whitebox/concolic/) |
| Cidon · decision | [First story verification](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/evidence/us-m4-01/verification.txt) · [Decision summary analysis](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/evidence/us-m4-09/symbolic.md) · [Concolic tests](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/239061722_cidon/test/whitebox/concolic/) |
| Cross-module checks | [Integration tests](https://github.com/CidonBiju/CreditScoringTool_17/tree/main/gu12/test/integration/) · [Defect reproductions](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/evidence/gu12/integration-testing-defects.md) · [Assessment checks](https://github.com/CidonBiju/CreditScoringTool_17/blob/main/evidence/gu12/assessment-quality.md) |

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| PyCharm cannot import a package or discovers zero tests | Open the extracted directory containing `main.py`. Check the interpreter and working directory, keep the package names intact and use `-t .` for a selected suite. |
| Applicant cannot be saved or found | Use a writable extraction. Check the ID and the active copy of `data/applicants.txt`. To repeat the example from scratch, use a fresh extraction. |
| An applicant is saved with a warning or cannot be assessed | Use **5** to supply missing living expenses, itemised accounts or payment history. Check that revolving limits and open credit card balances match their respective totals. Re-enter all accounts. Blank payment history keeps the previous entries. |
| The coverage command reports a missing module | Check the selected Python environment. Run the `unittest` commands independently or use PyCharm’s **Run with Coverage** on a unittest configuration if available. |
