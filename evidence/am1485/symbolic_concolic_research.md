# Module 1 (am1485) — Symbolic Execution & Concolic Testing Research

## 1. Function Inventory

| File | Function / Method | Story / Role | Key Branching / Guards | Linked Test File |
| :--- | :--- | :--- | :--- | :--- |
| `ingestion/applicant_input.py` | `create_applicant_profile(existing_ids)` | `US-M1-01` | Set comprehension, 5-attempt loop, regex int check, duplicate ID check, `ValueError` | `test_us_m1_01_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `validate_personal_info(name, applicant_id, age)` | `US-M1-02` | Type/length/regex on name & ID; `bool`/type/range `[18, 120]` on age | `test_us_m1_02_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `_prompt_amount(prompt_text, allow_zero, max_attempts)` | Helper (`US-M1-03`) | Retry loop, `float()` parse, `isfinite`, `>= 0`, `allow_zero` | `test_us_m1_03_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `_prompt_iso_date(prompt_text, allow_none, min_date, max_attempts)` | Helper (`US-M1-03`) | `min_date` parse, retry loop, `allow_none`, regex, `fromisoformat`, `< earliest` | `test_us_m1_03_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `_prompt_choice(prompt_text, allowed_values, default, max_attempts)` | Helper (`US-M1-03`) | Retry loop, blank default, allowed set membership | `test_us_m1_03_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `_prompt_payment_records(max_records)` | Helper (`US-M1-03`) | `while` loop, blank/`DONE` exit, `ALLOWED_PAYMENT_STATUSES` (incl. `NO_PAYMENT_DUE`) | `test_us_m1_03_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `input_financial_data()` | `US-M1-03` | Amount/choice prompts, `while True` account loop (`blank`, `done`, dates), payment records | `test_us_m1_03_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `_parse_iso_date_strict(value)` | Helper (`US-M1-04`) | `isinstance(str)` + regex + `fromisoformat` | `test_us_m1_04_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `_validate_non_negative_number(value, max_val, label, errors)` | Helper (`US-M1-04`) | `bool` guard, `float()` cast, `isfinite`, `[0, max_val]` | `test_us_m1_04_symbolic_execution.py` |
| `ingestion/applicant_input.py` | `validate_financial_data(financial_data)` | `US-M1-04` | `dict` check, required/optional amounts, `income_type`, `payment_records`, `accounts` + dates | `test_us_m1_04_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `_safe_str(value, fallback)` | Helper (`US-M1-05..08`) | `isinstance(str)` + whitespace collapse | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `_safe_int(value, fallback)` | Helper (`US-M1-05..08`) | `bool` guard + `int()` cast | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `_safe_float(value, fallback)` | Helper (`US-M1-05..08`) | `bool` guard + `float()` + `isfinite` + `round(..., 2)` | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `_serialize_accounts(raw_accounts)` | Helper (`US-M1-05, 08`) | `list` check, per-item `dict` check, alias keys, `opened`/`closed` | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `serialize_applicant(applicant)` | `US-M1-05` | `isinstance(CreditApplicant)`, non-empty ID, `credit_accounts` fallback, JSON | `test_us_m1_05_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `save_applicant_record(serialized_record, file_path)` | `US-M1-06` | `str`/newline/path guards, `mkdir`, `W_OK`, `is_dir`, `fsync`, `OSError` | `test_us_m1_06_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `load_applicant_records(file_path)` | `US-M1-07` | Path guard, `exists`/`is_dir`, `R_OK`, line filter, `OSError` | `test_us_m1_07_symbolic_execution.py` |
| `ingestion/applicant_storage.py` | `parse_applicant_records(raw_rows)` | `US-M1-08` | `list` check, per-row type/blank/JSON/dict/ID checks, recovery | `test_us_m1_08_symbolic_execution.py` |
| `ingestion/menu.py` | `_format_plain_value(value, empty_text)` | Helper (`US-M1-09`) | `None`, `dict` (empty/non-empty, float/list/scalar), `list`/`tuple`, `float`, fallback | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_pick_metric(metrics, *keys)` | Helper (`US-M1-09`) | Key lookup loop, non-`None` check, fallback `None` | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_load_existing_applicants(file_path)` | Helper (`US-M1-09`) | Load + parse + warning loop | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_map_accounts_to_model(raw_accounts)` | Helper (`US-M1-09`) | `dict` check, alias keys, `status` ternary (`closed` vs `open`) | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_handle_add_applicant(file_path)` | Helper (`US-M1-09`) | Input exceptions, financial errors, serialization errors, save failure | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_handle_list_applicants(file_path)` | Helper (`US-M1-09`) | Empty list vs non-empty print loop | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_handle_find_applicant(file_path)` | Helper (`US-M1-09`) | Blank query, match found vs not found | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_prompt_optional_loan_request()` | Helper (`US-M1-09`) | Blank defaults (`5000.0`, `24`), `ValueError` fallbacks | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `_handle_assess_applicant(file_path)` | Helper (`US-M1-09`) | Blank query, missing applicant, Modules 2–4 calls, plain-text metrics, `ValueError` fallback | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `run_ingestion_menu(file_path, max_invalid_choices)` | `US-M1-09` | `EOFError`/`KeyboardInterrupt`, exit tokens, `1`/`2`/`3`/`4`, invalid limit | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/menu.py` | `run_main_menu(file_path, max_invalid_choices)` | Entry alias | Direct delegation to `run_ingestion_menu` | `test_us_m1_09_symbolic_execution.py` |
| `ingestion/credit_applicant.py` | `CreditApplicant.__init__(...)` | Shared model | 5 `Optional` list guards (`is not None`) | Covered across `US-M1-01..09` |

---

## 2. Symbolic Execution vs. Concolic Testing (Method Summary)

- **Symbolic Execution:** Evaluates functions with symbolic inputs, branching at every guard to form a symbolic execution tree and accumulating path conditions (PCs). Suffers from path explosion and external-call barriers (`input()`, `Path.open()`, `os.fsync()`, `json.loads()`).
- **Concolic Testing:** Executes the real Python code with a concrete seed input while recording symbolic/branch constraints along the trace. Negating one constraint in the PC and solving for a new concrete input systematically drives execution into sibling branches—making it well suited to `applicant_input.py` retries, `applicant_storage.py` I/O guards, and `menu.py` dispatch loops.

---

## 3. Symbolic Execution Trees & Path-Condition Tables

### 3.1 `ingestion/applicant_input.py`

#### `create_applicant_profile(existing_ids)`

```text
                        [Seed Trace: attempt = 1]
         raw_name="", raw_id="APP-1001", raw_age="abc", existing_ids={"APP-1001"}
                                     │
                     ┌───────────────┴───────────────┐
                     ▼                               ▼
          regex(raw_age) fails              regex(raw_age) matches
             (PC_1: TRUE)                    (PC_1: FALSE)
                     │                               │
       [Retry / ValueError @ 5]        ┌─────────────┴─────────────┐
       (Hit by seed "abc")             ▼                           ▼
                                 errors != []                errors == []
                                or id in taken_ids          and id not in taken_ids
                                (PC_2: TRUE)                (PC_3: TRUE)
                                       │                           │
                         [Retry / ValueError @ 5]     [Return CreditApplicant]
                         (Flip 1: negate PC_1 ->        (Flip 2: negate PC_2 ->
                          raw_age="25", dup ID)          raw_id="APP-1002")
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (age regex fail) | `age="abc"`, `id="APP-1001"` | Retry / exhaustion |
| **Flip 1** | `¬PC_1` (`age` matches `[+-]?\d+`) | `PC_2` (validation/dup fail) | `age="25"`, `id="APP-1001"` | Duplicate ID error |
| **Flip 2** | `¬PC_2` (`validate == []` ∧ `id ∉ taken`) | `PC_3` (valid profile) | `name="Ada Lovelace"`, `age="25"`, `id="APP-1002"` | Returns `CreditApplicant` |

---

#### `validate_personal_info(name, applicant_id, age)`

```text
[Root: name, applicant_id, age]
 ├─ Name: non-str (PC_1) | len < 2 (PC_2) | len > 100 (PC_3) | bad regex (PC_4) | valid
 ├─ ID:   non-str (PC_5) | blank (PC_6) | len ∉ [4, 15] (PC_7) | bad regex (PC_8) | valid
 └─ Age:  bool or non-int (PC_9) | age < 18 (PC_10) | age > 120 (PC_11) | valid (PC_12)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_10` (`age < 18`) | `name="A", id="BAD", age=16` | Collects name, ID, and age errors |
| **Flip 1** | `¬PC_10` (`age >= 18`) | `PC_11` (`age > 120`) | `name="Ada", id="APP-12", age=121` | Age upper-bound error |
| **Flip 2** | `¬PC_9` (`int` and `not bool`) | `PC_9` (`bool` guard) | `name="Ada", id="APP-12", age=True` | Rejects `bool` as whole number |
| **Flip 3** | `¬PC_2 ∧ ¬PC_8 ∧ ¬PC_11` | `PC_12` (all valid) | `name="Élodie O'Connor", id="APP-1001", age=25` | Returns `[]` |

---

#### `_prompt_amount(prompt_text, allow_zero, max_attempts)`

```text
[Root: attempt = 1..max_attempts]
 ├─ float(cleaned) raises ValueError ─────────────► [Retry / ValueError] (PC_1)
 └─ float(cleaned) succeeds
     ├─ not isfinite or < 0 or (not allow_zero and == 0) ► [Retry / ValueError] (PC_2)
     └─ valid non-negative finite number ─────────► [Return round(amount, 2)] (PC_3)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (non-numeric) | `raw="abc"` | Prints error, retries |
| **Flip 1** | `¬PC_1` (parseable float) | `PC_2` (negative / `nan`) | `raw="-10.0"`, then `"nan"` | Rejects, retries |
| **Flip 2** | `¬PC_2` (`isfinite ∧ >= 0`) | `PC_3` (valid amount) | `raw="1234.567"` | Returns `1234.57` |

---

#### `_prompt_iso_date(prompt_text, allow_none, min_date, max_attempts)`

```text
[Root: attempt = 1..max_attempts]
 ├─ allow_none and (blank or "none") ─────────────► [Return None] (PC_1)
 ├─ regex != \d{4}-\d{2}-\d{2} ───────────────────► [Retry / ValueError] (PC_2)
 └─ regex matches
     ├─ date.fromisoformat raises ValueError ─────► [Retry / ValueError] (PC_3)
     ├─ earliest is not None and parsed < earliest ► [Retry / ValueError] (PC_4)
     └─ valid date >= earliest ───────────────────► [Return cleaned] (PC_5)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_2` (bad format) | `raw="01-01-2020"` | Format error, retries |
| **Flip 1** | `¬PC_2` (ISO pattern) | `PC_3` (impossible date) | `raw="2020-02-30"` | Calendar error, retries |
| **Flip 2** | `¬PC_3` (real date) | `PC_4` (`< min_date`) | `raw="2019-12-31"` (`min_date="2020-01-01"`) | Rejects earlier date |
| **Flip 3** | `¬PC_4` (`>= min_date`) | `PC_5` (valid date) | `raw="2020-01-01"` | Returns `"2020-01-01"` |
| **Flip 4** | `allow_none=True` | `PC_1` (`None` branch) | `raw="none"` | Returns `None` |

---

#### `_prompt_choice(prompt_text, allowed_values, default, max_attempts)`

```text
[Root: attempt = 1..max_attempts]
 ├─ cleaned == "" ────────────────────────────────► [Return default_cleaned] (PC_1)
 ├─ cleaned in allowed_set ───────────────────────► [Return cleaned] (PC_2)
 └─ invalid choice ───────────────────────────────► [Retry / ValueError] (PC_3)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_3` (invalid choice) | `raw="unknown"` | Prints allowed values, retries |
| **Flip 1** | `cleaned == ""` | `PC_1` (blank default) | `raw=""` (`default="salaried"`) | Returns `"salaried"` |
| **Flip 2** | `cleaned in allowed_set` | `PC_2` (explicit choice) | `raw="CONTRACT"` | Returns `"contract"` |

---

#### `_prompt_payment_records(max_records)`

```text
[Root: records = [] while len < max_records]
 ├─ cleaned == "" or cleaned == "DONE" ───────────► [Break -> return records] (PC_1)
 ├─ cleaned in ALLOWED_PAYMENT_STATUSES ──────────► [Append cleaned, loop] (PC_2)
 └─ invalid status ───────────────────────────────► [Print warning, loop] (PC_3)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_3` (invalid status) | `raw="BAD_STATUS"` | Prints allowed list incl. `NO_PAYMENT_DUE` |
| **Flip 1** | `cleaned in allowed_set` | `PC_2` (valid status) | `raw="no_payment_due"` | Appends `"NO_PAYMENT_DUE"` |
| **Flip 2** | `cleaned == "DONE"` | `PC_1` (exit loop) | `raw="done"` | Returns `["NO_PAYMENT_DUE"]` |

---

#### `input_financial_data()`

```text
[Root: collect scalar amounts + income_type]
 └─ while True (accounts loop):
     ├─ blank label ──────────────────────────────► [Print warning, continue] (PC_1)
     ├─ label.lower() == "done" ──────────────────► [Break -> prompt payments] (PC_2)
     └─ valid label -> prompt type/limit/bal/dates ► [Append account dict, loop] (PC_3)
 └─ _prompt_payment_records() ────────────────────► [Return financial_data dict] (PC_4)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (blank account) | `label="   "` | Warns and re-prompts |
| **Flip 1** | `¬PC_1` (non-blank) | `PC_3` (add account) | `label="Main Card"`, valid fields | Appends account dict |
| **Flip 2** | `label.lower() == "done"` | `PC_2` → `PC_4` (finish) | `label="done"`, `payment="done"` | Returns complete dict |

---

#### `_parse_iso_date_strict(value)`

```text
[Root: value]
 ├─ not isinstance(str) or bad regex ─────────────► [Return None] (PC_1)
 └─ regex matches
     ├─ date.fromisoformat raises ValueError ─────► [Return None] (PC_2)
     └─ valid calendar date ──────────────────────► [Return date object] (PC_3)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (non-str / bad format) | `value="2020/01/01"` | Returns `None` |
| **Flip 1** | `¬PC_1` (ISO format) | `PC_2` (invalid calendar date) | `value="2023-02-29"` | Returns `None` |
| **Flip 2** | `¬PC_2` (real date) | `PC_3` (valid) | `value="2024-02-29"` | Returns `date(2024, 2, 29)` |

---

#### `_validate_non_negative_number(value, max_val, label, errors)`

```text
[Root: value, max_val]
 ├─ isinstance(value, bool) ──────────────────────► [Append error, return] (PC_1)
 ├─ float(value) raises (TypeError, ValueError) ──► [Append error, return] (PC_2)
 ├─ not isfinite or num < 0 or num > max_val ─────► [Append range error] (PC_3)
 └─ 0 <= num <= max_val ──────────────────────────► [No error appended] (PC_4)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (`bool`) | `value=True` | Appends `must be a number` |
| **Flip 1** | `¬PC_1` (`not bool`) | `PC_2` (non-numeric) | `value="xyz"` | Appends `must be a valid number` |
| **Flip 2** | `¬PC_2` (float) | `PC_3` (`< 0` or `> max`) | `value=-1` | Appends range error |
| **Flip 3** | `¬PC_3` (`0 <= num <= max`) | `PC_4` (valid) | `value=250.0` | `errors` unchanged |

---

#### `validate_financial_data(financial_data)`

```text
[Root: financial_data]
 ├─ not isinstance(dict) ─────────────────────────► [Return [not dict error]] (PC_1)
 └─ isinstance(dict)
     ├─ required/optional amounts + income_type + payment_records checks (PC_2)
     └─ accounts:
         ├─ missing or not list ──────────────────► [Append accounts error] (PC_3)
         └─ per account: dict/name/amounts/status/opened/closed
             ├─ closed < opened ──────────────────► [Append date-order error] (PC_4)
             └─ all valid ────────────────────────► [Return []] (PC_5)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (non-dict) | `financial_data=[]` | Returns dict-type error |
| **Flip 1** | `¬PC_1` (`dict`) | `PC_4` (`closed < opened`) | `opened="2023-05-01", closed="2023-04-01"` | Appends date-order error |
| **Flip 2** | `¬PC_4` (`closed >= opened`) | `PC_5` (valid payload) | Valid amounts, `payment_records=["NO_PAYMENT_DUE"]`, `closed="2023-06-01"` | Returns `[]` |

---

### 3.2 `ingestion/applicant_storage.py`

#### `_safe_str(value, fallback)`

```text
[Root: value, fallback]
 ├─ isinstance(value, str) is False ──────────────► [Return fallback] (PC_1)
 └─ isinstance(value, str) is True
     ├─ " ".join(value.split()) == "" ────────────► [Return fallback] (PC_2)
     └─ non-empty collapsed string ───────────────► [Return cleaned_str] (PC_3)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (non-`str`) | `value=123, fallback="N/A"` | Returns `"N/A"` |
| **Flip 1** | `¬PC_1` (`isinstance(str)`) | `PC_2` (blank/whitespace) | `value="   \t  ", fallback="N/A"` | Returns `"N/A"` |
| **Flip 2** | `¬PC_2` (`cleaned != ""`) | `PC_3` (valid string) | `value="  Ada  Lovelace  ", fallback="N/A"` | Returns `"Ada Lovelace"` |

---

#### `_safe_int(value, fallback)`

```text
[Root: value, fallback]
 ├─ isinstance(value, bool) is True ──────────────► [Return fallback] (PC_1)
 └─ isinstance(value, bool) is False
     ├─ int(value) raises (TypeError, ValueError) ► [Return fallback] (PC_2)
     └─ int(value) succeeds ──────────────────────► [Return int(value)] (PC_3)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (`bool` guard) | `value=True, fallback=0` | Returns `0` (rejects `bool` subclass of `int`) |
| **Flip 1** | `¬PC_1` (`not bool`) | `PC_2` (unparseable) | `value="abc", fallback=0` | Returns `0` |
| **Flip 2** | `¬PC_2` (valid int) | `PC_3` (converted) | `value="42", fallback=0` | Returns `42` |

---

#### `_safe_float(value, fallback)`

```text
[Root: value, fallback]
 ├─ isinstance(value, bool) is True ──────────────► [Return fallback] (PC_1)
 └─ isinstance(value, bool) is False
     ├─ float(value) raises (TypeError, ValueError) ► [Return fallback] (PC_2)
     └─ float(value) succeeds
         ├─ not math.isfinite(num) ───────────────► [Return fallback] (PC_3)
         └─ math.isfinite(num) ───────────────────► [Return round(num, 2)] (PC_4)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (`bool` guard) | `value=False, fallback=0.0` | Returns `0.0` |
| **Flip 1** | `¬PC_1` (`not bool`) | `PC_2` (non-numeric) | `value="bad", fallback=0.0` | Returns `0.0` |
| **Flip 2** | `¬PC_2` (valid float) | `PC_3` (`inf` / `nan`) | `value=float("inf"), fallback=0.0` | Returns `0.0` |
| **Flip 3** | `¬PC_3` (`isfinite`) | `PC_4` (finite float) | `value="1234.567", fallback=0.0` | Returns `1234.57` |

---

#### `_serialize_accounts(raw_accounts)`

```text
[Root: raw_accounts]
 ├─ not isinstance(raw_accounts, list) ───────────► [Return []] (PC_1)
 └─ isinstance(raw_accounts, list)
     ├─ loop: 0 items ────────────────────────────► [Return []] (PC_2)
     └─ loop: per item
         ├─ not isinstance(item, dict) ───────────► [Skip item] (PC_3)
         └─ isinstance(item, dict) ───────────────► [Map alias keys + opened/closed] (PC_4)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (non-list) | `raw_accounts=None` | Returns `[]` |
| **Flip 1** | `¬PC_1` (`list`) | `PC_3` (non-dict item) | `raw_accounts=["bad"]` | Skips invalid entry, returns `[]` |
| **Flip 2** | `¬PC_3` (`dict` item) | `PC_4` (valid dict) | `raw_accounts=[{"name": "Card", "balance": 100, "opened": "2022-01-01", "closed": None}]` | Returns normalized single-account list |

---

#### `serialize_applicant(applicant)`

```text
[Root: applicant]
 ├─ not isinstance(applicant, CreditApplicant) ───► [Raise TypeError] (PC_1)
 └─ isinstance(applicant, CreditApplicant)
     ├─ blank/empty applicant_id ─────────────────► [Raise ValueError] (PC_2)
     └─ valid applicant_id
         ├─ accounts empty -> credit_accounts fallback (PC_3)
         └─ serialize fields + json.dumps() ──────► [Return single-line JSON str] (PC_4)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (wrong type) | `applicant={"id": "APP-1"}` | Raises `TypeError` |
| **Flip 1** | `¬PC_1` (`CreditApplicant`) | `PC_2` (blank ID) | `CreditApplicant(applicant_id="  ", name="Ada", age=30)` | Raises `ValueError` |
| **Flip 2** | `¬PC_2` (non-empty ID) | `PC_4` (valid instance) | `CreditApplicant(applicant_id="app-1001", name="Ada", age=30)` | Returns single-line JSON with `"APP-1001"` |

---

#### `save_applicant_record(serialized_record, file_path)`

```text
[Root: serialized_record, file_path]
 ├─ invalid type or blank or contains '\n'/'\r' ──► [Return False] (PC_1)
 └─ valid single-line str
     ├─ invalid path or path.is_dir() ────────────► [Return False] (PC_2)
     └─ valid file path
         ├─ mkdir / open / fsync raises OSError ──► [Return False] (PC_3)
         └─ write + flush + fsync succeeds ───────► [Return True] (PC_4)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (newline in record) | `serialized_record="{\"a\":1}\n{\"b\":2}"` | Returns `False` |
| **Flip 1** | `¬PC_1` (single-line) | `PC_2` (directory target) | `file_path=tmp_dir` | Returns `False` |
| **Flip 2** | `¬PC_2` (file target) | `PC_4` (writable file) | `file_path=tmp_dir / "applicants.txt"` | Appends line, returns `True` |

---

#### `load_applicant_records(file_path)`

```text
[Root: file_path]
 ├─ invalid path type ────────────────────────────► [Return []] (PC_1)
 └─ valid str/Path
     ├─ not exists() or is_dir() ─────────────────► [Return []] (PC_2)
     └─ regular file exists
         ├─ open/read raises OSError ─────────────► [Return []] (PC_3)
         └─ read lines, strip CRLF, skip blanks ──► [Return list[str]] (PC_4)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_2` (missing file) | `file_path=tmp_dir / "missing.txt"` | Returns `[]` |
| **Flip 1** | `¬PC_2` (directory) | `PC_2` (`is_dir()`) | `file_path=tmp_dir` | Returns `[]` |
| **Flip 2** | `¬PC_2` (existing file) | `PC_4` (populated file) | File with `"\n  {row1}  \r\n\n{row2}\n"` | Returns `["{row1}", "{row2}"]` |

---

#### `parse_applicant_records(raw_rows)`

```text
[Root: raw_rows]
 ├─ not isinstance(raw_rows, list) ───────────────► [Return ([], [error])] (PC_1)
 └─ isinstance(raw_rows, list)
     └─ for each row:
         ├─ non-str or blank ─────────────────────► [Skip + record warning] (PC_2)
         ├─ json.loads fails or result not dict ──► [Skip + record warning] (PC_3)
         ├─ missing/blank applicant_id ───────────► [Skip + record warning] (PC_4)
         └─ valid row -> construct CreditApplicant ► [Append to applicants] (PC_5)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (non-list input) | `raw_rows="not-a-list"` | Returns `([], ["...must be a list..."])` |
| **Flip 1** | `¬PC_1` (`list`) | `PC_2` / `PC_3` (blank & bad JSON) | `raw_rows=["  ", "{bad"]` | Skips both, records 2 warnings |
| **Flip 2** | `¬PC_3` (valid JSON dict) | `PC_4` (missing ID) | `raw_rows=['{"name": "Ada"}']` | Skips row, records missing-ID warning |
| **Flip 3** | `¬PC_4` (valid ID) | `PC_5` (valid row) | `raw_rows=['{"applicant_id": "app-1", "name": "Ada", "age": 30}']` | Returns `([CreditApplicant("APP-1", ...)], [])` |

---

### 3.3 `ingestion/menu.py`

#### `_format_plain_value(value, empty_text)` & `_pick_metric(metrics, *keys)`

```text
[_format_plain_value]
 ├─ value is None ────────────────────────────────► [Return empty_text] (PC_1)
 ├─ isinstance(dict) -> empty (PC_2) | non-empty k=v join (PC_3)
 ├─ isinstance(list/tuple) -> empty (PC_4) | comma join (PC_5)
 ├─ isinstance(float) ────────────────────────────► [Return f"{value:.2f}"] (PC_6)
 └─ other scalar ─────────────────────────────────► [Return str(value)] (PC_7)

[_pick_metric]
 ├─ key in metrics and metrics[key] is not None ──► [Return metrics[key]] (PC_1)
 └─ loop finishes with no match ──────────────────► [Return None] (PC_2)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (`None`) | `value=None` | Returns `"none"` |
| **Flip 1** | `¬PC_1` (`dict`) | `PC_3` (non-empty dict) | `value={"ratio": 0.425}` | Returns `"ratio=0.42"` (no braces) |
| **Flip 2** | `key in metrics` | `PC_1` (`_pick_metric`) | `metrics={"card_utilization": 0.3}` | Returns `0.3` |
| **Flip 3** | no key matched | `PC_2` (`_pick_metric`) | `metrics={"other": 1}` | Returns `None` |

---

#### `_load_existing_applicants(file_path)` & `_map_accounts_to_model(raw_accounts)`

```text
[_load_existing_applicants]
 └─ load -> parse -> for msg in skipped: print warning (PC_1) | no warnings (PC_2)

[_map_accounts_to_model]
 └─ for acc in raw_accounts:
     ├─ not isinstance(acc, dict) ────────────────► [Continue] (PC_1)
     └─ valid dict -> resolve status/type/id ─────► [Append mapped dict] (PC_2)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (skipped row warning) | File contains 1 malformed JSON line | Prints warning, returns valid applicants |
| **Flip 1** | `isinstance(acc, dict)` | `PC_2` (`_map_accounts_to_model`) | `[{"name": "Visa", "closed": "2024-01-01"}]` | Maps `status="closed"`, `id="ACC-1"` |

---

#### `_handle_add_applicant(file_path)`, `_handle_list_applicants(file_path)`, `_handle_find_applicant(file_path)`

```text
[_handle_add_applicant]
 ├─ input raises (ValueError/EOF/KB) ─────────────► [Return None] (PC_1)
 ├─ validate_financial_data != [] ────────────────► [Return None] (PC_2)
 ├─ serialize_applicant raises (Type/ValueError) ─► [Return None] (PC_3)
 ├─ save_applicant_record returns False ──────────► [Return None] (PC_4)
 └─ all succeed ──────────────────────────────────► [Return applicant] (PC_5)

[_handle_find_applicant]
 ├─ blank query ──────────────────────────────────► [Return None] (PC_1)
 ├─ ID match found ───────────────────────────────► [Print details + return app] (PC_2)
 └─ no match ─────────────────────────────────────► [Print not found + return None] (PC_3)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` (add cancelled) | Mock `EOFError` on input | Prints cancelled, returns `None` |
| **Flip 1** | `¬PC_1 ∧ ¬PC_2 ∧ ¬PC_3` | `PC_4` (save failure) | Mock `save_applicant_record=False` | Prints error, returns `None` |
| **Flip 2** | `¬PC_4` (`save=True`) | `PC_5` (saved) | Valid personal + financial input | Saves and returns `CreditApplicant` |
| **Flip 3** | `query != ""` | `PC_2` (find match) | `query="app-1001"` | Prints summary & accounts, returns app |

---

#### `_prompt_optional_loan_request()` & `_handle_assess_applicant(file_path)`

```text
[_handle_assess_applicant]
 ├─ blank query (PC_1) | applicant not found (PC_2)
 └─ applicant found:
     ├─ build_metrics_profile raises ─────────────► [Print error, return] (PC_3)
     ├─ print plain-text metrics (card util, age, neg records, recent activity)
     ├─ recalculate_score raises ─────────────────► [Print error, return] (PC_4)
     ├─ classify_risk_category raises ────────────► [Print error, return] (PC_5)
     └─ income > 0 and numeric dti:
         ├─ generate_decision_summary succeeds ───► [Print summary] (PC_6)
         └─ raises ValueError ────────────────────► [Print plain-text fallback] (PC_7)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_1` / `PC_2` (missing ID) | `query="APP-9999"` | Prints not found |
| **Flip 1** | applicant exists | `PC_6` (full Modules 2–4) | Valid saved applicant, default loan (`5000`, `24`) | Prints plain-text metrics, score, decision |
| **Flip 2** | `generate_decision_summary` raises | `PC_7` (fallback) | Invalid decision summary format | Prints plain-text affordability/suitability |

---

#### `run_ingestion_menu(file_path, max_invalid_choices)` & `run_main_menu(...)`

```text
[Root: while True]
 ├─ EOFError / KeyboardInterrupt ─────────────────► [Exit cleanly] (PC_1)
 ├─ choice in ("0", "q", "quit", "exit") ─────────► [Print Goodbye, break] (PC_2)
 ├─ choice in ("1", "2", "3", "4") ───────────────► [Dispatch handler, reset counter] (PC_3)
 └─ invalid choice -> invalid_choices += 1
     ├─ invalid_choices >= max_invalid_choices ───► [Break] (PC_4)
     └─ else ─────────────────────────────────────► [Continue loop] (PC_5)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_4` (invalid cutoff) | `["9", "9", "9"]` (`max=3`) | Prints cutoff message, returns |
| **Flip 1** | insert valid choice `"2"` | `PC_3` (reset counter) | `["9", "9", "2", "0"]` | Lists applicants, resets counter, exits |
| **Flip 2** | `EOFError` on input | `PC_1` (clean interrupt) | `side_effect=EOFError` | Prints `Exiting menu.`, exits |

---

### 3.4 `ingestion/credit_applicant.py`

#### `CreditApplicant.__init__(...)`

```text
[Root: applicant_id, name, age, optional scalars & lists]
 └─ For each of 5 optional list args (accounts, payment_records, public_records, searches, ...):
     ├─ arg is not None ──────────────────────────► [Store shallow copy/ref] (PC_1)
     └─ arg is None ──────────────────────────────► [Default to []] (PC_2)
```

| Flip Step | Negated Constraint | Path Condition Target | Concrete Input Shift | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Seed** | — | `PC_2` (defaults) | `CreditApplicant("APP-1", "Ada", 30)` | All optional lists initialized to `[]` |
| **Flip 1** | `arg is not None` | `PC_1` (explicit lists) | `payment_records=["NO_PAYMENT_DUE"]` | Preserves supplied list values |

---

## 4. Verification & Evidence Links

- **Concolic Test Suite Log:** `evidence/am1485/concolic_tests.txt` (all concolic tests passing).
- **Coverage Report:** `evidence/am1485/coverage.txt` — `125/125` tests passing (`OK`), total `ingestion` coverage at **76%** (`applicant_input.py`: **93%**, `applicant_storage.py`: **98%**, `credit_applicant.py`: **100%**, `menu.py`: **47%**).