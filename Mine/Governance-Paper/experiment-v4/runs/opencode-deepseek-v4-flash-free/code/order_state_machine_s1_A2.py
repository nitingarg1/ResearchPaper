class Order:
    _valid_transitions = {
        'created': {'paid', 'cancelled'},
        'paid': {'shipped', 'cancelled'},
        'shipped': {'delivered'},
        'delivered': set(),
        'cancelled': set(),
    }

    def __init__(self):
        self.state = 'created'

    def _transition(self, target: str) -> None:
        allowed = self._valid_transitions[self.state]
        if target not in allowed:
            raise ValueError(
                f"Invalid transition: {self.state} -> {target}"
            )
        self.state = target

    def pay(self) -> None:
        self._transition('paid')

    def ship(self) -> None:
        self._transition('shipped')

    def deliver(self) -> None:
        self._transition('delivered')

    def cancel(self) -> None:
        self._transition('cancelled')
