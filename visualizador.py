# ============================================================
# visualizador.py — Gráficos del backtesting
# ============================================================
# Genera gráficos para ver visualmente cómo se comportó
# la estrategia: precios, señales de compra/venta,
# evolución del capital, etc.
# ============================================================

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import numpy as np


def graficar_backtest(df: pd.DataFrame, trades: list, metricas: dict):
    """
    Genera un panel de 3 gráficos:
        1. Precio + SMAs + señales de compra/venta + Stop Loss/Take Profit
        2. RSI
        3. Evolución del capital a lo largo del tiempo
    """
    fig, axes = plt.subplots(3, 1, figsize=(16, 12), sharex=False)
    fig.suptitle("📊 Resultados del Backtest — Trading Bot",
                 fontsize=16, fontweight="bold", y=0.98)
    fig.patch.set_facecolor("#1a1a2e")

    for ax in axes:
        ax.set_facecolor("#16213e")
        ax.tick_params(colors="white")
        ax.spines["bottom"].set_color("#0f3460")
        ax.spines["top"].set_color("#0f3460")
        ax.spines["left"].set_color("#0f3460")
        ax.spines["right"].set_color("#0f3460")
        ax.yaxis.grid(True, color="#0f3460", linestyle="--", alpha=0.5)
        ax.xaxis.grid(True, color="#0f3460", linestyle="--", alpha=0.5)

    # ============================================================
    # GRÁFICO 1: Precio + SMAs + Señales
    # ============================================================
    ax1 = axes[0]
    ax1.plot(df.index, df["close"],     color="#e94560", linewidth=1.2, label="Precio (Close)")
    ax1.plot(df.index, df["sma_corta"], color="#00d2ff", linewidth=1,   linestyle="--", label=f"SMA {config_sma_corta}")
    ax1.plot(df.index, df["sma_larga"], color="#f5a623", linewidth=1,   linestyle="--", label=f"SMA {config_sma_larga}")

    # Marcar cada operación en el gráfico
    for trade in trades:
        ts    = trade["timestamp"]
        precio = trade["precio"]

        if "COMPRA" in trade["tipo"]:
            ax1.scatter(ts, precio, color="#00ff88", s=120, zorder=5, marker="^", edgecolors="white", linewidths=1.5)
        elif "Stop Loss" in trade["tipo"]:
            ax1.scatter(ts, precio, color="#ff4444", s=120, zorder=5, marker="v", edgecolors="white", linewidths=1.5)
        elif "Take Profit" in trade["tipo"]:
            ax1.scatter(ts, precio, color="#00d2ff", s=120, zorder=5, marker="v", edgecolors="white", linewidths=1.5)
        else:  # Venta por señal o cierre forzado
            ax1.scatter(ts, precio, color="#f5a623", s=100, zorder=5, marker="v", edgecolors="white", linewidths=1.5)

    # Leyenda manual para las señales
    from matplotlib.lines import Line2D
    leyenda_custom = [
        Line2D([0], [0], marker="^", color="w", markerfacecolor="#00ff88", markersize=10, label="Compra", linestyle="None"),
        Line2D([0], [0], marker="v", color="w", markerfacecolor="#ff4444", markersize=10, label="Venta (Stop Loss)", linestyle="None"),
        Line2D([0], [0], marker="v", color="w", markerfacecolor="#00d2ff", markersize=10, label="Venta (Take Profit)", linestyle="None"),
        Line2D([0], [0], marker="v", color="w", markerfacecolor="#f5a623", markersize=10, label="Venta (Señal)", linestyle="None"),
    ]
    handles, labels = ax1.get_legend_handles_labels()
    ax1.legend(handles=handles + leyenda_custom,
               labels=labels + [l.get_label() for l in leyenda_custom],
               loc="upper left", facecolor="#1a1a2e", edgecolor="#0f3460", labelcolor="white", fontsize=8)
    ax1.set_ylabel("Precio (USDT)", color="white")
    ax1.set_title("Precio y Señales de Trading", color="white", fontsize=12)

    # ============================================================
    # GRÁFICO 2: RSI
    # ============================================================
    ax2 = axes[1]
    ax2.plot(df.index, df["rsi"], color="#a855f7", linewidth=1.2)
    ax2.axhline(y=70, color="#ff4444", linestyle="--", linewidth=0.8, alpha=0.7, label="Sobrecomprado (70)")
    ax2.axhline(y=30, color="#00ff88", linestyle="--", linewidth=0.8, alpha=0.7, label="Sobrevendido (30)")
    ax2.axhline(y=50, color="gray",    linestyle=":",  linewidth=0.6, alpha=0.5)
    ax2.fill_between(df.index, 70, 100, color="#ff4444", alpha=0.08)
    ax2.fill_between(df.index, 0, 30,   color="#00ff88", alpha=0.08)
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("RSI", color="white")
    ax2.set_title("RSI (Relative Strength Index)", color="white", fontsize=12)
    ax2.legend(loc="upper right", facecolor="#1a1a2e", edgecolor="#0f3460", labelcolor="white", fontsize=8)

    # ============================================================
    # GRÁFICO 3: Evolución del Capital
    # ============================================================
    ax3 = axes[2]

    # Reconstruir la línea de capital a lo largo del tiempo
    capital_serie = pd.Series(index=df.index, dtype=float)
    capital_actual = metricas["capital_inicial"]
    trade_idx = 0
    trade_timestamps = {t["timestamp"]: t for t in trades}

    for ts in df.index:
        if ts in trade_timestamps:
            t = trade_timestamps[ts]
            if "COMPRA" in t["tipo"]:
                capital_actual -= t["capital_movido"]
            elif "VENTA" in t["tipo"]:
                capital_actual += t["capital_movido"]
        capital_serie[ts] = capital_actual

    color_capital = "#00ff88" if metricas["capital_final"] >= metricas["capital_inicial"] else "#ff4444"
    ax3.plot(capital_serie.index, capital_serie.values, color=color_capital, linewidth=1.5)
    ax3.axhline(y=metricas["capital_inicial"], color="gray", linestyle="--", linewidth=0.8, alpha=0.6, label=f'Capital Inicial (${metricas["capital_inicial"]})')
    ax3.fill_between(capital_serie.index, metricas["capital_inicial"], capital_serie.values,
                     where=(capital_serie.values >= metricas["capital_inicial"]),
                     color="#00ff88", alpha=0.15)
    ax3.fill_between(capital_serie.index, metricas["capital_inicial"], capital_serie.values,
                     where=(capital_serie.values < metricas["capital_inicial"]),
                     color="#ff4444", alpha=0.15)
    ax3.set_ylabel("Capital (USDT)", color="white")
    ax3.set_title("Evolución del Capital", color="white", fontsize=12)
    ax3.legend(loc="upper left", facecolor="#1a1a2e", edgecolor="#0f3460", labelcolor="white", fontsize=8)
    ax3.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig("backtest_resultados.png", dpi=150, facecolor="#1a1a2e", bbox_inches="tight")
    print("📊 Gráfico guardado como 'backtest_resultados.png'")
    plt.show()


# Variable para la leyenda (se setea desde main)
config_sma_corta = 7
config_sma_larga = 20


def setear_config(sma_corta, sma_larga):
    global config_sma_corta, config_sma_larga
    config_sma_corta = sma_corta
    config_sma_larga = sma_larga
