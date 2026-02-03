# ============================================================
# main.py — Punto de entrada principal del Trading Bot
# ============================================================
# Este es el ÚNICO archivo que necesitas ejecutar.
# Te presenta un menú donde elegís qué hacer:
#   1. Backtest (prueba con datos históricos)
#   2. Simulación en tiempo real
#   3. Trading Live (dinero real)
# ============================================================

import config
from data_fetcher import obtener_klines
from backtester import ejecutar_backtest
import visualizador


def imprimir_banner():
    print("""
╔══════════════════════════════════════════════════╗
║                                                  ║
║          🤖  TRADING BOT  🤖                     ║
║         Estrategia: Golden/Death Cross            ║
║                                                  ║
║  Desarrollado para aprender y practicar          ║
║  trading algorítmico. No es consejo financiero.  ║
║                                                  ║
╚══════════════════════════════════════════════════╝
    """)


def imprimir_configuracion():
    print("📋 Configuración actual:")
    print(f"   Par de trading:        {config.TRADING_PAIR}")
    print(f"   Capital inicial:       ${config.CAPITAL_INICIAL}")
    print(f"   SMA corta / larga:     {config.SMA_CORTA} / {config.SMA_LARGA}")
    print(f"   Capital por operación: {config.PORCENTAJE_CAPITAL_POR_OPERACION*100}%")
    print(f"   Stop Loss:             {config.STOP_LOSS_PORCIENTO*100}%")
    print(f"   Take Profit:           {config.TAKE_PROFIT_PORCIENTO*100}%")
    print(f"   Intervalo de vela:     {config.INTERVALO_VELA}")
    print()


def imprimir_metricas(metricas: dict):
    """Imprime las métricas del backtest de forma bonita."""
    retorno = metricas["retorno_porciento"]
    emoji_retorno = "🟢" if retorno >= 0 else "🔴"

    print("\n" + "=" * 55)
    print("  📊  RESULTADOS DEL BACKTEST")
    print("=" * 55)

    print(f"\n  💰 Capital")
    print(f"     Inicial:     ${metricas['capital_inicial']:.2f}")
    print(f"     Final:       ${metricas['capital_final']:.2f}")
    print(f"     Ganancia:    ${metricas['ganancia_total']:+.2f}")
    print(f"     Retorno:     {emoji_retorno} {retorno:+.2f}%")

    print(f"\n  📈 Operaciones")
    print(f"     Total:       {metricas['total_operaciones']}")
    print(f"     Ganadores:   {metricas['operaciones_ganadores']} ✅")
    print(f"     Perdedoras:  {metricas['operaciones_perdedoras']} ❌")
    print(f"     Win Rate:    {metricas['win_rate']:.1f}%")

    print(f"\n  📉 Promedios")
    print(f"     Ganancia promedio:  ${metricas['ganancia_promedio']:+.2f}")
    print(f"     Pérdida promedio:   ${metricas['perdida_promedio']:+.2f}")

    if metricas["mejor_operacion"]:
        print(f"\n  🏆 Mejor operación:  ${metricas['mejor_operacion']['resultado']:+.2f} "
              f"({metricas['mejor_operacion']['tipo']} en {metricas['mejor_operacion']['timestamp'].strftime('%Y-%m-%d %H:%M')})")
    if metricas["peor_operacion"]:
        print(f"  📉 Peor operación:   ${metricas['peor_operacion']['resultado']:+.2f} "
              f"({metricas['peor_operacion']['tipo']} en {metricas['peor_operacion']['timestamp'].strftime('%Y-%m-%d %H:%M')})")

    print(f"\n  ⚠️  Max Drawdown:    {metricas['max_drawdown']:.2f}%")
    print("=" * 55 + "\n")


def imprimir_trade_log(trades: list):
    """Imprime el log de cada operación."""
    print("\n📜 LOG DE OPERACIONES:")
    print("-" * 90)
    print(f"  {'Tipo':<35} {'Fecha':<20} {'Precio':>10} {'Cantidad':>12} {'Resultado':>12}")
    print("-" * 90)

    for t in trades:
        tipo      = t["tipo"]
        fecha     = t["timestamp"].strftime("%Y-%m-%d %H:%M")
        precio    = f"${t['precio']:.2f}"
        cantidad  = f"{t['cantidad']:.6f}"
        resultado = f"${t['resultado']:+.2f}" if t["resultado"] != 0 else "—"

        # Color según tipo
        if "COMPRA" in tipo:
            emoji = "💚"
        elif "Stop Loss" in tipo:
            emoji = "🔴"
        elif "Take Profit" in tipo:
            emoji = "🔵"
        else:
            emoji = "🟡"

        print(f"  {emoji} {tipo:<33} {fecha:<20} {precio:>10} {cantidad:>12} {resultado:>12}")

    print("-" * 90 + "\n")


def ejecutar_backtest_completo():
    """Flujo completo del backtesting."""
    print("\n🔄 Iniciando Backtesting...\n")
    imprimir_configuracion()

    # 1. Descargar datos históricos
    df = obtener_klines(
        par=config.TRADING_PAIR,
        intervalo=config.INTERVALO_VELA,
        fecha_inicio=config.BACKTEST_FECHA_INICIO,
        fecha_fin=config.BACKTEST_FECHA_FIN
    )

    # 2. Ejecutar el backtest
    resultados = ejecutar_backtest(df)

    # 3. Imprimir resultados
    imprimir_trade_log(resultados["trades"])
    imprimir_metricas(resultados["metricas"])

    # 4. Graficar
    visualizador.setear_config(config.SMA_CORTA, config.SMA_LARGA)
    graficar = input("📊 ¿Querés ver los gráficos? (s/n): ").strip().lower()
    if graficar == "s":
        visualizador.graficar_backtest(
            resultados["df_señales"],
            resultados["trades"],
            resultados["metricas"]
        )


def ejecutar_trading_live():
    """Inicia el bot en modo simulación o live."""
    from trader_live import TradingBot

    modo = config.MODO
    if modo == "backtest":
        modo = "simulacion"  # Si quedó en backtest, usar simulación por defecto

    print(f"\n⚡ Iniciando modo: {modo.upper()}")
    if modo == "live":
        confirmacion = input("  ⚠️  Esto usará DINERO REAL. ¿Estás seguro? (s/n): ").strip().lower()
        if confirmacion != "s":
            print("  Cancelado.")
            return

    bot = TradingBot(modo=modo)
    bot.iniciar()


def main():
    imprimir_banner()

    while True:
        print("\n📌 MENÚ PRINCIPAL")
        print("  1️⃣  Ejecutar Backtest")
        print("  2️⃣  Iniciar Simulación (tiempo real, sin dinero real)")
        print("  3️⃣  Iniciar Trading Live (dinero real ⚠️)")
        print("  4️⃣  Ver configuración actual")
        print("  5️⃣  Salir")
        print()

        opcion = input("  Elegí una opción (1-5): ").strip()

        if opcion == "1":
            ejecutar_backtest_completo()

        elif opcion == "2":
            config.MODO = "simulacion"
            ejecutar_trading_live()

        elif opcion == "3":
            config.MODO = "live"
            ejecutar_trading_live()

        elif opcion == "4":
            imprimir_configuracion()

        elif opcion == "5":
            print("\n👋 ¡Hasta luego!\n")
            break

        else:
            print("  ❌ Opción no válida. Intentá de nuevo.")


if __name__ == "__main__":
    main()
