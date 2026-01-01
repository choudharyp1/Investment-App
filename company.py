from datetime import date
from enum import Enum
from queue import LifoQueue, Queue
from typing import Dict, List

from stock import Stock
from stockbuy import StockBuy
from stockmarket import get_current_market_price
from stocksell import StockSell
from transaction import Transaction, TransactionType


class Company:
    name: str
    owned_quantity: int
    sold_quantity: int

    market_price_per_share: float
    market_value: float

    # Wealthsimple Stats
    wealthsimple_average_cost: float
    wealthsimple_total_cost: float
    wealthsimple_booked_profit: float
    wealthsimple_market_profit: float
    wealthsimple_total_profit: float

    # FIFO-based investment Stats
    fifo_average_cost: float
    fifo_total_cost: float
    fifo_booked_profit: float
    fifo_market_profit: float
    fifo_total_profit: float

    transaction_log: List[Transaction]

    def __init__(self, name: str) -> None:
        self.name = name
        self.owned_quantity = 0
        self.sold_quantity = 0

        self.wealthsimple_average_cost = 0
        self.wealthsimple_total_cost = 0
        self.wealthsimple_booked_profit = 0

        self.fifo_average_cost = 0
        self.fifo_booked_profit = 0
        self.fifo_total_cost = 0

        # Queues and Lists
        self.buy_queue = Queue()
        self.sold_stack = LifoQueue()
        self.transaction_log = []

    def __repr__(self):
        company_info = f"COMPANY: {self.name}, OWNED QUANTITY: {self.owned_quantity}, CURRENT MARKET PRICE: {self.market_price_per_share}\n"
        wealthsimple_info = f"WEALTHSIMPLE: TOTAL cost: {round(self.wealthsimple_total_cost, 2)}, Average Cost: {round(self.wealthsimple_average_cost, 2)}, PROFIT: BOOKED = {round(self.wealthsimple_booked_profit, 2)} MARKET = {round(self.wealthsimple_market_profit, 2)} TOTAL: {round(self.wealthsimple_total_profit, 2)}\n"
        fifo_info = f"FIFO: TOTAL cost: {round(self.fifo_total_cost,2)}, Average Cost: {round(self.fifo_average_cost, 2)}, PROFIT: BOOKED = {round(self.fifo_booked_profit, 2)} MARKET = {round(self.fifo_market_profit, 2)} TOTAL: {round(self.fifo_total_profit, 2)} \n"

        return f"{company_info}{wealthsimple_info}{fifo_info}"

    def add_to_buy_queue(self, stockbuy: StockBuy):
        for i in range(stockbuy.quantity):
            companyStock = Stock(
                stockbuy.company_name,
                stockbuy.transaction_date,
                stockbuy.cost_per_share,
            )
            self.buy_queue.put(companyStock)

    def sell_from_buy_queue(self, stocksell: StockSell) -> List[Stock]:
        stocks = []
        for i in range(stocksell.quantity):
            stock: Stock = self.buy_queue.get()
            stock.sell(stocksell.transaction_date, stocksell.price_per_share)
            stocks.append(stock)

        return stocks

    """
    1. Calculate wealthsimple cost price
    2. Calculate total sell price
    3. Calculate profit
    5. Update net wealthsimple profit
    6. Update wealthsimple total_cost
    """

    def wealthsimple_sell(self, stocksell: StockSell):
        cost_price = stocksell.quantity * self.wealthsimple_average_cost
        sell_price = stocksell.total_amount
        profit = sell_price - cost_price

        self.wealthsimple_booked_profit += profit
        self.wealthsimple_total_cost -= cost_price

        if self.owned_quantity - stocksell.quantity == 0:
            self.wealthsimple_average_cost = 0

    """
    1. Remove stocks from buy_queue
    2. Calculate total sell price
    3. Calculate and update FIFO total_cost from removed queue items
    4. Calculate and update FIFO profit
    5. Calculate and update FIFO average_cost
    """

    def fifo_sell(self, stocksell: StockSell):
        sold_stocks = self.sell_from_buy_queue(stocksell)
        cost = 0
        revenue = 0
        for stock in sold_stocks:
            cost += stock.buy_cost
            revenue += stock.sell_cost
            self.sold_stack.put(stock)

        profit = revenue - cost
        self.fifo_total_cost -= cost
        self.fifo_booked_profit += profit

        owned_quantity = self.owned_quantity - stocksell.quantity
        if owned_quantity > 0:
            self.fifo_average_cost = self.fifo_total_cost / owned_quantity
        else:
            self.fifo_average_cost = 0

    """
    1. Get cost_price of new stocks
    2. Get quantity of new stocks
    3. Update owned quantity
    4. Calculate Wealthsimple total_cost and total_average
    5. Add to buy queue
    6. Calculate FIFO total_cost and total_average
    """

    def buy_stock(self, stockbuy: StockBuy):
        buy_cost_price = stockbuy.total_amount
        buy_quantity = stockbuy.quantity
        self.owned_quantity += buy_quantity

        # Calculate Wealthsimple Stats
        self.wealthsimple_total_cost += buy_cost_price
        self.wealthsimple_average_cost = (
            self.wealthsimple_total_cost / self.owned_quantity
        )

        # Add to buy Queue
        self.add_to_buy_queue(stockbuy)

        # Calculate FIFO Stats
        self.fifo_total_cost += buy_cost_price
        self.fifo_average_cost = self.fifo_total_cost / self.owned_quantity

    """
    1. Calculate remaining owned quantity
    2. If owned quantity is negative, data is invalid. Exit
    3. Calculate wealthsimple sell
    4. Calculate fifo sell
    5. Update Owned quantity.
    """

    def sell_stock(self, stocksell: StockSell):
        remaining_stock_quantity = self.owned_quantity - stocksell.quantity
        if remaining_stock_quantity < 0:
            exit(1)
        self.wealthsimple_sell(stocksell)
        self.fifo_sell(stocksell)
        self.owned_quantity = remaining_stock_quantity
        self.sold_quantity += stocksell.quantity

    def process_transaction(self, transaction: Transaction):
        if transaction.transaction_type == TransactionType.BUY:
            if isinstance(transaction, StockBuy):
                self.buy_stock(transaction)
            else:
                # Convert Transaction to StockBuy if needed
                stock_buy = StockBuy(
                    transaction.transaction_date,
                    transaction.company_name,
                    transaction.quantity,
                    transaction.total_amount,
                )
                self.buy_stock(stock_buy)
        else:
            if isinstance(transaction, StockSell):
                self.sell_stock(transaction)
            else:
                # Convert Transaction to StockSell if needed
                stock_sell = StockSell(
                    transaction.transaction_date,
                    transaction.company_name,
                    transaction.quantity,
                    transaction.total_amount,
                )
                self.sell_stock(stock_sell)

    def set_market_price(self):
        self.market_price_per_share = get_current_market_price(self.name)

    def calculate_market_profit(self):
        """
        1. Get market price
        2. Set wealthsimple and fifo market profit
        3. Set wealthsimple and fifo total profit = market + booked profit
        """
        self.set_market_price()
        self.market_value = self.owned_quantity * self.market_price_per_share

        self.wealthsimple_market_profit = (
            self.market_value - self.wealthsimple_total_cost
        )
        self.fifo_market_profit = self.market_value - self.fifo_total_cost

        self.wealthsimple_total_profit = (
            self.wealthsimple_booked_profit + self.wealthsimple_market_profit
        )
        self.fifo_total_profit = self.fifo_market_profit + self.fifo_booked_profit

    def round_values(self):
        self.market_price_per_share = round(self.market_price_per_share, 2)
        self.market_value = round(self.market_value, 2)

        # Wealthsimple Stats
        self.wealthsimple_average_cost = round(self.wealthsimple_average_cost, 2)
        self.wealthsimple_total_cost = round(self.wealthsimple_total_cost, 2)
        self.wealthsimple_booked_profit = round(self.wealthsimple_booked_profit)
        self.wealthsimple_market_profit = round(self.wealthsimple_market_profit, 2)
        self.wealthsimple_market_profit = round(self.wealthsimple_total_profit, 2)

        # FIFO-based investment Stats
        self.fifo_average_cost = round(self.fifo_average_cost, 2)
        self.fifo_total_cost = round(self.fifo_total_cost, 2)
        self.fifo_booked_profit = round(self.fifo_booked_profit, 2)
        self.fifo_market_profit = round(self.fifo_market_profit, 2)
        self.fifo_total_profit = round(self.fifo_total_profit, 2)
