# Sneaker price drop alert with GitHub Actions

## Short answer

To get a price drop alert for a sneaker in your size without an app or a server, use this repository as a template and edit `watchlist.csv`.
A GitHub Action reads the prices twice a day. When a price reaches your limit, it opens an issue in your copy, and GitHub sends you a mail.
Prices of shops in Europe need no key and no account. StockX and GOAT prices need a Barcodes.gg API token.

The shop prices come from [HYPEIBIZA](https://hypeibiza.com), a price comparison for sneakers. The resale prices come from the [sneaker price API](https://barcodes.gg/sneaker-price-api) of Barcodes.gg. Both services and this repository are ours.

Other languages: [Español](README.es.md), [Deutsch](README.de.md)

## Set it up in 3 steps

1. Press **Use this template** and make a new repository. A private one works too.
2. Edit `watchlist.csv` in the browser.
3. Open **Actions**, choose **price alert** and press **Run workflow**. After that, it runs by itself at 07:17 and 17:17 UTC.

```csv
source,product,size,max_price,drop_percent
shops,https://hypeibiza.com/p/adidas-samba-og-la2431,42,110,
shops,DD1391-100,43,90,15
stockx,DZ5485-612,42.5,240,10
```

| Column | What to write |
|---|---|
| `source` | `shops` (new pairs in European shops), `stockx` or `goat` (resale) |
| `product` | the style code from the box label. For `shops`, the address of a product page on hypeibiza.com works too |
| `size` | your EU size: `42`, `42.5` or `42 2/3` |
| `max_price` | send an alert at this price or below. EUR for `shops` and `stockx`, USD for `goat` |
| `drop_percent` | send an alert when the price is this much below the highest of the last 30 checks |

Fill `max_price`, `drop_percent` or both. With both, an alert must be at or below `max_price`.

## What an alert looks like

```text
adidas Samba OG Burgundy/White/Beige, EU 42: 107.95 EUR at Zalando DE (at or below 110)
```

You get no second message for the same price. A new one comes when the price falls again, or when a size that was not available is back.

Each check adds a line to `history.csv`. After some weeks you see if a "sale" price is really lower than before.

## Send the alert to Discord or Telegram

Add these under **Settings, Secrets and variables, Actions**. The issue stays on.

| Secret | For |
|---|---|
| `DISCORD_WEBHOOK_URL` | a message in a Discord channel |
| `TELEGRAM_TOKEN` and `TELEGRAM_CHAT_ID` | a message from your Telegram bot |
| `BARCODES_TOKEN` | the sources `stockx` and `goat`. A new [barcodes.gg](https://barcodes.gg/pricing) account has 250 test calls for 7 days, without a payment method |

## Run it on your computer

It needs Python 3.8 or later and no packages.

```sh
python price_alert.py --dry-run   # only print
python price_alert.py             # also write history.csv and send the alerts
python test_price_alert.py        # check the rules
```

## Questions

**Which shops does it check?**
The shops on HYPEIBIZA that say they have your size, for example Zalando, ASOS, Footshop and Asphaltgold. It does not check every shop. The price is without shipping. The links on HYPEIBIZA can be affiliate links.

**How many pairs can I watch?**
The free server of HYPEIBIZA takes 60 calls a minute and 3,000 a day from one network. A style code uses 2 calls, a page address 1. GitHub runners share networks, so keep the list short. For `stockx` and `goat`, one pair is one API call for each check.

**Is a StockX price the final price?**
No. It is the lowest ask, before fees and shipping. The [marketplace fees table](https://github.com/disable-0001/sneaker-marketplace-fees) has the seller side.

**Why not twice an hour?**
Two checks a day are enough for a normal sale, and they keep the load on a free server low. For a limited release, a price alert is the wrong tool: use the [release calendar](https://hypeibiza.com/releases).

**Does it work without GitHub?**
Yes. Run `price_alert.py` with cron or with the Windows Task Scheduler. Set the Discord or Telegram variables in the environment.

## Related

- [hypeibiza-mcp](https://github.com/disable-0001/hypeibiza-mcp): the same shop prices for AI assistants
- [sneaker-price-api](https://github.com/disable-0001/sneaker-price-api): StockX and GOAT prices per size in Python, JavaScript and PHP
- [ebay-price-history-api](https://github.com/disable-0001/ebay-price-history-api): sold prices of the last 3 years on eBay

MIT licence. Sneaker names and marks belong to their owners. We have no link with StockX, GOAT or the shops.
