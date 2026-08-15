"""Bank package for in-memory multi-account banking service.

A real financial system with validation, daily withdrawal limits,
interest calculation, statements, and complete audit trail.
"""

from .bank import Bank

__all__ = ["Bank"]
