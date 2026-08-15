import pytest
from payroll import Pipeline


@pytest.fixture
def p():
    return Pipeline()


class TestAddEmployee:
    def test_add_returns_id(self, p):
        eid = p.add_employee({"name": "Alice", "dept": "eng", "rate": 50, "hours": 40})
        assert isinstance(eid, int)
        assert eid >= 1

    def test_add_sequential_ids(self, p):
        e1 = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 0})
        e2 = p.add_employee({"name": "B", "dept": "x", "rate": 10, "hours": 0})
        assert e2 == e1 + 1


class TestValidation:
    def test_missing_key(self, p):
        with pytest.raises(ValueError, match="missing keys"):
            p.add_employee({"name": "A", "dept": "x"})

    def test_bad_rate_type(self, p):
        with pytest.raises(ValueError, match="rate must be numeric"):
            p.add_employee({"name": "A", "dept": "x", "rate": "fifty", "hours": 10})

    def test_negative_hours(self, p):
        with pytest.raises(ValueError, match="hours must be non-negative"):
            p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": -5})

    def test_empty_name(self, p):
        with pytest.raises(ValueError, match="name must be a non-empty string"):
            p.add_employee({"name": "", "dept": "x", "rate": 10, "hours": 5})

    def test_non_dict_record(self, p):
        with pytest.raises(ValueError, match="record must be a dict"):
            p.add_employee("not a dict")


class TestComputePay:
    def test_no_overtime(self, p):
        eid = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 40})
        assert p.compute_pay(eid) == 400.0

    def test_exact_overtime_boundary(self, p):
        eid = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 40})
        assert p.compute_pay(eid) == 400.0

    def test_overtime(self, p):
        eid = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 45})
        # 40*10 + 5*10*1.5 = 400 + 75 = 475
        assert p.compute_pay(eid) == 475.0

    def test_zero_hours(self, p):
        eid = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 0})
        assert p.compute_pay(eid) == 0.0

    def test_unknown_id(self, p):
        with pytest.raises(KeyError, match="not found"):
            p.compute_pay(999)

    def test_bad_id_type(self, p):
        with pytest.raises(ValueError, match="must be an integer"):
            p.compute_pay("abc")


class TestSetRate:
    def test_updates_rate(self, p):
        eid = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 40})
        p.set_rate(eid, 20)
        assert p.compute_pay(eid) == 800.0

    def test_bad_rate(self, p):
        eid = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 40})
        with pytest.raises(ValueError, match="rate must be non-negative"):
            p.set_rate(eid, -5)


class TestLogHours:
    def test_adds_hours(self, p):
        eid = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 10})
        p.log_hours(eid, 5)
        # 15 hours at 10/hr = 150
        assert p.compute_pay(eid) == 150.0

    def test_log_past_overtime(self, p):
        eid = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 38})
        p.log_hours(eid, 5)
        # 43 hours: 40*10 + 3*10*1.5 = 400+45 = 445
        assert p.compute_pay(eid) == 445.0


class TestTotalPayroll:
    def test_empty(self, p):
        assert p.total_payroll() == 0.0

    def test_multiple(self, p):
        p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 40})
        p.add_employee({"name": "B", "dept": "y", "rate": 20, "hours": 30})
        # 400 + 600 = 1000
        assert p.total_payroll() == 1000.0


class TestEmployeesByDept:
    def test_basic(self, p):
        e1 = p.add_employee({"name": "A", "dept": "eng", "rate": 10, "hours": 40})
        e2 = p.add_employee({"name": "B", "dept": "sales", "rate": 10, "hours": 40})
        e3 = p.add_employee({"name": "C", "dept": "eng", "rate": 10, "hours": 40})
        assert sorted(p.employees_by_dept("eng")) == sorted([e1, e3])

    def test_empty_dept(self, p):
        assert p.employees_by_dept("nonexistent") == []


class TestRemoveEmployee:
    def test_remove(self, p):
        eid = p.add_employee({"name": "A", "dept": "x", "rate": 10, "hours": 40})
        p.remove_employee(eid)
        with pytest.raises(KeyError, match="not found"):
            p.compute_pay(eid)

    def test_remove_nonexistent(self, p):
        with pytest.raises(KeyError, match="not found"):
            p.remove_employee(999)


class TestSummary:
    def test_empty(self, p):
        s = p.summary()
        assert s == {"count": 0, "total": 0.0, "by_dept": {}}

    def test_mixed(self, p):
        p.add_employee({"name": "A", "dept": "eng", "rate": 10, "hours": 40})
        p.add_employee({"name": "B", "dept": "eng", "rate": 20, "hours": 45})
        p.add_employee({"name": "C", "dept": "sales", "rate": 15, "hours": 30})
        s = p.summary()
        assert s["count"] == 3
        # A: 400, B: 40*20+5*20*1.5=800+150=950, C: 450
        assert s["total"] == 1800.0
        assert s["by_dept"]["eng"] == 1350.0
        assert s["by_dept"]["sales"] == 450.0
