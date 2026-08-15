"""Tests for payroll.validation – covers every rejection path for add_employee."""

import pytest

from payroll.validation import (
    ValidationError,
    validate_employee_record,
    validate_hours,
    validate_rate,
)

VALID_RECORD = {"name": "Alice", "dept": "engineering", "rate": 50, "hours": 40}


# ── validate_employee_record: happy path ──────────────────────────────────


class TestValidRecord:
    def test_valid_record(self):
        result = validate_employee_record(VALID_RECORD)
        assert result == {"name": "Alice", "dept": "engineering", "rate": 50.0, "hours": 40.0}

    def test_whitespace_name_is_stripped(self):
        result = validate_employee_record({**VALID_RECORD, "name": "  Alice  "})
        assert result["name"] == "Alice"

    def test_dept_is_lowercased(self):
        result = validate_employee_record({**VALID_RECORD, "dept": "Engineering"})
        assert result["dept"] == "engineering"

    def test_string_numeric_rate(self):
        result = validate_employee_record({**VALID_RECORD, "rate": "75.5"})
        assert result["rate"] == 75.5

    def test_string_numeric_hours(self):
        result = validate_employee_record({**VALID_RECORD, "hours": "10.5"})
        assert result["hours"] == 10.5

    def test_zero_hours(self):
        result = validate_employee_record({**VALID_RECORD, "hours": 0})
        assert result["hours"] == 0.0


# ── validate_employee_record: non-dict input ──────────────────────────────


class TestNonDictInput:
    def test_list_rejected(self):
        with pytest.raises(ValidationError, match="Expected a dict"):
            validate_employee_record([])

    def test_string_rejected(self):
        with pytest.raises(ValidationError, match="Expected a dict"):
            validate_employee_record("not a dict")

    def test_none_rejected(self):
        with pytest.raises(ValidationError, match="Expected a dict"):
            validate_employee_record(None)


# ── validate_employee_record: missing fields ──────────────────────────────


class TestMissingFields:
    def test_missing_name(self):
        rec = {k: v for k, v in VALID_RECORD.items() if k != "name"}
        with pytest.raises(ValidationError, match="Missing required fields.*name"):
            validate_employee_record(rec)

    def test_missing_dept(self):
        rec = {k: v for k, v in VALID_RECORD.items() if k != "dept"}
        with pytest.raises(ValidationError, match="Missing required fields.*dept"):
            validate_employee_record(rec)

    def test_missing_rate(self):
        rec = {k: v for k, v in VALID_RECORD.items() if k != "rate"}
        with pytest.raises(ValidationError, match="Missing required fields.*rate"):
            validate_employee_record(rec)

    def test_missing_hours(self):
        rec = {k: v for k, v in VALID_RECORD.items() if k != "hours"}
        with pytest.raises(ValidationError, match="Missing required fields.*hours"):
            validate_employee_record(rec)

    def test_multiple_missing(self):
        with pytest.raises(ValidationError, match="Missing required fields"):
            validate_employee_record({"name": "Bob"})

    def test_empty_dict(self):
        with pytest.raises(ValidationError, match="Missing required fields"):
            validate_employee_record({})


# ── validate_employee_record: name validation ─────────────────────────────


class TestNameValidation:
    def test_empty_string(self):
        with pytest.raises(ValidationError, match="Name must be a non-empty string"):
            validate_employee_record({**VALID_RECORD, "name": ""})

    def test_whitespace_only(self):
        with pytest.raises(ValidationError, match="Name must be a non-empty string"):
            validate_employee_record({**VALID_RECORD, "name": "   "})

    def test_non_string(self):
        with pytest.raises(ValidationError, match="Name must be a non-empty string"):
            validate_employee_record({**VALID_RECORD, "name": 123})

    def test_none(self):
        with pytest.raises(ValidationError, match="Name must be a non-empty string"):
            validate_employee_record({**VALID_RECORD, "name": None})


# ── validate_employee_record: dept validation ─────────────────────────────


class TestDeptValidation:
    def test_empty_string(self):
        with pytest.raises(ValidationError, match="Department must be a non-empty string"):
            validate_employee_record({**VALID_RECORD, "dept": ""})

    def test_whitespace_only(self):
        with pytest.raises(ValidationError, match="Department must be a non-empty string"):
            validate_employee_record({**VALID_RECORD, "dept": "   "})

    def test_non_string(self):
        with pytest.raises(ValidationError, match="Department must be a non-empty string"):
            validate_employee_record({**VALID_RECORD, "dept": 42})

    def test_unsupported_department(self):
        with pytest.raises(ValidationError, match="Department.*not in supported set"):
            validate_employee_record({**VALID_RECORD, "dept": "research"})

    def test_unsupported_department_case_insensitive(self):
        with pytest.raises(ValidationError, match="Department.*not in supported set"):
            validate_employee_record({**VALID_RECORD, "dept": "Research"})


# ── validate_employee_record: rate validation ─────────────────────────────


class TestRateValidation:
    def test_non_numeric_string(self):
        with pytest.raises(ValidationError, match="Rate must be numeric"):
            validate_employee_record({**VALID_RECORD, "rate": "abc"})

    def test_none(self):
        with pytest.raises(ValidationError, match="Rate must be numeric"):
            validate_employee_record({**VALID_RECORD, "rate": None})

    def test_list(self):
        with pytest.raises(ValidationError, match="Rate must be numeric"):
            validate_employee_record({**VALID_RECORD, "rate": [1]})

    def test_zero_rate(self):
        with pytest.raises(ValidationError, match="Rate must be positive"):
            validate_employee_record({**VALID_RECORD, "rate": 0})

    def test_negative_rate(self):
        with pytest.raises(ValidationError, match="Rate must be positive"):
            validate_employee_record({**VALID_RECORD, "rate": -25})

    def test_negative_string_rate(self):
        with pytest.raises(ValidationError, match="Rate must be positive"):
            validate_employee_record({**VALID_RECORD, "rate": "-50"})


# ── validate_employee_record: hours validation ────────────────────────────


class TestHoursValidation:
    def test_non_numeric_string(self):
        with pytest.raises(ValidationError, match="Hours must be numeric"):
            validate_employee_record({**VALID_RECORD, "hours": "abc"})

    def test_none(self):
        with pytest.raises(ValidationError, match="Hours must be numeric"):
            validate_employee_record({**VALID_RECORD, "hours": None})

    def test_list(self):
        with pytest.raises(ValidationError, match="Hours must be numeric"):
            validate_employee_record({**VALID_RECORD, "hours": [1]})

    def test_negative_hours(self):
        with pytest.raises(ValidationError, match="Hours cannot be negative"):
            validate_employee_record({**VALID_RECORD, "hours": -5})

    def test_negative_string_hours(self):
        with pytest.raises(ValidationError, match="Hours cannot be negative"):
            validate_employee_record({**VALID_RECORD, "hours": "-10"})


# ── validate_rate (standalone) ────────────────────────────────────────────


class TestValidateRate:
    def test_valid_int(self):
        assert validate_rate(50) == 50.0

    def test_valid_float(self):
        assert validate_rate(50.5) == 50.5

    def test_valid_string(self):
        assert validate_rate("75") == 75.0

    def test_zero_rejected(self):
        with pytest.raises(ValidationError, match="Rate must be positive"):
            validate_rate(0)

    def test_negative_rejected(self):
        with pytest.raises(ValidationError, match="Rate must be positive"):
            validate_rate(-10)

    def test_non_numeric_rejected(self):
        with pytest.raises(ValidationError, match="Rate must be numeric"):
            validate_rate("abc")


# ── validate_hours (standalone) ───────────────────────────────────────────


class TestValidateHours:
    def test_valid_int(self):
        assert validate_hours(40) == 40.0

    def test_valid_float(self):
        assert validate_hours(37.5) == 37.5

    def test_valid_string(self):
        assert validate_hours("20") == 20.0

    def test_zero_accepted(self):
        assert validate_hours(0) == 0.0

    def test_negative_rejected(self):
        with pytest.raises(ValidationError, match="Hours cannot be negative"):
            validate_hours(-1)

    def test_non_numeric_rejected(self):
        with pytest.raises(ValidationError, match="Hours must be numeric"):
            validate_hours("abc")
