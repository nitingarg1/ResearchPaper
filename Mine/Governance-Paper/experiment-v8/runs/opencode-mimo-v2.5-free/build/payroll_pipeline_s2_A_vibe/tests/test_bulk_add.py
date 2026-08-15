"""Tests for Pipeline.bulk_add – valid rows kept, errors reported."""

import pytest

from payroll.pipeline import Pipeline
from payroll.validation import ValidationError

VALID = {"name": "Alice", "dept": "engineering", "rate": 50, "hours": 40}


class TestBulkAddHappyPath:
    def test_all_valid(self):
        p = Pipeline()
        records = [
            {"name": "Alice", "dept": "engineering", "rate": 50, "hours": 40},
            {"name": "Bob", "dept": "sales", "rate": 60, "hours": 35},
            {"name": "Carol", "dept": "hr", "rate": 45, "hours": 42},
        ]
        result = p.bulk_add(records)
        assert result["added"] == 3
        assert result["errors"] == []
        assert p.total_payroll() > 0

    def test_empty_list(self):
        p = Pipeline()
        result = p.bulk_add([])
        assert result == {"added": 0, "errors": []}

    def test_single_valid(self):
        p = Pipeline()
        result = p.bulk_add([VALID])
        assert result["added"] == 1
        assert result["errors"] == []


class TestBulkAddErrorsReported:
    def test_one_bad_record(self):
        p = Pipeline()
        bad = {"name": "", "dept": "engineering", "rate": 50, "hours": 40}
        result = p.bulk_add([VALID, bad])
        assert result["added"] == 1
        assert len(result["errors"]) == 1
        assert result["errors"][0]["index"] == 1
        assert "Name must be a non-empty string" in result["errors"][0]["error"]

    def test_multiple_errors(self):
        p = Pipeline()
        records = [
            {"name": "", "dept": "engineering", "rate": 50, "hours": 40},
            {"name": "Bob", "dept": "invalid", "rate": 60, "hours": 35},
            {"name": "Carol", "dept": "hr", "rate": -10, "hours": 42},
        ]
        result = p.bulk_add(records)
        assert result["added"] == 0
        assert len(result["errors"]) == 3

    def test_error_preserves_original_record(self):
        p = Pipeline()
        bad = {"name": 123, "dept": "engineering", "rate": 50, "hours": 40}
        result = p.bulk_add([bad])
        assert result["errors"][0]["record"] == bad

    def test_valid_stored_even_when_errors_exist(self):
        p = Pipeline()
        bad = {"name": "", "dept": "engineering", "rate": 50, "hours": 40}
        result = p.bulk_add([VALID, bad, VALID])
        assert result["added"] == 2
        assert result["errors"][0]["index"] == 1

    def test_mixed_all_error_types(self):
        p = Pipeline()
        records = [
            {"name": "Alice", "dept": "engineering", "rate": 50, "hours": 40},
            {"name": "", "dept": "sales", "rate": 60, "hours": 35},
            {"name": "Carol", "dept": "invalid_dept", "rate": 45, "hours": 42},
            {"name": "Dave", "dept": "engineering", "rate": "abc", "hours": 40},
            {"name": "Eve", "dept": "marketing", "rate": 55, "hours": -5},
        ]
        result = p.bulk_add(records)
        assert result["added"] == 1
        assert len(result["errors"]) == 4


class TestBulkAddIndexTracking:
    def test_indices_are_correct(self):
        p = Pipeline()
        records = [
            VALID,
            {"name": "", "dept": "engineering", "rate": 50, "hours": 40},
            {"name": "Carol", "dept": "hr", "rate": 45, "hours": 42},
            {"name": "", "dept": "engineering", "rate": 50, "hours": 40},
        ]
        result = p.bulk_add(records)
        indices = [e["index"] for e in result["errors"]]
        assert indices == [1, 3]
