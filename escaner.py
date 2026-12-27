import os, json, urllib.request

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]

def enviar(texto):
    url = "https://api.telegram.org/bot" + TOKEN + "/sendMessage"
    datos = json.dumps({"chat_id": CHAT, "text": texto}).encode()
    req = urllib.request.Request(url, datos, {"Content-Type": "application/json"})
    urllib.request.urlopen(req)

def velas(simbolo):
    url = "https://data-api.binance.vision/api/v3/klines?symbol=" + simbolo + "&interval=5m&limit=100"
    with urllib.request.urlopen(url) as r:
        return [float(v[4]) for v in json.load(r)]

def ema_serie(precios, n):
    k = 2 / (n + 1)
    e = precios[0]
    serie = [e]
    for p in precios[1:]:
        e = p * k + e * (1 - k)
        serie.append(e)
    return serie

def rsi(precios, n=14):
    sub = 0
    baj = 0
    for i in range(-n, 0):
        d = precios[i] - precios[i - 1]
        if d > 0:
            sub = sub + d
        else:
            baj = baj - d
    if baj == 0:
        return 100
    return 100 - 100 / (1 + (sub / n) / (baj / n))

p = velas("BTCUSDT")
precio = p[-1]
precio_ant = p[-2]

e9_serie = ema_serie(p, 9)
e50_serie = ema_serie(p, 50)
e9 = e9_serie[-1]
e9_ant = e9_serie[-2]
e50 = e50_serie[-1]
r = rsi(p)

senal = None

# COMPRA en retroceso: tendencia alcista, toco la EMA9 y volvio arriba
if e9 > e50 and precio_ant <= e9_ant * 1.0005 and precio > e9 and 45 < r < 65:
    senal = "🟢 COMPRA RETROCESO 20 MIN"

# VENTA en retroceso: tendencia bajista, toco la EMA9 y volvio abajo
elif e9 < e50 and precio_ant >= e9_ant * 0.9995 and precio < e9 and 35 < r < 55:
    senal = "🔴 VENTA RETROCESO 20 MIN"

if senal:
    enviar(senal + "\nCRYPTO IDX (proxy BTC)" +
           "\nPrecio: " + str(precio) +
           "\nEMA9: " + str(round(e9, 2)) +
           "\nEMA50: " + str(round(e50, 2)) +
           "\nRSI: " + str(round(r, 1)) +
           "\nEntrada: de una, 20 minutos")
else:
    print("Sin retroceso, no se envia nada")

print("Escaneo terminado")
