# ============================================================
# config.py — Configuración central del bot
# ============================================================
# Aquí vas a cambiar los parámetros según tu preferencia.
# No toques los otros archivos a menos que quieras modificar
# la lógica core.
# ============================================================

# --- EXCHANGE / API ---
# Para usar Binance, creá una cuenta y generá un API Key en:
# https://www.binance.com/en/api-management
EXCHANGE = "binance"
API_KEY = "TU_API_KEY_AQUI"
API_SECRET = "TU_API_SECRET_AQUI"

# --- PAR DE TRADING ---
# Ejemplos: "BTCUSDT", "ETHUSDT", "SOLUSDT"
TRADING_PAIR = "BTCUSDT"

# --- CAPITAL INICIAL (para backtesting y modo simulación) ---
CAPITAL_INICIAL = 1000  # en USDT

# --- ESTRATEGIA: MEDIA MÓVIL CRUCE (Golden/Death Cross) ---
# Cuando la media móvil corta (SMA_CORTA) cruza por ENCIMA
# de la media móvil larga (SMA_LARGA) => señal de COMPRA
# Cuando cruza por DEBAJO => señal de VENTA
SMA_CORTA = 7       # periodos de la media móvil corta
SMA_LARGA = 20      # periodos de la media móvil larga

# --- GESTIÓN DE RIESGO ---
# Porcentaje del capital que se usan por cada operación
PORCENTAJE_CAPITAL_POR_OPERACION = 0.10  # 10% del capital

# Stop Loss: si el precio cae un X% desde donde compraste, se vende
STOP_LOSS_PORCIENTO = 0.05  # 5%

# Take Profit: si el precio sube un X% desde donde compraste, se vende
TAKE_PROFIT_PORCIENTO = 0.15  # 15%

# --- INTERVALOS DE TIEMPO ---
# Intervalo de las velas (candlesticks) para el análisis
# Opciones válidas en Binance: "1m","3m","5m","15m","30m","1h","2h","4h","6h","8h","12h","1d","3d","1w","1M"
INTERVALO_VELA = "1h"

# Cada cuántos segundos el bot revisa el mercado (modo live)
INTERVALO_CHEQUEO_SEGUNDOS = 60

# --- MODO DE EJECUCIÓN ---
# "backtest"  => prueba con datos históricos (no usa dinero real)
# "simulacion"=> simula operaciones en tiempo real sin dinero real
# "live"      => opera con dinero REAL (usá con cuidado)
MODO = "backtest"

# --- BACKTESTING ---
# Rango de fechas para el backtesting (formato: "YYYY-MM-DD")
BACKTEST_FECHA_INICIO = "2024-06-01"
BACKTEST_FECHA_FIN    = "2024-12-31"
