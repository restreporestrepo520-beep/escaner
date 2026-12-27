import os, json, urllib.request

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]

def enviar(texto):
    url = "https://api.telegram.org/bot" + TOKEN + "/sendMessage"
    datos = json.dumps({"chat_id": CHAT, "text": texto}).encode()
    req = urllib.request.Request(url, datos, {"Content-Type": "application/json"})
    urllib.request.urlopen(req)

def velas(simbolo):
    url = "https://data-api.binance.vision/api/v3/klines?symbol=" + simbolo + "&interval=15m&limit=100"
    with urllib.request.urlopen(url) as r:
        return [float(v[4]) for v in json.load(r)]

def ema(precios, n):
    k = 2 / (n + 1)
    e = precios[0]
    for p in precios[1:]:
        e = p * k + e * (1 - k)
    return e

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

for simbolo, nombre in [("BTCUSDT", "BTC"), ("PAXGUSDT", "ORO")]:
    p = velas(simbolo)
    precio = p[-1]
    e9 = ema(p, 9)
    e21 = ema(p, 21)
    r = rsi(p)
    if e9 > e21 and r < 70:
        senal = "COMPRA"
    elif e9 < e21 and r > 30:
        senal = "VENTA"
    else:
        continue
    enviar(senal + " " + nombre + "\nPrecio: " + str(precio) + "\nEMA9: " + str(round(e9, 2)) + "\nEMA21: " + str(round(e21, 2)) + "\nRSI: " + str(round(r, 1)))

print("Escaneo terminado")
