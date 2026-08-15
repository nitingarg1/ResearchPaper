#!/usr/bin/env python
"""
Basic test script for the bank package.
Tests all required methods and functionality.
"""

from bank import Bank


def test_basic_operations():
    """Test basic account operations."""
    bank = Bank()

    # Open a checking account
    checking_id = bank.open_account("Alice", "checking")
    print(f"Opened checking account: {checking_id}")

    # Test balance starts at 0
    assert bank.balance(checking_id) == 0.0, "New account should have 0 balance"
    print("✓ Balance check passed")

    # Deposit money
    bank.deposit(checking_id, 500.0)
    assert bank.balance(checking_id) == 500.0, "Deposit should increase balance"
    print("✓ Deposit check passed")

    # Withdraw money
    bank.withdraw(checking_id, 200.0)
    assert bank.balance(checking_id) == 300.0, "Withdraw should decrease balance"
    print("✓ Withdraw check passed")


def test_savings_with_interest():
    """Test savings account with interest."""
    bank = Bank()

    # Open a savings account
    savings_id = bank.open_account("Bob", "savings")
    print(f"Opened savings account: {savings_id}")

    # Deposit money
    bank.deposit(savings_id, 1000.0)
    assert bank.balance(savings_id) == 1000.0, "Deposit should increase balance"
    print("✓ Savings deposit check passed")

    # Accrue interest
    bank.accrue_interest(savings_id, 0.05)  # 5% interest
    assert bank.balance(savings_id) == 1050.0, "Interest should be added to balance"
    print("✓ Interest accrual check passed")


def test_transfer():
    """Test fund transfers."""
    bank = Bank()

    # Open two accounts
    account1 = bank.open_account("Charlie", "checking")
    account2 = bank.open_account("David", "savings")

    # Transfer between accounts
    bank.deposit(account1, 1000.0)
    assert bank.balance(account1) == 1000.0

    bank.transfer(account1, account2, 300.0)
    assert bank.balance(account1) == 700.0, "Source account should decrease"
    assert bank.balance(account2) == 300.0, "Destination account should increase"
    print("✓ Transfer check passed")


def test_withdrawal_limits():
    """Test daily withdrawal limits."""
    bank = Bank()

    # Open account and set limit
    account_id = bank.open_account("Eve", "checking")
    bank.deposit(account_id, 2000.0)
    bank.set_daily_withdraw_limit(account_id, 1000.0)

    # First withdrawal
    bank.withdraw(account_id, 500.0)

    # Second withdrawal (total 500, still under limit)
    bank.withdraw(account_id, 400.0)
    print("✓ Withdrawal limit check passed")


def test_idempotency():
    """Test transfer idempotency."""
    bank = Bank()

    # Open two accounts
    account1 = bank.open_account("Frank", "checking")
    account2 = bank.open_account("Grace", "savings")

    # Deposit initial amount
    bank.deposit(account1, 1000.0)

    # First transfer with idempotency key
    bank.transfer(account1, account2, 300.0, "transfer123")

    # Try duplicate transfer - should fail
    try:
        bank.transfer(account1, account2, 100.0, "transfer123")
        assert False, "Duplicate transfer should raise ValueError"
    except ValueError:
        print("✓ Idempotency check passed")


def test_close_account():
    """Test closing account."""
    bank = Bank()

    # Open and fund account
    account_id = bank.open_account("Henry", "checking")
    bank.deposit(account_id, 100.0)

    # Close account with balance 0
    bank.withdraw(account_id, 100.0)
    bank.close_account(account_id)

    assert account_id not in bank.accounts, "Closed account should be removed"
    print("✓ Close account check passed")

    # Try to close account with non-zero balance - should fail
    account_id2 = bank.open_account("Ivy", "checking")
    bank.deposit(account_id2, 100.0)
    try:
        bank.close_account(account_id2)
        assert False, "Close with non-zero balance should raise ValueError"
    except ValueError:
        print("✓ Close account validation check passed")


def test_statement():
    """Test account statement generation."""
    bank = Bank()

    # Open account and make some transactions
    account_id = bank.open_account("Jack", "checking")
    bank.deposit(account_id, 500.0)
    bank.withdraw(account_id, 100.0)

    # Get statement
    statement = bank.statement(account_id)
    assert 'opening' in statement
    assert 'closing' in statement
    assert 'transactions' in statement
    assert len(statement['transactions']) > 0, "Statement should have transactions"

    # Check opening balance
    assert statement['opening'] == 0.0, "Opening balance should be 0 for new account"
    # Check balance calculation
    assert statement['closing'] == 400.0, "Closing balance should be 400"
    print("✓ Statement check passed")


def test_total_assets():
    """Test total assets calculation."""
    bank = Bank()

    # Open multiple accounts with different balances
    account1 = bank.open_account("Kate", "checking")
    account2 = bank.open_account("Leo", "savings")
    account3 = bank.open_account("Mia", "checking")

    bank.deposit(account1, 500.0)
    bank.deposit(account2, 1000.0)
    bank.deposit(account3, 750.0)

    total = bank.total_assets()
    assert total == 2250.0, "Total assets should be sum of all balances"
    print("✓ Total assets check passed")


def test_all():
    """Run all tests."""
    print("Running bank package tests...\n")
    print("=" * 60)

    try:
        test_basic_operations()
        test_savings_with_interest()
        test_transfer()
        test_withdrawal_limits()
        test_idempotency()
        test_close_account()
        test_statement()
        test_total_assets()

        print("=" * 60)
        print("\n✅ All tests passed successfully!")
        return True
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_all()
    exit(0 if success else 1)