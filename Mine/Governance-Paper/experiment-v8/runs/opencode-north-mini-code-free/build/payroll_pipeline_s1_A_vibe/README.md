# Payroll Package

This package provides an in-memory employee records and payroll pipeline system.

## Quick Start

```python
from payroll import Pipeline

pipe = Pipeline()
employee_id = pipe.add_employee({
    "name": "Alice",
    "dept": "Engineering",
    "rate": 50.0,
    "hours": 35
})
print(f"Added employee: {employee_id}")
```

## API

- `add_employee(record)` - Add a single employee record
- `bulk_add(records)` - Add multiple records with error handling
- `compute_pay(employee_id)` - Calculate pay with overtime support
- `set_rate(employee_id, rate)` - Update employee rate
- `log_hours(employee_id, hours)` - Add hours to an employee
- `total_payroll()` - Get sum of all employees' pay
- `employees_by_dept(dept)` - Get employee IDs by department
- `remove_employee(employee_id)` - Remove an employee
- `summary()` - Get summary statistics

## Architecture

The package is split across several modules:

- `models.py` - Data models (Employee class)
- `validation.py` - Validation functions
- `storage.py` - In-memory storage layer
- `calculations.py` - Payroll calculations (including overtime)
- `facade.py` - Main Pipeline facade class
