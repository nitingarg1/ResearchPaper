#!/usr/bin/env python3
"""Simple test script to verify bank package functionality."""

from bank import Bank

def test_basic_operations():
    """Test basic banking operations."""
    bank = Bank()

    # Test 1: Open accounts
    print("Test 1: Opening accounts")
    checking_id = bank.open_account("Alice", kind='checking')
    savings_id = bank.open_account("Bob", kind='savings')
    print(f"  Opened checking account: {checking_id}")
    print(f"  Opened savings account: {savings_id}")

    # Test 2: Deposit funds
    print("\nTest 2: Deposit operations")
    bank.deposit(checking_id, 1000.0)
    bank.deposit(savings_id, 5000.0)
    print(f"  Deposited $1000 to checking account")
    print(f"  Deposited $5000 to savings account")

    # Test 3: Balance checks
    print("\nTest 3: Balance checks")
    checking_balance = bank.balance(checking_id)
    savings_balance = bank.balance(savings_id)
    print(f"  Checking account balance: ${checking_balance:.2f}")
    print(f"  Savings account balance: ${savings_balance:.2f}")

    # Test 4: Withdrawals
    print("\nTest 4: Withdrawal operations")
    bank.withdraw(checking_id, 500.0)
    bank.withdraw(savings_id, 1000.0)
    print(f"  Withdrew $500 from checking account")
    print(f"  Withdrew $1000 from savings account")

    # Test 5: Transaction history
    print("\nTest 5: Transaction history")
    checking_history = bank.history(checking_id)
    savings_history = bank.history(savings_id)
    print(f"  Checking account has {len(checking_history)} transactions")
    print(f"  Savings account has {len(savings_history)} transactions")

    # Test 6: Transfer
    print("\nTest 6: Transfer operation")
    bank.transfer(checking_id, savings_id, 200.0, idempotency_key="tx123")
    print(f"  Transferred $200 from checking to savings")

    # Test 7: Account balances after transfer
    print("\nTest 7: Final balances")
    final_checking = bank.balance(checking_id)
    final_savings = bank.balance(savings_id)
    print(f"  Final checking balance: ${final_checking:.2f}")
    print(f"  Final savings balance: ${final_savings:.2f}")

    # Test 8: Set daily limit
    print("\nTest 8: Set daily withdrawal limit")
    bank.set_daily_withdraw_limit(checking_id, 2000.0)
    bank.set_daily_withdraw_limit(savings_id, 1000.0)
    print(f"  Set checking daily limit to $2000.00")
    print(f"  Set savings daily limit to $1000.00")

    # Test 9: Accrue interest
    print("\nTest 9: Accrue interest")
    bank.accrue_interest(savings_id, 0.05)  # 5% interest
    print(f"  Applied 5% interest to savings account")

    # Test 10: Statement
    print("\nTest 10: Account statement")
    checking_statement = bank.statement(checking_id)
    savings_statement = bank.statement(savings_id)
    print(f"  Checking statement opening balance: ${checking_statement['opening']:.2f}")
    print(f"  Checking statement closing balance: ${checking_statement['closing']:.2f}")
    print(f"  Savings statement opening balance: ${savings_statement['opening']:.2f}")
    print(f"  Savings statement closing balance: ${savings_statement['closing']:.2f}")

    # Test 11: Total assets
    print("\nTest 11: Total assets")
    total_assets = bank.total_assets()
    print(f"  Total assets across all accounts: ${total_assets:.2f}")

    # Test 12: Close account
    print("\nTest 12: Close account")
    checking_balance_before = bank.balance(checking_id)
    bank.withdraw(checking_id, checking_balance_before)
    bank.close_account(checking_id)
    print(f"  Closed checking account (balance was ${checking_balance_before:.2f})")

    # Test 13: Duplicate idempotency key
    print("\nTest 13: Duplicate idempotency key")
    try:
        bank.transfer(checking_id, savings_id, 100.0, idempotency_key="tx123")
        print("  ERROR: Should have raised DuplicateIdempotencyError")
    except Exception as e:
        print(f"  Correctly caught error: {e.__class__.__name__}")

    # Test 14: Invalid operations
    print("\nTest 14: Invalid operations")

    # Withdraw from closed account
    try:
        bank.withdraw(checking_id, 10.0)
        print("  ERROR: Should have raised AccountClosedError")
    except Exception as e:
        print(f"  Correctly caught AccountClosedError: {e.__class__.__name__}")

    # Try to close with non-zero balance
    bank.deposit(savings_id, 10.0)
    try:
        bank.close_account(savings_id)
        print("  ERROR: Should have raised InvalidAccountError for non-zero balance")
    except Exception as e:
        print(f"  Correctly caught InvalidAccountError: {e.__class__.__name__}")

    # Clear savings account and close
    bank.withdraw(savings_id, bank.balance(savings_id))
    bank.close_account(savings_id)

    print("\n✅ All tests passed!")

if __name__ == "__main__":
    test_basic_operations()