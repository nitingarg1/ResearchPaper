class Pipeline:
    def __init__(self):
        from payroll.storage import EmployeeStorage
        from payroll.calculations import PayrollCalculator
        self._storage = EmployeeStorage()
        self._calculator = PayrollCalculator(self._storage)

    def add_employee(self, record):
        from payroll.validation import validate_employee_record
        from payroll.models import EmployeeRecord
        validate_employee_record(record)
        employee = EmployeeRecord.from_dict(record)
        return self._storage.add(employee)

    def bulk_add(self, records):
        from payroll.validation import validate_employee_record
        added_records = []
        errors = []

        for record in records:
            try:
                validate_employee_record(record)
                from payroll.models import EmployeeRecord
                employee = EmployeeRecord.from_dict(record)
                employee_id = self._storage.add(employee)
                added_records.append(employee_id)
            except ValueError as e:
                errors.append(str(e))

        return {'added': len(added_records), 'errors': errors}

    def compute_pay(self, employee_id):
        return self._calculator.compute_pay(employee_id)

    def set_rate(self, employee_id, rate):
        from payroll.validation import validate_rate
        validate_rate(rate)
        if not self._storage.update_rate(employee_id, rate):
            raise ValueError(f"Employee not found: {employee_id}")

    def set_bonus(self, employee_id, amount):
        from payroll.validation import validate_bonus
        validate_bonus(amount)
        if not self._storage.update_bonus(employee_id, amount):
            raise ValueError(f"Employee not found: {employee_id}")

    def log_hours(self, employee_id, hours):
        from payroll.validation import validate_hours
        validate_hours(hours)
        if not self._storage.add_hours(employee_id, hours):
            raise ValueError(f"Employee not found: {employee_id}")

    def total_payroll(self):
        return self._calculator.total_payroll()

    def employees_by_dept(self, dept):
        return self._storage.get_by_dept(dept)

    def remove_employee(self, employee_id):
        if not self._storage.remove(employee_id):
            raise ValueError(f"Employee not found: {employee_id}")

    def summary(self):
        return self._calculator.summary()