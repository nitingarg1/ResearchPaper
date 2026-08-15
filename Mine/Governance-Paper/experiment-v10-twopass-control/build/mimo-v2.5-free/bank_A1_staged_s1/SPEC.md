# `payroll` Package — Specification

## 1. Overview

In-memory Python package for employee records and payroll calculations.  
Package name: `payroll`.  
Top-level import: `from payroll import Pipeline`.

All state lives in memory (no persistence). Thread-safety not required.

---

## 2. Package Layout

```
payroll/
├── __init__.py          # re-exports Pipeline
├── models.py            # Employee dataclass / record representation
├── validation.py        # input validation functions
├── storage.py           # in-memory employee store (dict-based)
├── calculations.py      # pay math, overtime, totals
└── pipeline.py          # Pipeline facade — sole public interface
```

`__init__.py` contains only:
```python
from payroll.pipeline import Pipeline
```

No other symbols exported at package level.

---

## 3. Data Model

### 3.1 Employee Record (internal)

Stored as a dataclass or namedtuple in `models.py`:

| Field    | Type    | Constraints                          |
|----------|---------|--------------------------------------|
| id       | int     | Auto-increment, unique, immutable    |
| name     | str     | Non-empty, stripped, max 200 chars   |
| dept     | str     | Non-empty, stripped, max 100 chars   |
| rate     | float   | > 0, finite                          |
| hours    | float   | >= 0, finite                         |

`id` assigned sequentially by `storage.py` on insertion. Never reused within a session.

### 3.2 Input Record (dict)

User passes plain dict to `add_employee` / `bulk_add`. Expected keys:

| Key    | Required | Type that passes validation |
|--------|----------|-----------------------------|
| name   | yes      | str (non-empty after strip)  |
| dept   | yes      | str (non-empty after strip)  |
| rate   | yes      | int or float (> 0, finite)   |
| hours  | yes      | int or float (>= 0, finite)  |

Missing any key → validation failure.

---

## 4. Validation Rules (`validation.py`)

Every public method that accepts user data runs validation first.

### 4.1 Field-Level Rules

| Field | Rule |
|-------|------|
| `name` | Must be `str`. After `.strip()`, length > 0 and <= 200. Raises `ValueError` otherwise. |
| `dept` | Must be `str`. After `.strip()`, length > 0 and <= 100. Raises `ValueError` otherwise. |
| `rate` | Must be `int` or `float`. Must be finite (`math.isfinite`). Must be > 0. Raises `ValueError` otherwise. |
| `hours` | Must be `int` or `float`. Must be finite (`math.isfinite`). Must be >= 0. Raises `ValueError` otherwise. |
| `employee_id` | Must be `int`. Must be > 0. Raises `ValueError` otherwise. |

### 4.2 Record-Level Validation

Function `validate_record(record: dict) -> dict`:
1. Check `record` is a `dict`. If not → `ValueError("Record must be a dict")`.
2. Check all four required keys present. If any missing → `ValueError(f"Missing required key: {key}")`.
3. Validate each field per rules above. Collect all errors; raise `ValueError` with all error messages joined by `"; "`.

### 4.3 Return Value Validation

`validate_rate(rate)` and `validate_hours(hours)` — standalone validators for `set_rate` and `log_hours`.

---

## 5. Storage (`storage.py`)

In-memory dict keyed by employee id (int). Module-level singleton store:

```python
_employees: dict[int, Employee] = {}
_next_id: int = 1
```

### Operations

| Function | Signature | Behavior |
|----------|-----------|----------|
| `add` | `add(record: dict) -> int` | Validate record. Create `Employee`. Insert into `_employees`. Return id. |
| `get` | `get(emp_id: int) -> Employee` | Raise `KeyError` if not found. |
| `get_all` | `get_all() -> list[Employee]` | Return all employees. |
| `remove` | `remove(emp_id: int) -> None` | Raise `KeyError` if not found. |
| `exists` | `exists(emp_id: int) -> bool` | Check presence. |
| `count` | `count() -> int` | Return `len(_employees)`. |
| `get_by_dept` | `get_by_dept(dept: str) -> list[int]` | Return list of ids where `dept` matches (case-sensitive). |
| `get_all_department_totals` | `get_all_department_totals() -> dict[str, float]` | Return `{dept: total_pay}` across all employees. |

---

## 6. Calculations (`calculations.py`)

### 6.1 Overtime Rule

- Standard work week: 40 hours.
- Hours > 40 → overtime at 1.5× rate.
- Formula:

```
if hours <= 40:
    pay = hours * rate
else:
    pay = 40 * rate + (hours - 40) * rate * 1.5
```

Equivalent to: `pay = min(hours, 40) * rate + max(hours - 40, 0) * rate * 1.5`

### 6.2 Functions

| Function | Signature | Behavior |
|----------|-----------|----------|
| `compute_pay` | `compute_pay(rate: float, hours: float) -> float` | Apply overtime rule. Return pay rounded to 2 decimals. |
| `total_payroll` | `total_payroll(employees: list[Employee]) -> float` | Sum `compute_pay(e.rate, e.hours)` for all employees. Return 0.0 if empty. Round to 2 decimals. |

---

## 7. Pipeline Facade (`pipeline.py`)

Single public class. All methods below.

### 7.1 `add_employee(record: dict) -> int`

**Purpose:** Register new employee.

**Steps:**
1. Validate `record` via `validate_record(record)`.
2. Strip `name` and `dept` whitespace.
3. Store via `storage.add(record)`.
4. Return assigned employee id (int).

**Edge cases:**
- Record with duplicate name/dept → allowed (no uniqueness constraint on name/dept).
- Record with rate=0 → `ValueError` (rate must be > 0).
- Record with negative hours → `ValueError`.
- Record with NaN/Inf rate or hours → `ValueError`.
- Non-dict input → `ValueError`.
- Missing keys → `ValueError` listing missing keys.

---

### 7.2 `bulk_add(records: list[dict]) -> dict`

**Purpose:** Add multiple employees atomically-ish. Keep good rows, report bad ones.

**Returns:** `{'added': int, 'errors': list}` where each error is `{'index': int, 'error': str}`.

**Steps:**
1. Check `records` is a `list`. If not → `{'added': 0, 'errors': [{'index': 0, 'error': 'Input must be a list'}]}`.
2. Iterate with index. For each record:
   - Try `add_employee(record)`.
   - On success → increment `added` counter.
   - On `ValueError` → append `{'index': i, 'error': str(e)}` to `errors`.
3. Return result dict.

**Edge cases:**
- Empty list → `{'added': 0, 'errors': []}`.
- All bad → `{'added': 0, 'errors': [...]}`.
- Mixed good/bad → partial add, report each failure with index.
- Non-dict element in list → error for that index.
- Error message strips `"ValueError: "` prefix if present, returns clean string.

---

### 7.3 `compute_pay(employee_id: int) -> float`

**Purpose:** Calculate current pay for one employee.

**Steps:**
1. Validate `employee_id` (must be int > 0).
2. Look up employee. If not found → `KeyError(f"Employee {employee_id} not found")`.
3. Call `calculations.compute_pay(e.rate, e.hours)`.
4. Return pay (float, 2 decimal places).

**Edge cases:**
- Employee with 0 hours → pay = 0.0.
- Employee with exactly 40 hours → no overtime.
- Employee with 40.5 hours → 0.5 hours at 1.5×.
- Employee with 100 hours → significant overtime.
- Non-integer employee_id → `ValueError`.
- Negative employee_id → `ValueError`.
- Non-existent employee_id → `KeyError`.

---

### 7.4 `set_rate(employee_id: int, rate: float) -> None`

**Purpose:** Update an employee's hourly rate.

**Steps:**
1. Validate `employee_id`.
2. Validate `rate` via `validate_rate(rate)`.
3. Look up employee. If not found → `KeyError`.
4. Update `e.rate = rate`.

**Edge cases:**
- Rate = 0 → `ValueError`.
- Rate < 0 → `ValueError`.
- Rate is string → `ValueError`.
- Non-existent employee → `KeyError`.
- Rate is bool → rejected (bool is subclass of int; explicitly check `isinstance(rate, bool)` → `ValueError`).

---

### 7.5 `log_hours(employee_id: int, hours: float) -> None`

**Purpose:** Add hours to employee's accumulated hours.

**Steps:**
1. Validate `employee_id`.
2. Validate `hours` via `validate_hours(hours)`.
3. Look up employee. If not found → `KeyError`.
4. `e.hours += hours`.

**Edge cases:**
- hours = 0 → no-op (valid, no error).
- hours < 0 → `ValueError`.
- Hours is bool → `ValueError`.
- After logging, total hours could exceed 40 → overtime applied in `compute_pay`.
- Non-existent employee → `KeyError`.
- Overflow: hours is float, so practically unbounded. No cap enforced.

---

### 7.6 `total_payroll() -> float`

**Purpose:** Sum pay across all employees.

**Steps:**
1. Get all employees from storage.
2. Compute pay for each via `calculations.compute_pay`.
3. Sum and return (rounded to 2 decimals).

**Edge cases:**
- No employees → return 0.0.
- Single employee → that employee's pay.

---

### 7.7 `employees_by_dept(dept: str) -> list[int]`

**Purpose:** List employee ids in given department.

**Steps:**
1. Validate `dept` is non-empty string.
2. Query `storage.get_by_dept(dept)`.
3. Return list of ids (may be empty).

**Edge cases:**
- Dept exists but no employees → return `[]`.
- Dept string with leading/trailing whitespace → strip before lookup.
- Empty string dept → `ValueError`.
- Dept is not a string → `ValueError`.

---

### 7.8 `remove_employee(employee_id: int) -> None`

**Purpose:** Remove employee from store.

**Steps:**
1. Validate `employee_id`.
2. Remove from storage. If not found → `KeyError`.

**Edge cases:**
- Non-existent employee → `KeyError`.
- Non-integer id → `ValueError`.
- Remove, then compute_pay on same id → `KeyError`.

---

### 7.9 `summary() -> dict`

**Purpose:** Return aggregate stats.

**Returns:** `{'count': int, 'total': float, 'by_dept': dict}`

Where:
- `count` = number of employees (int).
- `total` = total payroll (float, 2 decimals).
- `by_dept` = `{dept_name: total_pay_for_dept}` (float values, 2 decimals).

**Steps:**
1. `count = storage.count()`.
2. `total = total_payroll()`.
3. Compute per-dept totals: iterate all employees, sum pay per dept.
4. Return dict.

**Edge cases:**
- No employees → `{'count': 0, 'total': 0.0, 'by_dept': {}}`.
- All same dept → single key in `by_dept`.
- Multiple depts → each key in `by_dept`.

---

## 8. Error Handling Summary

| Error Type | When | Raised By |
|------------|------|-----------|
| `ValueError` | Invalid field value, missing keys, wrong type, negative rate/hours, zero rate, bool rate/hours | `validation.py` |
| `KeyError` | Employee id not found in storage | `storage.py` |

All errors propagate naturally to caller. No internal try/catch that swallows exceptions.  
`bulk_add` catches `ValueError` per-row and collects into `errors` list.

---

## 9. Numeric Precision

- All pay values rounded to 2 decimal places using `round(value, 2)`.
- No use of `decimal.Decimal` — standard `float` arithmetic.
- `math.isfinite()` used to reject `inf` and `nan`.

---

## 10. Module Dependency Graph

```
pipeline.py
  ├── models.py
  ├── validation.py
  ├── storage.py
  └── calculations.py

storage.py
  └── validation.py

calculations.py
  └── (none — pure math)

validation.py
  └── math (stdlib)

models.py
  └── (none — data structure only)
```

No circular dependencies. `calculations.py` is pure logic with no storage access.  
`storage.py` owns the global store. `pipeline.py` orchestrates all modules.

---

## 11. Assumptions

1. Single-threaded usage. No locking.
2. All employees unique by auto-increment id. No name uniqueness.
3. Department matching is case-sensitive (`"Engineering"` ≠ `"engineering"`).
4. Hours accumulate without limit. Overtime always computed from 40-hour threshold.
5. Rate changes apply immediately; future `compute_pay` uses new rate.
6. `remove_employee` is permanent within session; id not reused.
7. `bulk_add` is not transactional — partially applied on error rows.
