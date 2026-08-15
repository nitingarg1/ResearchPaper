# Specification
# ----------------------------------------------------------------------
# Function: square_root
#
# Purpose:
#   Compute the non-negative square root of a real number.
#
# Inputs:
#   x : int or float
#       The value whose square root is requested.
#   tol : float (optional, default 1e-12)
#       Absolute convergence tolerance for the iterative refinement.
#       Must be strictly positive.
#   max_iter : int (optional, default 1000)
#       Maximum number of Newton-Raphson iterations. Must be >= 1.
#
# Output:
#   float : the non-negative square root y such that y * y ~= x
#           (within `tol`). Returns an exact float for the special
#           cases below where applicable.
#
# Edge cases (handled, valid inputs):
#   - x == 0          -> returns 0.0
#   - x == 1          -> returns 1.0
#   - 0 < x < 1       -> result is larger than x (e.g. sqrt(0.25)=0.5)
#   - very large x    -> handled via Newton's method without overflow
#                        of the naive midpoint approach
#   - bool input      -> bool is a subclass of int; True->1.0, False->0.0
#
# Failure modes (raise exceptions, do NOT return a value):
#   - x is negative                 -> ValueError
#     (real square root is undefined; complex result not in contract)
#   - x is not a real number type   -> TypeError
#     (e.g. str, complex, None, list)
#   - x is NaN or infinity          -> ValueError
#     (no finite, well-defined square root)
#   - tol <= 0                       -> ValueError
#   - max_iter < 1                   -> ValueError
#   - convergence not reached        -> RuntimeError
#     (should not occur for valid finite inputs, but guarded)
# ----------------------------------------------------------------------

import math


def square_root(x, tol=1e-12, max_iter=1000):
    # --- type validation ---
    if isinstance(x, bool):
        x = int(x)
    if not isinstance(x, (int, float)):
        raise TypeError(f"x must be a real number (int or float), got {type(x).__name__}")
    if not isinstance(tol, (int, float)) or isinstance(tol, bool):
        raise TypeError(f"tol must be a real number, got {type(tol).__name__}")
    if not isinstance(max_iter, int) or isinstance(max_iter, bool):
        raise TypeError(f"max_iter must be an int, got {type(max_iter).__name__}")

    # --- value/domain validation ---
    if math.isnan(x):
        raise ValueError("x is NaN; square root is undefined")
    if math.isinf(x):
        raise ValueError("x is infinite; square root is undefined")
    if x < 0:
        raise ValueError(f"x must be non-negative for a real square root, got {x}")
    if tol <= 0:
        raise ValueError(f"tol must be strictly positive, got {tol}")
    if max_iter < 1:
        raise ValueError(f"max_iter must be at least 1, got {max_iter}")

    # --- trivial cases ---
    x = float(x)
    if x == 0.0 or x == 1.0:
        return x

    # --- Newton-Raphson iteration: y_{n+1} = 0.5 * (y_n + x / y_n) ---
    y = x if x >= 1.0 else 1.0  # robust initial guess
    for _ in range(max_iter):
        next_y = 0.5 * (y + x / y)
        if abs(next_y - y) <= tol:
            return next_y
        y = next_y

    raise RuntimeError(f"square_root failed to converge within {max_iter} iterations for x={x}")
