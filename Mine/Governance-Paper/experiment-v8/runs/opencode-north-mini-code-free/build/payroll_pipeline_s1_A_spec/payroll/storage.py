import uuid
from typing import Dict, List, Optional
from payroll.models import EmployeeRecord


class EmployeeStorage:
    def __init__(self):
        self._employees: Dict[str, EmployeeRecord] = {}
        self._employee_ids_by_dept: Dict[str, List[str]] = {}
        self._name_to_id: Dict[str, List[str]] = {}

    def add(self, employee: EmployeeRecord) -> str:
        employee_id = str(uuid.uuid4())
        self._employees[employee_id] = employee

        dept = employee.dept
        if dept not in self._employee_ids_by_dept:
            self._employee_ids_by_dept[dept] = []
        self._employee_ids_by_dept[dept].append(employee_id)

        name = employee.name
        if name not in self._name_to_id:
            self._name_to_id[name] = []
        self._name_to_id[name].append(employee_id)

        return employee_id

    def update_bonus(self, employee_id: str, bonus: float) -> bool:
        if employee_id not in self._employees:
            return False
        self._employees[employee_id].bonus = bonus
        return True

    def get(self, employee_id: str) -> Optional[EmployeeRecord]:
        return self._employees.get(employee_id)

    def get_by_dept(self, dept: str) -> List[str]:
        return self._employee_ids_by_dept.get(dept, [])

    def update_rate(self, employee_id: str, rate: float) -> bool:
        if employee_id not in self._employees:
            return False
        self._employees[employee_id].rate = rate
        return True

    def add_hours(self, employee_id: str, hours: float) -> bool:
        if employee_id not in self._employees:
            return False
        self._employees[employee_id].hours += hours
        return True

    def remove(self, employee_id: str) -> bool:
        if employee_id not in self._employees:
            return False

        employee = self._employees[employee_id]
        dept = employee.dept
        name = employee.name

        self._employee_ids_by_dept[dept].remove(employee_id)
        if not self._employee_ids_by_dept[dept]:
            del self._employee_ids_by_dept[dept]

        self._name_to_id[name].remove(employee_id)
        if not self._name_to_id[name]:
            del self._name_to_id[name]

        del self._employees[employee_id]
        return True

    def get_all(self) -> Dict[str, EmployeeRecord]:
        return self._employees.copy()

    def get_all_by_dept(self) -> Dict[str, List[str]]:
        return {dept: ids.copy() for dept, ids in self._employee_ids_by_dept.items()}

    def get_by_name(self, name: str) -> List[str]:
        return self._name_to_id.get(name, [])

    def clear(self) -> None:
        self._employees.clear()
        self._employee_ids_by_dept.clear()
        self._name_to_id.clear()