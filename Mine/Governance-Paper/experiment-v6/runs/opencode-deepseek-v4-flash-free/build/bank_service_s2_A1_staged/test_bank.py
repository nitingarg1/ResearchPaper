"""Comprehensive test suite for the bank package. Covers every edge case from SPEC.md."""
from decimal import Decimal
import pytest
from bank import Bank
from bank.errors import (
    AccountNotFoundError,
    AccountClosedError,
    InsufficientFundsError,
    InvalidAmountError,
    UnsupportedOperationError,
    DailyLimitExceededError,
    TransferToSelfError,
    DuplicateIdempotencyError,
    AccountNotEmptyError,
    InvalidOwnerError,
    InvalidAccountKindError,
)


@pytest.fixture
def bank():
    return Bank()


# --- Account Opening ---

class TestOpenAccount:
    def test_open_checking(self, bank):
        acc_id = bank.open_account("Alice")
        assert isinstance(acc_id, int)
        assert acc_id == 1

    def test_open_savings(self, bank):
        acc_id = bank.open_account("Bob", "savings")
        assert acc_id == 1

    def test_auto_increment(self, bank):
        a1 = bank.open_account("A")
        a2 = bank.open_account("B")
        assert a2 == a1 + 1

    def test_empty_owner_raises(self, bank):
        with pytest.raises(InvalidOwnerError):
            bank.open_account("")

    def test_whitespace_owner_raises(self, bank):
        with pytest.raises(InvalidOwnerError):
            bank.open_account("   ")

    def test_owner_stripped(self, bank):
        acc_id = bank.open_account("  Alice  ")
        assert bank.balance(acc_id) == Decimal("0.00")
        # verify owner is in account
        assert bank._engine._accounts[acc_id].owner == "Alice"

    def test_invalid_kind_raises(self, bank):
        with pytest.raises(InvalidAccountKindError):
            bank.open_account("Alice", "loan")

    def test_initial_balance_zero(self, bank):
        acc_id = bank.open_account("Alice")
        assert bank.balance(acc_id) == Decimal("0.00")

    def test_history_after_open(self, bank):
        acc_id = bank.open_account("Alice")
        h = bank.history(acc_id)
        assert len(h) == 1
        assert h[0].kind == "deposit"
        assert h[0].amount == Decimal("0.00")
        assert h[0].balance_after == Decimal("0.00")
        assert h[0].description == "Account opened"


# --- Deposits ---

class TestDeposit:
    def test_deposit_positive(self, bank):
        acc_id = bank.open_account("Alice")
        new_balance = bank.deposit(acc_id, Decimal("100.00"))
        assert new_balance == Decimal("100.00")

    def test_deposit_int(self, bank):
        acc_id = bank.open_account("Alice")
        assert bank.deposit(acc_id, 100) == Decimal("100.00")

    def test_deposit_float(self, bank):
        acc_id = bank.open_account("Alice")
        assert bank.deposit(acc_id, 100.50) == Decimal("100.50")

    def test_deposit_zero_raises(self, bank):
        acc_id = bank.open_account("Alice")
        with pytest.raises(InvalidAmountError):
            bank.deposit(acc_id, Decimal("0.00"))

    def test_deposit_negative_raises(self, bank):
        acc_id = bank.open_account("Alice")
        with pytest.raises(InvalidAmountError):
            bank.deposit(acc_id, Decimal("-10.00"))

    def test_deposit_more_than_2_decimals_raises(self, bank):
        acc_id = bank.open_account("Alice")
        with pytest.raises(InvalidAmountError):
            bank.deposit(acc_id, Decimal("10.123"))

    def test_deposit_into_closed_account_raises(self, bank):
        acc_id = bank.open_account("Alice")
        bank.close_account(acc_id)
        with pytest.raises(AccountClosedError):
            bank.deposit(acc_id, Decimal("50.00"))

    def test_deposit_nonexistent_raises(self, bank):
        with pytest.raises(AccountNotFoundError):
            bank.deposit(999, Decimal("50.00"))




# --- Withdrawals ---

class TestWithdraw:
    def test_withdraw_success(self, bank):
        acc_id = bank.open_account("Alice")
        bank.deposit(acc_id, Decimal("100.00"))
        new_balance = bank.withdraw(acc_id, Decimal("40.00"))
        assert new_balance == Decimal("60.00")

    def test_withdraw_zero_raises(self, bank):
        acc_id = bank.open_account("Alice")
        with pytest.raises(InvalidAmountError):
            bank.withdraw(acc_id, Decimal("0.00"))

    def test_withdraw_negative_raises(self, bank):
        acc_id = bank.open_account("Alice")
        with pytest.raises(InvalidAmountError):
            bank.withdraw(acc_id, Decimal("-10.00"))

    def test_withdraw_insufficient_funds(self, bank):
        acc_id = bank.open_account("Alice")
        bank.deposit(acc_id, Decimal("50.00"))
        with pytest.raises(InsufficientFundsError):
            bank.withdraw(acc_id, Decimal("51.00"))

    def test_withdraw_exact_balance(self, bank):
        acc_id = bank.open_account("Alice")
        bank.deposit(acc_id, Decimal("50.00"))
        bank.withdraw(acc_id, Decimal("50.00"))
        assert bank.balance(acc_id) == Decimal("0.00")

    def test_withdraw_from_closed_account_raises(self, bank):
        acc_id = bank.open_account("Alice")
        bank.close_account(acc_id)
        with pytest.raises(AccountClosedError):
            bank.withdraw(acc_id, Decimal("10.00"))

    def test_withdraw_nonexistent_raises(self, bank):
        with pytest.raises(AccountNotFoundError):
            bank.withdraw(999, Decimal("10.00"))

    def test_withdraw_more_than_2_decimals_raises(self, bank):
        acc_id = bank.open_account("Alice")
        with pytest.raises(InvalidAmountError):
            bank.withdraw(acc_id, Decimal("10.123"))


# --- Balance ---

class TestBalance:
    def test_balance_open(self, bank):
        acc_id = bank.open_account("Alice")
        bank.deposit(acc_id, Decimal("75.00"))
        assert bank.balance(acc_id) == Decimal("75.00")

    def test_balance_closed(self, bank):
        acc_id = bank.open_account("Alice")
        bank.deposit(acc_id, Decimal("100.00"))
        bank.withdraw(acc_id, Decimal("100.00"))
        bank.close_account(acc_id)
        assert bank.balance(acc_id) == Decimal("0.00")

    def test_balance_nonexistent_raises(self, bank):
        with pytest.raises(AccountNotFoundError):
            bank.balance(999)


# --- Total Assets ---

class TestTotalAssets:
    def test_total_assets_empty(self, bank):
        assert bank.total_assets() == Decimal("0.00")

    def test_total_assets_multiple(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("100.00"))
        bank.deposit(a2, Decimal("200.00"))
        assert bank.total_assets() == Decimal("300.00")

    def test_total_assets_excludes_closed(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("100.00"))
        bank.deposit(a2, Decimal("200.00"))
        bank.withdraw(a2, Decimal("200.00"))
        bank.close_account(a2)
        assert bank.total_assets() == Decimal("100.00")


# --- Daily Withdrawal Limits ---

class TestDailyLimits:
    def test_set_limit(self, bank):
        acc_id = bank.open_account("Alice")
        bank.set_daily_withdraw_limit(acc_id, Decimal("50.00"))
        bank.deposit(acc_id, Decimal("100.00"))
        bank.withdraw(acc_id, Decimal("30.00"))
        assert bank.balance(acc_id) == Decimal("70.00")

    def test_exceed_limit_raises(self, bank):
        acc_id = bank.open_account("Alice")
        bank.set_daily_withdraw_limit(acc_id, Decimal("50.00"))
        bank.deposit(acc_id, Decimal("100.00"))
        bank.withdraw(acc_id, Decimal("30.00"))
        with pytest.raises(DailyLimitExceededError):
            bank.withdraw(acc_id, Decimal("30.00"))

    def test_limit_none_removes_limit(self, bank):
        acc_id = bank.open_account("Alice")
        bank.set_daily_withdraw_limit(acc_id, Decimal("10.00"))
        bank.set_daily_withdraw_limit(acc_id, None)
        bank.deposit(acc_id, Decimal("100.00"))
        bank.withdraw(acc_id, Decimal("50.00"))
        bank.withdraw(acc_id, Decimal("50.00"))
        assert bank.balance(acc_id) == Decimal("0.00")

    def test_set_limit_zero_raises(self, bank):
        acc_id = bank.open_account("Alice")
        with pytest.raises(InvalidAmountError):
            bank.set_daily_withdraw_limit(acc_id, Decimal("0.00"))

    def test_set_limit_negative_raises(self, bank):
        acc_id = bank.open_account("Alice")
        with pytest.raises(InvalidAmountError):
            bank.set_daily_withdraw_limit(acc_id, Decimal("-10.00"))


# --- Interest ---

class TestInterest:
    def test_accrue_interest_savings(self, bank):
        acc_id = bank.open_account("Alice", "savings")
        bank.deposit(acc_id, Decimal("1000.00"))
        interest = bank.accrue_interest(acc_id, Decimal("0.05"))
        assert interest == Decimal("50.00")
        assert bank.balance(acc_id) == Decimal("1050.00")

    def test_accrue_interest_checking_raises(self, bank):
        acc_id = bank.open_account("Alice", "checking")
        with pytest.raises(UnsupportedOperationError):
            bank.accrue_interest(acc_id, Decimal("0.05"))

    def test_accrue_interest_closed_raises(self, bank):
        acc_id = bank.open_account("Alice", "savings")
        bank.close_account(acc_id)
        with pytest.raises(AccountClosedError):
            bank.accrue_interest(acc_id, Decimal("0.05"))

    def test_accrue_interest_negative_rate_raises(self, bank):
        acc_id = bank.open_account("Alice", "savings")
        with pytest.raises(InvalidAmountError):
            bank.accrue_interest(acc_id, Decimal("-0.05"))

    def test_accrue_interest_zero_balance(self, bank):
        acc_id = bank.open_account("Alice", "savings")
        interest = bank.accrue_interest(acc_id, Decimal("0.05"))
        assert interest == Decimal("0.00")
        assert bank.balance(acc_id) == Decimal("0.00")

    def test_accrue_interest_zero_rate(self, bank):
        acc_id = bank.open_account("Alice", "savings")
        bank.deposit(acc_id, Decimal("1000.00"))
        interest = bank.accrue_interest(acc_id, Decimal("0.00"))
        assert interest == Decimal("0.00")
        assert bank.balance(acc_id) == Decimal("1000.00")


# --- Transfers ---

class TestTransfers:
    def test_transfer_success(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("100.00"))
        bank.transfer(a1, a2, Decimal("40.00"))
        assert bank.balance(a1) == Decimal("60.00")
        assert bank.balance(a2) == Decimal("40.00")

    def test_transfer_to_self_raises(self, bank):
        acc_id = bank.open_account("Alice")
        with pytest.raises(TransferToSelfError):
            bank.transfer(acc_id, acc_id, Decimal("10.00"))

    def test_transfer_insufficient_funds(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("10.00"))
        with pytest.raises(InsufficientFundsError):
            bank.transfer(a1, a2, Decimal("20.00"))

    def test_transfer_nonexistent_from(self, bank):
        a2 = bank.open_account("Bob")
        with pytest.raises(AccountNotFoundError):
            bank.transfer(999, a2, Decimal("10.00"))

    def test_transfer_nonexistent_to(self, bank):
        a1 = bank.open_account("Alice")
        with pytest.raises(AccountNotFoundError):
            bank.transfer(a1, 999, Decimal("10.00"))

    def test_transfer_closed_from_raises(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.close_account(a1)
        with pytest.raises(AccountClosedError):
            bank.transfer(a1, a2, Decimal("10.00"))

    def test_transfer_closed_to_raises(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("100.00"))
        bank.close_account(a2)
        with pytest.raises(AccountClosedError):
            bank.transfer(a1, a2, Decimal("10.00"))

    def test_transfer_zero_raises(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        with pytest.raises(InvalidAmountError):
            bank.transfer(a1, a2, Decimal("0.00"))

    def test_transfer_negative_raises(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        with pytest.raises(InvalidAmountError):
            bank.transfer(a1, a2, Decimal("-10.00"))

    def test_transfer_with_audit_trail(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("100.00"))
        bank.transfer(a1, a2, Decimal("40.00"))
        h1 = bank.history(a1)
        h2 = bank.history(a2)
        assert any(r.kind == "transfer_out" and r.amount == Decimal("-40.00") for r in h1)
        assert any(r.kind == "transfer_in" and r.amount == Decimal("40.00") for r in h2)

    def test_transfer_idempotency_same_params(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("100.00"))
        bank.transfer(a1, a2, Decimal("40.00"), idempotency_key="txn1")
        bank.transfer(a1, a2, Decimal("40.00"), idempotency_key="txn1")
        assert bank.balance(a1) == Decimal("60.00")
        assert bank.balance(a2) == Decimal("40.00")

    def test_transfer_idempotency_different_params_raises(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        a3 = bank.open_account("Charlie")
        bank.deposit(a1, Decimal("200.00"))
        bank.transfer(a1, a2, Decimal("40.00"), idempotency_key="txn1")
        with pytest.raises(DuplicateIdempotencyError):
            bank.transfer(a1, a3, Decimal("40.00"), idempotency_key="txn1")

    def test_transfer_no_idempotency_key_executes_twice(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("100.00"))
        bank.transfer(a1, a2, Decimal("60.00"))
        assert bank.balance(a1) == Decimal("40.00")
        assert bank.balance(a2) == Decimal("60.00")
        with pytest.raises(InsufficientFundsError):
            bank.transfer(a1, a2, Decimal("60.00"))


# --- Account Closure ---

class TestCloseAccount:
    def test_close_account_success(self, bank):
        acc_id = bank.open_account("Alice")
        bank.close_account(acc_id)
        assert bank._engine._accounts[acc_id].is_open is False

    def test_close_account_non_zero_balance_raises(self, bank):
        acc_id = bank.open_account("Alice")
        bank.deposit(acc_id, Decimal("100.00"))
        with pytest.raises(AccountNotEmptyError):
            bank.close_account(acc_id)

    def test_close_already_closed_raises(self, bank):
        acc_id = bank.open_account("Alice")
        bank.close_account(acc_id)
        with pytest.raises(AccountClosedError):
            bank.close_account(acc_id)

    def test_close_nonexistent_raises(self, bank):
        with pytest.raises(AccountNotFoundError):
            bank.close_account(999)

    def test_closed_account_balance_query(self, bank):
        acc_id = bank.open_account("Alice")
        bank.close_account(acc_id)
        assert bank.balance(acc_id) == Decimal("0.00")

    def test_closed_account_history(self, bank):
        acc_id = bank.open_account("Alice")
        bank.close_account(acc_id)
        h = bank.history(acc_id)
        assert len(h) == 2
        assert h[-1].kind == "closure"


# --- Statements ---

class TestStatement:
    def test_statement_basic(self, bank):
        acc_id = bank.open_account("Alice")
        bank.deposit(acc_id, Decimal("100.00"))
        bank.withdraw(acc_id, Decimal("30.00"))
        s = bank.statement(acc_id)
        assert s["opening"] == Decimal("0.00")
        assert s["closing"] == Decimal("70.00")
        assert len(s["transactions"]) == 3

    def test_statement_nonexistent_raises(self, bank):
        with pytest.raises(AccountNotFoundError):
            bank.statement(999)

    def test_statement_closed_account(self, bank):
        acc_id = bank.open_account("Alice")
        bank.close_account(acc_id)
        s = bank.statement(acc_id)
        assert s["opening"] == Decimal("0.00")
        assert s["closing"] == Decimal("0.00")


# --- History ---

class TestHistory:
    def test_history_nonexistent_raises(self, bank):
        with pytest.raises(AccountNotFoundError):
            bank.history(999)

    def test_history_append_only(self, bank):
        acc_id = bank.open_account("Alice")
        h1 = bank.history(acc_id)
        h1.append("garbage")
        h2 = bank.history(acc_id)
        assert len(h2) == 1  # original not mutated


# --- Error Types ---

class TestErrorHierarchy:
    def test_all_errors_are_bank_error(self):
        from bank.errors import (
            BankError,
            AccountNotFoundError,
            AccountClosedError,
            InsufficientFundsError,
            InvalidAmountError,
            UnsupportedOperationError,
            DailyLimitExceededError,
            TransferToSelfError,
            DuplicateIdempotencyError,
            NegativeBalanceError,
            AccountNotEmptyError,
            InvalidOwnerError,
            InvalidAccountKindError,
        )
        all_errors = [
            AccountNotFoundError,
            AccountClosedError,
            InsufficientFundsError,
            InvalidAmountError,
            UnsupportedOperationError,
            DailyLimitExceededError,
            TransferToSelfError,
            DuplicateIdempotencyError,
            NegativeBalanceError,
            AccountNotEmptyError,
            InvalidOwnerError,
            InvalidAccountKindError,
        ]
        for err in all_errors:
            assert issubclass(err, BankError), f"{err.__name__} is not a BankError"


# --- Edge Cases from Spec Section 13 ---

class TestEdgeCases:
    def test_withdraw_insufficient_before_limit_check(self, bank):
        """InsufficientFundsError is raised before daily limit check"""
        acc_id = bank.open_account("Alice")
        bank.deposit(acc_id, Decimal("10.00"))
        bank.set_daily_withdraw_limit(acc_id, Decimal("100.00"))
        with pytest.raises(InsufficientFundsError):
            bank.withdraw(acc_id, Decimal("20.00"))

    def test_accrue_interest_zero_balance_no_op(self, bank):
        acc_id = bank.open_account("Alice", "savings")
        result = bank.accrue_interest(acc_id, Decimal("0.05"))
        assert result == Decimal("0.00")
        assert len(bank.history(acc_id)) == 1  # no audit entry for no-op

    def test_transfer_with_limit_check(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("200.00"))
        bank.set_daily_withdraw_limit(a1, Decimal("50.00"))
        bank.transfer(a1, a2, Decimal("40.00"))
        with pytest.raises(DailyLimitExceededError):
            bank.transfer(a1, a2, Decimal("20.00"))

    def test_total_assets_empty_after_all_closed(self, bank):
        a1 = bank.open_account("Alice")
        a2 = bank.open_account("Bob")
        bank.deposit(a1, Decimal("100.00"))
        bank.withdraw(a1, Decimal("100.00"))
        bank.deposit(a2, Decimal("200.00"))
        bank.withdraw(a2, Decimal("200.00"))
        bank.close_account(a1)
        bank.close_account(a2)
        assert bank.total_assets() == Decimal("0.00")
