# ============================================================
# strategy.py — Indicadores técnicos y señales de trading
# ============================================================
# Aquí viven los indicadores y la lógica que decide cuándo
# comprar y cuándo vender.
#
# La estrategia actual es "Golden Cross / Death Cross":
#   - COMPRA  cuando SMA corta cruza por ENCIMA de SMA larga
#   - VENTA   cuando SMA corta cruza por DEBAJO de SMA larga
#
# Si quieres agregar otra estrategia, agregá una función
# nueva aquí y usala en el bot.
# ============================================================

import pandas as pd


def calcular_sma(serie: pd.Series, periodos: int) -> pd.Series:
    """
    Calcula la Simple Moving Average (Media Móvil Simple).
    Es el promedio de los últimos N precios de cierre.
    """
    return serie.rolling(window=periodos).mean()


def calcular_rsi(serie: pd.Series, periodos: int = 14) -> pd.Series:
    """
    Calcula el RSI (Relative Strength Index).
    - RSI > 70 => sobrecomprado (posible señal de venta)
    - RSI < 30 => sobrevendido  (posible señal de compra)
    """
    delta = serie.diff()
    ganancia = delta.clip(lower=0)
    perdida  = (-delta).clip(lower=0)

    media_ganancia = ganancia.rolling(window=periodos).mean()
    media_perdida  = perdida.rolling(window=periodos).mean()

    rs  = media_ganancia / media_perdida
    rsi = 100 - (100 / (1 + rs))
    return rsi


def calcular_indicadores(df: pd.DataFrame, sma_corta: int, sma_larga: int) -> pd.DataFrame:
    """
    Agrega los indicadores al DataFrame de precios.
    """
    df = df.copy()
    df["sma_corta"] = calcular_sma(df["close"], sma_corta)
    df["sma_larga"] = calcular_sma(df["close"], sma_larga)
    df["rsi"]       = calcular_rsi(df["close"])
    return df


def generar_señales(df: pd.DataFrame) -> pd.DataFrame:
    """
    Genera las señales de compra y venta basándose en el cruce
    de medias móviles.

    Lógica:
        - Cuando sma_corta cruza por ENCIMA de sma_larga  => señal = 1  (COMPRA)
        - Cuando sma_corta cruza por DEBAJO de sma_larga  => señal = -1 (VENTA)
        - Si no hay cruce                                  => señal = 0  (NADA)

    El cruce se detecta comparando la posición relativa
    en la vela actual vs la vela anterior.
    """
    df = df.copy()

    # 1 si sma_corta está por encima de sma_larga, 0 si no
    df["posicion"] = (df["sma_corta"] > df["sma_larga"]).astype(int)

    # El cruce ocurre cuando "posicion" cambia de valor respecto
    # a la vela anterior
    df["señal"] = df["posicion"].diff()

    # señal  1 => cruce hacia arriba  (COMPRA)
    # señal -1 => cruce hacia abajo   (VENTA)
    # señal  0 => sin cambio          (HACER NADA)

    return df
