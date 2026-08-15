# Payroll Package Specification

## Overview

A Python package providing an in-memory employee records and payroll pipeline. The package exposes a single public class `Pipeline` importable as `from payroll import Pipeline`.

## Package Structure

```
payroll/
├── __init__.py      # Package init; exports Pipeline
├── models.py        # Data classes for Employee
├── validation.py    # Input validation functions
├── storage.py       # In-memory storage backend
├── calculations.py  # Pay computation logic
└── facade.py        # Pipeline class (public API)
```

## Data Model

### Employee (internal representation)

| Field    | Type  | Constraints                        |
|----------|-------|------------------------------------|
| id       | str   | Auto-generated UUID, immutable     |
| name     | str   | Required, non-empty, stripped      |
| dept     | str   | Required, non-empty, stripped      |
| rate     | float | Required, strictly positive (> 0)  |
| hours    | float | Required, non-negative (≥ 0)       |

### Record (input dict)

| Key    | Type         | Required | Notes                        |
|--------|--------------|----------|------------------------------|
| name   | str          | Yes      | Must be non-empty after strip |
| dept   | str          | Yes      | Must be non-empty after strip |
| rate   | int or float | Yes      | Must be > 0                   |
| hours  | int or float | Yes      | Must be ≥ 0                   |

## Public API

All methods are on the `Pipeline` class. No constructor arguments.

### `add_employee(record: dict) -> str`

Adds a single employee record. Returns the generated employee ID.

**Validation:**
- `record` must be a `dict`
- Keys `name`, `dept`, `rate`, `hours` must all be present
- `name`: must be `str`, non-empty after `.strip()`
- `dept`: must be `str`, non-empty after `.strip()`
- `rate`: must be `int` or `float`, strictly greater than 0
- `hours`: must be `int` or `float`, greater than or equal to 0

**Errors:**
- Raises `TypeError` if `record` is not a `dict`
- Raises `ValueError` with descriptive message for any validation failure

### `bulk_add(records: list[dict]) -> dict`

Adds multiple employee records. Returns `{'added': int, 'errors': list}`.

**Behavior:**
- Iterates `records` in order
- Attempts `add_employee` for each
- Good rows are added; bad rows are skipped
- `errors` is a list of `{'index': int, 'record': dict, 'error': str}` for each failure

**Validation:**
- `records` must be a `list`
- Each element attempted via `add_employee`; individual failures do not halt iteration

**Returns:**
- `added`: count of successfully added employees
- `errors`: list of error dicts (empty list if all succeed)

### `compute_pay(employee_id: str) -> float`

Computes pay for a single employee.

**Formula:**
```
if hours <= 40:
    pay = hours * rate
else:
    pay = (40 * rate) + ((hours - 40) * rate * 1.5)
```

**Errors:**
- Raises `ValueError` if `employee_id` does not exist

### `set_rate(employee_id: str, rate: (int, float)) -> None`

Updates the hourly rate for an employee.

**Validation:**
- `employee_id` must exist
- `rate` must be `int` or `float`, strictly greater than 0

**Errors:**
- Raises `ValueError` if employee not found
- Raises `ValueError` if rate is invalid

### `log_hours(employee_id: str, hours: (int, float)) -> None`

Adds hours to an employee's accumulated hours.

**Validation:**
- `employee_id` must exist
- `hours` must be `int` or `float`, non-negative

**Behavior:**
- `employee.hours += hours`

**Errors:**
- Raises `ValueError` if employee not found
- Raises `ValueError` if hours is invalid

### `total_payroll() -> float`

Returns the sum of `compute_pay(eid)` for all employees.

**Returns:** `0.0` if no employees exist.

### `employees_by_dept(dept: str) -> list[str]`

Returns a list of employee IDs belonging to the given department.

**Validation:**
- `dept` must be `str`

**Returns:** List of employee ID strings (may be empty).

### `remove_employee(employee_id: str) -> None`

Removes an employee by ID.

**Errors:**
- Raises `ValueError` if `employee_id` does not exist

### `summary() -> dict`

Returns a payroll summary.

**Returns:**
```python
{
    'count': int,           # total number of employees
    'total': float,         # total payroll (sum of all compute_pay)
    'by_dept': {
        'Engineering': 5,   # employee count per department
        'Sales': 3,
    }
}
```

## Module Responsibilities

### `models.py`

- Defines `Employee` dataclass with fields: `id`, `name`, `dept`, `rate`, `hours`
- `id` is a `str` (UUID4 hex), set on construction, immutable
- No business logic; pure data holder

### `validation.py`

- `validate_record(record)` -> raises `ValueError`/`TypeError` or returns `None`
- `validate_rate(rate)` -> raises `ValueError`/`TypeError` or returns `None`
- `validate_hours(hours)` -> raises `ValueError`/`TypeError` or returns `None`
- `validate_employee_id(eid, storage)` -> raises `ValueError` or returns `None`
- All validators are pure functions; no side effects

### `storage.py`

- `EmployeeStorage` class
- Methods: `add(employee)`, `get(eid) -> Employee`, `remove(eid)`, `all() -> list[Employee]`, `by_dept(dept) -> list[Employee]`
- Backed by `dict[str, Employee]` keyed on employee ID
- No validation logic; assumes inputs are pre-validated

### `calculations.py`

- `compute_pay(hours: float, rate: float) -> float`
- Pure function implementing the overtime formula
- No I/O, no storage access

### `facade.py`

- `Pipeline` class
- Imports and composes: `EmployeeStorage`, validation functions, `calculations.compute_pay`
- Orchestrates validation -> storage -> calculation flow
- All public methods delegate to internal modules

## Edge Cases and Failure Modes

| Scenario                              | Behavior                                      |
|---------------------------------------|-----------------------------------------------|
| `record` is not a dict                | `TypeError` raised                            |
| Missing key in `record`               | `ValueError` raised with key name             |
| `name` is empty string                | `ValueError` raised                           |
| `dept` is whitespace only             | `ValueError` raised (strip yields empty)      |
| `rate` is `0`                         | `ValueError` raised (must be > 0)             |
| `rate` is negative                    | `ValueError` raised                           |
| `rate` is a string                    | `TypeError` raised                            |
| `hours` is negative                   | `ValueError` raised                           |
| `hours` is a string                   | `TypeError` raised                            |
| `hours` is exactly `40`               | No overtime; pay = 40 * rate                  |
| `hours` is `40.001`                   | Overtime applies to the 0.001 excess          |
| `bulk_add` with empty list            | Returns `{'added': 0, 'errors': []}`          |
| `bulk_add` with all bad records       | Returns `{'added': 0, 'errors': [...]}`       |
| Operation on non-existent employee_id  | `ValueError` raised                           |
| `remove_employee` on already-removed   | `ValueError` raised                           |
| `set_rate` with rate = 0              | `ValueError` raised                           |
| `log_hours` with negative hours       | `ValueError` raised                           |
| `employees_by_dept` for empty dept     | Returns `[]`                                  |
| `summary` with no employees           | `{'count': 0, 'total': 0.0, 'by_dept': {}}`  |
| `compute_pay` with 0 hours            | Returns `0.0`                                 |
| Duplicate name+dept combination       | Allowed (IDs are unique UUIDs)                |
| `rate` passed as `float('inf')`       | `ValueError` raised (not finite)              |
| `hours` passed as `float('nan')`      | `ValueError` raised (not finite)              |
| `rate` passed as `bool`               | `TypeError` raised (bool is subclass of int)  |
| `hours` passed as `bool`              | `TypeError` raised                            |

## Implementation Notes

- Employee IDs are generated via `uuid.uuid4().hex` (32-char hex string)
- All monetary values are `float`
- `Pipeline` maintains no state beyond what `EmployeeStorage` holds
- No file I/O; entirely in-memory
- Thread safety is NOT required
- Python 3.9+ compatible; use `from __future__ import annotations` if needed
- No external dependencies beyond the standard library
