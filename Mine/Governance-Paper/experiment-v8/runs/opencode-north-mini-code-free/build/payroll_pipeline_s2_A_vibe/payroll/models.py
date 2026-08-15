class Employee:
    def __init__(self, employee_id, name, dept, rate, hours):
        self.employee_id = employee_id
        self.name = name
        self.dept = dept
        self.rate = rate
        self.hours = hours

    def to_dict(self):
        return {
            "employee_id": self.employee_id,
            "name": self.name,
            "dept": self.dept,
            "rate": self.rate,
            "hours": self.hours
        }
