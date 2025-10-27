from typing import List, Dict

from investmentaccount import InvestmentAccount
from stockmarket import NASDAQ, NYSE, get_company_listings

get_company_listings("data/nasdaq.csv", NASDAQ)
get_company_listings("data/nyse.csv", NYSE)


wealthsimple_tfsa = InvestmentAccount("data/transactions.csv")

for k, v in wealthsimple_tfsa.company_map.items():
    print(v)


wealthsimple_tfsa.generate_excel_sheets()


# transactions = wealthsimple_tfsa.transactions
# company_map = wealthsimple_tfsa.company_map



# total_wealthsimple_profit = 0
# total_fifo_profit = 0
# print("\nPROFITS FOR EACH COMPANY")
# for company_name, company in company_map.items():
#     print(f"{company_name}: WEALTHSIMPLE PROFIT: {company.wealthsimple_profit} FIFO PROFIT: {company.fifo_profit}")
#     total_wealthsimple_profit += company.wealthsimple_profit
#     total_fifo_profit += company.fifo_profit


# print("\n")
# print(f"WEALTHSIMPLE PROFIT: {total_wealthsimple_profit}")
# print(f"FIFO PROFIT: {total_fifo_profit}")
# # print(transactions)


# print("\n")
# print("AVERAGE COST")
# for company_name, company in company_map.items():
#     print(f"{company_name}: {company.fifo_average_cost}")



# generate_excel_sheets(company_map)

# get_company_listings("data/nasdaq.csv", NASDAQ)
# get_company_listings("data/nyse.csv", NYSE)

# get_current_market_price("SNAP")
# get_current_market_price("TSLA")
# get_current_market_price("AAPL")
# get_current_market_price("META")
# get_current_market_price("NVDA")


# def sync_buys(company_map: Dict[str, Company], stocksBought: List[StockBuy]) -> Dict[str, Company]:
#     for stockBuy in stocksBought:
#         if not company_map.get(stockBuy.companyName):
#             company_map[stockBuy.companyName] = Company(stockBuy.companyName)
#         company_map.get(stockBuy.companyName).buy_log.append(stockBuy)

#     return company_map

# stocksBought = read_buys("data/buys.csv")
# company_map = sync_buys({}, stocksBought)

# print(company_map)