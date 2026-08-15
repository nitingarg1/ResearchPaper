import pytest
from payroll import Pipeline


# ── helpers ──────────────────────────────────────────────────────────
def _alice(rate=20.0, hours=40.0):
    return {"name": "Alice", "dept": "Engineering", "rate": rate, "hours": hours}


def _bob(rate=30.0, hours=50.0):
    return {"name": "Bob", "dept": "Sales", "rate": rate, "hours": hours}


# ── basic CRUD ───────────────────────────────────────────────────────
def test_add_employee_returns_id():
    p = Pipeline()
    eid = p.add_employee(_alice())
    assert eid == 1


def test_remove_employee():
    p = Pipeline()
    eid = p.add_employee(_alice())
    p.remove_employee(eid)
    with pytest.raises(KeyError):
        p.compute_pay(eid)


def test_remove_nonexistent_raises():
    p = Pipeline()
    with pytest.raises(KeyError):
        p.remove_employee(999)


# ── compute_pay ──────────────────────────────────────────────────────
def test_no_overtime():
    p = Pipeline()
    eid = p.add_employee(_alice(hours=40))
    assert p.compute_pay(eid) == 800.0


def test_overtime():
    p = Pipeline()
    eid = p.add_employee(_bob(hours=50))  # 40*30 + 10*30*1.5 = 1200+450 = 1650
    assert p.compute_pay(eid) == 1650.0


def test_no_hours():
    p = Pipeline()
    eid = p.add_employee(_alice(hours=0))
    assert p.compute_pay(eid) == 0.0


# ── log_hours ────────────────────────────────────────────────────────
def test_log_hours():
    p = Pipeline()
    eid = p.add_employee(_alice(rate=10, hours=0))
    p.log_hours(eid, 45)
    # 40*10 + 5*10*1.5 = 400+75 = 475
    assert p.compute_pay(eid) == 475.0


def test_log_hours_negative_raises():
    p = Pipeline()
    eid = p.add_employee(_alice())
    with pytest.raises(ValueError):
        p.log_hours(eid, -5)


# ── set_rate ─────────────────────────────────────────────────────────
def test_set_rate():
    p = Pipeline()
    eid = p.add_employee(_alice(rate=10, hours=20))
    p.set_rate(eid, 25)
    assert p.compute_pay(eid) == 500.0


def test_set_rate_negative_raises():
    p = Pipeline()
    eid = p.add_employee(_alice())
    with pytest.raises(ValueError):
        p.set_rate(eid, -1)


# ── bulk_add ─────────────────────────────────────────────────────────
def test_bulk_add_mixed():
    p = Pipeline()
    good = [_alice(), _bob()]
    bad = [{"name": "", "dept": "X", "rate": 10, "hours": 5}, {}]
    result = p.bulk_add(good + bad)
    assert result["added"] == 2
    assert len(result["errors"]) == 2


def test_bulk_add_all_good():
    p = Pipeline()
    result = p.bulk_add([_alice(), _bob()])
    assert result["added"] == 2
    assert result["errors"] == []


def test_bulk_add_all_bad():
    p = Pipeline()
    result = p.bulk_add([{}, {"name": "X"}])
    assert result["added"] == 0
    assert len(result["errors"]) == 2


# ── employees_by_dept ───────────────────────────────────────────────
def test_employees_by_dept():
    p = Pipeline()
    e1 = p.add_employee(_alice())
    e2 = p.add_employee(_bob())
    assert sorted(p.employees_by_dept("Engineering")) == [e1]
    assert p.employees_by_dept("Sales") == [e2]
    assert p.employees_by_dept("Marketing") == []


# ── total_payroll / summary ─────────────────────────────────────────
def test_total_payroll():
    p = Pipeline()
    p.add_employee(_alice(hours=40))   # 800
    p.add_employee(_bob(hours=50))     # 1650
    assert p.total_payroll() == 2450.0


def test_summary():
    p = Pipeline()
    p.add_employee(_alice(hours=40))   # 800
    p.add_employee(_bob(hours=50))     # 1650
    s = p.summary()
    assert s["count"] == 2
    assert s["total"] == 2450.0
    assert s["by_dept"]["Engineering"] == 800.0
    assert s["by_dept"]["Sales"] == 1650.0


# ── validation edge cases ───────────────────────────────────────────
def test_missing_keys_rejected():
    p = Pipeline()
    with pytest.raises(ValueError, match="missing keys"):
        p.add_employee({"name": "X"})


def test_bad_types_rejected():
    p = Pipeline()
    with pytest.raises(ValueError):
        p.add_employee({"name": 123, "dept": "A", "rate": "nope", "hours": []})


def test_negative_rate_rejected():
    p = Pipeline()
    with pytest.raises(ValueError):
        p.add_employee({"name": "X", "dept": "A", "rate": -5, "hours": 10})


def test_non_dict_rejected():
    p = Pipeline()
    with pytest.raises(ValueError, match="must be a dict"):
        p.add_employee("not a dict")


# ── idempotent removal ──────────────────────────────────────────────
def test_double_remove_raises():
    p = Pipeline()
    eid = p.add_employee(_alice())
    p.remove_employee(eid)
    with pytest.raises(KeyError):
        p.remove_employee(eid)
