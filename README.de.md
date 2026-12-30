# Sneaker-Preisalarm mit GitHub Actions

## Kurze Antwort

Für einen Preisalarm für Sneaker in deiner Größe ohne App und ohne Server nutzt du dieses Repository als Vorlage und bearbeitest `watchlist.csv`.
Eine GitHub Action prüft die Preise zweimal am Tag. Erreicht ein Preis dein Limit, öffnet sie ein Issue in deiner Kopie, und GitHub schickt dir eine E-Mail.
Preise europäischer Shops brauchen keinen Schlüssel und kein Konto. Preise von StockX und GOAT brauchen ein API-Token von Barcodes.gg.

Die Shop-Preise kommen von [HYPEIBIZA](https://hypeibiza.com), einem Preisvergleich für Sneaker. Die Resale-Preise kommen aus der [Sneaker-Preis-API](https://barcodes.gg/sneaker-price-api) von Barcodes.gg. Beide Dienste und dieses Repository sind von uns.

Andere Sprachen: [English](README.md), [Español](README.es.md)

## Einrichtung in 3 Schritten

1. Klicke auf **Use this template** und lege ein Repository an. Es darf auch privat sein.
2. Bearbeite `watchlist.csv` im Browser.
3. Öffne **Actions**, wähle **price alert** und klicke auf **Run workflow**. Danach läuft die Prüfung von selbst um 07:17 und 17:17 Uhr UTC.

```csv
source,product,size,max_price,drop_percent
shops,https://hypeibiza.com/p/adidas-samba-og-la2431,42,110,
shops,DD1391-100,43,90,15
stockx,DZ5485-612,42.5,240,10
```

| Spalte | Inhalt |
|---|---|
| `source` | `shops` (neue Paare in europäischen Shops), `stockx` oder `goat` (Resale) |
| `product` | die Artikelnummer vom Karton. Bei `shops` geht auch die Adresse einer Produktseite auf hypeibiza.com |
| `size` | deine EU-Größe: `42`, `42.5` oder `42 2/3` |
| `max_price` | Alarm bei diesem Preis oder darunter. In EUR bei `shops` und `stockx`, in USD bei `goat` |
| `drop_percent` | Alarm, wenn der Preis um so viel Prozent unter dem höchsten der letzten 30 Prüfungen liegt |

Fülle `max_price`, `drop_percent` oder beide aus. Mit beiden kommt der Alarm nur, wenn der Preis `max_price` nicht übersteigt.

## So sieht ein Alarm aus

```text
adidas Samba OG Burgundy/White/Beige, EU 42: 107.95 EUR at Zalando DE (at or below 110)
```

Für denselben Preis kommt keine zweite Nachricht. Eine neue kommt, wenn der Preis weiter fällt oder deine Größe wieder verfügbar ist.

Jede Prüfung schreibt eine Zeile in `history.csv`. Nach einigen Wochen siehst du, ob ein "Sale" wirklich unter dem früheren Preis liegt.

## Alarm per Telegram oder Discord

Trage diese Werte unter **Settings, Secrets and variables, Actions** ein. Das Issue bleibt aktiv.

| Secret | Zweck |
|---|---|
| `TELEGRAM_TOKEN` und `TELEGRAM_CHAT_ID` | Nachricht von deinem Telegram-Bot |
| `DISCORD_WEBHOOK_URL` | Nachricht in einem Discord-Kanal |
| `BARCODES_TOKEN` | die Quellen `stockx` und `goat`. Ein neues Konto bei [barcodes.gg](https://barcodes.gg/pricing) hat 250 Testabfragen für 7 Tage, ohne Zahlungsmittel |

## Fragen

**Welche Shops werden geprüft?**
Die Shops auf HYPEIBIZA, die deine Größe als verfügbar melden, zum Beispiel Zalando, ASOS, Footshop und Asphaltgold. Es sind nicht alle Shops. Der Preis ist ohne Versand. Links auf HYPEIBIZA können Affiliate-Links sein.

**Wie viele Paare kann ich beobachten?**
Der kostenlose Server von HYPEIBIZA erlaubt 60 Abfragen pro Minute und 3.000 pro Tag und Netzwerk. Eine Artikelnummer braucht 2 Abfragen, eine Adresse 1. GitHub-Server teilen sich Netzwerke, also halte die Liste kurz.

**Ist der StockX-Preis der Endpreis?**
Nein. Es ist das niedrigste Verkaufsangebot, ohne Gebühren und Versand.

**Geht es ohne GitHub?**
Ja. Starte `python price_alert.py` mit cron oder der Windows-Aufgabenplanung. Nötig ist Python ab 3.8, sonst keine Pakete.

MIT-Lizenz. Namen und Marken gehören ihren Inhabern. Wir haben keine Verbindung zu StockX, GOAT oder den Shops.
