from bank.accounts import InsufficientFundsError, PermissionError

class Interest:
    def __init__(self, accounts, transactions):
        self._accounts = accounts
        self._transactions = transactions

    def apply_to_account(self, account_id, rate):
        account = self._accounts.get(account_id)
        if account['type'] != 'savings':
            raise ValueError("Only savings accounts can accrue interest")

        interest_amount = self._accounts.get_balance(account_id) * rate
        new_balance = self._accounts.accrue_interest(account_id, interest_amount)
        self._transactions.add_interest_transaction(account_id, interest_amount, new_balance)
