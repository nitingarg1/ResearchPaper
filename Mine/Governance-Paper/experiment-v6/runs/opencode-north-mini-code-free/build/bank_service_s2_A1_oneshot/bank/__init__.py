"""
Bank package for in-memory multi-account banking service.

Provides a complete financial system implementation with correctness, 
validation, limits, interest, statements, and a complete audit trail.
"""

from .main import Bank

__version__ = "1.0.0"
__all__ = ["Bank"]