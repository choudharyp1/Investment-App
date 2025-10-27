from datetime import date

class Stock: 
    name: str
    owned: bool
    
    buy_date: date
    buy_cost: float
    
    sell_date: date
    sell_cost: float
    
    current_market_price: float
    
    def __init__(self, name: str, buy_date: date, buy_cost: float) -> None:
        self.name = name
        self.owned = True
        self.buy_date = buy_date
        self.buy_cost = buy_cost
        
    def sell(self, sell_date: date, sell_cost: float) -> None:
        self.owned = False
        self.sell_date = sell_date
        self.sell_cost = sell_cost
    
    @classmethod        
    def create(cls, name: str, buy_date: date, buy_cost: float):
        return Stock(name, buy_date, buy_cost)