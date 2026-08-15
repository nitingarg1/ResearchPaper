# Specification
# ------------------------------------------------------------
# Function: sqrt
# Purpose: Compute the non-negative square root of a real number.
#
# Inputs:
#   - x: an int or float representing the value whose square root
#        is to be computed.
#   - tol: optional float, the absolute convergence tolerance for
#          the iterative approximation (must be > 0). Default 1e-12.
#   - max_iter: optional int, maximum number of Newton iterations
#               to attempt (must be > 0). Default 1000.
#
# Output:
#   - A float: the non-negative square root y such that y*y ~= x
#     within the given tolerance.
#
# Edge cases:
#   - x == 0          -> returns 0.0 exactly.
#   - x == 1          -> returns 1.0.
#   - 0 < x < 1       -> result is larger than x (handled normally).
#   - very large x    -> handled by Newton's method; may approach
#                        floating-point limits.
#   - x is a bool     -> bool is a subclass of int; treated as 0/1
#                        (True -> 1.0, False -> 0.0). Allowed.
#
# Failure modes (raise exceptions, do not return garbage):
#   - x is not an int/float (e.g. str, None, complex)
#       -> TypeError.
#   - x is NaN          -> ValueError (no meaningful root).
#   - x is +infinity    -> ValueError (overflow / not finite).
#   - x < 0             -> ValueError (no real square root).
#   - tol <= 0          -> ValueError.
#   - max_iter <= 0     -> ValueError.
#   - Failure to converge within max_iter
#       -> RuntimeError.
# ------------------------------------------------------------

import math


def sqrt(x, tol=1e-12, max_iter=1000):
    # --- Validate types ---
    if isinstance(x, bool):
        x = float(x)
    elif isinstance(x, int):
        x = float(x)
    elif not isinstance(x, float):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")

    if not isinstance(tol, (int, float)) or isinstance(tol, bool):
        raise TypeError(f"tol must be a number, got {type(tol).__name__}")
    if not isinstance(max_iter, int) or isinstance(max_iter, bool):
        raise TypeError(f"max_iter must be an int, got {type(max_iter).__name__}")

    # --- Validate values ---
    if math.isnan(x):
        raise ValueError("cannot compute square root of NaN")
    if math.isinf(x):
        raise ValueError("cannot compute square root of infinity")
    if x < 0.0:
        raise ValueError("cannot compute square root of a negative number")
    if tol <= 0.0:
        raise ValueError("tol must be positive")
    if max_iter <= 0:
        raise ValueError("max_iter must be positive")

    # --- Handle simple edge cases ---
    if x == 0.0:
        return 0.0
    if x == 1.0:
        return 1.0

    # --- Newton's method: y_{n+1} = 0.5 * (y_n + x / y_n) ---
    guess = x if x >= 1.0 else 1.0  # start at a reasonable point
    for _ in range(max_iter):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) <= tol:
            return next_guess
        guess = next_guess

    raise RuntimeError("square root failed to converge within max_iter iterations")
