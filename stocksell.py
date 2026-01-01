from datetime import date

from transaction import Transaction, TransactionType


class StockSell(Transaction):
    price_per_share: float

    def __init__(
        self, sell_date: date, company_name: str, quantity: int, total_revenue: float
    ) -> None:
        Transaction.__init__(
            self, sell_date, company_name, TransactionType.SELL, quantity, total_revenue
        )
        self.price_per_share = total_revenue / quantity

    def __repr__(self):
        return f"[{super().__repr__()} price_per_share: {self.price_per_share}]"
