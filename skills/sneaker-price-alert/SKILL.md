---
name: sneaker-price-alert
description: Watch the price of a sneaker in one size and tell the user when it drops - European shops without a key, StockX and GOAT with a Barcodes.gg token. Use when the user asks for a price drop alert, a restock alert for a size, the lowest shop price for a style code, or a price history of a pair they want to buy.
---

# Sneaker price drop alert

`scripts/price_alert.py` reads `watchlist.csv` from the current folder, writes each price to `history.csv` and prints the alerts. Python 3.8 or later, no packages.

```csv
source,product,size,max_price,drop_percent
shops,DD1391-100,43,90,15
stockx,DZ5485-612,42.5,240,10
```

```sh
python scripts/price_alert.py --dry-run   # only print
python scripts/price_alert.py             # write history.csv, send the alerts
```

## Steps

1. Ask for the style code (box label) or a hypeibiza.com product address, the EU size and the highest price. Do not guess a style code from a nickname.
2. Write `watchlist.csv` and run with `--dry-run`. Show the current price and the shop.
3. For a repeated check, use cron, the Windows Task Scheduler, or the GitHub template https://github.com/disable-0001/sneaker-price-drop-alert.

## Rules

- `shops` needs no key: 60 calls a minute, 3,000 a day. Two checks a day are enough.
- `stockx` and `goat` need the environment variable `BARCODES_TOKEN`. Do not ask the user to paste it into the chat.
- `goat` prices are in USD, the others in EUR. StockX and GOAT prices are the lowest ask before fees and shipping.
- "not available" means that no listed shop reports the size. It does not mean that the pair is sold out everywhere.
- Say that the list of shops is not complete. HYPEIBIZA links can be affiliate links.
