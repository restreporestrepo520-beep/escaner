import os, json, time, urllib.request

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
        datos = json.load(r)
    cierres = [float(v[4]) for v in datos]
    maximos = [float(v[2]) for v in datos]
    minimos = [float(v[3]) for v in datos]
    return cierres, maximos, minimos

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

def escanear(ultima_senal):
    p, maximos, minimos = velas("BTCUSDT")
    precio = p[-1]
    precio_ant = p[-2]

    e9 = ema_serie(p, 9)[-1]
    e50 = ema_serie(p, 50)[-1]
    r = rsi(p)

    resistencia = max(maximos[-32:-2])
    soporte = min(minimos[-32:-2])
    tol = 0.0007

    senal = None
    zona = None

    if precio_ant >= resistencia * (1 - tol) and precio < resistencia * (1 - tol) and precio < precio_ant and r > 50:
        senal = "🔴 VENTA RECHAZO RESISTENCIA 20 MIN"
        zona = resistencia
    elif precio_ant <= soporte * (1 + tol) and precio > soporte * (1 + tol) and precio > precio_ant and r < 50:
        senal = "🟢 COMPRA RECHAZO SOPORTE 20 MIN"
        zona = soporte

    print("Precio:", precio, "Soporte:", soporte, "Resistencia:", resistencia, "RSI:", round(r, 1), flush=True)

    if senal and senal != ultima_senal:
        enviar(senal + "\nCRYPTO IDX (proxy BTC)" +
               "\nPrecio: " + str(precio) +
               "\nZona: " + str(round(zona, 2)) +
               "\nEMA9: " + str(round(e9, 2)) +
               "\nEMA50: " + str(round(e50, 2)) +
               "\nRSI: " + str(round(r, 1)) +
               "\nEntrada: de una, 20 minutos")
        return senal

    return ultima_senal if senal else None

# Escanea cada 30 segundos durante casi 5 minutos
inicio = time.time()
ultima = None
while time.time() - inicio < 290:
    try:
        ultima = escanear(ultima)
    except Exception as e:
        print("Error:", e, flush=True)
    time.sleep(30)

print("Escaneo terminado")
