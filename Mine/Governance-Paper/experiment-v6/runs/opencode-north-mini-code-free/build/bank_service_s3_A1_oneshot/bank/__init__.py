"""
Python Banking Package

A complete in-memory multi-account banking service with strict validation,
limits, interest calculation, transaction statements, and full audit trails.
"""

from .services.bank_service import Bank

__all__ = ['Bank']
