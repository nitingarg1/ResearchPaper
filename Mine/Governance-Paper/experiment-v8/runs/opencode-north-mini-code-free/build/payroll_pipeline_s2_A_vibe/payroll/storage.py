import uuid
from .models import Employee

class EmployeeStorage:
    def __init__(self):
        self.employees = {}
        self.next_id = 1

    def add_employee(self, record):
        from .validation import EmployeeValidator

        EmployeeValidator.validate_employee_record(record)

        employee_id = self.next_id
        self.next_id += 1

        employee = Employee(employee_id, record["name"], record["dept"],
                          record["rate"], record["hours"])
        self.employees[employee_id] = employee
        return employee_id

    def bulk_add(self, records):
        added_count = 0
        errors = []

        for idx, record in enumerate(records):
            try:
                employee_id = self.add_employee(record)
                added_count += 1
            except Exception as e:
                errors.append({
                    "row": idx + 1,
                    "error": str(e),
                    "data": record
                })

        return {"added": added_count, "errors": errors}

    def get_employee(self, employee_id):
        return self.employees.get(employee_id)

    def get_all_employees(self):
        return list(self.employees.values())

    def set_rate(self, employee_id, rate):
        from .validation import EmployeeValidator

        EmployeeValidator.validate_rate(rate)

        employee = self.employees.get(employee_id)
        if not employee:
            raise ValueError(f"Employee with ID {employee_id} not found")

        employee.rate = rate

    def log_hours(self, employee_id, hours):
        from .validation import EmployeeValidator

        EmployeeValidator.validate_hours(hours)

        employee = self.employees.get(employee_id)
        if not employee:
            raise ValueError(f"Employee with ID {employee_id} not found")

        employee.hours += hours

    def employees_by_dept(self, dept):
        return [emp.employee_id for emp in self.employees.values() if emp.dept == dept]

    def remove_employee(self, employee_id):
        if employee_id in self.employees:
            del self.employees[employee_id]
            return True
        return False
