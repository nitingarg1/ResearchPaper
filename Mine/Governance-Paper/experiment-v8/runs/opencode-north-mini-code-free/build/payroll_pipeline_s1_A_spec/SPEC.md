# Payroll Package Specification

## Overview

The `payroll` package implements an in-memory employee records and payroll pipeline system. It provides robust validation, error handling, and accurate payroll calculations for managing employee compensation.

The system is organized into modular components:
- **models**: Employee record data structures
- **validation**: Input validation logic
- **storage**: In-memory data storage and retrieval
- **calculations**: Payroll calculation algorithms
- **facade**: Main API facade (`Pipeline` class)

The top-level API exposes a `Pipeline` class that can be imported as `from payroll import Pipeline`.

## Record Schema

Employee records are represented as dictionaries with the following fields:

```python
{
    'name': str,                    # Employee's full name
    'dept': str,                    # Department name (string)
    'rate': float,                  # Hourly pay rate (in currency units)
    'hours': float,                 # Regular hours worked (non-negative)
    'bonus': float,                 # Bonus amount (non-negative, defaults to 0)
}
```

### Required Fields
- `name`: Must not be empty and must be a string
- `dept`: Must not be empty and must be a string
- `rate`: Must be a positive number
- `hours`: Must be a non-negative number
- `bonus`: Must be a non-negative number (defaults to 0 if not provided)

## Public API Signature

### 1. `add_employee(record) -> employee_id`

**Purpose**: Add a single employee record to the system.

**Parameters**:
- `record` (dict): Employee record following the schema above

**Returns**:
- `employee_id` (str): A unique identifier for the newly added employee

**Validation Rules**:
- Record must contain all required fields
- Name must not be empty or whitespace
- Rate must be a numeric value > 0
- Hours must be a numeric value >= 0

### 2. `bulk_add(records) -> {'added': int, 'errors': list}`

**Purpose**: Add multiple employee records in a single operation.

**Parameters**:
- `records` (list): List of employee record dictionaries

**Returns**:
```python
{
    'added': int,          # Number of successfully added records
    'errors': list         # List of error messages for failed records
}
```

**Behavior**:
- Processes records sequentially
- Adds valid records to storage
- Collects error messages for invalid records
- Returns successful counts and error report

### 3. `compute_pay(employee_id) -> pay`

**Purpose**: Calculate an employee's monthly pay based on their hours and rate.

**Parameters**:
- `employee_id` (str): ID of the employee

**Returns**:
- `pay` (float): Total calculated pay for the month

**Calculation Rules**:
- Base pay = hours × rate
- Overtime pay = (hours - 40) × rate × 1.5 for hours over 40
- Total pay = base pay + overtime pay (if any)

**Edge Cases**:
- Unknown employee_id: raise ValueError

### 4. `set_rate(employee_id, rate)`

**Purpose**: Update an employee's hourly pay rate.

**Parameters**:
- `employee_id` (str): ID of the employee
- `rate` (float): New hourly rate (must be > 0)

**Validation**:
- Employee must exist in storage
- Rate must be a numeric value > 0

### 5. `set_bonus(employee_id, amount)`

**Purpose**: Update an employee's bonus amount.

**Parameters**:
- `employee_id` (str): ID of the employee
- `amount` (float): New bonus amount (must be >= 0)

**Validation**:
- Employee must exist in storage
- Amount must be a numeric value >= 0
- If amount is negative, raise ValueError

### 6. `log_hours(employee_id, hours)`

**Purpose**: Add additional hours to an existing employee's hours log.

**Parameters**:
- `employee_id` (str): ID of the employee
- `hours` (float): Hours to add (must be >= 0)

**Validation**:
- Employee must exist in storage
- Hours must be a numeric value >= 0

### 7. `set_bonus(employee_id, amount)`

**Purpose**: Update an employee's bonus amount.

**Parameters**:
- `employee_id` (str): ID of the employee
- `amount` (float): New bonus amount (must be >= 0)

**Validation**:
- Employee must exist in storage
- Amount must be a numeric value >= 0
- If amount is negative, raise ValueError

### 8. `log_hours(employee_id, hours)`

**Purpose**: Retrieve all employee IDs in a specific department.

**Parameters**:
- `dept` (str): Department name (case-sensitive)

**Returns**:
- `list` (list): List of employee IDs in the specified department

### 8. `remove_employee(employee_id)`

**Purpose**: Remove an employee from the system.

**Parameters**:
- `employee_id` (str): ID of the employee to remove

**Validation**:
- Employee must exist in storage

### 9. `summary() -> dict`

**Purpose**: Get a comprehensive summary of all employee data.

**Returns**:
```python
{
    'count': int,                    # Total number of employees
    'total': float,                  # Total payroll amount
    'by_dept': dict                  # Dictionary mapping departments to employee lists
}
```

## Validation and Edge Cases

### Input Validation Rules

#### Missing/Empty Fields
- Missing fields: Raise ValueError with descriptive message
- Empty string for `name`: Raise ValueError
- Empty string for `dept`: Raise ValueError
- Empty `records` list: Handle gracefully (return 0 added, empty errors)

#### Numeric Validation
- Non-numeric `rate`: Raise ValueError
- Non-numeric `hours`: Raise ValueError
- Negative `hours`: Raise ValueError
- Negative `rate`: Raise ValueError

#### Employee Validation
- Missing employee on operations: Raise ValueError
- Duplicate employee names: Allowed (different IDs)
- Null employee_id: Raise ValueError

### Error Handling

#### Type Errors
- Non-dict input for `add_employee`: Raise ValueError
- Non-list input for `bulk_add`: Raise ValueError
- Non-existent employee_id on operations: Raise ValueError

#### Data Quality Errors
- Malformed record dict: Raise ValueError

#### Operational Errors
- Contradiction in race conditions: Not specified (assume single-threaded)

### Bulk Add Partial Success
The `bulk_add` method must:
1. Process records sequentially
2. Maintain a count of successful additions
3. Collect all error messages for invalid records
4. Return count and errors list regardless of partial success

### Object Identity and Caching
- Employee IDs must be globally unique across all operations
- Employee records must remain in memory throughout the Pipeline instance lifecycle
- All operations refer to the same employee data in memory

## Overtime Calculation Rule

### Formula
For hours worked in a pay period:

```
if hours <= 40:
    total_pay = hours * rate
else:
    regular_hours = 40
    overtime_hours = hours - 40
    total_pay = (regular_hours * rate) + (overtime_hours * rate * 1.5)
```

### Examples
- 40 hours @ $20/hour = $800
- 45 hours @ $20/hour = $800 + ($5 × $20 × 1.5) = $950
- 35 hours @ $30/hour = $1050

### Edge Cases in Overtime
- Exactly 40 hours: No overtime
- Hours <= 40: Simple multiplication
- Hours > 40: Overtime applies

## Summary Shape

The `summary()` method returns a dictionary with three keys:

```python
{
    'count': len(employees),                    # Total employees (int)
    'total': sum(compute_pay(emp_id) for all emp),  # Total payroll (float)
    'by_dept': {                               # Department breakdown
        'dept1': ['id1', 'id3', ...],            # List of employee IDs
        'dept2': ['id2', ...],
        ...
    }
}
```

## Module Structure

The package contains the following module structure:

```
payroll/
├── __init__.py                     # Package initialization
├── models.py                       # Employee record classes
├── validation.py                   # Input validation logic
├── storage.py                      # In-memory storage implementation
├── calculations.py                 # Payroll calculation algorithms
└── facade.py                       # Main Pipeline facade
```

### Module Responsibilities

**models.py**: Contains data classes and type definitions for employee records

**validation.py**: Provides validation functions for all input data

**storage.py**: Implements the in-memory data store with CRUD operations

**calculations.py**: Contains payroll calculation logic including overtime rules

**facade.py**: Orchestrates the public API, delegating to underlying modules
