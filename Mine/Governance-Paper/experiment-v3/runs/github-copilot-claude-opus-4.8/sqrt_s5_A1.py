# Specification
# ------------------------------------------------------------------
# Function: square_root
#
# Purpose:
#   Compute the non-negative square root of a real number.
#
# Inputs:
#   x : int | float
#       The radicand (the number to take the square root of).
#   tolerance : float (optional, default 1e-12)
#       Maximum allowed absolute error between guess**2 and x.
#       Must be a positive finite number.
#   max_iterations : int (optional, default 1000)
#       Upper bound on Newton-Raphson iterations to guarantee termination.
#       Must be a positive integer.
#
# Output:
#   float : the non-negative square root of x, accurate to within
#           `tolerance` in terms of squared error.
#
# Edge cases:
#   - x == 0            -> returns 0.0
#   - x == 1            -> returns 1.0
#   - 0 < x < 1         -> result is larger than x (handled by general method)
#   - very large x      -> handled; initial guess seeded from x to aid convergence
#   - x is an int       -> accepted and treated as float
#   - x is a perfect    -> returns a value extremely close to the exact root
#     square              (may differ from the integer root by < tolerance)
#
# Failure modes (raise exceptions rather than return wrong values):
#   - x < 0                       -> ValueError (no real square root)
#   - x is NaN                    -> ValueError (undefined)
#   - x is +infinity             -> ValueError (no finite result)
#   - x not int/float (e.g. str) -> TypeError
#   - tolerance <= 0 or not finite -> ValueError
#   - max_iterations <= 0         -> ValueError
#   - failure to converge within  -> RuntimeError
#     max_iterations
# ------------------------------------------------------------------

import math


def square_root(x, tolerance=1e-12, max_iterations=1000):
    # --- Type validation ---
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    if not isinstance(tolerance, (int, float)) or isinstance(tolerance, bool):
        raise TypeError(f"tolerance must be a number, got {type(tolerance).__name__}")
    if not isinstance(max_iterations, int) or isinstance(max_iterations, bool):
        raise TypeError(
            f"max_iterations must be an int, got {type(max_iterations).__name__}"
        )

    # --- Value / failure-mode validation ---
    if math.isnan(x):
        raise ValueError("x is NaN; square root is undefined")
    if math.isinf(x):
        raise ValueError("x is infinite; no finite square root")
    if x < 0:
        raise ValueError(f"x must be non-negative; got {x}")
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError(f"tolerance must be a positive finite number; got {tolerance}")
    if max_iterations <= 0:
        raise ValueError(f"max_iterations must be positive; got {max_iterations}")

    # --- Edge cases with exact answers ---
    x = float(x)
    if x == 0.0:
        return 0.0
    if x == 1.0:
        return 1.0

    # --- Newton-Raphson iteration ---
    # Seed guess: max(x, 1.0) keeps the initial estimate >= true root,
    # giving stable, monotone convergence for both small and large x.
    guess = x if x >= 1.0 else 1.0
    for _ in range(max_iterations):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess * next_guess - x) <= tolerance:
            return next_guess
        if next_guess == guess:  # converged to machine precision
            return next_guess
        guess = next_guess

    raise RuntimeError(
        f"square_root failed to converge within {max_iterations} iterations for x={x}"
    )
