# ============================================================
# trader_live.py — Ejecución en tiempo real (Live / Simulación)
# ============================================================
# Este módulo se encarga de operar en tiempo real.
# En modo "simulacion" simula las operaciones sin dinero real.
# En modo "live" ejecuta órdenes reales en Binance.
#
# ⚠️  USÁ "live" SOLO cuando estés seguro de que todo
#      funciona correctamente en modo simulación.
# ============================================================

import time
import requests
import hmac
import hashlib
from urllib.parse import urlencode
import pandas as pd
from data_fetcher import obtener_precio_actual
from strategy import calcular_indicadores, generar_señales
import config

BINANCE_BASE_URL = "https://api.binance.com"


# ============================================================
# Clase para firmar requests autenticados con Binance
# ============================================================
class BinanceTrader:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key  = api_key
        self.secret   = api_secret
        self.base_url = BINANCE_BASE_URL

    def _firma(self, params: dict) -> str:
        """Genera la firma HMAC-SHA256 que necesita Binance."""
        payload = urlencode(params)
        return hmac.new(self.secret.encode(), payload.encode(), hashlib.sha256).hexdigest()

    def _headers(self) -> dict:
        return {"X-MBX-APIKEY": self.api_key}

    def orden_compra(self, par: str, cantidad: float):
        """Ejecuta una orden de compra MARKET en Binance."""
        params = {
            "symbol":   par,
            "side":     "BUY",
            "type":     "MARKET",
            "quantity": round(cantidad, 8),
            "timestamp": int(time.time() * 1000),
            "recvWindow": 5000
        }
        params["signature"] = self._firma(params)

        url = f"{self.base_url}/api/v3/order"
        respuesta = requests.post(url, params=params, headers=self._headers())

        if respuesta.status_code == 200:
            print(f"  ✅ Orden de COMPRA ejecutada: {respuesta.json()}")
            return respuesta.json()
        else:
            print(f"  ❌ Error en orden de compra: {respuesta.text}")
            return None

    def orden_venta(self, par: str, cantidad: float):
        """Ejecuta una orden de venta MARKET en Binance."""
        params = {
            "symbol":   par,
            "side":     "SELL",
            "type":     "MARKET",
            "quantity": round(cantidad, 8),
            "timestamp": int(time.time() * 1000),
            "recvWindow": 5000
        }
        params["signature"] = self._firma(params)

        url = f"{self.base_url}/api/v3/order"
        respuesta = requests.post(url, params=params, headers=self._headers())

        if respuesta.status_code == 200:
            print(f"  ✅ Orden de VENTA ejecutada: {respuesta.json()}")
            return respuesta.json()
        else:
            print(f"  ❌ Error en orden de venta: {respuesta.text}")
            return None


# ============================================================
# Motor principal de trading en tiempo real
# ============================================================
class TradingBot:
    def __init__(self, modo: str = "simulacion"):
        self.modo              = modo
        self.capital           = config.CAPITAL_INICIAL
        self.posicion_abierta  = False
        self.precio_entrada    = 0.0
        self.cantidad          = 0.0
        self.capital_invertido = 0.0

        if modo == "live":
            self.trader = BinanceTrader(config.API_KEY, config.API_SECRET)
            print("⚠️  MODO LIVE ACTIVADO — Las operaciones usarán dinero REAL.")
        else:
            self.trader = None
            print("🔄 MODO SIMULACIÓN — No se usará dinero real.")

    def obtener_ultimas_velas(self, cantidad_velas: int = 50) -> pd.DataFrame:
        """
        Obtiene las últimas N velas de Binance para calcular los indicadores.
        """
        params = {
            "symbol":   config.TRADING_PAIR,
            "interval": config.INTERVALO_VELA,
            "limit":    cantidad_velas
        }
        respuesta = requests.get(f"{BINANCE_BASE_URL}/api/v3/klines", params=params)
        velas = respuesta.json()

        df = pd.DataFrame(velas, columns=[
            "timestamp", "open", "high", "low", "close",
            "volume", "close_time", "quote_asset_volume",
            "number_of_trades", "taker_buy_base", "taker_buy_quote", "ignore"
        ])
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        df["close"]     = df["close"].astype(float)
        df.set_index("timestamp", inplace=True)
        return df[["open", "high", "low", "close", "volume"]].astype(float)

    def verificar_stop_take(self, precio_actual: float) -> str | None:
        """Chequea si se activó Stop Loss o Take Profit."""
        if not self.posicion_abierta:
            return None

        cambio = (precio_actual - self.precio_entrada) / self.precio_entrada

        if cambio <= -config.STOP_LOSS_PORCIENTO:
            return "stop_loss"
        if cambio >= config.TAKE_PROFIT_PORCIENTO:
            return "take_profit"
        return None

    def ejecutar_compra(self, precio: float):
        """Ejecuta una compra."""
        capital_a_usar     = self.capital * config.PORCENTAJE_CAPITAL_POR_OPERACION
        self.cantidad      = capital_a_usar / precio
        self.precio_entrada = precio
        self.capital_invertido = capital_a_usar
        self.capital      -= capital_a_usar
        self.posicion_abierta = True

        print(f"  💚 COMPRA: {self.cantidad:.6f} {config.TRADING_PAIR} a ${precio:.2f}")

        if self.modo == "live" and self.trader:
            self.trader.orden_compra(config.TRADING_PAIR, self.cantidad)

    def ejecutar_venta(self, precio: float, motivo: str = "señal"):
        """Ejecuta una venta."""
        capital_recuperado = self.cantidad * precio
        resultado = capital_recuperado - self.capital_invertido
        self.capital += capital_recuperado
        self.posicion_abierta = False

        emoji = "🔴" if resultado < 0 else "🟢"
        print(f"  {emoji} VENTA ({motivo}): {self.cantidad:.6f} {config.TRADING_PAIR} a ${precio:.2f} | Resultado: ${resultado:+.2f}")

        if self.modo == "live" and self.trader:
            self.trader.orden_venta(config.TRADING_PAIR, self.cantidad)

        self.cantidad = 0

    def ejecutar_ciclo(self):
        """
        Un ciclo del bot: obtiene datos, calcula señales,
        y ejecuta operaciones si es necesario.
        """
        print(f"\n{'='*50}")
        print(f"  🕐 Nuevo ciclo | Capital: ${self.capital:.2f} | Posición abierta: {self.posicion_abierta}")
        print(f"{'='*50}")

        # Obtener velas recientes
        df = self.obtener_ultimas_velas(cantidad_velas=max(config.SMA_LARGA * 2, 50))

        # Calcular indicadores y señales
        df = calcular_indicadores(df, config.SMA_CORTA, config.SMA_LARGA)
        df = generar_señales(df)

        precio_actual = df["close"].iloc[-1]
        señal_actual  = df["señal"].iloc[-1]

        print(f"  📈 Precio actual: ${precio_actual:.2f}")
        print(f"  📊 SMA corta: {df['sma_corta'].iloc[-1]:.2f} | SMA larga: {df['sma_larga'].iloc[-1]:.2f}")
        print(f"  📉 RSI: {df['rsi'].iloc[-1]:.2f}")
        print(f"  🔔 Señal: {'COMPRA ⬆️' if señal_actual == 1 else 'VENTA ⬇️' if señal_actual == -1 else 'ESPERAR ➡️'}")

        # Verificar Stop Loss / Take Profit primero
        accion_sl_tp = self.verificar_stop_take(precio_actual)
        if accion_sl_tp == "stop_loss":
            self.ejecutar_venta(precio_actual, motivo="Stop Loss")
            return
        elif accion_sl_tp == "take_profit":
            self.ejecutar_venta(precio_actual, motivo="Take Profit")
            return

        # Ejecutar según señal
        if señal_actual == 1 and not self.posicion_abierta:
            self.ejecutar_compra(precio_actual)
        elif señal_actual == -1 and self.posicion_abierta:
            self.ejecutar_venta(precio_actual, motivo="Señal")

    def iniciar(self):
        """Inicia el loop principal del bot."""
        print(f"\n🚀 Iniciando Trading Bot en modo {self.modo.upper()}...")
        print(f"   Par: {config.TRADING_PAIR} | Intervalo: {config.INTERVALO_VELA}")
        print(f"   Capital: ${self.capital:.2f}\n")

        while True:
            try:
                self.ejecutar_ciclo()
            except Exception as e:
                print(f"  ❌ Error en el ciclo: {e}")

            print(f"\n  ⏳ Esperando {config.INTERVALO_CHEQUEO_SEGUNDOS}s para el siguiente ciclo...")
            time.sleep(config.INTERVALO_CHEQUEO_SEGUNDOS)
