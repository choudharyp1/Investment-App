from datetime import date
from typing import List

from stock import Stock
from transaction import Transaction, TransactionType


class StockBuy(Transaction):
    cost_per_share: float

    def __init__(
        self, buy_date: date, company_name: str, quantity: int, total_cost: float
    ) -> None:
        Transaction.__init__(
            self, buy_date, company_name, TransactionType.BUY, quantity, total_cost
        )
        self.cost_per_share = total_cost / quantity

    def __repr__(self):
        return f"[{super().__repr__()} cost_per_share: {self.total_amount}]"
