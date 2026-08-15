# payroll — Specification

## 1. Package Structure

```
payroll/
├── __init__.py        # Exposes Pipeline as top-level import
├── models.py          # Employee data class
├── validation.py      # Input validation helpers
├── storage.py         # In-memory store (dict-based)
├── calculations.py    # Pay computation + overtime logic
└── facade.py          # Pipeline class — public API
```

Import path: `from payroll import Pipeline`

---

## 2. Data Model

### Employee (models.py)

Internal representation stored in memory.

| Field      | Type    | Constraints                        |
|------------|---------|-------------------------------------|
| `id`       | `int`   | Auto-increment, unique, immutable   |
| `name`     | `str`   | Non-empty, non-whitespace-only      |
| `dept`     | `str`   | Non-empty, non-whitespace-only      |
| `rate`     | `float` | > 0                                |
| `hours`    | `float` | >= 0                               |

- `id` assigned internally on successful `add_employee`. Never exposed to caller until returned from `add_employee`.
- No two employees share the same `id`. Removed IDs are never reused.

---

## 3. Module Responsibilities

### models.py
- `Employee` dataclass: fields `id`, `name`, `dept`, `rate`, `hours`.
- No business logic. Pure container.

### validation.py
- `validate_employee_record(record: dict) -> Employee` — raises `ValueError` on bad input.
- `validate_employee_id(employee_id) -> int` — raises `ValueError` / `TypeError` on invalid.
- `validate_rate(rate) -> float` — raises `ValueError` if not positive number.
- `validate_hours(hours) -> float` — raises `ValueError` if negative.

### storage.py
- `InMemoryStore` class. Wraps `dict[int, Employee]`.
- Methods: `add(employee) -> int`, `get(id) -> Employee`, `remove(id)`, `all() -> list[Employee]`, `by_dept(dept) -> list[int]`, `count() -> int`.
- Manages auto-increment counter.

### calculations.py
- `compute_pay(employee: Employee) -> float`.
- Pure function. No side effects.

### facade.py
- `Pipeline` class. Orchestrates validation, storage, calculations.
- This is the public API. All other modules accessed only through it.

---

## 4. Public API — Pipeline

### add_employee(record: dict) -> int

**Input:** `{'name': str, 'dept': str, 'rate': (int|float), 'hours': (int|float)}`

**Returns:** `int` — assigned employee id.

**Edge cases / failure modes:**
- `record` not a dict → `TypeError("record must be a dict")`
- Missing required key (`name`, `dept`, `rate`, `hours`) → `ValueError("missing key: <key>")`
- `name` empty, whitespace-only, or non-string → `ValueError("name must be non-empty string")`
- `dept` empty, whitespace-only, or non-string → `ValueError("dept must be non-empty string")`
- `rate` not numeric, zero, or negative → `ValueError("rate must be a positive number")`
- `hours` not numeric or negative → `ValueError("hours must be a non-negative number")`
- `rate` or `hours` as string that cannot convert to float → `ValueError`

**Behavior:** Validates → creates `Employee` → stores → returns `id`. On any validation failure, raises immediately; nothing stored.

---

### bulk_add(records: list[dict]) -> dict

**Input:** `list[dict]` — each dict same shape as `add_employee`.

**Returns:** `{'added': int, 'errors': list[dict]}` where each error entry is `{'index': int, 'error': str}`.

**Edge cases / failure modes:**
- `records` not a list → `TypeError`
- Empty list → `{'added': 0, 'errors': []}`
- Non-dict element at index `i` → error entry `{'index': i, 'error': 'record must be a dict'}`
- Each record validated independently. One bad record does not block good ones.
- `records` containing `None` → error entry with index and message.

**Behavior:** Iterate. For each record, attempt `add_employee`. On success, increment `added`. On `ValueError`/`TypeError`, append to `errors`. Return result dict. **Never raises** for individual bad records.

---

### compute_pay(employee_id: int) -> float

**Input:** employee id.

**Returns:** `float` — computed pay.

**Overtime rule:**
- Hours <= 40: `pay = hours * rate`
- Hours > 40: `pay = 40 * rate + (hours - 40) * rate * 1.5`

**Edge cases / failure modes:**
- `employee_id` not an int or not numeric → `TypeError`
- Employee not found → `ValueError("employee not found: <id>")`
- `hours` is 0 → pay is 0.0
- `rate` is fractional → works normally (float math)
- Negative hours (should be impossible after validation) → still computes; validation catches on input.

---

### set_rate(employee_id: int, rate: (int|float)) -> None

**Edge cases / failure modes:**
- `employee_id` invalid → `TypeError` / `ValueError` (same as `compute_pay`)
- `rate` not numeric, zero, or negative → `ValueError`
- Employee not found → `ValueError`
- Rate is `None` → `ValueError`

**Behavior:** Validates inputs, updates employee's `rate` in store. No return value.

---

### log_hours(employee_id: int, hours: (int|float)) -> None

**Edge cases / failure modes:**
- `employee_id` invalid → `TypeError` / `ValueError`
- `hours` not numeric → `TypeError`
- `hours` negative → `ValueError`
- `hours` is 0 → no-op (valid, does nothing meaningful but doesn't error)
- Employee not found → `ValueError`
- `hours` as string → `TypeError` (not auto-converted)

**Behavior:** Validates, then `employee.hours += hours`. **Additive** — accumulates over multiple calls.

---

### total_payroll() -> float

**Returns:** Sum of `compute_pay(emp.id)` for all employees.

**Edge cases:**
- No employees → returns `0.0`
- Single employee → that employee's pay
- Uses same overtime logic as `compute_pay`

---

### employees_by_dept(dept: str) -> list[int]

**Returns:** List of employee ids where `dept` matches (exact, case-sensitive).

**Edge cases / failure modes:**
- `dept` not a string → `TypeError`
- `dept` empty → `ValueError`
- No employees in that dept → `[]`
- Case-sensitive: `'Engineering'` ≠ `'engineering'`

---

### remove_employee(employee_id: int) -> None

**Edge cases / failure modes:**
- `employee_id` not int → `TypeError`
- Employee not found → `ValueError`
- Already removed → `ValueError` (not silent)

**Behavior:** Removes from store. ID never reused. `compute_pay` and other lookups on removed ID raise `ValueError`.

---

### summary() -> dict

**Returns:** `{'count': int, 'total': float, 'by_dept': dict[str, int]}`

**`by_dept` shape:** `{'Engineering': 3, 'Sales': 2, ...}` — count of employees per dept.

**Edge cases:**
- No employees → `{'count': 0, 'total': 0.0, 'by_dept': {}}`
- Multiple depts → all present in `by_dept`
- `total` uses same overtime-aware pay computation as `total_payroll`

---

## 5. Validation Rules (validation.py)

### Employee Record Validation

| Field  | Rule                                                          | Error on failure          |
|--------|---------------------------------------------------------------|---------------------------|
| (root) | Must be `dict`                                                | `TypeError`               |
| `name` | Must exist, `str`, non-empty after `.strip()`                 | `ValueError`              |
| `dept` | Must exist, `str`, non-empty after `.strip()`                 | `ValueError`              |
| `rate` | Must exist, `int` or `float`, `> 0`                          | `ValueError`              |
| `hours`| Must exist, `int` or `float`, `>= 0`                         | `ValueError`              |

- `bool` is rejected for `rate`/`hours` (bool is subclass of int; treat as invalid).
- `Decimal` accepted for `rate`/`hours` if > 0 / >= 0.
- `name` and `dept` are **not** stripped before storage — caller decides what whitespace means. Validation only checks non-empty after strip.

### ID Validation

- Must be `int`. Not `float`, not `str`.
- `True`/`False` rejected (bool check).

---

## 6. Overtime Calculation (calculations.py)

```
def compute_pay(hours: float, rate: float) -> float:
    if hours <= 40:
        return hours * rate
    else:
        return 40 * rate + (hours - 40) * rate * 1.5
```

- Pure function, no side effects.
- Returns `float`. No rounding. Caller responsible for display formatting.
- Edge: `hours = 40.0` → no overtime. `hours = 40.0000001` → tiny overtime on 0.0000001 hours.

---

## 7. Storage Design (storage.py)

- Backed by `dict[int, Employee]`.
- Auto-increment counter starts at 1.
- `add(employee)` assigns `id = counter; counter += 1; store[id] = employee; return id`.
- Removed IDs are **not** recycled. Counter only increments.
- Thread-safety: **not** required. Single-process, single-thread assumed.

---

## 8. Error Hierarchy

| Error             | When                                              |
|-------------------|---------------------------------------------------|
| `TypeError`       | Wrong Python type (non-int id, non-dict record)   |
| `ValueError`      | Right type, wrong value (negative rate, empty name)|

All errors raised as standard Python exceptions. No custom exception classes.

---

## 9. Invariants

1. Every employee in store has a unique `int` id.
2. Every employee has non-empty `name` and `dept`.
3. Every employee has `rate > 0` and `hours >= 0`.
4. `compute_pay` always respects the 40-hour overtime threshold.
5. `bulk_add` never raises for individual bad records; only `TypeError` if input is not a list.
6. `summary()['total']` equals `total_payroll()`.
7. `summary()['count']` equals `len(storage.all())`.
8. `remove_employee` makes the id permanently invalid for all operations.

---

## 10. Test Surface

Key scenarios to verify:

1. Add employee, retrieve pay with no overtime
2. Add employee, log hours past 40, verify 1.5x on excess
3. `bulk_add` with mix of valid and invalid records
4. `set_rate` then recompute pay
5. `remove_employee` then call `compute_pay` on removed id
6. `summary` reflects correct counts and totals
7. All validation rejections produce correct exception types
8. `employees_by_dept` with empty dept returns `[]`
9. Multiple employees in same dept
10. `hours = 0` yields pay of 0
11. `rate` as float (e.g. 25.50)
12. `bulk_add` with empty list
13. `bulk_add` with non-list input
14. Duplicate names allowed (id is the unique key)
15. `total_payroll` with 0 employees

---

## 11. Non-Goals

- Persistence (all data in memory, lost on process exit).
- Authentication / authorization.
- Currency formatting.
- Date/time handling (no pay periods).
- Multi-currency support.
- Export / reporting to file.
