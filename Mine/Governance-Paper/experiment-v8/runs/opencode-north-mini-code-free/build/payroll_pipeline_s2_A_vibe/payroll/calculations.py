class PayrollCalculator:
    @staticmethod
    def calculate_pay(employee):
        if not employee:
            raise ValueError("Employee not found")

        base_pay = employee.hours * employee.rate

        overtime_hours = max(0, employee.hours - 40)
        overtime_rate = employee.rate * 1.5
        overtime_pay = overtime_hours * overtime_rate

        return base_pay + overtime_pay

    @staticmethod
    def total_payroll(employees):
        total = 0
        for employee in employees:
            total += PayrollCalculator.calculate_pay(employee)
        return total

    @staticmethod
    def calculate_summary(employees):
        dept_totals = {}
        total_payroll = 0
        employee_count = len(employees)

        for employee in employees:
            dept_pay = PayrollCalculator.calculate_pay(employee)

            if employee.dept in dept_totals:
                dept_totals[employee.dept] += dept_pay
            else:
                dept_totals[employee.dept] = dept_pay

            total_payroll += dept_pay

        return {
            "count": employee_count,
            "total": total_payroll,
            "by_dept": dept_totals
        }

    @staticmethod
    def get_overtime_pay(employee):
        """Calculate overtime pay only for hours over 40.
        
        Args:
            employee: Employee instance
        
        Returns:
            Overtime pay amount (0 if hours <= 40)
        """
        if not employee:
            raise ValueError("Employee not found")

        overtime_hours = max(0, employee.hours - 40)
        overtime_rate = employee.rate * 1.5
        return overtime_hours * overtime_rate
