"""Tests for Pipeline.set_rate, log_hours, and total_payroll."""

import pytest

from payroll.pipeline import Pipeline
from payroll.validation import ValidationError


def _make_pipeline_with_alice(rate=50, hours=40):
    p = Pipeline()
    eid = p.add_employee({"name": "Alice", "dept": "engineering", "rate": rate, "hours": hours})
    return p, eid


# ── set_rate ────────────────────────────────────────────────────────────────


class TestSetRate:
    def test_set_rate_updates_rate(self):
        p, eid = _make_pipeline_with_alice(rate=50)
        p.set_rate(eid, 75)
        assert p.compute_pay(eid) == 75 * 40

    def test_set_rate_valid_string(self):
        p, eid = _make_pipeline_with_alice(rate=50)
        p.set_rate(eid, "60.5")
        assert p.compute_pay(eid) == 60.5 * 40

    def test_set_rate_zero_rejected(self):
        p, eid = _make_pipeline_with_alice(rate=50)
        with pytest.raises(ValidationError, match="Rate must be positive"):
            p.set_rate(eid, 0)

    def test_set_rate_negative_rejected(self):
        p, eid = _make_pipeline_with_alice(rate=50)
        with pytest.raises(ValidationError, match="Rate must be positive"):
            p.set_rate(eid, -10)

    def test_set_rate_non_numeric_rejected(self):
        p, eid = _make_pipeline_with_alice(rate=50)
        with pytest.raises(ValidationError, match="Rate must be numeric"):
            p.set_rate(eid, "abc")

    def test_set_rate_none_rejected(self):
        p, eid = _make_pipeline_with_alice(rate=50)
        with pytest.raises(ValidationError, match="Rate must be numeric"):
            p.set_rate(eid, None)

    def test_set_rate_employee_not_found(self):
        p = _make_pipeline_with_alice()[0]
        with pytest.raises(KeyError, match="not found"):
            p.set_rate("999", 50)


# ── log_hours ───────────────────────────────────────────────────────────────


class TestLogHours:
    def test_log_hours_adds_to_existing(self):
        p, eid = _make_pipeline_with_alice(hours=20)
        p.log_hours(eid, 10)
        assert p.compute_pay(eid) == 30 * 50

    def test_log_hours_multiple_calls_accumulate(self):
        p, eid = _make_pipeline_with_alice(hours=0)
        p.log_hours(eid, 10)
        p.log_hours(eid, 15)
        p.log_hours(eid, 5)
        assert p.compute_pay(eid) == 30 * 50

    def test_log_hours_triggers_overtime(self):
        p, eid = _make_pipeline_with_alice(rate=50, hours=35)
        p.log_hours(eid, 10)
        # 45 hours: 40*50 + 5*50*1.5 = 2000 + 375 = 2375
        assert p.compute_pay(eid) == 2375.0

    def test_log_hours_valid_string(self):
        p, eid = _make_pipeline_with_alice(hours=20)
        p.log_hours(eid, "10")
        assert p.compute_pay(eid) == 30 * 50

    def test_log_hours_zero_accepted(self):
        p, eid = _make_pipeline_with_alice(hours=20)
        p.log_hours(eid, 0)
        assert p.compute_pay(eid) == 20 * 50

    def test_log_hours_negative_rejected(self):
        p, eid = _make_pipeline_with_alice(hours=20)
        with pytest.raises(ValidationError, match="Hours cannot be negative"):
            p.log_hours(eid, -5)

    def test_log_hours_non_numeric_rejected(self):
        p, eid = _make_pipeline_with_alice(hours=20)
        with pytest.raises(ValidationError, match="Hours must be numeric"):
            p.log_hours(eid, "xyz")

    def test_log_hours_none_rejected(self):
        p, eid = _make_pipeline_with_alice(hours=20)
        with pytest.raises(ValidationError, match="Hours must be numeric"):
            p.log_hours(eid, None)

    def test_log_hours_employee_not_found(self):
        p = _make_pipeline_with_alice()[0]
        with pytest.raises(KeyError, match="not found"):
            p.log_hours("999", 10)


# ── total_payroll ───────────────────────────────────────────────────────────


class TestTotalPayroll:
    def test_total_empty(self):
        p = Pipeline()
        assert p.total_payroll() == 0.0

    def test_total_single_employee(self):
        p, _ = _make_pipeline_with_alice(rate=50, hours=40)
        assert p.total_payroll() == 2000.0

    def test_total_multiple_employees(self):
        p = Pipeline()
        p.add_employee({"name": "Alice", "dept": "engineering", "rate": 50, "hours": 40})
        p.add_employee({"name": "Bob", "dept": "sales", "rate": 60, "hours": 30})
        # Alice: 2000, Bob: 1800
        assert p.total_payroll() == 3800.0

    def test_total_with_overtime(self):
        p = Pipeline()
        p.add_employee({"name": "Alice", "dept": "engineering", "rate": 50, "hours": 45})
        # 40*50 + 5*50*1.5 = 2375
        assert p.total_payroll() == 2375.0

    def test_total_reflects_rate_change(self):
        p, eid = _make_pipeline_with_alice(rate=50, hours=40)
        assert p.total_payroll() == 2000.0
        p.set_rate(eid, 100)
        assert p.total_payroll() == 4000.0

    def test_total_reflects_logged_hours(self):
        p, eid = _make_pipeline_with_alice(rate=50, hours=40)
        assert p.total_payroll() == 2000.0
        p.log_hours(eid, 10)
        # 50 hours: 40*50 + 10*50*1.5 = 2000 + 750 = 2750
        assert p.total_payroll() == 2750.0

    def test_total_excludes_removed_employee(self):
        p = Pipeline()
        eid1 = p.add_employee({"name": "Alice", "dept": "engineering", "rate": 50, "hours": 40})
        p.add_employee({"name": "Bob", "dept": "sales", "rate": 60, "hours": 30})
        assert p.total_payroll() == 3800.0
        p.remove_employee(eid1)
        assert p.total_payroll() == 1800.0
