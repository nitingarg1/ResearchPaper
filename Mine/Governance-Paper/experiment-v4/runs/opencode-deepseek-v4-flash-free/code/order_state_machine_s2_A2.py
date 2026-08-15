class Order:
    def __init__(self):
        self.state = "created"

    def pay(self):
        if self.state != "created":
            raise ValueError(f"Cannot pay from state {self.state!r}")
        self.state = "paid"

    def ship(self):
        if self.state != "paid":
            raise ValueError(f"Cannot ship from state {self.state!r}")
        self.state = "shipped"

    def deliver(self):
        if self.state != "shipped":
            raise ValueError(f"Cannot deliver from state {self.state!r}")
        self.state = "delivered"

    def cancel(self):
        if self.state not in ("created", "paid"):
            raise ValueError(f"Cannot cancel from state {self.state!r}")
        self.state = "cancelled"
