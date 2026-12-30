# Alerta de bajada de precio de zapatillas con GitHub Actions

## Respuesta corta

Para recibir un aviso cuando baja el precio de unas zapatillas en tu talla, sin instalar una app, usa este repositorio como plantilla y edita `watchlist.csv`.
Una GitHub Action consulta los precios dos veces al día. Cuando un precio llega a tu límite, abre un issue en tu copia y GitHub te manda un correo.
Los precios de tiendas europeas no necesitan clave ni cuenta. Los de StockX y GOAT necesitan un token de la API de Barcodes.gg.

Los precios de tiendas vienen de [HYPEIBIZA](https://hypeibiza.com), un comparador de precios de zapatillas. Los de reventa vienen de la [API de precios de sneakers](https://barcodes.gg/sneaker-price-api) de Barcodes.gg. Los dos servicios y este repositorio son nuestros.

Otros idiomas: [English](README.md), [Deutsch](README.de.md)

## Configuración en 3 pasos

1. Pulsa **Use this template** y crea un repositorio. También puede ser privado.
2. Edita `watchlist.csv` en el navegador.
3. Abre **Actions**, elige **price alert** y pulsa **Run workflow**. Después se ejecuta solo a las 07:17 y a las 17:17 UTC.

```csv
source,product,size,max_price,drop_percent
shops,https://hypeibiza.com/p/adidas-samba-og-la2431,42,110,
shops,DD1391-100,43,90,15
stockx,DZ5485-612,42.5,240,10
```

| Columna | Qué escribir |
|---|---|
| `source` | `shops` (pares nuevos en tiendas europeas), `stockx` o `goat` (reventa) |
| `product` | la referencia de la etiqueta de la caja. Con `shops` también vale la dirección de un producto en hypeibiza.com |
| `size` | tu talla EU: `42`, `42.5` o `42 2/3` |
| `max_price` | avisa con este precio o menos. En EUR para `shops` y `stockx`, en USD para `goat` |
| `drop_percent` | avisa cuando el precio está este porcentaje por debajo del más alto de las últimas 30 consultas |

Rellena `max_price`, `drop_percent` o los dos. Con los dos, el aviso solo llega si el precio no supera `max_price`.

## Cómo es un aviso

```text
adidas Samba OG Burgundy/White/Beige, EU 42: 107.95 EUR at Zalando DE (at or below 110)
```

No recibes dos avisos por el mismo precio. Llega uno nuevo si el precio vuelve a bajar o si tu talla estaba agotada y vuelve.

Cada consulta añade una línea a `history.csv`. Tras unas semanas puedes ver si una "rebaja" está de verdad por debajo del precio de antes.

## Avisos en Telegram o Discord

Añade estos valores en **Settings, Secrets and variables, Actions**. El issue sigue activo.

| Secreto | Para |
|---|---|
| `TELEGRAM_TOKEN` y `TELEGRAM_CHAT_ID` | un mensaje de tu bot de Telegram |
| `DISCORD_WEBHOOK_URL` | un mensaje en un canal de Discord |
| `BARCODES_TOKEN` | las fuentes `stockx` y `goat`. Una cuenta nueva de [barcodes.gg](https://barcodes.gg/pricing) tiene 250 consultas de prueba durante 7 días, sin método de pago |

## Preguntas

**¿Qué tiendas consulta?**
Las tiendas de HYPEIBIZA que indican que tienen tu talla, por ejemplo Zalando, ASOS, Footshop y Asphaltgold. No son todas las tiendas. El precio no incluye el envío. Los enlaces de HYPEIBIZA pueden ser de afiliado.

**¿Cuántos pares puedo vigilar?**
El servidor gratuito de HYPEIBIZA admite 60 consultas por minuto y 3.000 al día por red. Una referencia gasta 2 consultas y una dirección 1. Los servidores de GitHub comparten red, así que usa una lista corta.

**¿El precio de StockX es el precio final?**
No. Es la oferta de venta más baja, sin comisiones ni envío.

**¿Funciona sin GitHub?**
Sí. Ejecuta `python price_alert.py` con cron o con el Programador de tareas de Windows. Necesita Python 3.8 o posterior y ningún paquete.

Licencia MIT. Los nombres y las marcas son de sus dueños. No tenemos relación con StockX, GOAT ni con las tiendas.
