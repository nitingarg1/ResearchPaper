class Order:
    def __init__(self):
        self.state = "created"

    def pay(self):
        if self.state != "created":
            raise ValueError(f"Cannot pay from {self.state!r}")
        self.state = "paid"

    def ship(self):
        if self.state != "paid":
            raise ValueError(f"Cannot ship from {self.state!r}")
        self.state = "shipped"

    def deliver(self):
        if self.state != "shipped":
            raise ValueError(f"Cannot deliver from {self.state!r}")
        self.state = "delivered"

    def cancel(self):
        if self.state in ("shipped", "delivered"):
            raise ValueError(f"Cannot cancel from {self.state!r}")
        self.state = "cancelled"
