import csv
from typing import Dict
import requests

URL = "https://www.google.com/finance/quote/{company_stock}?hl=en"
Companies: Dict[str, str] = {}

NASDAQ = "NASDAQ"
NYSE = "NYSE"

def get_company_listings(filename: str, exchange: str):
    with open(filename, newline='') as csvfile:
        reader = csv.reader(csvfile, delimiter=',')
        for row in reader:
            Companies[row[0]] = exchange
    

def get_current_market_price(company_name: str) -> float:
    company_stock = f"{company_name}:{Companies.get(company_name)}"
    url = URL.format(company_stock = company_stock)
    resp = requests.get(url)
    content = str(resp.content)
    ind =content.find("YMlKec fxKbKc\">")
    val = ""

    cur_str = ""
    found_dollar = False
    while cur_str != "<":
        cur_str = str(content[ind])
        if cur_str == "$":
            found_dollar = True
        if cur_str == "<":
            break
        
        if found_dollar:
            val = f"{val}{cur_str}"
        
        ind += 1
    
    val = val[1:]
    return float(val)