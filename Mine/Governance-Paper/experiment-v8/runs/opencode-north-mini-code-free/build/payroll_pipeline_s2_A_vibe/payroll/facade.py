class Pipeline:
    def __init__(self):
        from .storage import EmployeeStorage
        from .validation import EmployeeValidator
        from .calculations import PayrollCalculator

        self.storage = EmployeeStorage()
        self.validator = EmployeeValidator()
        self.calculator = PayrollCalculator()

    def add_employee(self, record):
        employee_id = self.storage.add_employee(record)
        return employee_id

    def bulk_add(self, records):
        """Add multiple employee records in bulk.
        
        Keeps valid rows and returns a summary with added count and errors for bad ones.
        
        Args:
            records: List of employee record dictionaries to add.
        
        Returns:
            Dict with 'added': count of valid rows, 'errors': list of error records.
        """
        return self.storage.bulk_add(records)

    def compute_pay(self, employee_id):
        """Calculate pay for a specific employee with overtime rule.
        
        Hours over 40 are paid at 1.5x rate (time and a half).
        
        Args:
            employee_id: The ID of the employee to calculate pay for.
        
        Returns:
            Calculated pay amount as float.
        """
        employee = self.storage.get_employee(employee_id)
        return self.calculator.calculate_pay(employee)

    def set_rate(self, employee_id, rate):
        self.storage.set_rate(employee_id, rate)

    def log_hours(self, employee_id, hours):
        self.storage.log_hours(employee_id, hours)

    def total_payroll(self):
        return self.calculator.total_payroll(self.storage.get_all_employees())

    def employees_by_dept(self, dept):
        return self.storage.employees_by_dept(dept)

    def remove_employee(self, employee_id):
        self.storage.remove_employee(employee_id)

    def summary(self):
        employees = self.storage.get_all_employees()
        return self.calculator.calculate_summary(employees)
