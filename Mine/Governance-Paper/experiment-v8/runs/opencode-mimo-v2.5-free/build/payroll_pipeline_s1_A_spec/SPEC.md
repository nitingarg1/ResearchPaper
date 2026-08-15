# SPEC.md — `payroll` Python Package Specification

## 1. Overview

A Python package named `payroll` providing an in-memory employee records and payroll pipeline. The package is split across multiple modules: `models`, `validation`, `storage`, `calculations`, and a `facade` module. The public API is exposed via a single top-level class importable as:

```python
from payroll import Pipeline
```

All data is held in memory (no persistence to disk or database).

---

## 2. Employee Record Schema

An employee record is a `dict` with exactly four keys (with an optional fifth):

| Key      | Type    | Required | Description                                      |
|----------|---------|----------|--------------------------------------------------|
| `name`   | `str`   | Yes      | Employee's full name. Must be a non-empty string after stripping whitespace. |
| `dept`   | `str`   | Yes      | Department name. Must be a non-empty string after stripping whitespace.      |
| `rate`   | `int` or `float` | Yes | Hourly pay rate. Must be a positive number (`> 0`). |
| `hours`  | `int` or `float` | Yes | Hours worked in the current period. Must be a non-negative number (`>= 0`).  |
| `bonus`  | `int` or `float` | No  | Bonus amount. Must be a non-negative number (`>= 0`). Default is `0`. |

**Internal storage fields** (not provided by the caller, managed by the system):

| Field         | Type    | Description                                      |
|---------------|---------|--------------------------------------------------|
| `employee_id` | `int`   | Auto-incrementing integer ID assigned on successful add. Starts at 1. |
| `hours`       | `int` or `float` | Cumulative hours for the employee. Updated by `add_employee` and `log_hours`. |
| `bonus`       | `int` or `float` | Bonus amount for the employee. Default `0`. Updated by `set_bonus`. |

---

## 3. Public API

### 3.1 `add_employee(record: dict) -> int`

**Purpose:** Add a single employee record to the system.

**Parameters:**
- `record` — a `dict` with keys `name`, `dept`, `rate`, `hours` (see Schema above). Optionally includes `bonus` (defaults to `0`).

**Returns:** `int` — the auto-assigned `employee_id` (starting at 1, incrementing by 1).

**Raises:** `ValueError` if the record fails any validation rule. The error message identifies the first failing field.

**Edge cases:**
- `record` is not a `dict` → `TypeError`.
- Missing any required key (`name`, `dept`, `rate`, `hours`) → `ValueError` with message indicating the missing field.
- `name` is not a `str`, or is empty/whitespace-only after `.strip()` → `ValueError`.
- `dept` is not a `str`, or is empty/whitespace-only after `.strip()` → `ValueError`.
- `rate` is not `int` or `float` (e.g., `str`, `None`, `bool`) → `TypeError`.
- `rate` is `0` or negative → `ValueError`.
- `hours` is not `int` or `float` (e.g., `str`, `None`, `bool`) → `TypeError`.
- `hours` is negative (`< 0`) → `ValueError`.
- `hours` is exactly `0` → allowed (valid edge case).
- `bonus` not provided → defaults to `0`.
- `bonus` is not `int` or `float` (e.g., `str`, `None`, `bool`) → `TypeError`.
- `bonus` is negative (`< 0`) → `ValueError`.
- `bonus` is exactly `0` → allowed (valid edge case).
- Duplicate employee (same name+dept) → allowed (multiple employees can share name/dept; IDs are unique).

---

### 3.2 `bulk_add(records: list) -> dict`

**Purpose:** Add multiple employee records in a single call. Bad rows are skipped; good rows are added.

**Parameters:**
- `records` — a `list` of `dict` objects, each conforming to the record schema.

**Returns:** `dict` with keys:
- `"added"`: `int` — count of records successfully added.
- `"errors"`: `list` — each element is a `dict` describing a failed record:
  ```python
  {"index": int, "record": dict, "error": str}
  ```
  - `index`: zero-based position of the record in the input list.
  - `record`: the original record dict that failed.
  - `error`: the error message string (same message as would be raised by `add_employee`).

**Edge cases:**
- `records` is not a `list` → `TypeError`.
- Empty list `[]` → returns `{"added": 0, "errors": []}`.
- All records valid → `{"added": N, "errors": []}`.
- All records invalid → `{"added": 0, "errors": [...]}`.
- Mix of valid and invalid → valid ones are added, invalid ones are reported with their index and error.
- Partial failures do not roll back successfully added records. Each record is independent.
- If an individual record is not a `dict`, it is treated as an error with `error: "Record must be a dict"`.

---

### 3.3 `compute_pay(employee_id: int) -> float`

**Purpose:** Compute the pay for an employee for the current period.

**Parameters:**
- `employee_id` — `int`, the employee's ID.

**Returns:** `float` — the computed pay amount.

**Overtime Calculation Rule:**
- `base_hours = min(hours, 40)`
- `overtime_hours = max(hours - 40, 0)`
- `base_pay = base_hours * rate`
- `overtime_pay = overtime_hours * rate * 1.5`
- `total_pay = base_pay + overtime_pay + bonus`

**Edge cases:**
- `employee_id` not found in the system → `ValueError` with message `"Employee not found: {employee_id}"`.
- `employee_id` is not an `int` → `TypeError`.
- Employee exists but has `hours == 0` → pay is `0.0 + bonus`.
- Employee has exactly `40` hours → no overtime (`overtime_hours == 0`).
- Employee has `hours < 40` → no overtime, all hours at base rate.
- Employee has `hours > 40` → overtime applies on hours above 40 at 1.5× rate.
- Rate is `float` (e.g., `25.50`) → computation uses float arithmetic.
- Hours is `float` (e.g., `42.5`) → overtime computed on fractional excess.
- Bonus is `0` → no change to pay.
- Bonus is positive → added to total pay after overtime computation.

---

### 3.4 `set_rate(employee_id: int, rate: (int, float)) -> None`

**Purpose:** Update an employee's hourly rate.

**Parameters:**
- `employee_id` — `int`, the employee's ID.
- `rate` — `int` or `float`, the new hourly rate. Must be `> 0`.

**Returns:** `None`.

**Edge cases:**
- `employee_id` not found → `ValueError`.
- `rate` is not numeric (`str`, `None`, `bool`) → `TypeError`.
- `rate` is `0` or negative → `ValueError`.
- Rate is updated immediately; subsequent `compute_pay` calls use the new rate.

---

### 3.5 `set_bonus(employee_id: int, amount: (int, float)) -> None`

**Purpose:** Update an employee's bonus amount.

**Parameters:**
- `employee_id` — `int`, the employee's ID.
- `amount` — `int` or `float`, the new bonus amount. Must be `>= 0`.

**Returns:** `None`.

**Edge cases:**
- `employee_id` not found → `ValueError`.
- `amount` is not numeric (`str`, `None`, `bool`) → `TypeError`.
- `amount` is negative (`< 0`) → `ValueError`.
- `amount` is `0` → allowed (valid edge case; effectively clears bonus).
- Bonus is updated immediately; subsequent `compute_pay` calls use the new bonus.

---

### 3.6 `log_hours(employee_id: int, hours: (int, float)) -> None`

**Purpose:** Add hours to the employee's cumulative hours for the current period.

**Parameters:**
- `employee_id` — `int`, the employee's ID.
- `hours` — `int` or `float`, the number of hours to add. Must be `>= 0`.

**Returns:** `None`.

**Behavior:** `employee["hours"] += hours` (additive, not replacement).

**Edge cases:**
- `employee_id` not found → `ValueError`.
- `hours` is not numeric → `TypeError`.
- `hours` is negative (`< 0`) → `ValueError`.
- `hours` is `0` → no change, but allowed (no error).
- Adding `0` hours is a valid no-op.
- Cumulative hours can exceed 40; overtime is computed dynamically by `compute_pay`.

---

### 3.7 `total_payroll() -> float`

**Purpose:** Compute the sum of pay across all employees in the system.

**Returns:** `float` — the total payroll amount.

**Edge cases:**
- No employees in the system → returns `0.0`.
- Each employee's pay is computed via `compute_pay` (including overtime rules) and summed.

---

### 3.8 `employees_by_dept(dept: str) -> list`

**Purpose:** Retrieve all employee IDs belonging to a given department.

**Parameters:**
- `dept` — `str`, the department name.

**Returns:** `list` of `int` — employee IDs in the department. Order is not guaranteed (internal iteration order).

**Edge cases:**
- `dept` is not a `str` → `TypeError`.
- `dept` is empty string or whitespace-only → `ValueError`.
- No employees in the given department → returns `[]`.
- Department comparison is exact string match (case-sensitive). `"Engineering"` ≠ `"engineering"`.

---

### 3.9 `remove_employee(employee_id: int) -> None`

**Purpose:** Remove an employee from the system.

**Parameters:**
- `employee_id` — `int`, the employee's ID.

**Returns:** `None`.

**Edge cases:**
- `employee_id` not found → `ValueError`.
- `employee_id` is not an `int` → `TypeError`.
- After removal, the employee ID is not reused. The auto-increment counter is not reset.
- Subsequent calls to `compute_pay`, `set_rate`, `log_hours` with the removed ID raise `ValueError`.
- The employee is excluded from `total_payroll`, `employees_by_dept`, and `summary`.

---

### 3.10 `summary() -> dict`

**Purpose:** Return a summary of the current payroll state.

**Returns:** `dict` with keys:
- `"count"`: `int` — total number of employees in the system.
- `"total"`: `float` — total payroll amount (same as `total_payroll()`).
- `"by_dept"`: `dict[str, int]` — mapping of department name to count of employees in that department.

**Example shape:**
```python
{
    "count": 3,
    "total": 7500.00,
    "by_dept": {
        "Engineering": 2,
        "Marketing": 1
    }
}
```

**Edge cases:**
- No employees → `{"count": 0, "total": 0.0, "by_dept": {}}`.
- All employees in one department → `by_dept` has one key.

---

## 4. Validation Rules (Consolidated)

| Rule | Applies To | Error Type | Message |
|------|-----------|------------|---------|
| Input must be a `dict` | `add_employee` | `TypeError` | `"Record must be a dict"` |
| `name` key must exist | `add_employee` | `ValueError` | `"Missing required field: name"` |
| `dept` key must exist | `add_employee` | `ValueError` | `"Missing required field: dept"` |
| `rate` key must exist | `add_employee` | `ValueError` | `"Missing required field: rate"` |
| `hours` key must exist | `add_employee` | `ValueError` | `"Missing required field: hours"` |
| `name` must be `str` | `add_employee` | `TypeError` | `"name must be a string"` |
| `name` must be non-empty after `.strip()` | `add_employee` | `ValueError` | `"name must be non-empty"` |
| `dept` must be `str` | `add_employee` | `TypeError` | `"dept must be a string"` |
| `dept` must be non-empty after `.strip()` | `add_employee` | `ValueError` | `"dept must be non-empty"` |
| `rate` must be `int` or `float` (not `bool`) | `add_employee`, `set_rate` | `TypeError` | `"rate must be a number"` |
| `rate` must be `> 0` | `add_employee`, `set_rate` | `ValueError` | `"rate must be positive"` |
| `hours` must be `int` or `float` (not `bool`) | `add_employee`, `log_hours` | `TypeError` | `"hours must be a number"` |
| `hours` must be `>= 0` | `add_employee`, `log_hours` | `ValueError` | `"hours must be non-negative"` |
| `bonus` must be `int` or `float` (not `bool`) | `add_employee`, `set_bonus` | `TypeError` | `"bonus must be a number"` |
| `bonus` must be `>= 0` | `add_employee`, `set_bonus` | `ValueError` | `"bonus must be non-negative"` |
| `employee_id` must be `int` | all lookup methods | `TypeError` | `"employee_id must be an integer"` |
| `employee_id` must exist | all lookup methods | `ValueError` | `"Employee not found: {id}"` |
| `dept` must be `str` | `employees_by_dept` | `TypeError` | `"dept must be a string"` |
| `dept` must be non-empty | `employees_by_dept` | `ValueError` | `"dept must be non-empty"` |
| Input must be `list` | `bulk_add` | `TypeError` | `"records must be a list"` |

---

## 5. Edge Cases Summary

1. **Empty system:** All queries return empty/zero results gracefully.
2. **Zero hours:** Employee with `hours=0` has `compute_pay` → `0.0 + bonus`.
3. **Exactly 40 hours:** No overtime. `compute_pay` → `40 * rate + bonus`.
4. **Fractional hours:** `hours=42.5` → overtime on `2.5` hours at `1.5×`.
5. **Fractional rate:** `rate=25.75` → pay computed with float arithmetic.
6. **Log hours after initial add:** `log_hours` is additive; `compute_pay` reflects cumulative.
7. **Bulk partial success:** Valid records are persisted; invalid records are reported with index and error.
8. **Remove then query:** Removed employee triggers `ValueError` on any subsequent operation.
9. **Boolean values:** `True`/`False` are not accepted as numeric for `rate`, `hours`, or `bonus` (they are instances of `int` in Python, but must be explicitly rejected as not being intended numeric input).
10. **None values:** `None` for any field raises `TypeError`.
11. **Whitespace-only strings:** `name="   "` or `dept="  "` → `ValueError`.
12. **Bonus default:** When `bonus` is not provided in the record, it defaults to `0`.
13. **Bonus is additive:** `bonus` is added to the total pay after overtime computation.
14. **Concurrent usage:** Not thread-safe. Single-threaded use only.

---

## 6. Module Structure

```
payroll/
├── __init__.py        # Exports: from payroll import Pipeline
├── models.py          # Employee dataclass or dict wrapper
├── validation.py      # Input validation functions
├── storage.py         # In-memory storage (dict-based)
├── calculations.py    # Pay computation logic (overtime rule)
└── facade.py          # Pipeline class (public API surface)
```

- `models.py` defines the internal employee representation.
- `validation.py` contains pure validation functions that raise `TypeError`/`ValueError`.
- `storage.py` manages the in-memory store and ID generation.
- `calculations.py` contains `compute_pay` and `total_payroll` logic.
- `facade.py` defines the `Pipeline` class that composes the above modules.
- `__init__.py` re-exports `Pipeline` from `facade`.

---

## 7. Design Constraints

- **No external dependencies.** Only Python standard library.
- **Python 3.8+** compatible.
- **No persistence.** All data lost when the `Pipeline` instance is garbage collected.
- **Single-threaded.** No locking or thread safety required.
- **Float precision.** Pay amounts are `float`. No rounding is applied by the system; callers may round as needed.
- **Immutable ID assignment.** Employee IDs are monotonically increasing integers starting at 1. Removed IDs are never reused.
