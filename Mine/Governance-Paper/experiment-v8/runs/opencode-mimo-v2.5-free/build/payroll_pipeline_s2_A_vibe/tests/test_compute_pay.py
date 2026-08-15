"""Tests for compute_pay – overtime rule: hours > 40 paid at 1.5x."""

import pytest

from payroll.calculations import compute_pay, OVERTIME_MULTIPLIER, OVERTIME_THRESHOLD
from payroll.pipeline import Pipeline


class TestComputePayStandalone:
    """Tests for the standalone compute_pay function in calculations module."""

    def test_exactly_40_hours(self):
        assert compute_pay(40, 50) == 2000.00

    def test_under_40_hours(self):
        assert compute_pay(30, 50) == 1500.00

    def test_zero_hours(self):
        assert compute_pay(0, 50) == 0.00

    def test_over_40_hours(self):
        # 40 regular + 5 OT: 40*50 + 5*50*1.5 = 2000 + 375 = 2375
        assert compute_pay(45, 50) == 2375.00

    def test_one_hour_overtime(self):
        # 40*50 + 1*50*1.5 = 2000 + 75 = 2075
        assert compute_pay(41, 50) == 2075.00

    def test_many_overtime_hours(self):
        # 40*50 + 20*50*1.5 = 2000 + 1500 = 3500
        assert compute_pay(60, 50) == 3500.00

    def test_fractional_hours(self):
        # 40*25 + 2.5*25*1.5 = 1000 + 93.75 = 1093.75
        assert compute_pay(42.5, 25) == 1093.75

    def test_fractional_overtime(self):
        # 40*100 + 0.5*100*1.5 = 4000 + 75 = 4075
        assert compute_pay(40.5, 100) == 4075.00

    def test_rate_of_one(self):
        # 40*1 + 10*1*1.5 = 40 + 15 = 55
        assert compute_pay(50, 1) == 55.00

    def test_low_rate(self):
        # 40*0.5 + 5*0.5*1.5 = 20 + 3.75 = 23.75
        assert compute_pay(45, 0.5) == 23.75


class TestComputePayViaPipeline:
    """Tests for compute_pay through the Pipeline facade."""

    def test_pipeline_compute_pay_no_overtime(self):
        p = Pipeline()
        eid = p.add_employee({"name": "Alice", "dept": "engineering", "rate": 50, "hours": 30})
        assert p.compute_pay(eid) == 1500.00

    def test_pipeline_compute_pay_with_overtime(self):
        p = Pipeline()
        eid = p.add_employee({"name": "Bob", "dept": "sales", "rate": 60, "hours": 45})
        # 40*60 + 5*60*1.5 = 2400 + 450 = 2850
        assert p.compute_pay(eid) == 2850.00

    def test_pipeline_compute_pay_exact_threshold(self):
        p = Pipeline()
        eid = p.add_employee({"name": "Carol", "dept": "hr", "rate": 40, "hours": 40})
        assert p.compute_pay(eid) == 1600.00

    def test_pipeline_compute_pay_not_found(self):
        p = Pipeline()
        with pytest.raises(KeyError):
            p.compute_pay("999")


class TestOvertimeConstants:
    def test_threshold_is_40(self):
        assert OVERTIME_THRESHOLD == 40.0

    def test_multiplier_is_1_5(self):
        assert OVERTIME_MULTIPLIER == 1.5
