# ============================================================
# backtester.py — Motor de Backtesting
# ============================================================
# Este módulo simula las operaciones usando datos históricos.
# Te dice exactamente qué hubieras ganado o perdido si hubieras
# usado esta estrategia en el pasado.
#
# Incluye:
#   - Stop Loss y Take Profit automáticos
#   - Registro de cada operación (trade log)
#   - Métricas de performance
# ============================================================

import pandas as pd
from strategy import calcular_indicadores, generar_señales
import config


def ejecutar_backtest(df: pd.DataFrame) -> dict:
    """
    Ejecuta el backtesting completo sobre un DataFrame de precios.

    Retorna un diccionario con:
        - trades      : lista de todas las operaciones realizadas
        - capital_final: capital al final del periodo
        - metricas    : diccionario con estadísticas de performance
        - df_señales  : DataFrame con los indicadores y señales (para graficar)
    """

    # --- Parámetros desde config ---
    capital          = config.CAPITAL_INICIAL
    sma_corta        = config.SMA_CORTA
    sma_larga        = config.SMA_LARGA
    porcapital       = config.PORCENTAJE_CAPITAL_POR_OPERACION
    stop_loss_pct    = config.STOP_LOSS_PORCIENTO
    take_profit_pct  = config.TAKE_PROFIT_PORCIENTO

    # --- Calcular indicadores y señales ---
    df = calcular_indicadores(df, sma_corta, sma_larga)
    df = generar_señales(df)

    # --- Variables de estado ---
    posicion_abierta   = False      # ¿Tenemos compra abierta?
    precio_entrada     = 0.0        # Precio en que compramos
    cantidad_comprada  = 0.0        # Cantidad del activo que tenemos
    capital_invertido  = 0.0        # Cuánto capital usamos en esa operación

    trades = []  # Log de todas las operaciones

    # --- Iterar vela por vela (así simula el tiempo real) ---
    for timestamp, fila in df.iterrows():
        precio_actual = fila["close"]
        señal         = fila["señal"]

        # ========================================================
        # SI TENEMOS POSICIÓN ABIERTA: verificar Stop Loss y Take Profit
        # ========================================================
        if posicion_abierta:
            cambio_porciento = (precio_actual - precio_entrada) / precio_entrada

            # --- STOP LOSS activado ---
            if cambio_porciento <= -stop_loss_pct:
                capital_recuperado = cantidad_comprada * precio_actual
                perdida = capital_recuperado - capital_invertido

                trades.append({
                    "tipo":            "VENTA (Stop Loss)",
                    "timestamp":       timestamp,
                    "precio":          precio_actual,
                    "cantidad":        cantidad_comprada,
                    "capital_movido":  capital_recuperado,
                    "resultado":       perdida,
                    "capital_total":   capital + capital_recuperado
                })

                capital           += capital_recuperado
                posicion_abierta   = False
                cantidad_comprada  = 0
                continue

            # --- TAKE PROFIT activado ---
            if cambio_porciento >= take_profit_pct:
                capital_recuperado = cantidad_comprada * precio_actual
                ganancia = capital_recuperado - capital_invertido

                trades.append({
                    "tipo":            "VENTA (Take Profit)",
                    "timestamp":       timestamp,
                    "precio":          precio_actual,
                    "cantidad":        cantidad_comprada,
                    "capital_movido":  capital_recuperado,
                    "resultado":       ganancia,
                    "capital_total":   capital + capital_recuperado
                })

                capital           += capital_recuperado
                posicion_abierta   = False
                cantidad_comprada  = 0
                continue

        # ========================================================
        # SEÑAL DE COMPRA (cruce hacia arriba)
        # ========================================================
        if señal == 1 and not posicion_abierta:
            capital_invertido  = capital * porcapital
            cantidad_comprada  = capital_invertido / precio_actual
            precio_entrada     = precio_actual
            capital           -= capital_invertido
            posicion_abierta   = True

            trades.append({
                "tipo":            "COMPRA",
                "timestamp":       timestamp,
                "precio":          precio_actual,
                "cantidad":        cantidad_comprada,
                "capital_movido":  capital_invertido,
                "resultado":       0,
                "capital_total":   capital
            })

        # ========================================================
        # SEÑAL DE VENTA (cruce hacia abajo) — sin Stop Loss ni Take Profit
        # ========================================================
        elif señal == -1 and posicion_abierta:
            capital_recuperado = cantidad_comprada * precio_actual
            resultado = capital_recuperado - capital_invertido

            trades.append({
                "tipo":            "VENTA (Señal)",
                "timestamp":       timestamp,
                "precio":          precio_actual,
                "cantidad":        cantidad_comprada,
                "capital_movido":  capital_recuperado,
                "resultado":       resultado,
                "capital_total":   capital + capital_recuperado
            })

            capital           += capital_recuperado
            posicion_abierta   = False
            cantidad_comprada  = 0

    # ============================================================
    # Si al final del periodo aún tenemos posición abierta,
    # la "cerramos" al precio de la última vela
    # ============================================================
    if posicion_abierta:
        precio_final           = df["close"].iloc[-1]
        capital_recuperado     = cantidad_comprada * precio_final
        resultado              = capital_recuperado - capital_invertido

        trades.append({
            "tipo":            "VENTA (Cierre forzado fin de backtest)",
            "timestamp":       df.index[-1],
            "precio":          precio_final,
            "cantidad":        cantidad_comprada,
            "capital_movido":  capital_recuperado,
            "resultado":       resultado,
            "capital_total":   capital + capital_recuperado
        })

        capital += capital_recuperado

    # ============================================================
    # Calcular métricas de performance
    # ============================================================
    metricas = calcular_metricas(trades, config.CAPITAL_INICIAL, capital)

    return {
        "trades":        trades,
        "capital_final": capital,
        "metricas":      metricas,
        "df_señales":    df
    }


def calcular_metricas(trades: list, capital_inicial: float, capital_final: float) -> dict:
    """
    Calcula las métricas principales del backtest.
    """
    # Filtrar solo las operaciones de venta (las que tienen resultado real)
    ventas = [t for t in trades if "VENTA" in t["tipo"]]

    total_ops        = len(ventas)
    ops_ganadores    = [t for t in ventas if t["resultado"] > 0]
    ops_perdedoras   = [t for t in ventas if t["resultado"] <= 0]

    ganancia_total   = sum(t["resultado"] for t in ventas)
    retorno_pct      = ((capital_final - capital_inicial) / capital_inicial) * 100

    # Win Rate
    win_rate = (len(ops_ganadores) / total_ops * 100) if total_ops > 0 else 0

    # Ganancia promedio vs Pérdida promedio
    ganancia_promedio = (sum(t["resultado"] for t in ops_ganadores) / len(ops_ganadores)) if ops_ganadores else 0
    perdida_promedio  = (sum(t["resultado"] for t in ops_perdedoras) / len(ops_perdedoras)) if ops_perdedoras else 0

    # Mejor y peor operación
    mejor_op = max(ventas, key=lambda t: t["resultado"]) if ventas else None
    peor_op  = min(ventas, key=lambda t: t["resultado"]) if ventas else None

    # Máximo Drawdown (mayor caída desde un máximo de capital)
    max_drawdown = calcular_max_drawdown(trades, capital_inicial)

    return {
        "capital_inicial":   capital_inicial,
        "capital_final":     capital_final,
        "ganancia_total":    ganancia_total,
        "retorno_porciento": retorno_pct,
        "total_operaciones": total_ops,
        "operaciones_ganadores":  len(ops_ganadores),
        "operaciones_perdedoras": len(ops_perdedoras),
        "win_rate":              win_rate,
        "ganancia_promedio":     ganancia_promedio,
        "perdida_promedio":      perdida_promedio,
        "mejor_operacion":       mejor_op,
        "peor_operacion":        peor_op,
        "max_drawdown":          max_drawdown
    }


def calcular_max_drawdown(trades: list, capital_inicial: float) -> float:
    """
    Calcula el Maximum Drawdown: la mayor caída porcentual
    desde un máximo histórico de capital.
    Es una métrica clave de riesgo.
    """
    if not trades:
        return 0.0

    capital_máximo = capital_inicial
    drawdown_máximo = 0.0
    capital_actual  = capital_inicial

    for trade in trades:
        if "COMPRA" in trade["tipo"]:
            capital_actual -= trade["capital_movido"]
        elif "VENTA" in trade["tipo"]:
            capital_actual += trade["capital_movido"]

        if capital_actual > capital_máximo:
            capital_máximo = capital_actual

        drawdown_actual = (capital_máximo - capital_actual) / capital_máximo
        if drawdown_actual > drawdown_máximo:
            drawdown_máximo = drawdown_actual

    return drawdown_máximo * 100  # Como porcentaje
