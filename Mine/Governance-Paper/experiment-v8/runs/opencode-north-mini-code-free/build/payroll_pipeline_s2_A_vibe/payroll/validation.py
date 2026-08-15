class ValidationError(Exception):
    pass

class EmployeeValidator:
    @staticmethod
    def validate_employee_record(record):
        if not isinstance(record, dict):
            raise ValidationError(f"Record must be a dict, got {type(record).__name__}")

        required_fields = ["name", "dept", "rate", "hours"]
        for field in required_fields:
            if field not in record:
                raise ValidationError(f"Missing required field: '{field}'")

        if not isinstance(record["name"], str) or not record["name"].strip():
            raise ValidationError("Name must be a non-empty string")

        if not isinstance(record["dept"], str) or not record["dept"].strip():
            raise ValidationError("Department must be a non-empty string")

        if not (isinstance(record["rate"], (int, float)) and record["rate"] > 0):
            raise ValidationError("Rate must be a positive number")

        if not (isinstance(record["hours"], (int, float)) and record["hours"] >= 0):
            raise ValidationError("Hours must be a non-negative number")

        return True

    @staticmethod
    def validate_rate(rate):
        if not isinstance(rate, (int, float)):
            raise ValidationError("Rate must be numeric")
        if rate <= 0:
            raise ValidationError("Rate must be positive")
        return True

    @staticmethod
    def validate_hours(hours):
        if not isinstance(hours, (int, float)):
            raise ValidationError("Hours must be numeric")
        if hours < 0:
            raise ValidationError("Hours cannot be negative")
        return True
