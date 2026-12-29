# Module 1 (am1485) — Symbolic Execution & Concolic Testing Research

## 1. Function Inventory

| File | Function / Method | Story / Role | Key Branching / Guards | Linked Test File |
| :--- | :--- | :--- | :--- | :--- |
| `ingestion/applicant_input.py` | `create_applicant_profile(existing_ids)` | `US-M1-01` | Set comprehension, 5-attempt loop, regex int check, duplicate ID check, `ValueError` | `test_us_m1_01_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `validate_personal_info(name, applicant_id, age)` | `US-M1-02` | Type/length/regex on name & ID; `bool`/type/range `[18, 120]` on age | `test_us_m1_02_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `_prompt_amount(prompt_text, allow_zero, max_attempts)` | Helper (`US-M1-03`) | Retry loop, `float()` parse, `isfinite`, `>= 0`, `allow_zero` | `test_us_m1_03_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `_prompt_iso_date(prompt_text, allow_none, min_date, max_attempts)` | Helper (`US-M1-03`) | `min_date` parse, retry loop, `allow_none`, regex, `fromisoformat`, `< earliest` | `test_us_m1_03_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `input_financial_data()` | `US-M1-03` | 5 amount prompts + `while True` account loop (`blank`, `done`, dates) | `test_us_m1_03_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `_parse_iso_date_strict(value)` | Helper (`US-M1-04`) | `isinstance(str)` + regex + `fromisoformat` | `test_us_m1_04_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `validate_financial_data(financial_data)` | `US-M1-04` | `dict` check, 5 amount limits, `accounts` list check + per-account checks | `test_us_m1_04_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `_safe_str(value, fallback)` | Helper (`US-M1-05..08`) | `isinstance(str)` + whitespace collapse | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `_safe_int(value, fallback)` | Helper (`US-M1-05..08`) | `bool` guard + `int()` cast | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `_safe_float(value, fallback)` | Helper (`US-M1-05..08`) | `bool` guard + `float()` + `isfinite` + `round(..., 2)` | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `_serialize_accounts(raw_accounts)` | Helper (`US-M1-05, 08`) | `list` check, per-item `dict` check, alias keys, `opened`/`closed` | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `serialize_applicant(applicant)` | `US-M1-05` | `isinstance(CreditApplicant)`, non-empty ID, `credit_accounts` fallback, JSON | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `save_applicant_record(serialized_record, file_path)` | `US-M1-06` | `str`/newline/path guards, `mkdir`, `W_OK`, `is_dir`, `fsync`, `OSError` | `test_us_m1_06_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `load_applicant_records(file_path)` | `US-M1-07` | Path guard, `exists`/`is_dir`, `R_OK`, line filter, `OSError` | `test_us_m1_07_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `parse_applicant_records(raw_rows)` | `US-M1-08` | `list` check, per-row type/blank/JSON/dict/ID checks, recovery | `test_us_m1_08_symbolic_execution.py` |
| `ingestion/menu.py` | `_load_existing_applicants(file_path)` | Helper (`US-M1-09`) | Load + parse + warning loop | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_map_accounts_to_model(raw_accounts)` | Helper (`US-M1-09`) | `dict` check, alias keys, `status` ternary (`closed` vs `open`) | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_handle_add_applicant(file_path)` | Helper (`US-M1-09`) | Input exceptions, financial errors, serialization errors, save failure | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_handle_list_applicants(file_path)` | Helper (`US-M1-09`) | Empty list vs non-empty print loop | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_handle_find_applicant(file_path)` | Helper (`US-M1-09`) | Blank query, match found vs not found | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `run_ingestion_menu(file_path, max_invalid_choices)` | `US-M1-09` | `EOFError`/`KeyboardInterrupt`, exit tokens, `1`/`2`/`3`, invalid limit | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `run_main_menu(file_path, max_invalid_choices)` | Entry alias | Direct delegation to `run_ingestion_menu` | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/credit_applicant.py` | `CreditApplicant.__init__(...)` | Shared model | 5 `Optional` list guards (`is not None`) | Covered across `US-M1-01..09` |

---

## 2. Symbolic Execution vs. Concolic Testing (Method Summary)

* **Symbolic Execution:** Evaluates functions with symbolic inputs, branching at every guard to form a symbolic execution tree and accumulating path conditions (PCs). Suffers from path explosion and external-call barriers (`input()`, `Path.open()`, `os.fsync()`, `json.loads()`).
* **Concolic Testing:** Executes the real Python code with a concrete seed input while recording symbolic/branch constraints along the trace. Negating one constraint in the PC and solving for a new concrete input systematically drives execution into sibling branches—making it well suited to `applicant_input.py` retries, `applicant_storage.py` I/O guards, and `menu.py` dispatch loops.

---

## 3. Symbolic Execution Trees & Path-Condition Tables

### 3.1 `ingestion/applicant_input.py`

#### `create_applicant_profile(existing_ids)`
```text
[Root: attempt = 1..5]
 ├─ regex(raw_age) fails ──► [Retry / ValueError after 5] (PC_1)
 └─ regex(raw_age) matches
     ├─ validate_personal_info != [] or id in taken_ids ──► [Retry / ValueError] (PC_2)
     └─ valid & unique ──► [Return CreditApplicant] (PC_3)