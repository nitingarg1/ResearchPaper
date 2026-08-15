class Order:
    def __init__(self):
        self.state = 'created'
        self._transitions = {
            'created': {'pay', 'cancel'},
            'paid': {'ship', 'cancel'},
            'shipped': {'deliver'},
            'delivered': set(),
            'cancelled': set(),
        }
        self._method_map = {
            'pay': 'paid',
            'ship': 'shipped',
            'deliver': 'delivered',
            'cancel': 'cancelled',
        }

    def pay(self):
        self._transition('pay')

    def ship(self):
        self._transition('ship')

    def deliver(self):
        self._transition('deliver')

    def cancel(self):
        self._transition('cancel')

    def _transition(self, action):
        if action not in self._transitions[self.state]:
            raise ValueError(f'Cannot {action} an order in state {self.state}')
        self.state = self._method_map[action]
