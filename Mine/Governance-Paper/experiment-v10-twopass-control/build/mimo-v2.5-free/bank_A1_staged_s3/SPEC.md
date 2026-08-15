# payroll — Specification

## 1. Overview

Python package `payroll` provides in-memory employee records and payroll pipeline. All state held in memory (no disk persistence). Package exposed via top-level class `Pipeline`.

```
from payroll import Pipeline
```

---

## 2. Package Structure

| Module | Responsibility |
|---|---|
| `payroll/__init__.py` | Package root. Exports `Pipeline`. |
| `payroll/models.py` | `Employee` dataclass. Single source of truth for employee fields. |
| `payroll/validation.py` | Pure functions that validate inputs. Raise `ValueError` on bad data. |
| `payroll/storage.py` | `EmployeeStore` — dict-backed CRUD. No business logic. |
| `payroll/calculations.py` | Pay computation (base + overtime). Pure functions. |
| `payroll/pipeline.py` | `Pipeline` facade. Wires modules together. Public API surface. |

### Dependency Flow

```
pipeline.py  →  validation.py
            →  storage.py      →  models.py
            →  calculations.py →  models.py
```

`Pipeline` is the only public entry point. Other modules are implementation details (importable but not part of public contract).

---

## 3. Data Model

### 3.1 Employee Record (dict input)

All public methods accept/return plain dicts for records.

| Field | Type | Required | Constraints |
|---|---|---|---|
| `name` | `str` | yes | Non-empty after strip. Max 200 chars. No control characters. |
| `dept` | `str` | yes | Non-empty after strip. Max 100 chars. Case-insensitive storage (lowercased). |
| `rate` | `int` or `float` | yes | `> 0`. Max `1_000_000`. Rounded to 2 decimals on store. |
| `hours` | `int` or `float` | yes | `>= 0`. Max `1_000` per entry. Rounded to 2 decimals on store. |

### 3.2 Internal Employee Object

```python
@dataclass
class Employee:
    id: int           # auto-increment, starting at 1
    name: str
    dept: str         # lowercased
    rate: Decimal     # 2 decimal places
    hours: Decimal    # 2 decimal places
```

Uses `decimal.Decimal` internally for financial precision. All arithmetic via `Decimal`.

---

## 4. Public API — `Pipeline`

### 4.1 `add_employee(record: dict) -> int`

**Purpose:** Insert single employee. Return assigned ID.

**Steps:**
1. Validate `record` dict (see §5).
2. Store via `EmployeeStore.add()`.
3. Return `employee_id` (int).

**Edge cases:**
- `record` not a dict → `TypeError`
- Missing required field → `ValueError` with message naming missing field
- Invalid field value → `ValueError` with field name and reason
- Duplicate name+dept allowed (different employees can share name in same dept)

**Returns:** `int` — new employee ID.

---

### 4.2 `bulk_add(records: list[dict]) -> dict`

**Purpose:** Insert many employees. Return summary.

**Input:** `records` — list of dicts, each same shape as `add_employee`.

**Steps:**
1. Initialize `added = 0`, `errors = []`.
2. For each record at index `i`:
   - Try validate + store.
   - On success: `added += 1`.
   - On `ValueError`: append `{'index': i, 'error': str(exc)}` to `errors`.
   - On `TypeError`: append `{'index': i, 'error': str(exc)}` to `errors`.
3. Return `{'added': added, 'errors': errors}`.

**Edge cases:**
- Empty list → `{'added': 0, 'errors': []}`
- `records` not a list → `TypeError`
- All bad → `{'added': 0, 'errors': [per-bad-row]}`
- All good → `{'added': N, 'errors': []}`
- Mixed → partial add, errors reported per row

**Returns:** `dict` with keys `added` (int) and `errors` (list of dicts).

---

### 4.3 `compute_pay(employee_id: int) -> Decimal`

**Purpose:** Calculate pay for one employee.

**Algorithm:**
```
if hours <= 40:
    pay = hours * rate
else:
    pay = 40 * rate + (hours - 40) * rate * 1.5
```

**Steps:**
1. Validate `employee_id` is `int` or `float` (convertible to int). Must be `> 0`.
2. Look up employee. Raise `ValueError` if not found.
3. Compute pay per algorithm.
4. Return `Decimal` (2 decimal places).

**Edge cases:**
- `employee_id` not found → `ValueError`
- `employee_id` is `None` → `TypeError`
- `employee_id` negative → `ValueError`
- `hours == 0` → pay is `0`
- `hours == 40` → straight time (no overtime)
- `hours == 40.0001` → overtime on the `0.0001` portion
- Very large hours (e.g. 1000) → overtime applies correctly

**Returns:** `Decimal`.

---

### 4.4 `set_rate(employee_id: int, rate: (int, float)) -> None`

**Purpose:** Update pay rate.

**Steps:**
1. Validate `employee_id` (same rules as §4.3).
2. Validate `rate`:
   - Must be `int` or `float`.
   - Must be `> 0`.
   - Must be `<= 1_000_000`.
3. Look up employee. Raise `ValueError` if not found.
4. Set `employee.rate = Decimal(str(round(rate, 2)))`.

**Edge cases:**
- Employee not found → `ValueError`
- Rate zero → `ValueError`
- Rate negative → `ValueError`
- Rate is string → `TypeError`
- Rate > max → `ValueError`

**Returns:** `None`.

---

### 4.5 `log_hours(employee_id: int, hours: (int, float)) -> None`

**Purpose:** Add hours to employee's cumulative hours.

**Steps:**
1. Validate `employee_id` (same rules).
2. Validate `hours`:
   - Must be `int` or `float`.
   - Must be `>= 0`.
   - Must be `<= 1_000`.
3. Look up employee. Raise `ValueError` if not found.
4. `employee.hours += Decimal(str(round(hours, 2)))`.

**Edge cases:**
- Employee not found → `ValueError`
- Hours negative → `ValueError`
- Hours zero → no-op (valid, just adds nothing)
- Hours is string → `TypeError`
- Cumulative hours can exceed 1000 (each entry capped, total not)
- Hours > max per entry → `ValueError`

**Returns:** `None`.

---

### 4.6 `total_payroll() -> Decimal`

**Purpose:** Sum of `compute_pay(eid)` for all employees.

**Steps:**
1. Iterate all employees.
2. Sum each `compute_pay(eid)`.
3. Return `Decimal` (2 decimal places).

**Edge cases:**
- No employees → `Decimal('0.00')`
- Single employee → that employee's pay

**Returns:** `Decimal`.

---

### 4.7 `employees_by_dept(dept: str) -> list[int]`

**Purpose:** List employee IDs in given department.

**Steps:**
1. Validate `dept`:
   - Must be `str`.
   - Non-empty after strip.
2. Lowercase and strip the dept.
3. Filter employees where `employee.dept == normalized_dept`.
4. Return list of IDs (order: insertion order).

**Edge cases:**
- No employees in dept → `[]`
- Dept not found → `[]` (not an error)
- Case insensitive: `"Engineering"` == `"engineering"`
- Empty string → `ValueError`
- Whitespace-only string → `ValueError`

**Returns:** `list[int]`.

---

### 4.8 `remove_employee(employee_id: int) -> None`

**Purpose:** Delete employee record.

**Steps:**
1. Validate `employee_id` (same rules).
2. Look up employee. Raise `ValueError` if not found.
3. Remove from store.

**Edge cases:**
- Employee not found → `ValueError`
- Already removed → `ValueError` (not idempotent)
- `employee_id` negative → `ValueError`

**Returns:** `None`.

---

### 4.9 `summary() -> dict`

**Purpose:** Aggregate stats.

**Returns:**
```python
{
    'count': int,        # number of employees
    'total': Decimal,    # total payroll (same as total_payroll())
    'by_dept': {         # department → employee count
        'engineering': 5,
        'sales': 3
    }
}
```

**Steps:**
1. Count employees.
2. Compute total payroll.
3. Group by dept, count each.

**Edge cases:**
- No employees → `{'count': 0, 'total': Decimal('0.00'), 'by_dept': {}}`
- Single dept → dict with one key

**Returns:** `dict`.

---

## 5. Validation Rules (validation.py)

### 5.1 `validate_record(record: dict) -> dict`

Validates a full employee record dict. Returns cleaned dict on success. Raises `ValueError` on failure.

**Checks in order:**
1. `record` must be `dict`. Else `TypeError`.
2. Keys `name`, `dept`, `rate`, `hours` all present. Else `ValueError("missing field: <name>")`.
3. `name`:
   - Must be `str`. Else `ValueError("name must be string")`.
   - Strip whitespace. Must be non-empty. Else `ValueError("name cannot be empty")`.
   - Length ≤ 200. Else `ValueError("name too long (max 200)")`.
   - No control characters (ord 0-31, 127). Else `ValueError("name contains invalid characters")`.
4. `dept`:
   - Must be `str`. Else `ValueError("dept must be string")`.
   - Strip and lowercase. Must be non-empty. Else `ValueError("dept cannot be empty")`.
   - Length ≤ 100. Else `ValueError("dept too long (max 100)")`.
5. `rate`:
   - Must be `int` or `float`. Else `ValueError("rate must be numeric")`.
   - Must be `> 0`. Else `ValueError("rate must be positive")`.
   - Must be `<= 1_000_000`. Else `ValueError("rate too large")`.
   - No `NaN` or `Inf`. Else `ValueError("rate must be finite")`.
   - Round to 2 decimals.
6. `hours`:
   - Must be `int` or `float`. Else `ValueError("hours must be numeric")`.
   - Must be `>= 0`. Else `ValueError("hours cannot be negative")`.
   - Must be `<= 1_000`. Else `ValueError("hours exceeds maximum (1000)")`.
   - No `NaN` or `Inf`. Else `ValueError("hours must be finite")`.
   - Round to 2 decimals.

**Returns:** Cleaned dict with `name` stripped, `dept` lowercased+stripped, `rate`/`hours` as `Decimal`.

---

### 5.2 `validate_employee_id(employee_id) -> int`

Checks employee_id is valid:
1. Must be `int` or `float`. If `float`, must be whole number (e.g. `1.0`). Else `TypeError`.
2. Must be `> 0`. Else `ValueError`.
3. Return as `int`.

---

### 5.3 `validate_rate(rate) -> Decimal`

1. Must be `int` or `float`. Else `TypeError`.
2. `> 0`, `<= 1_000_000`, finite. Else `ValueError`.
3. Return `Decimal` rounded to 2 places.

---

### 5.4 `validate_hours(hours) -> Decimal`

1. Must be `int` or `float`. Else `TypeError`.
2. `>= 0`, `<= 1_000`, finite. Else `ValueError`.
3. Return `Decimal` rounded to 2 places.

---

## 6. Storage (storage.py)

### 6.1 `EmployeeStore`

Internal class. Not part of public API.

**State:**
- `_employees: dict[int, Employee]` — keyed by ID.
- `_next_id: int` — auto-increment counter, starts at 1.

**Methods:**
- `add(employee: Employee) -> int` — assign ID, store, return ID.
- `get(employee_id: int) -> Employee` — raise `ValueError` if not found.
- `remove(employee_id: int) -> None` — raise `ValueError` if not found.
- `all() -> list[Employee]` — return all employees (insertion order).
- `by_dept(dept: str) -> list[Employee]` — filter by dept.

No persistence. Lost on process exit.

---

## 7. Calculations (calculations.py)

### 7.1 `compute_pay(rate: Decimal, hours: Decimal) -> Decimal`

Pure function. No side effects.

```python
if hours <= Decimal('40'):
    return rate * hours
else:
    straight = rate * Decimal('40')
    overtime = (hours - Decimal('40')) * rate * Decimal('1.5')
    return straight + overtime
```

Result rounded to 2 decimal places.

---

## 8. Error Handling

| Condition | Exception | Message |
|---|---|---|
| Argument wrong type | `TypeError` | e.g. `"name must be string"` |
| Argument out of range | `ValueError` | e.g. `"rate must be positive"` |
| Missing field | `ValueError` | `"missing field: <name>"` |
| Employee not found | `ValueError` | `"employee not found: <id>"` |
| Already removed | `ValueError` | `"employee not found: <id>"` |

`bulk_add` catches `ValueError` and `TypeError` per row, never propagates. Returns error list.

---

## 9. Numeric Precision

- All stored values as `Decimal`.
- Input `int`/`float` converted via `Decimal(str(round(value, 2)))`.
- Never use `Decimal(float)` directly (avoid float contamination).
- Pay computation: all intermediate results in `Decimal`.
- Final pay rounded to 2 decimal places.

---

## 10. Thread Safety

Not required. Single-threaded in-memory store.

---

## 11. Example Usage

```python
from payroll import Pipeline

p = Pipeline()
eid = p.add_employee({'name': 'Alice', 'dept': 'Engineering', 'rate': 50, 'hours': 40})
p.log_hours(eid, 10)
pay = p.compute_pay(eid)  # 40*50 + 10*50*1.5 = 2000 + 750 = 2750
p.set_rate(eid, 60)
p.employees_by_dept('engineering')  # [1]
p.remove_employee(eid)
p.summary()  # {'count': 0, 'total': Decimal('0.00'), 'by_dept': {}}
```

---

## 12. Testing Expectations (not in scope for this spec)

Tests should cover:
- All happy paths
- All validation failures
- Overtime boundary (hours=40, 40.0001, 0)
- bulk_add mixed good/bad
- remove then compute → ValueError
- decimal precision (rate=33.33, hours=37.5)
- Dept case insensitivity
- Empty store summary
