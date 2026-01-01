from datetime import date
from enum import Enum

"""
TransactionType is a ENUM of two types: BUY and SELL
"""


class TransactionType(Enum):
    BUY = 1
    SELL = 2


class Transaction:
    transaction_date: date
    company_name: str
    transaction_type: TransactionType
    quantity: int
    total_amount: float

    def __init__(
        self,
        date: date,
        company_name: str,
        ttype: TransactionType,
        quantity: int,
        total_amount: float,
    ) -> None:
        self.transaction_date = date
        self.company_name = company_name
        self.transaction_type = ttype
        self.quantity = quantity
        self.total_amount = total_amount

    def __repr__(self) -> str:
        return f"{self.transaction_type} {self.company_name}: Quantity: {self.quantity}, Amount: {self.total_amount}"
