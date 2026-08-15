class Order:
    _transitions = {
        'created':   {'pay': 'paid',     'cancel': 'cancelled'},
        'paid':      {'ship': 'shipped', 'cancel': 'cancelled'},
        'shipped':   {'deliver': 'delivered'},
        'delivered': {},
        'cancelled': {},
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
        target = self._transitions[self.state].get(method)
        if target is None:
            raise RuntimeError(
                f"Cannot {method} from state '{self.state}'"
            )
        self.state = target
