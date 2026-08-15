class Order:
    _transitions = {
        'created':   {'paid', 'cancelled'},
        'paid':      {'shipped', 'cancelled'},
        'shipped':   {'delivered'},
        'delivered': set(),
        'cancelled': set(),
    }

    def __init__(self):
        self.state = 'created'

    def pay(self):
        self._transition('paid')

    def ship(self):
        self._transition('shipped')

    def deliver(self):
        self._transition('delivered')

    def cancel(self):
        self._transition('cancelled')

    def _transition(self, target):
        if target not in self._transitions[self.state]:
            raise ValueError(f"cannot transition from '{self.state}' to '{target}'")
        self.state = target
