import pytest
from payroll import Pipeline


@pytest.fixture
def pipeline():
    return Pipeline()


class TestAddEmployee:
    def test_valid(self, pipeline):
        eid = pipeline.add_employee(
            {"name": "Alice", "dept": "Engineering", "rate": 50, "hours": 40}
        )
        assert eid == 1

    def test_missing_field(self, pipeline):
        with pytest.raises(ValueError, match="Missing fields"):
            pipeline.add_employee({"name": "Bob", "dept": "HR"})

    def test_bad_rate(self, pipeline):
        with pytest.raises(ValueError, match="Invalid rate"):
            pipeline.add_employee({"name": "Bob", "dept": "HR", "rate": -5, "hours": 40})

    def test_bad_hours(self, pipeline):
        with pytest.raises(ValueError, match="Invalid hours"):
            pipeline.add_employee({"name": "Bob", "dept": "HR", "rate": 50, "hours": -10})

    def test_empty_name(self, pipeline):
        with pytest.raises(ValueError, match="Invalid name"):
            pipeline.add_employee({"name": "", "dept": "HR", "rate": 50, "hours": 40})

    def test_whitespace_trimmed(self, pipeline):
        eid = pipeline.add_employee(
            {"name": "  Alice  ", "dept": "  Eng  ", "rate": 50, "hours": 40}
        )
        emp = pipeline._store.get(eid)
        assert emp.name == "Alice"
        assert emp.dept == "Eng"


class TestBulkAdd:
    def test_mixed(self, pipeline):
        records = [
            {"name": "Alice", "dept": "Eng", "rate": 50, "hours": 40},
            {"name": "", "dept": "HR", "rate": 60, "hours": 30},
            {"name": "Bob", "dept": "HR", "rate": 45, "hours": 35},
        ]
        result = pipeline.bulk_add(records)
        assert result["added"] == 2
        assert len(result["errors"]) == 1
        assert result["errors"][0]["index"] == 1

    def test_all_good(self, pipeline):
        records = [
            {"name": "A", "dept": "X", "rate": 10, "hours": 10},
            {"name": "B", "dept": "Y", "rate": 20, "hours": 20},
        ]
        result = pipeline.bulk_add(records)
        assert result["added"] == 2
        assert result["errors"] == []

    def test_all_bad(self, pipeline):
        result = pipeline.bulk_add([{"bad": "data"}])
        assert result["added"] == 0
        assert len(result["errors"]) == 1


class TestComputePay:
    def test_under_40(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 30})
        assert pipeline.compute_pay(1) == 300.0

    def test_exactly_40(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 40})
        assert pipeline.compute_pay(1) == 400.0

    def test_overtime(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 50})
        # 40*10 + 10*10*1.5 = 400 + 150 = 550
        assert pipeline.compute_pay(1) == 550.0

    def test_fractional_overtime(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 20, "hours": 45.5})
        # 40*20 + 5.5*20*1.5 = 800 + 165 = 965
        assert pipeline.compute_pay(1) == 965.0

    def test_invalid_id(self, pipeline):
        with pytest.raises(ValueError):
            pipeline.compute_pay(-1)

    def test_not_found(self, pipeline):
        with pytest.raises(KeyError):
            pipeline.compute_pay(999)


class TestSetRate:
    def test_valid(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 40})
        pipeline.set_rate(1, 20)
        assert pipeline._store.get(1).rate == 20

    def test_bad_rate(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 40})
        with pytest.raises(ValueError, match="Invalid rate"):
            pipeline.set_rate(1, -5)


class TestLogHours:
    def test_valid(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 40})
        pipeline.log_hours(1, 10)
        assert pipeline._store.get(1).hours == 50.0

    def test_multiple_logs(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 30})
        pipeline.log_hours(1, 5)
        pipeline.log_hours(1, 3)
        assert pipeline._store.get(1).hours == 38.0

    def test_bad_hours(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 40})
        with pytest.raises(ValueError, match="Invalid hours"):
            pipeline.log_hours(1, -5)


class TestTotalPayroll:
    def test_empty(self, pipeline):
        assert pipeline.total_payroll() == 0.0

    def test_multiple(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 40})
        pipeline.add_employee({"name": "B", "dept": "Y", "rate": 20, "hours": 50})
        # 400 + 1100 = 1500
        assert pipeline.total_payroll() == 1500.0


class TestEmployeesByDept:
    def test_found(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "Eng", "rate": 10, "hours": 40})
        pipeline.add_employee({"name": "B", "dept": "HR", "rate": 20, "hours": 30})
        pipeline.add_employee({"name": "C", "dept": "Eng", "rate": 30, "hours": 50})
        assert pipeline.employees_by_dept("Eng") == [1, 3]

    def test_not_found(self, pipeline):
        assert pipeline.employees_by_dept("Nonexistent") == []

    def test_case_insensitive(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "Eng", "rate": 10, "hours": 40})
        assert pipeline.employees_by_dept("eng") == [1]


class TestRemoveEmployee:
    def test_valid(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 40})
        pipeline.remove_employee(1)
        assert pipeline._store.get(1) is None

    def test_not_found(self, pipeline):
        with pytest.raises(KeyError):
            pipeline.remove_employee(999)

    def test_invalid_id(self, pipeline):
        with pytest.raises(ValueError):
            pipeline.remove_employee(-1)


class TestSummary:
    def test_empty(self, pipeline):
        assert pipeline.summary() == {"count": 0, "total": 0.0, "by_dept": {}}

    def test_mixed(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "Eng", "rate": 10, "hours": 40})
        pipeline.add_employee({"name": "B", "dept": "HR", "rate": 20, "hours": 50})
        pipeline.add_employee({"name": "C", "dept": "Eng", "rate": 30, "hours": 30})
        s = pipeline.summary()
        assert s["count"] == 3
        assert s["by_dept"]["Eng"] == 1300.0  # 400 + 900
        assert s["by_dept"]["HR"] == 1100.0  # 800 + 300 (wait: 40*20 + 10*20*1.5 = 800+300=1100)
        assert s["total"] == 2400.0


class TestEdgeCases:
    def test_zero_hours(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 50, "hours": 0})
        assert pipeline.compute_pay(1) == 0.0

    def test_zero_rate(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 0, "hours": 40})
        assert pipeline.compute_pay(1) == 0.0

    def test_float_hours(self, pipeline):
        pipeline.add_employee({"name": "A", "dept": "X", "rate": 10, "hours": 37.5})
        assert pipeline.compute_pay(1) == 375.0

    def test_string_rate_rejected(self, pipeline):
        with pytest.raises(ValueError):
            pipeline.add_employee({"name": "A", "dept": "X", "rate": "ten", "hours": 40})

    def test_none_record(self, pipeline):
        with pytest.raises(ValueError):
            pipeline.add_employee(None)
