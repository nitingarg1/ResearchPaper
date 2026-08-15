# Payroll Package Specification

## 1. Overview

A Python package providing an in-memory employee records and payroll pipeline. The package exposes a single facade class `Pipeline` importable via `from payroll import Pipeline`.

---

## 2. Package Structure

```
payroll/
├── __init__.py          # Re-exports Pipeline facade
├── models.py            # Employee data class
├── validation.py        # Input validation functions
├── storage.py           # In-memory store (dict-based)
├── calculations.py      # Pay computation logic (base + overtime)
└── pipeline.py          # Public API facade (Pipeline class)
```

Module dependency direction: `pipeline` → `calculations`, `storage`, `validation`, `models`. No circular imports.

---

## 3. Data Model — `Employee` (models.py)

### 3.1 Fields

| Field       | Type    | Mutability | Constraints                          |
|-------------|---------|------------|--------------------------------------|
| `id`        | `int`   | immutable  | Auto-incremented, positive, unique   |
| `name`      | `str`   | mutable    | Non-empty, non-whitespace-only string |
| `dept`      | `str`   | mutable    | Non-empty, non-whitespace-only string, case-preserved |
| `rate`      | `float` | mutable    | Strictly positive (`> 0`)            |
| `hours`     | `float` | mutable    | Non-negative (`≥ 0`)                 |

### 3.2 Auto-Generated ID

- IDs start at `1` and increment monotonically.
- Removed IDs are never reused during the lifetime of a `Pipeline` instance.

---

## 4. Validation Rules (validation.py)

All validation functions raise `ValueError` (for domain-level failures) or `TypeError` (for wrong-type inputs). The caller (`Pipeline`) is expected to catch these and convert them into structured error reports where bulk operations are concerned.

### 4.1 `validate_name(name)`

| Rule | Failure | Error |
|------|---------|-------|
| `name` must be `str` | Not a string | `TypeError("name must be a string")` |
| `name` must be non-empty after stripping whitespace | Empty or whitespace-only | `ValueError("name must not be empty or whitespace-only")` |

### 4.2 `validate_dept(dept)`

| Rule | Failure | Error |
|------|---------|-------|
| `dept` must be `str` | Not a string | `TypeError("dept must be a string")` |
| `dept` must be non-empty after stripping whitespace | Empty or whitespace-only | `ValueError("dept must not be empty or whitespace-only")` |

### 4.3 `validate_rate(rate)`

| Rule | Failure | Error |
|------|---------|-------|
| `rate` must be `int` or `float` | Not numeric | `TypeError("rate must be a number")` |
| `rate` must be `> 0` | `≤ 0` | `ValueError("rate must be strictly positive")` |

### 4.4 `validate_hours(hours)`

| Rule | Failure | Error |
|------|---------|-------|
| `hours` must be `int` or `float` | Not numeric | `TypeError("hours must be a number")` |
| `hours` must be `≥ 0` | Negative | `ValueError("hours must be non-negative")` |

### 4.5 `validate_record(record)`

Validates a complete employee record dict. Returns `None` on success; raises on failure.

| Rule | Failure | Error |
|------|---------|-------|
| `record` must be a `dict` | Not a dict | `TypeError("record must be a dict")` |
| Required keys: `name`, `dept`, `rate`, `hours` | Missing key | `ValueError("record missing required key: {key}")` |
| Calls individual validators for each field | Per-field failure | Re-raises the underlying error |

### 4.6 `validate_employee_id(employee_id)`

| Rule | Failure | Error |
|------|---------|-------|
| Must be an `int` | Not an int | `TypeError("employee_id must be an integer")` |
| Must be positive (`> 0`) | `≤ 0` | `ValueError("employee_id must be positive")` |

### 4.7 `validate_set_rate_rate(rate)`

Same rules as `validate_rate(rate)`. The name is distinct for clarity in the facade but delegates to the same logic.

---

## 5. Storage Layer (storage.py)

An in-memory store wrapping a Python `dict`.

### 5.1 Interface

```python
class Store:
    def __init__(self) -> None: ...
    def add(self, employee: Employee) -> int:  # returns id
    def get(self, employee_id: int) -> Employee | None: ...
    def remove(self, employee_id: int) -> bool:  # True if existed and removed
    def all(self) -> list[Employee]: ...
    def by_dept(self, dept: str) -> list[Employee]: ...
```

### 5.2 Internal State

- `_employees: dict[int, Employee]` — keyed by `id`.
- `_next_id: int` — auto-increment counter, starts at `1`.

### 5.3 Guarantees

- `add` always assigns a new, unique id.
- `get` returns `None` for unknown ids.
- `remove` returns `False` for unknown ids (no exception).
- `by_dept` returns employees whose `dept` matches exactly (case-sensitive).

---

## 6. Calculation Layer (calculations.py)

### 6.1 `compute_pay(rate: float, hours: float) -> float`

| Scenario | Formula | Result |
|----------|---------|--------|
| `hours ≤ 40` | `hours * rate` | base pay |
| `hours > 40` | `40 * rate + (hours - 40) * rate * 1.5` | base + overtime |

- Return type: `float`.
- Rounding: None applied. Floating-point arithmetic is used directly.
- Both `rate` and `hours` are assumed pre-validated (non-negative, numeric).

---

## 7. Facade — `Pipeline` Class (pipeline.py)

### 7.1 Constructor

```python
Pipeline()
```

- Creates a fresh `Store` instance.
- No arguments.

### 7.2 `add_employee(record: dict) -> int`

**Signature:** `add_employee(record) -> int`

**Parameters:**
- `record`: A `dict` with keys `name`, `dept`, `rate`, `hours`.

**Behavior:**
1. Validates `record` via `validate_record(record)`.
2. Creates an `Employee` via `Store.add(employee)`.
3. Returns the assigned `employee_id` (int).

**Edge Cases:**
- Duplicate names are allowed (employees are identified by id, not name).
- `rate` and `hours` are stored as-is; no coercion to `float` is required if already numeric.

**Failure Modes:**
| Condition | Exception |
|-----------|-----------|
| `record` is not a dict | `TypeError` |
| Missing required key | `ValueError` |
| Invalid field values | `ValueError` or `TypeError` |

---

### 7.3 `bulk_add(records: list[dict]) -> dict`

**Signature:** `bulk_add(records) -> dict`

**Returns:** `{'added': int, 'errors': list}`

**Parameters:**
- `records`: A `list` of `dict`s, each conforming to the record schema.

**Behavior:**
1. Iterates over `records` in order.
2. For each valid record, calls `add_employee(record)` and increments `added` counter.
3. For each invalid record, appends a dict `{'index': int, 'error': str}` to the `errors` list and continues to the next record.
4. Returns the result dict.

**Error entry format:**
```python
{'index': <original_index>, 'error': '<exception message>'}
```

**Edge Cases:**
- Empty list → `{'added': 0, 'errors': []}`.
- All records invalid → `{'added': 0, 'errors': [...]}`.
- `records` is not a list → raises `TypeError("records must be a list")`.
- Non-dict elements in the list → caught and reported in errors.

---

### 7.4 `compute_pay(employee_id: int) -> float`

**Signature:** `compute_pay(employee_id) -> float`

**Parameters:**
- `employee_id`: A positive integer.

**Behavior:**
1. Validates `employee_id` via `validate_employee_id`.
2. Looks up employee in store.
3. Calls `calculations.compute_pay(employee.rate, employee.hours)`.
4. Returns the pay amount.

**Overtime Rule:**
- Hours up to and including 40: paid at base `rate`.
- Hours above 40: paid at `rate * 1.5` (time-and-a-half).

**Edge Cases:**
| Input | Result |
|-------|--------|
| `hours = 0` | `0.0` |
| `hours = 40` | `40 * rate` |
| `hours = 41` | `40 * rate + 1 * rate * 1.5` |
| `hours = 80` | `40 * rate + 40 * rate * 1.5` |

**Failure Modes:**
| Condition | Exception |
|-----------|-----------|
| `employee_id` not found | `ValueError("employee not found: {employee_id}")` |
| Invalid `employee_id` type or value | `TypeError` / `ValueError` |

---

### 7.5 `set_rate(employee_id: int, rate: float) -> None`

**Signature:** `set_rate(employee_id, rate) -> None`

**Parameters:**
- `employee_id`: Positive integer.
- `rate`: Strictly positive number.

**Behavior:**
1. Validates `employee_id` via `validate_employee_id`.
2. Validates `rate` via `validate_rate`.
3. Looks up employee; raises `ValueError` if not found.
4. Sets `employee.rate = rate`.

**Failure Modes:**
| Condition | Exception |
|-----------|-----------|
| `employee_id` not found | `ValueError("employee not found: {employee_id}")` |
| Invalid rate | `TypeError` / `ValueError` |

---

### 7.6 `log_hours(employee_id: int, hours: float) -> None`

**Signature:** `log_hours(employee_id, hours) -> None`

**Parameters:**
- `employee_id`: Positive integer.
- `hours`: Non-negative number.

**Behavior:**
1. Validates `employee_id` via `validate_employee_id`.
2. Validates `hours` via `validate_hours`.
3. Looks up employee; raises `ValueError` if not found.
4. **Adds** `hours` to the employee's existing `hours` (cumulative).

**Edge Cases:**
- Calling `log_hours` multiple times accumulates hours.
- `log_hours(emp_id, 0)` is a no-op on the hours value.

**Failure Modes:**
| Condition | Exception |
|-----------|-----------|
| `employee_id` not found | `ValueError("employee not found: {employee_id}")` |
| Invalid hours | `TypeError` / `ValueError` |

---

### 7.7 `total_payroll() -> float`

**Signature:** `total_payroll() -> float`

**Parameters:** None.

**Behavior:**
1. Iterates over all employees in the store.
2. Computes pay for each via `calculations.compute_pay`.
3. Returns the sum as a `float`.

**Edge Cases:**
- No employees → returns `0.0`.

---

### 7.8 `employees_by_dept(dept: str) -> list[int]`

**Signature:** `employees_by_dept(dept) -> list[int]`

**Parameters:**
- `dept`: Non-empty, non-whitespace-only string.

**Behavior:**
1. Validates `dept` via `validate_dept`.
2. Queries store for employees with matching `dept` (exact, case-sensitive).
3. Returns list of `employee_id` values (ints).

**Edge Cases:**
- No employees in that dept → returns `[]`.
- Case-sensitive: `"Engineering"` ≠ `"engineering"`.

**Failure Modes:**
| Condition | Exception |
|-----------|-----------|
| `dept` not a string | `TypeError` |
| `dept` empty or whitespace-only | `ValueError` |

---

### 7.9 `remove_employee(employee_id: int) -> None`

**Signature:** `remove_employee(employee_id) -> None`

**Parameters:**
- `employee_id`: Positive integer.

**Behavior:**
1. Validates `employee_id` via `validate_employee_id`.
2. Looks up employee; raises `ValueError` if not found.
3. Removes employee from the store.

**Failure Modes:**
| Condition | Exception |
|-----------|-----------|
| `employee_id` not found | `ValueError("employee not found: {employee_id}")` |
| Invalid `employee_id` type or value | `TypeError` / `ValueError` |

---

### 7.10 `summary() -> dict`

**Signature:** `summary() -> dict`

**Returns:** `{'count': int, 'total': float, 'by_dept': dict}`

**Fields:**
| Key | Type | Description |
|-----|------|-------------|
| `count` | `int` | Total number of employees currently in the store |
| `total` | `float` | Sum of all employees' computed pay |
| `by_dept` | `dict[str, int]` | Employee count per department |

**Behavior:**
1. Collects all employees.
2. Computes `count = len(employees)`.
3. Computes `total = total_payroll()`.
4. Builds `by_dept` by iterating employees and counting per `dept` key.

**Edge Cases:**
- No employees → `{'count': 0, 'total': 0.0, 'by_dept': {}}`.

---

## 8. `__init__.py` Public Interface

```python
from payroll.pipeline import Pipeline

__all__ = ["Pipeline"]
```

Users import via:
```python
from payroll import Pipeline
```

---

## 9. Error Handling Strategy

### 9.1 Single-Operation Errors

All methods raise standard Python exceptions (`TypeError`, `ValueError`) for invalid inputs. The caller is expected to handle these.

### 9.2 Bulk Operation Errors

`bulk_add` never raises for individual record failures. Instead, it accumulates errors in the `errors` list. It does raise `TypeError` if the top-level `records` argument is not a list.

### 9.3 Employee-Not-Found Errors

Every method that takes `employee_id` raises `ValueError` with the message `"employee not found: {employee_id}"` if the id does not exist in the store.

---

## 10. Type Coercion Policy

| Input | Accepted Types | Coercion |
|-------|----------------|----------|
| `name` | `str` | None (must already be string) |
| `dept` | `str` | None (must already be string) |
| `rate` | `int`, `float` | None (both are valid; stored as-is) |
| `hours` | `int`, `float` | None (both are valid; stored as-is) |
| `employee_id` | `int` | None (must already be int; no `bool` accepted) |

`bool` is **not** accepted as `int` for `employee_id` or numeric fields.

---

## 11. Threading / Concurrency

Not in scope. The package is designed for single-threaded use. No locking mechanisms are provided.

---

## 12. Persistence

Not in scope. All data is held in memory for the lifetime of the `Pipeline` instance. Destroying the instance loses all data.

---

## 13. Floating-Point Precision

- No rounding or `Decimal` conversion is applied.
- Pay amounts are computed with standard IEEE 754 floating-point arithmetic.
- Users requiring exact decimal arithmetic should wrap results externally.

---

## 14. Summary Table of All Public Methods

| Method | Signature | Returns | Raises |
|--------|-----------|---------|--------|
| `add_employee` | `(record: dict) -> int` | `employee_id` | `TypeError`, `ValueError` |
| `bulk_add` | `(records: list[dict]) -> dict` | `{'added': int, 'errors': list}` | `TypeError` (only if `records` not a list) |
| `compute_pay` | `(employee_id: int) -> float` | pay amount | `TypeError`, `ValueError` |
| `set_rate` | `(employee_id: int, rate: float) -> None` | `None` | `TypeError`, `ValueError` |
| `log_hours` | `(employee_id: int, hours: float) -> None` | `None` | `TypeError`, `ValueError` |
| `total_payroll` | `() -> float` | total sum | None |
| `employees_by_dept` | `(dept: str) -> list[int]` | list of ids | `TypeError`, `ValueError` |
| `remove_employee` | `(employee_id: int) -> None` | `None` | `TypeError`, `ValueError` |
| `summary` | `() -> dict` | `{'count', 'total', 'by_dept'}` | None |

---

## 15. Acceptance Criteria

1. `from payroll import Pipeline` works after package creation.
2. All methods described above exist with exactly the signatures specified.
3. Every input field is validated before any mutation.
4. Overtime is correctly applied: `(hours - 40) * rate * 1.5` for hours over 40.
5. `bulk_add` reports per-record errors without aborting.
6. `remove_employee` and `compute_pay` raise `ValueError` for unknown ids.
7. `summary` returns live data reflecting the current store state.
8. All tests can verify the above behaviors against the implementation.
