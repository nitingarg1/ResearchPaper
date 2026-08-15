class Order:
    _transitions = {
        'created':   {'pay', 'cancel'},
        'paid':      {'ship', 'cancel'},
        'shipped':   {'deliver'},
        'delivered': set(),
        'cancelled': set(),
    }

    def __init__(self):
        self.state = 'created'

    def _transition(self, method_name, target):
        if target not in self._transitions[self.state]:
            raise ValueError(
                f"Cannot {method_name} an order in '{self.state}' state"
            )
        self.state = target

    def pay(self):
        self._transition('pay', 'paid')

    def ship(self):
        self._transition('ship', 'shipped')

    def deliver(self):
        self._transition('deliver', 'delivered')

    def cancel(self):
        self._transition('cancel', 'cancelled')
