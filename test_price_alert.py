import price_alert as p

r = p.reason
assert r(None, [100]) == ""
assert r(90, [], max_price=100) == "at or below 100"           # First check, already cheap.
assert r(90, [90], max_price=100) == ""                        # No second message for the same price.
assert r(85, [90], max_price=100) == "at or below 100"         # Cheaper again.
assert r(95, [120, 90, 110], max_price=100) == "at or below 100"
assert r(110, [120], max_price=100) == ""
assert r(110, [120, None]) == "size is available again"
assert r(110, [120, None], max_price=100) == ""                # Back, but too expensive.
assert r(80, [100, 99], drop_percent=15) == "20% below 100"
assert r(80, [100, 80], drop_percent=15) == ""
assert r(90, [100], drop_percent=15) == ""
assert r(100, [], drop_percent=15) == ""                       # One price is not a drop.
assert p.eu("42 1/2") == p.eu("42.5") == p.eu("42,5") == 42.5 and p.eu("42 2/3") == 42.67 and p.eu("43") == 43 and p.eu("-") is None
assert p.number("1,5") == 1.5 and p.number("") is None

offers = [{"shop": "A", "price": 90, "currency": "EUR", "size_status": "out"}, {"shop": "B", "price": 99.9, "currency": "EUR", "size_status": "low"},
          {"shop": "C", "price": 80, "currency": "GBP", "size_status": "in"}, {"shop": "D", "price": 120, "currency": "EUR", "size_status": "in"}]
p.shops = lambda tool, **a: [{"slug": "nike-dunk-low-dd1391-100"}] if tool == "search_sneakers" else {"name": a["slug"], "url": "u", "offers": offers}
assert p.shop_price("DD1391-100", "42")["price"] == 99.9 and p.shop_price("https://hypeibiza.com/p/x-y-z", "42")["where"] == "B"
try:
    p.shop_price("ZZ9999-999", "42"); raise SystemExit("wrong product accepted")
except RuntimeError:
    pass
p.os.environ["BARCODES_TOKEN"] = "x"
p.request = lambda *a, **k: {"error": False, "results": {"sites": [{"currency": "EUR", "sizes": [{"eu": "42 1/2", "price": 259}, {"eu": "43", "price": 1}, {"eu": "42.5", "price": 255}]}]}}
assert p.resale_price("stockx", "DZ5485-612", "42.5")["price"] == 255
sent = []
p.request = lambda url, body=None, headers=None: sent.append((url, body))
for name in ("DISCORD_WEBHOOK_URL", "TELEGRAM_TOKEN", "TELEGRAM_CHAT_ID"):
    p.os.environ.pop(name, None)
p.os.environ.update(GITHUB_TOKEN="x", GITHUB_REPOSITORY="me/alerts")
p.send(["Samba, EU 42: 90 EUR at A (at or below 100) https://hypeibiza.com/p/x"])
assert len(sent) == 1 and sent[0][1]["title"] == "Samba, EU 42: 90 EUR at A (at or below 100)" and "https://" in sent[0][1]["body"]
print("ok")
