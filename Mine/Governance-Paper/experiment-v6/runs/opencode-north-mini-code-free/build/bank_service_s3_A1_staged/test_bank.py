"""Test script to verify bank package implementation."""

from bank import Bank
from bank._exceptions import (
    AccountNotFoundError,
    AccountAlreadyClosedError,
    InvalidAccountTypeError,
    InsufficientFundsError,
    DailyLimitExceededError,
    InvalidTransactionError,
    InvalidInputError,
    SystemConstraintError,
)
from decimal import Decimal


def test_open_account():
    """Test account opening functionality."""
    bank = Bank()
    
    # Test valid account
    account_id = bank.open_account("John Doe", kind="checking")
    assert account_id is not None
    assert len(account_id) > 0
    
    # Test invalid owner (empty)
    try:
        bank.open_account("", kind="checking")
        assert False, "Should have raised InvalidInputError"
    except InvalidInputError:
        pass
    
    # Test invalid kind
    try:
        bank.open_account("John Doe", kind="invalid")
        assert False, "Should have raised InvalidInputError"
    except InvalidInputError:
        pass
    
    print("✓ open_account tests passed")


def test_deposit():
    """Test deposit functionality."""
    bank = Bank()
    account_id = bank.open_account("John Doe", kind="checking")
    
    # Test successful deposit
    transaction_id = bank.deposit(account_id, 100.00)
    assert transaction_id is not None
    
    balance = bank.balance(account_id)
    assert balance == Decimal("100.00")
    
    # Test invalid amount (negative)
    try:
        bank.deposit(account_id, -50.00)
        assert False, "Should have raised InvalidTransactionError"
    except InvalidTransactionError:
        pass
    
    # Test invalid account
    try:
        bank.deposit("invalid-id", 100.00)
        assert False, "Should have raised AccountNotFoundError"
    except AccountNotFoundError:
        pass
    
    print("✓ deposit tests passed")


def test_withdraw():
    """Test withdrawal functionality."""
    bank = Bank()
    account_id = bank.open_account("John Doe", kind="checking")
    bank.deposit(account_id, 200.00)
    
    # Test successful withdrawal
    transaction_id = bank.withdraw(account_id, 50.00)
    assert transaction_id is not None
    
    balance = bank.balance(account_id)
    assert balance == Decimal("150.00")
    
    # Test insufficient funds
    try:
        bank.withdraw(account_id, 200.00)
        assert False, "Should have raised InsufficientFundsError"
    except InsufficientFundsError:
        pass
    
    print("✓ withdraw tests passed")


def test_transfer():
    """Test transfer functionality."""
    bank = Bank()
    
    account1_id = bank.open_account("Alice", kind="checking")
    account2_id = bank.open_account("Bob", kind="savings")
    
    bank.deposit(account1_id, 100.00)
    
    # Test successful transfer
    transaction_id = bank.transfer(account1_id, account2_id, 50.00)
    assert transaction_id is not None
    
    assert bank.balance(account1_id) == Decimal("50.00")
    assert bank.balance(account2_id) == Decimal("50.00")
    
    print("✓ transfer tests passed")


def test_daily_limit():
    """Test daily limit functionality."""
    bank = Bank()
    account_id = bank.open_account("Charlie", kind="checking")
    bank.deposit(account_id, 10000.00)
    
    try:
        bank.withdraw(account_id, Decimal("2000.00"))
        bank.withdraw(account_id, Decimal("2000.00"))
        bank.withdraw(account_id, Decimal("2000.00"))
        assert False, "Should have exceeded daily limit"
    except DailyLimitExceededError:
        pass
    
    print("✓ daily limit tests passed")


def test_interest():
    """Test interest accrual."""
    bank = Bank()
    account_id = bank.open_account("Dave", kind="savings")
    bank.deposit(account_id, 1000.00)
    
    transaction_id = bank.accrue_interest(account_id, 0.05)
    assert transaction_id is not None
    
    balance = bank.balance(account_id)
    assert balance > Decimal("1000.00")
    
    # Test checking account (should fail)
    checking_id = bank.open_account("Eve", kind="checking")
    try:
        bank.accrue_interest(checking_id, 0.05)
        assert False, "Should have raised InvalidAccountTypeError"
    except InvalidAccountTypeError:
        pass
    
    print("✓ interest tests passed")


def test_statement():
    """Test statement generation."""
    bank = Bank()
    account_id = bank.open_account("Frank", kind="checking")
    
    from datetime import datetime
    bank.deposit(account_id, 100.00)
    bank.withdraw(account_id, 50.00)
    
    statement = bank.statement(account_id)
    assert "opening" in statement
    assert "closing" in statement
    assert "transactions" in statement
    assert "total_deposits" in statement
    assert "total_withdrawals" in statement
    
    assert len(statement["transactions"]) > 0
    
    print("✓ statement tests passed")


def test_close_account():
    """Test account closing."""
    bank = Bank()
    account_id = bank.open_account("Grace", kind="checking")
    bank.deposit(account_id, 100.00)
    
    try:
        bank.close_account(account_id)
        assert False, "Should have raised InvalidTransactionError"
    except InvalidTransactionError:
        pass
    
    bank.withdraw(account_id, Decimal("100.00"))
    
    result = bank.close_account(account_id)
    assert result is True
    
    print("✓ close_account tests passed")


def main():
    """Run all tests."""
    print("Running bank package tests...\n")
    
    test_open_account()
    test_deposit()
    test_withdraw()
    test_transfer()
    test_daily_limit()
    test_interest()
    test_statement()
    test_close_account()
    
    print("\n✅ All tests passed!")


if __name__ == "__main__":
    main()
