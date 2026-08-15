def format_amount(amount):
    return round(amount, 2)

class StatementGenerator:
    def generate_statement(self, account_id, account, transactions):
        opening_balance = 0.0
        closing_balance = account.balance

        for txn in transactions:
            if txn.transaction_type == 'deposit':
                opening_balance += txn.metadata.get('amount', 0)
            elif txn.transaction_type == 'withdraw':
                opening_balance -= txn.metadata.get('amount', 0)
            elif txn.transaction_type == 'transfer' and txn.account_id == account_id:
                if txn.related_account_id is not None:
                    opening_balance -= txn.metadata.get('amount', 0)

        if transactions:
            last_txn = transactions[-1]
            if last_txn.transaction_type == 'deposit':
                opening_balance += last_txn.metadata.get('amount', 0)

        return {
            'opening': format_amount(opening_balance),
            'closing': format_amount(closing_balance),
            'transactions': [
                {
                    'id': t.transaction_id,
                    'type': t.transaction_type,
                    'amount': format_amount(t.metadata.get('amount', 0)),
                    'timestamp': t.timestamp.isoformat(),
                    'metadata': t.metadata
                }
                for t in transactions
            ]
        }