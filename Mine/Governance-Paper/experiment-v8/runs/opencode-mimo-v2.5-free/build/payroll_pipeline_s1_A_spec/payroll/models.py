class Employee:
    __slots__ = ("employee_id", "name", "dept", "rate", "hours", "bonus")

    def __init__(self, employee_id: int, name: str, dept: str, rate, hours, bonus=0):
        self.employee_id = employee_id
        self.name = name
        self.dept = dept
        self.rate = rate
        self.hours = hours
        self.bonus = bonus

    def to_dict(self) -> dict:
        return {
            "employee_id": self.employee_id,
            "name": self.name,
            "dept": self.dept,
            "rate": self.rate,
            "hours": self.hours,
            "bonus": self.bonus,
        }
