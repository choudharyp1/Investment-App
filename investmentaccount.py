import csv
import datetime
from typing import Dict, List

import pandas
from pandas import DataFrame, ExcelWriter

from company import Company
from stockbuy import StockBuy
from stocksell import StockSell
from transaction import Transaction

# import xl


NAME = "name"
OWNED_QUANTITY = "owned_quantity"
COST_PER_SHARE = "cost per share"
COST_VALUE = "cost value"
MARKET_PRICE_PER_SHARE = "market price per share"
MARKET_VALUE = "market value"
BOOKED_PROFIT = "booked profit"
MARKET_PROFIT = "market profit"
SOLD_QUANTITY = "sold quantity"
TOTAL_PROFIT = "total profit"
TRANSACTION_DATE = "Date"
TRANSACTION_TYPE = "buy/sell"
QUANTITY = "quantity"
TOTAL_AMOUNT = "Total Amount"


class InvestmentAccount:
    """
    InvestmentAccount class represents the current state of the Investment Account (e.g, TFSA, RRSP, non-registered).

    transactions: List of Transactions.
    company_map: Map of company symbol -> Company Class
    """

    transactions: List[Transaction]
    company_map: Dict[str, Company]

    def __init__(self, transaction_file: str) -> None:
        """Instantiate the Investment Account

        Args:
            transaction_file (str): csv file containing all transactions till date.
        """
        self.transactions = read_transactions(transaction_file)
        self.company_map = load_current_state(self.transactions)

    def save_state(self) -> None:
        print(self.company_map)

    def generate_excel_sheets(self) -> None:
        pivot_styled = self.get_styled_privot_dataframe()
        pivot_df = self.get_privot_dataframe()  # Get the raw DataFrame
        transactions_df = self.get_transactions_dataframe()
        with ExcelWriter("data/output/pivot.xlsx") as writer:
            pivot_styled.to_excel(
                writer, sheet_name="Pivot", header=True, float_format="%.2f", na_rep=""
            )
            worksheet = writer.sheets["Pivot"]  # pull worksheet object
            for idx, col in enumerate(pivot_df):  # loop through all columns
                series = pivot_df[col]
                max_len = (
                    max(
                        (
                            series.astype(str).map(len).max(),  # len of largest item
                            len(str(series.name)),  # len of column name/header
                        )
                    )
                    + 1
                )  # adding a little extra space
                worksheet.set_column(idx, idx, max_len)

            transactions_df.to_excel(
                writer,
                sheet_name="Transactions",
                header=True,
                float_format="%.2f",
                na_rep="",
            )
            for column in transactions_df:
                column_length = (
                    max(
                        transactions_df[column].astype(str).map(len).max(),
                        len("Total Amount"),
                    )
                    + 5
                )
                col_idx = transactions_df.columns.get_loc(column)
                writer.sheets["Transactions"].set_column(
                    col_idx, col_idx, column_length
                )

    def get_privot_dataframe(self):
        companies = list(self.company_map.keys())
        quantities = self.get_quantities()
        c = []
        for i in range(len(companies)):
            owned_qty = quantities.get(OWNED_QUANTITY, [])
            cost_per_share = quantities.get(COST_PER_SHARE, [])
            cost_value = quantities.get(COST_VALUE, [])
            market_price = quantities.get(MARKET_PRICE_PER_SHARE, [])
            market_value = quantities.get(MARKET_VALUE, [])
            market_profit = quantities.get(MARKET_PROFIT, [])
            sold_qty = quantities.get(SOLD_QUANTITY, [])
            booked_profit = quantities.get(BOOKED_PROFIT, [])
            total_profit = quantities.get(TOTAL_PROFIT, [])

            if (
                i < len(owned_qty)
                and i < len(cost_per_share)
                and i < len(cost_value)
                and i < len(market_price)
                and i < len(market_value)
                and i < len(market_profit)
                and i < len(sold_qty)
                and i < len(booked_profit)
                and i < len(total_profit)
            ):
                print(
                    f"{companies[i]} {owned_qty[i]} {cost_per_share[i]} {cost_value[i]} {market_price[i]} {market_value[i]} {market_profit[i]} {sold_qty[i]} {booked_profit[i]} {total_profit[i]}"
                )
            c.append(companies[i])
        c.append("Total")
        df = DataFrame(quantities, index=c)
        return df

    def get_styled_privot_dataframe(self):
        df = self.get_privot_dataframe()
        last_row = pandas.IndexSlice[df.index[df.index == "Total"], :]
        return df.style.map(df_style, subset=last_row)

    def get_transactions_dataframe(self) -> DataFrame:
        dates = []
        transaction_type = []
        company_name = []
        quantity = []
        cost_per_share = []
        total_amount = []
        for transaction in self.transactions:
            dates.append(transaction.transaction_date.strftime("%m-%d-%Y"))
            transaction_type.append(transaction.transaction_type.name)
            company_name.append(transaction.company_name)
            quantity.append(transaction.quantity)
            cost_per_share.append(transaction.total_amount / transaction.quantity)
            total_amount.append(transaction.total_amount)
        quantities = {
            TRANSACTION_DATE: dates,
            TRANSACTION_TYPE: transaction_type,
            NAME: company_name,
            QUANTITY: quantity,
            COST_PER_SHARE: cost_per_share,
            TOTAL_AMOUNT: total_amount,
        }
        return DataFrame(quantities)

    def get_quantities(self) -> Dict[str, List]:
        net_quantity = []
        cost_per_share = []
        total_cost = []
        market_value = []
        market_per_share = []
        market_profit = []
        sold_quantity = []
        booked_profit = []
        total_profit = []
        for company_name, company in self.company_map.items():
            net_quantity.append(company.owned_quantity)
            cost_per_share.append(company.fifo_average_cost)
            total_cost.append(company.fifo_total_cost)
            market_value.append(company.market_value)
            market_per_share.append(company.market_price_per_share)
            market_profit.append(company.fifo_market_profit)
            sold_quantity.append(company.sold_quantity)
            booked_profit.append(company.fifo_booked_profit)
            total_profit.append(company.fifo_total_profit)

        net_quantity.append(sum(net_quantity))
        cost_per_share.append(0)
        total_cost.append(sum(total_cost))
        market_value.append(sum(market_value))
        market_per_share.append(0)
        sold_quantity.append(sum(sold_quantity))
        booked_profit.append(sum(booked_profit))
        market_profit.append(sum(market_profit))
        total_profit.append(sum(total_profit))

        quantities = {
            OWNED_QUANTITY: net_quantity,
            SOLD_QUANTITY: sold_quantity,
            COST_PER_SHARE: cost_per_share,
            COST_VALUE: total_cost,
            MARKET_PRICE_PER_SHARE: market_per_share,
            MARKET_VALUE: market_value,
            MARKET_PROFIT: market_profit,
            BOOKED_PROFIT: booked_profit,
            TOTAL_PROFIT: total_profit,
        }
        return quantities


def read_transactions(filename: str) -> List[Transaction]:
    """_summary_

    Args:
        filename (str): _description_

    Returns:
        List[Transaction]: _description_
    """
    transactions = []
    with open(filename, newline="") as csvfile:
        reader = csv.reader(csvfile, delimiter=",")
        for row in reader:
            tdate = datetime.datetime.strptime(row[0], "%d-%m-%Y").date()
            transaction_type = row[1]
            company_name = row[2]
            quantity = int(row[3])
            total_amount = float(row[4])
            if transaction_type == "BUY":
                stockbuy = StockBuy(tdate, company_name, quantity, total_amount)
                transactions.append(stockbuy)
            elif transaction_type == "SELL":
                stocksell = StockSell(tdate, company_name, quantity, total_amount)
                transactions.append(stocksell)
            else:
                exit(1)

    return transactions


def load_current_state(transactions: List[Transaction]) -> Dict[str, Company]:
    company_map: Dict[str, Company] = {}
    for transaction in transactions:
        company_name = transaction.company_name
        if not company_map.get(company_name):
            company_map[company_name] = Company(company_name)

        company = company_map.get(company_name)
        if company is not None:
            company.process_transaction(transaction)

    for _, company in company_map.items():
        company.calculate_market_profit()

    return dict(sorted(company_map.items()))


# def generate_excel_sheets(company_map: Dict[str, Company]) -> None:
#     companies = list(company_map.keys())
#     net_quantity = get_quantities(company_map)
#     for i in range(len(companies)):
#         print(f"{companies[i]} {net_quantity[i]}")
def df_style(val):
    return "font-weight: bold"
