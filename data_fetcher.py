# ============================================================
# data_fetcher.py — Descarga datos históricos de Binance
# ============================================================
# Este módulo se encarga SOLO de traer datos del mercado.
# Usa la API pública de Binance (no necesita autenticación
# para datos históricos).
# ============================================================

import requests
import pandas as pd
from datetime import datetime

BINANCE_BASE_URL = "https://api.binance.com/api/v3"


def obtener_klines(par: str, intervalo: str, fecha_inicio: str, fecha_fin: str) -> pd.DataFrame:
    """
    Descarga velas (klines/candlesticks) de Binance.

    Parámetros:
        par        : ej. "BTCUSDT"
        intervalo  : ej. "1h", "4h", "1d"
        fecha_inicio: ej. "2024-06-01"
        fecha_fin  : ej. "2024-12-31"

    Retorna:
        DataFrame con columnas: timestamp, open, high, low, close, volume
    """
    # Convertir fechas a milisegundos (formato que usa Binance)
    inicio_ms = int(pd.Timestamp(fecha_inicio).timestamp() * 1000)
    fin_ms    = int(pd.Timestamp(fecha_fin).timestamp() * 1000)

    todas_las_velas = []
    start_time = inicio_ms

    print(f"📥 Descargando datos de {par} desde {fecha_inicio} hasta {fecha_fin}...")

    # Binance retorna máximo 1000 velas por request, así que
    # lo hacemos en bucle hasta cubrir todo el rango
    while start_time < fin_ms:
        params = {
            "symbol":    par,
            "interval":  intervalo,
            "startTime": start_time,
            "endTime":   fin_ms,
            "limit":     1000
        }

        respuesta = requests.get(f"{BINANCE_BASE_URL}/klines", params=params)

        if respuesta.status_code != 200:
            print(f"❌ Error al fetchar datos: {respuesta.status_code} - {respuesta.text}")
            break

        velas = respuesta.json()

        if not velas:
            break  # Ya no hay más datos

        todas_las_velas.extend(velas)

        # Avanzar el start_time al final de la última vela descargada + 1ms
        start_time = velas[-1][6] + 1  # índice 6 = close_time

        print(f"   ✓ Descargadas {len(todas_las_velas)} velas hasta ahora...")

    # Construir el DataFrame
    df = pd.DataFrame(todas_las_velas, columns=[
        "timestamp", "open", "high", "low", "close",
        "volume", "close_time", "quote_asset_volume",
        "number_of_trades", "taker_buy_base_asset_volume",
        "taker_buy_quote_asset_volume", "ignore"
    ])

    # Convertir tipos de datos
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df["open"]      = df["open"].astype(float)
    df["high"]      = df["high"].astype(float)
    df["low"]       = df["low"].astype(float)
    df["close"]     = df["close"].astype(float)
    df["volume"]    = df["volume"].astype(float)

    # Quedarnos solo con las columnas útiles
    df = df[["timestamp", "open", "high", "low", "close", "volume"]]
    df.set_index("timestamp", inplace=True)

    print(f"✅ Datos descargados: {len(df)} velas totales.\n")
    return df


def obtener_precio_actual(par: str) -> float:
    """
    Obtiene el precio actual de un par en Binance (sin autenticación).
    """
    respuesta = requests.get(f"{BINANCE_BASE_URL}/ticker/price", params={"symbol": par})
    if respuesta.status_code == 200:
        return float(respuesta.json()["price"])
    else:
        raise Exception(f"Error al obtener precio: {respuesta.text}")
