from investmentaccount import InvestmentAccount
from stockmarket import NASDAQ, NYSE, get_company_listings

get_company_listings("data/nasdaq.csv", NASDAQ)
get_company_listings("data/nyse.csv", NYSE)

wealthsimple_tfsa = InvestmentAccount("data/transactions.csv")
for k, v in wealthsimple_tfsa.company_map.items():
    print(v)

wealthsimple_tfsa.generate_excel_sheets()
