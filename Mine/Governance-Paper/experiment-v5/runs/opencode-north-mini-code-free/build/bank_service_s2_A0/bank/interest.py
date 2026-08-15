"""
Interest calculation for savings accounts.
Handles accrual of interest with proper rate validation.
"""

from datetime import datetime
from typing import Dict, List


class Interest:
    def __init__(self):
        self.transactions = []

    def accrue(self, account_id: str, balance: float, rate: float) -> float:
        if rate < 0:
            raise ValueError("interest rate cannot be negative")
        if rate >= 1:
            raise ValueError("interest rate must be less than 1 (e.g., 0.05 for 5%)")

        interest_amount = balance * rate
        new_balance = balance + interest_amount
        return interest_amount


def calculate_interest_amount(balance: float, rate: float) -> float:
    return balance * rate