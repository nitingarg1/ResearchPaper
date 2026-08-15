from payroll.calculations import compute_pay
from payroll.models import Employee
from payroll.storage import EmployeeStore
from payroll.validation import validate_record, validate_rate, validate_hours


class Pipeline:
    def __init__(self):
        self._store = EmployeeStore()

    def add_employee(self, record: dict) -> int:
        errors = validate_record(record)
        if errors:
            raise ValueError("; ".join(errors))
        emp = Employee(
            name=record["name"].strip(),
            dept=record["dept"].strip(),
            rate=float(record["rate"]),
            hours=float(record["hours"]),
        )
        return self._store.add(emp)

    def bulk_add(self, records: list[dict]) -> dict:
        added = 0
        errors = []
        for i, rec in enumerate(records):
            errs = validate_record(rec)
            if errs:
                errors.append({"index": i, "record": rec, "errors": errs})
            else:
                emp = Employee(
                    name=rec["name"].strip(),
                    dept=rec["dept"].strip(),
                    rate=float(rec["rate"]),
                    hours=float(rec["hours"]),
                )
                self._store.add(emp)
                added += 1
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: int) -> float:
        emp = self._get_or_raise(employee_id)
        return compute_pay(emp.rate, emp.hours)

    def set_rate(self, employee_id: int, rate: float):
        errs = validate_rate(rate)
        if errs:
            raise ValueError("; ".join(errs))
        emp = self._get_or_raise(employee_id)
        emp.rate = float(rate)

    def log_hours(self, employee_id: int, hours: float):
        errs = validate_hours(hours)
        if errs:
            raise ValueError("; ".join(errs))
        emp = self._get_or_raise(employee_id)
        emp.hours += float(hours)

    def total_payroll(self) -> float:
        return sum(self.compute_pay(e.employee_id) for e in self._store.all_employees())

    def employees_by_dept(self, dept: str) -> list[int]:
        return self._store.by_dept(dept)

    def remove_employee(self, employee_id: int):
        if not self._store.remove(employee_id):
            raise KeyError(f"Employee {employee_id} not found")

    def summary(self) -> dict:
        employees = self._store.all_employees()
        total = sum(self.compute_pay(e.employee_id) for e in employees)
        by_dept: dict[str, float] = {}
        for emp in employees:
            pay = self.compute_pay(emp.employee_id)
            by_dept[emp.dept] = by_dept.get(emp.dept, 0.0) + pay
        return {"count": len(employees), "total": total, "by_dept": by_dept}

    def _get_or_raise(self, employee_id: int) -> Employee:
        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")
        return emp
