class Order:
    _transitions = {
        'created':  {'pay', 'cancel'},
        'paid':     {'ship', 'cancel'},
        'shipped':  {'deliver'},
        'delivered': set(),
        'cancelled': set(),
    }

    def __init__(self):
        self.state = 'created'

    def pay(self):
        self._transition('pay')

    def ship(self):
        self._transition('ship')

    def deliver(self):
        self._transition('deliver')

    def cancel(self):
        self._transition('cancel')

    def _transition(self, method):
        valid = self._transitions[self.state]
        if method not in valid:
            raise ValueError(
                f"Cannot {method} from state '{self.state}'"
            )
        self.state = method
