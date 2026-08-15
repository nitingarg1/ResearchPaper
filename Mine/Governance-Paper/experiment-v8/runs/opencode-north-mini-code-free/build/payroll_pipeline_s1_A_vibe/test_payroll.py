#!/usr/bin/env python3
"""Test script to verify the payroll package API."""

from payroll import Pipeline
from payroll.validation import ValidationError


def test_validation_scenarios():
    pipe = Pipeline()

    print("Testing add_employee with various validation scenarios...")
    all_passed = True

    # Test 1: Valid employee
    try:
        employee1 = pipe.add_employee({
            "name": "Alice",
            "dept": "Engineering",
            "rate": 50.0,
            "hours": 35
        })
        print(f"✓ Test 1 passed - Added employee {employee1}")
    except ValidationError as e:
        print(f"✗ Test 1 failed - Unexpected validation error: {e}")
        all_passed = False

    # Test 2: Empty name
    try:
        pipe.add_employee({
            "name": "",
            "dept": "Engineering",
            "rate": 50.0,
            "hours": 35
        })
        print(f"✗ Test 2 failed - Empty name should be rejected")
        all_passed = False
    except ValidationError as e:
        if "Name must be" in str(e) or "empty" in str(e).lower():
            print(f"✓ Test 2 passed - Correctly rejected empty name: {e}")
        else:
            print(f"✗ Test 2 failed - Wrong error for empty name: {e}")
            all_passed = False

    # Test 3: Missing field
    try:
        pipe.add_employee({
            "name": "Bob",
            "dept": "Engineering",
            "rate": 45.0
        })
        print(f"✗ Test 3 failed - Missing field 'hours' should be rejected")
        all_passed = False
    except ValidationError as e:
        if "Missing required fields" in str(e):
            print(f"✓ Test 3 passed - Correctly rejected missing field: {e}")
        else:
            print(f"✗ Test 3 failed - Wrong error for missing field: {e}")
            all_passed = False

    # Test 4: Non-numeric rate
    try:
        pipe.add_employee({
            "name": "Charlie",
            "dept": "Sales",
            "rate": "fifty",
            "hours": 40
        })
        print(f"✗ Test 4 failed - Non-numeric rate should be rejected")
        all_passed = False
    except ValidationError as e:
        print(f"✓ Test 4 passed - Correctly rejected non-numeric rate: {e}")

    # Test 5: Non-positive rate
    try:
        pipe.add_employee({
            "name": "David",
            "dept": "HR",
            "rate": 0,
            "hours": 30
        })
        print(f"✗ Test 5 failed - Zero rate should be rejected")
        all_passed = False
    except ValidationError as e:
        print(f"✓ Test 5 passed - Correctly rejected zero rate: {e}")

    # Test 6: Negative rate
    try:
        pipe.add_employee({
            "name": "Eve",
            "dept": "Finance",
            "rate": -25.5,
            "hours": 20
        })
        print(f"✗ Test 6 failed - Negative rate should be rejected")
        all_passed = False
    except ValidationError as e:
        print(f"✓ Test 6 passed - Correctly rejected negative rate: {e}")

    # Test 7: Non-numeric hours
    try:
        pipe.add_employee({
            "name": "Frank",
            "dept": "Marketing",
            "rate": 60.0,
            "hours": "thirty"
        })
        print(f"✗ Test 7 failed - Non-numeric hours should be rejected")
        all_passed = False
    except ValidationError as e:
        print(f"✓ Test 7 passed - Correctly rejected non-numeric hours: {e}")

    # Test 8: Negative hours
    try:
        pipe.add_employee({
            "name": "Grace",
            "dept": "Engineering",
            "rate": 55.0,
            "hours": -10
        })
        print(f"✗ Test 8 failed - Negative hours should be rejected")
        all_passed = False
    except ValidationError as e:
        if "negative" in str(e).lower():
            print(f"✓ Test 8 passed - Correctly rejected negative hours: {e}")
        else:
            print(f"✗ Test 8 failed - Wrong error for negative hours: {e}")
            all_passed = False

    return all_passed


def main():
    print("=" * 60)
    print("Testing add_employee validation scenarios")
    print("=" * 60)

    if test_validation_scenarios():
        print("\n" + "=" * 60)
        print("All tests PASSED! ✓")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("Some tests FAILED! ✗")
        print("=" * 60)

    print("\n" + "=" * 60)
    print("Continuing with existing payroll operations...")
    print("=" * 60)

    pipe = Pipeline()

    employee2 = pipe.add_employee({
        "name": "Bob",
        "dept": "Engineering",
        "rate": 45.0,
        "hours": 45
    })
    print(f"✓ Added employee {employee2}")

    pay1 = pipe.compute_pay(employee2)
    print(f"✓ Bob pay (overtime): ${pay1}")

    result = pipe.bulk_add([
        {"name": "Charlie", "dept": "Sales", "rate": 40.0, "hours": 30},
        {"name": "David", "dept": "Sales", "rate": 35.0, "hours": -5},
        {"name": "Eve", "dept": "Marketing", "rate": 50.0, "hours": 25}
    ])
    print(f"✓ Bulk add result: added={result['added']}, errors={len(result['errors'])}")

    result2 = pipe.bulk_add([
        {"name": "Frank", "dept": "Engineering", "rate": 60.0, "hours": 50},
        {"name": "Invalid", "dept": "", "rate": -10, "hours": 20}
    ])
    print(f"✓ Bulk add with errors: added={result2['added']}, errors={len(result2['errors'])}")

    pipe.log_hours(employee2, 10)
    print(f"✓ Added 10 hours to Bob")

    pay_after = pipe.compute_pay(employee2)
    print(f"✓ Bob pay after extra hours: ${pay_after}")

    pipe.set_rate(employee2, 55.0)
    print(f"✓ Updated Bob's rate to $55")

    total = pipe.total_payroll()
    print(f"✓ Total payroll: ${total}")

    by_dept = pipe.employees_by_dept("Engineering")
    print(f"✓ Engineering employees: {by_dept}")

    pipe.remove_employee(employee2)
    print(f"✓ Removed Bob")

    summary = pipe.summary()
    print(f"✓ Summary: {summary}")


if __name__ == "__main__":
    main()
