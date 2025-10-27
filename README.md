# Investment APP

This is a python script that can be used to summarize the stock investments and generate a pivot table
containing the list of stocks invested on, number of stocks owned, number of stocks sold, market value,
booked profit and market profit. 

The profit calculation follows the FIFO for stocks bought and sold. 

To use the script, do the following steps:

1. Create a `transactions.csv`, with the following schema:

```bash
date_of_transaction,BUY or SELL,stock_name,number of shares,total cost
```

2. Create virtual env and download requirements

```bash
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
```

3. Run the script

```bash
python3 main.py
```