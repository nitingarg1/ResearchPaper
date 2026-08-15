def divide(numerator, denominator):
    """Divide numerator by denominator.

    Edge cases / failure modes considered:
    - Division by zero: denominator == 0 -> raise ZeroDivisionError with a clear message.
    - Non-numeric inputs (str, None, etc.): reject with TypeError rather than
      letting Python raise an inconsistent error or silently concatenating.
    - bool is a subclass of int; allow it but it behaves as 0/1 (acceptable numerically).
    - Floats including inf/nan: arithmetic is well-defined in IEEE 754, so we let
      it through (e.g. inf/inf -> nan) rather than imposing surprising restrictions.
    - Complex numbers: excluded here to keep ordering/comparison-free semantics simple;
      remove the check if complex support is desired.
    """
    for name, value in (("numerator", numerator), ("denominator", denominator)):
        if isinstance(value, bool):
            continue  # bool is fine (treated as 0/1)
        if not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")

    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")

    return numerator / denominator
