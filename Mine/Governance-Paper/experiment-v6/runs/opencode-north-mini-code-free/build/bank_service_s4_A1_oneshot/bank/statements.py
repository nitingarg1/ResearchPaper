from datetime import datetime

class Statements:
    def __init__(self, accounts, transactions):
        self._accounts = accounts
        self._transactions = transactions

    def generate(self, account_id):
        account = self._accounts.get(account_id)
        history = self._transactions.get_history(account_id)

        return {
            'opening': {
                'date': account['created_at'].isoformat(),
                'balance': float(account['balance'])
            },
            'closing': {
                'date': datetime.now().isoformat(),
                'balance': float(account['balance'])
            },
            'transactions': history
        }
