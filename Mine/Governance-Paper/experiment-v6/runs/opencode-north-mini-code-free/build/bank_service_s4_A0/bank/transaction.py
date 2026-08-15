from datetime import datetime

class Transaction:
    def __init__(self, transaction_id, transaction_type, account_id, related_account_id, **kwargs):
        self.transaction_id = transaction_id
        self.transaction_type = transaction_type
        self.account_id = account_id
        self.related_account_id = related_account_id
        self.timestamp = datetime.now()
        self.metadata = kwargs

    def __repr__(self):
        return f"<Transaction {self.transaction_id}: {self.transaction_type} from {self.account_id} to {self.related_account_id}>"