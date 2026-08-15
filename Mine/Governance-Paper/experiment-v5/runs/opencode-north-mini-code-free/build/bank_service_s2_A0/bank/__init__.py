"""
Core banking package implementing in-memory multi-account banking services.
Includes account management, transactions, limits, interest, and auditing.
"""

from .bank import Bank

__all__ = ['Bank']