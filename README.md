# 🤖 Trading Bot — Guía Paso a Paso

## Estructura del proyecto

```
trading_bot/
│
├── config.py          → Toda la configuración (parámetros, API keys, estrategia)
├── data_fetcher.py    → Descarga datos históricos de Binance
├── strategy.py        → Indicadores técnicos y señales de compra/venta
├── backtester.py      → Motor de backtesting (simula operaciones en el pasado)
├── visualizador.py    → Gráficos de los resultados
├── trader_live.py     → Ejecución en tiempo real (simulación y live)
├── main.py            → Punto de entrada principal (menú)
└── README.md          → Este archivo
```

---

## Paso 1: Installar las dependencias

Necesitás Python 3.10 o más nuevo. Si no lo tenés, descargarlo de https://python.org

Abrí una terminal (cmd en Windows, Terminal en Mac/Linux) y ejecutá:

```bash
pip install pandas requests matplotlib numpy
```

Estas son las librerías que usa el bot:
- **pandas** → Para manipular datos (DataFrames)
- **requests** → Para hacer llamadas a la API de Binance
- **matplotlib** → Para graficar los resultados
- **numpy** → Para cálculos matemáticos

---

## Paso 2: Entender los archivos

### config.py — El panel de control

Este es el **único archivo que vas a cambiar regularmente**. Ahí definís todo:

```python
TRADING_PAIR = "BTCUSDT"           # Qué activo tradear
CAPITAL_INICIAL = 1000             # Capital simulado en USDT
SMA_CORTA = 7                      # Media móvil corta (periodos)
SMA_LARGA = 20                     # Media móvil larga (periodos)
STOP_LOSS_PORCIENTO = 0.05         # Si cae 5%, se vende automáticamente
TAKE_PROFIT_PORCIENTO = 0.15       # Si sube 15%, se vende automáticamente
```

### strategy.py — La estrategia: Golden Cross / Death Cross

La estrategia es sencilla y es una de las más populares en trading:

1. Calculamos dos **medias móviles**: una corta (ej: 7 periodos) y una larga (ej: 20 periodos).
2. La media móvil corta reacciona rápido a los cambios de precio. La larga es más estable.
3. **Golden Cross (señal de COMPRA):** Cuando la media corta cruza por *encima* de la larga, indica una tendencia alcista.
4. **Death Cross (señal de VENTA):** Cuando la media corta cruza por *debajo* de la larga, indica una tendencia bajista.

Así se ve visualmente:

```
Precio:     /\      /\
           /  \    /  \
SMA corta:/    \  /    \     ← Reacciona rápido
SMA larga:------\/------\-   ← Más estable
                ↑        ↑
            Death Cross  Golden Cross
            (VENTA)      (COMPRA)
```

### backtester.py — Cómo funciona el backtesting

El backtesting simula que vos eras un trader en el pasado:

1. Toma los datos históricos de precios.
2. Vela por vela, calcula los indicadores.
3. Cuando hay señal de compra, "compra" con tu capital simulado.
4. En cada vela posterior, chequea si se activó el Stop Loss o Take Profit.
5. Cuando hay señal de venta (o se activa SL/TP), "vende".
6. Al final, calculamos cuánto ganaste o perdiste.

**Métricas que calculamos:**
- **Retorno (%):** Cuánto ganaste/perdiste en porcentaje.
- **Win Rate:** Porcentaje de operaciones que fueron ganadores.
- **Max Drawdown:** La mayor caída desde un máximo de capital (métrica clave de riesgo). Un drawdown de 20% significa que en algún punto perdiste el 20% de tu capital máximo.

### data_fetcher.py — Cómo traemos los datos

Usamos la API pública de Binance (no necesita autenticación) para descargar las velas históricas. Como Binance retorna máximo 1000 velas por request, hacemos un loop hasta cubrir todo el rango de fechas que vos definiste.

---

## Paso 3: Ejecutar el Backtesting

Abrí una terminal, andá a la carpeta del proyecto y ejecutá:

```bash
python main.py
```

Elegí la opción **1** (Backtest). El bot va a:

1. Descargar los datos históricos de Binance (puede tomar unos segundos según el rango de fechas).
2. Simular las operaciones.
3. Mostrar el log de cada operación y las métricas.
4. Preguntarte si querés ver los gráficos.

---

## Paso 4: Interpretar los resultados

Cuando se termine el backtest, vas a ver algo así:

```
  💰 Capital
     Inicial:     $1000.00
     Final:       $1150.00
     Ganancia:    +$150.00
     Retorno:     🟢 +15.00%

  📈 Operaciones
     Total:       12
     Ganadores:   8 ✅
     Perdedoras:  4 ❌
     Win Rate:    66.7%
```

**Cómo leerlo:**
- Si el retorno es positivo, la estrategia hubiera funcionado en ese periodo.
- Un Win Rate de 60%+ es generalmente bueno.
- El Max Drawdown te dice cuánto riesgo corriste. Un drawdown alto (ej: 30%+) significa que hubo momentos donde perdiste mucho capital antes de recuperarlo.

---

## Paso 5: Ajustar los parámetros

Experimentar con diferentes valores en `config.py` es parte clave del proceso. Intentá:

- Cambiar `SMA_CORTA` y `SMA_LARGA` (ej: 5/15, 10/30, 3/12)
- Cambiar el `INTERVALO_VELA` (ej: "4h", "1d")
- Ajustar `STOP_LOSS` y `TAKE_PROFIT`
- Probar con diferentes pares (ETHUSDT, SOLUSDT)
- Cambiar el rango de fechas del backtest

Cada combinación va a dar resultados diferentes. El objetivo es encontrar los parámetros que funcionan mejor para el activo que quieras tradear.

---

## Paso 6: Pasar a Simulación en tiempo real

Una vez que estés satisfecho con los resultados del backtest, podés pasar a simulación en tiempo real. Esto ejecuta la estrategia con datos reales de Binance, pero sin usar dinero real.

Ejecutá `main.py` y elegí opción **2**. El bot va a estar chequando cada minuto (configurable) si hay señales de compra/venta.

---

## Paso 7: Trading Live (avanzado)

⚠️ **Solo hacé esto cuando estés muy seguro** de que la estrategia funciona.

Para operar con dinero real necesitás:

1. Una cuenta en Binance.
2. Generá un API Key con permisos de trading en: https://www.binance.com/en/api-management
3. Colocá tu API Key y Secret en `config.py`.
4. Ejecutá `main.py` y elegí opción **3**.

El bot te pedirá confirmación antes de empezar.

---

## ⚠️ Consideraciones importantes

**Esto es para aprender.** El trading algorítmico es complejo y no hay estrategia que funcione siempre. Un backtest positivo no garantiza resultados futuros.

Antes de usar dinero real, tener en cuenta:

- **Backtesting tiene sesgo.** Los datos históricos no predicen el futuro.
- **Fees.** Binance cobra comisiones por cada operación. En un backtest real deberías sumarlo.
- **Slippage.** En el mercado real, el precio puede cambiar entre que dás la orden y se ejecuta.
- **Regulación en Argentina.** Para crypto, la situación regulatoria va cambiando. Para acciones argentinas, hay que cumplir con las reglas de la CNV.
- **Nunca invertís más de lo que podés perder.**

---

## Agregar nuevas estrategias

Para agregar otra estrategia al bot:

1. Escribí una nueva función en `strategy.py` que retorne señales de compra/venta.
2. En `backtester.py`, usá esa función en lugar de la actual.

Algunas ideas de estrategias para explorar:
- RSI con niveles de sobrecompra/sobrevendido
- MACD (Moving Average Convergence Divergence)
- Bandas de Bollinger
- Estrategia de mean reversion (retorno a la media)
