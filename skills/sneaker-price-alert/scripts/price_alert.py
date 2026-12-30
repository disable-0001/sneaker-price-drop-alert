#!/usr/bin/env python3
"""Sneaker price drop alert per size: shops in Europe, StockX and GOAT.

    python price_alert.py            # check watchlist.csv, write history.csv, send the alerts
    python price_alert.py --dry-run  # only print

Python 3.8 or later. No packages. The source "shops" needs no key.
The sources "stockx" and "goat" need BARCODES_TOKEN (https://barcodes.gg).
"""
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

WATCHLIST, HISTORY = "watchlist.csv", "history.csv"
FIELDS = ["date", "source", "product", "size", "price", "currency", "where", "alert"]
AGENT = {"User-Agent": "sneaker-price-drop-alert/1", "Accept": "application/json, text/event-stream"}


def request(url, body=None, headers=None, tries=3):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data, {**AGENT, "Content-Type": "application/json", **(headers or {})})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                text = response.read().decode()
                return json.loads(text) if text.strip() else {}
        except urllib.error.HTTPError as error:
            wait = int(error.headers.get("Retry-After") or 10)
            if error.code not in (429, 503) or wait > 120 or attempt == tries - 1:
                raise RuntimeError(f"HTTP {error.code} from {urllib.parse.urlparse(url).netloc}")
            time.sleep(wait)


# --- Prices -----------------------------------------------------------------

def shops(tool, **arguments):
    """One call of the free HYPEIBIZA MCP server. It has no key and no session."""
    answer = request("https://hypeibiza.com/mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                                   "params": {"name": tool, "arguments": arguments}})["result"]
    text = answer["content"][0]["text"]
    if answer.get("isError"):
        raise RuntimeError(text)
    return json.loads(text)


def shop_price(product, size):
    """Lowest price in EUR of the shops that have the size. `product`: page address, slug or style code."""
    slug = product.rstrip("/").split("/")[-1].lower()
    if not product.startswith("http") and slug.count("-") < 2:  # A style code such as DD1391-100.
        found = shops("search_sneakers", query=product, limit=1)
        found = found if isinstance(found, list) else next(v for v in found.values() if isinstance(v, list))
        if not found or slug not in found[0]["slug"]:
            raise RuntimeError(f"no product with the style code {product}")
        slug = found[0]["slug"]
    page = shops("get_offers", slug=slug, size=size)
    offers = [o for o in page["offers"] if o.get("size_status") in ("in", "low") and o["currency"] == "EUR"]
    best = min(offers, key=lambda o: o["price"], default=None)
    return {"name": f"{page['name']} {page.get('colourway') or ''}".strip(), "url": page["url"],
            "price": best and best["price"], "currency": "EUR", "where": best["shop"] if best else ""}


def eu(size):
    """'42 1/2' and '42.5' are the same size. '42 2/3' stays 42.67."""
    whole = re.match(r"(\d+)(?:[.,](\d+)|\s+(\d)/(\d))?", str(size).strip())
    if not whole:
        return None
    n, decimal, top, bottom = whole.groups()
    return round(float(f"{n}.{decimal or 0}") + (int(top) / int(bottom) if top else 0), 2)


def resale_price(site, code, size):
    """Lowest ask of one EU size on StockX (EUR) or Alias, the seller app of GOAT (USD)."""
    token = os.environ.get("BARCODES_TOKEN")
    if not token:
        raise RuntimeError("set BARCODES_TOKEN for stockx and goat")
    api = {"stockx": "stockx", "goat": "alias"}[site]
    url = f"https://barcodes.gg/api/v2/prices/{urllib.parse.quote(code)}?sites={api}&currency=EUR"
    answer = request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    if answer.get("error"):
        raise RuntimeError(answer.get("message") or "no price")
    best = None
    for block in answer["results"]["sites"]:
        for row in block["sizes"]:
            ask = row.get("price") or row.get("ask")
            if ask and eu(row.get("eu")) == eu(size) and (best is None or ask < best[0]):
                best = (ask, block["currency"])
    return {"name": answer["results"].get("name") or code, "url": f"https://barcodes.gg/sneaker-price-api",
            "price": best and best[0], "currency": best[1] if best else "", "where": site}


# --- Rules ------------------------------------------------------------------

def number(text):
    text = str(text or "").replace(",", ".").strip()
    return float(text) if text else None


def reason(price, past, max_price=None, drop_percent=None):
    """Why this price is an alert, or "". `past` holds the earlier prices, oldest first; None = not available."""
    if price is None:
        return ""
    last = past[-1] if past else None
    fell = last is None or price < last
    if max_price is not None and price > max_price:
        return ""
    if past and last is None:
        return "size is available again"
    if max_price is not None and (fell or last > max_price):
        return f"at or below {max_price:g}"
    high = max((p for p in past[-30:] if p is not None), default=None)
    if drop_percent and high and fell and price <= high * (1 - drop_percent / 100):
        return f"{(1 - price / high) * 100:.0f}% below {high:g}"
    return ""


# --- Messages ---------------------------------------------------------------

def send(lines):
    """Discord, Telegram and a GitHub issue: each one only when its variables are set."""
    env, text = os.environ.get, "\n".join(lines)
    if env("DISCORD_WEBHOOK_URL"):
        request(env("DISCORD_WEBHOOK_URL"), {"content": text[:1900]})
    if env("TELEGRAM_TOKEN") and env("TELEGRAM_CHAT_ID"):
        request(f"https://api.telegram.org/bot{env('TELEGRAM_TOKEN')}/sendMessage",
                {"chat_id": env("TELEGRAM_CHAT_ID"), "text": text[:4000], "disable_web_page_preview": True})
    if env("GITHUB_TOKEN") and env("GITHUB_REPOSITORY"):
        title = lines[0].rsplit(" http", 1)[0][:200] if len(lines) == 1 else f"{len(lines)} sneaker price alerts"
        request(f"https://api.github.com/repos/{env('GITHUB_REPOSITORY')}/issues",
                {"title": title, "body": "\n".join([f"- {line}" for line in lines] + ["", f"@{env('GITHUB_REPOSITORY').split('/')[0]}"])},
                {"Authorization": f"Bearer {env('GITHUB_TOKEN')}", "Accept": "application/vnd.github+json"})


def main():
    sys.stdout.reconfigure(errors="replace")
    dry = "--dry-run" in sys.argv
    with open(WATCHLIST, newline="", encoding="utf-8-sig") as file:
        items = list(csv.DictReader(file))
    history = []
    if os.path.exists(HISTORY):
        with open(HISTORY, newline="", encoding="utf-8") as file:
            history = list(csv.DictReader(file))
    today, new, alerts, errors = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M}", [], [], 0
    for item in items:
        source, product, size = (item[k].strip() for k in ("source", "product", "size"))
        past = [number(r["price"]) for r in history if (r["source"], r["product"], r["size"]) == (source, product, size)]
        try:
            now = shop_price(product, size) if source == "shops" else resale_price(source, product, size)
        except (RuntimeError, OSError, KeyError) as error:
            errors += 1
            print(f"{product} EU {size}: {error}")
            continue
        why = reason(now["price"], past, number(item.get("max_price")), number(item.get("drop_percent")))
        new.append({"date": today, "source": source, "product": product, "size": size, "price": now["price"] or "",
                    "currency": now["currency"], "where": now["where"], "alert": why})
        line = f"{now['name']}, EU {size}: " + (f"{now['price']:g} {now['currency']} at {now['where']}" if now["price"] else "not available")
        print(line, f"[{why}]" if why else "")
        if why:
            alerts.append(f"{line} ({why}) {now['url']}")
    if not dry:
        with open(HISTORY, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, FIELDS)
            writer.writeheader()
            writer.writerows(history + new)
        if alerts:
            send(alerts)
    print(f"{len(new)} checked, {len(alerts)} alerts, {errors} errors")
    if items and errors == len(items):
        sys.exit(1)


if __name__ == "__main__":
    main()
