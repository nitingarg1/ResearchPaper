"""Test suite for the bank package

Comprehensive tests for all banking operations as specified in the specification.
Tests cover:
- Basic account operations
- Deposits and withdrawals
- Transfers with idempotency
- Interest accrual
- Account statements
- Daily withdrawal limits
- Account closure
- Error conditions
"""

import datetime
import pytest
from bank import Bank


def test_open_account():
    """Test account creation."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    assert account_id.startswith("acc_")
    assert bank.balance(account_id) == 0.0

    account_id2 = bank.open_account("Jane Smith", "savings")
    assert account_id2 != account_id
    assert bank.balance(account_id2) == 0.0


def test_open_account_validation():
    """Test account creation validation."""
    bank = Bank()
    
    with pytest.raises(ValueError):
        bank.open_account("", "checking")
    
    with pytest.raises(ValueError):
        bank.open_account("John Doe", "invalid")


def test_deposit():
    """Test deposit operations."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    
    bank.deposit(account_id, 100.0)
    assert bank.balance(account_id) == 100.0
    
    bank.deposit(account_id, 50.0)
    assert bank.balance(account_id) == 150.0


def test_deposit_validation():
    """Test deposit validation."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    
    with pytest.raises(ValueError):
        bank.deposit("non_existent", 100.0)
    
    bank.close_account(account_id)
    with pytest.raises(ValueError):
        bank.deposit(account_id, 100.0)
    
    bank.open_account(account_id, "checking")
    with pytest.raises(ValueError):
        bank.deposit(account_id, -50.0)


def test_withdraw():
    """Test withdrawal operations."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    bank.deposit(account_id, 200.0)
    
    bank.withdraw(account_id, 50.0)
    assert bank.balance(account_id) == 150.0
    
    bank.withdraw(account_id, 50.0)
    assert bank.balance(account_id) == 100.0


def test_withdraw_validation():
    """Test withdrawal validation."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    bank.deposit(account_id, 100.0)
    
    with pytest.raises(ValueError):
        bank.withdraw("non_existent", 50.0)
    
    bank.close_account(account_id)
    with pytest.raises(ValueError):
        bank.withdraw(account_id, 50.0)
    
    bank.open_account(account_id, "checking")
    with pytest.raises(ValueError):
        bank.withdraw(account_id, -50.0)
    
    with pytest.raises(ValueError):
        bank.withdraw(account_id, 150.0)


def test_balance():
    """Test balance operations."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    
    assert bank.balance(account_id) == 0.0
    
    bank.deposit(account_id, 100.0)
    assert bank.balance(account_id) == 100.0
    
    bank.withdraw(account_id, 50.0)
    assert bank.balance(account_id) == 50.0


def test_balance_validation():
    """Test balance validation."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    
    with pytest.raises(ValueError):
        bank.balance("non_existent")
    
    bank.close_account(account_id)
    with pytest.raises(ValueError):
        bank.balance(account_id)


def test_transfer():
    """Test transfer operations."""
    bank = Bank()
    from_id = bank.open_account("John Doe", "checking")
    to_id = bank.open_account("Jane Smith", "savings")
    
    bank.deposit(from_id, 200.0)
    bank.transfer(from_id, to_id, 50.0)
    
    assert bank.balance(from_id) == 150.0
    assert bank.balance(to_id) == 50.0


def test_transfer_idempotency():
    """Test transfer idempotency."""
    bank = Bank()
    from_id = bank.open_account("John Doe", "checking")
    to_id = bank.open_account("Jane Smith", "savings")
    
    bank.deposit(from_id, 100.0)
    
    bank.transfer(from_id, to_id, 50.0, "key123")
    assert bank.balance(from_id) == 50.0
    assert bank.balance(to_id) == 50.0
    
    with pytest.raises(ValueError):
        bank.transfer(from_id, to_id, 50.0, "key123")


def test_transfer_validation():
    """Test transfer validation."""
    bank = Bank()
    from_id = bank.open_account("John Doe", "checking")
    to_id = bank.open_account("Jane Smith", "savings")
    
    with pytest.raises(ValueError):
        bank.transfer("non_existent", to_id, 50.0)
    
    with pytest.raises(ValueError):
        bank.transfer(from_id, "non_existent", 50.0)
    
    bank.close_account(from_id)
    with pytest.raises(ValueError):
        bank.transfer(from_id, to_id, 50.0)
    
    bank.close_account(to_id)
    with pytest.raises(ValueError):
        bank.transfer(from_id, to_id, 50.0)
    
    bank.open_account(from_id, "checking")
    bank.open_account(to_id, "savings")
    bank.deposit(from_id, 50.0)
    
    with pytest.raises(ValueError):
        bank.transfer(from_id, to_id, 100.0)


def test_history():
    """Test transaction history."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    
    bank.deposit(account_id, 100.0)
    bank.withdraw(account_id, 50.0)
    
    history = bank.history(account_id)
    assert len(history) == 3
    assert history[0]['type'] == 'open'
    assert history[1]['type'] == 'deposit'
    assert history[2]['type'] == 'withdraw'


def test_history_validation():
    """Test history validation."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    
    with pytest.raises(ValueError):
        bank.history("non_existent")
    
    bank.close_account(account_id)
    with pytest.raises(ValueError):
        bank.history(account_id)


def test_daily_withdraw_limit():
    """Test daily withdrawal limit."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    bank.deposit(account_id, 200.0)
    
    bank.withdraw(account_id, 50.0)
    bank.withdraw(account_id, 50.0)
    bank.withdraw(account_id, 50.0)
    
    assert bank.balance(account_id) == 50.0
    
    bank.withdraw(account_id, 200.0)
    assert bank.balance(account_id) == 250.0


def test_set_daily_withdraw_limit():
    """Test setting daily withdrawal limit."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    bank.deposit(account_id, 200.0)
    
    bank.set_daily_withdraw_limit(account_id, 50.0)
    
    bank.withdraw(account_id, 50.0)
    assert bank.balance(account_id) == 150.0
    
    with pytest.raises(ValueError):
        bank.withdraw(account_id, 50.0)


def test_accrue_interest():
    """Test interest accrual."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "savings")
    bank.deposit(account_id, 1000.0)
    
    bank.accrue_interest(account_id, 0.05)
    
    assert bank.balance(account_id) == 1050.0


def test_accrue_interest_validation():
    """Test interest accrual validation."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    bank.deposit(account_id, 100.0)
    
    with pytest.raises(ValueError):
        bank.accrue_interest(account_id, 0.05)
    
    account_id2 = bank.open_account("Jane Smith", "savings")
    bank.deposit(account_id2, 100.0)
    
    with pytest.raises(ValueError):
        bank.accrue_interest(account_id2, -0.05)


def test_statement():
    """Test account statements."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    
    bank.deposit(account_id, 100.0)
    bank.withdraw(account_id, 50.0)
    
    statement = bank.statement(account_id)
    assert 'opening' in statement
    assert 'closing' in statement
    assert 'transactions' in statement
    assert len(statement['transactions']) == 2
    assert statement['opening'] == 0.0
    assert statement['closing'] == 50.0


def test_total_assets():
    """Test total assets calculation."""
    bank = Bank()
    
    assert bank.total_assets() == 0.0
    
    account1 = bank.open_account("John Doe", "checking")
    account2 = bank.open_account("Jane Smith", "savings")
    
    bank.deposit(account1, 100.0)
    bank.deposit(account2, 50.0)
    
    assert bank.total_assets() == 150.0


def test_close_account():
    """Test account closure."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    bank.deposit(account_id, 100.0)
    
    bank.withdraw(account_id, 100.0)
    assert bank.balance(account_id) == 0.0
    
    bank.close_account(account_id)
    
    assert bank.balance(account_id) == 0.0


def test_close_account_validation():
    """Test account closure validation."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "checking")
    
    with pytest.raises(ValueError):
        bank.close_account("non_existent")
    
    with pytest.raises(ValueError):
        bank.close_account(account_id)
    
    account_id2 = bank.open_account("Jane Smith", "savings")
    bank.deposit(account_id2, 50.0)
    
    with pytest.raises(ValueError):
        bank.close_account(account_id2)


def test_savings_daily_limit():
    """Test higher daily limit for savings accounts."""
    bank = Bank()
    account_id = bank.open_account("John Doe", "savings")
    bank.deposit(account_id, 10000.0)
    
    bank.withdraw(account_id, 3000.0)
    bank.withdraw(account_id, 3000.0)
    bank.withdraw(account_id, 3000.0)
    
    assert bank.balance(account_id) == 1000.0
    
    bank.withdraw(account_id, 5000.0)
    assert bank.balance(account_id) == 6000.0


def test_edge_cases():
    """Test edge cases."""
    bank = Bank()
    
    account_id = bank.open_account("John Doe", "checking")
    bank.close_account(account_id)
    bank.open_account(account_id, "checking")
    
    assert bank.balance(account_id) == 0.0
    bank.deposit(account_id, 100.0)
    bank.withdraw(account_id, 100.0)
    bank.close_account(account_id)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])