# AUDIT — finance-analytics

Fecha de construcción: 2026-12-13. Solo trabajo local; sin push a GitHub
(el coordinador audita y empuja). Sin archivos binarios en el repo:
`outputs/*.png` está en `.gitignore` (el PNG se regenera al correr el
script; la web dibuja las gráficas en canvas). `.venv/` y la caché de
datos también están gitignored.

## Datos

- **Fuente usada:** yfinance (Yahoo Finance), precios ajustados
  (`auto_adjust=True`), tickers SOXL, SMH, SPY, XLP, XLK, historia máxima.
- **Stooq intentado y descartado:** `https://stooq.com/q/d/l/?s=soxl.us&i=d`
  devolvió una página de verificación JavaScript anti-bot, no CSV.
  El código conserva Stooq como respaldo si vuelve a servir CSV.
- **Corte:** 2026-12-11 (última sesión disponible al descargar).
- SOXL disponible desde 2010-03-11; el backtest arranca 2010-04-16
  (primera semana con MM200 y demás indicadores válidos usando historia
  previa de SMH/SPY). Sectorial XLP/XLK desde 1998-12-22.
- Caché local: `data/cache_prices.csv` (gitignored). `--refresh` fuerza
  descarga nueva; sin red se usa la caché y se etiqueta como tal.

## Qué se ejecutó (comandos exactos)

```bash
python3 -m venv .venv
.venv/bin/pip install pandas numpy matplotlib yfinance   # yfinance 1.8.0, pandas 3.1.2
.venv/bin/python strategies/soxl_timing.py --refresh
.venv/bin/python strategies/sector_rotation.py
.venv/bin/python tests/test_soxl_timing.py   # 6/6 OK
node --check docs/app.js                     # OK
node -e "<validación de rejilla>"            # 25 celdas, series finitas, longitudes OK
```

No se pudo hacer captura visual: no hay Chrome/Chromium en la VM
(`impeccable shot` lo confirmó). La validación web fue: sintaxis JS,
carga de datos en Node, consistencia de la rejilla y revisión de código.
Pendiente de ojo humano: render en navegador real (desktop + móvil).

## Resultados principales (coste 10 pb, umbral 5%)

| | Múltiplo | CAGR | Vol | Sharpe | Max DD |
|---|---|---|---|---|---|
| Estrategia | 63.119× | 28.26% | 69.9% | 0.71 | −80.5% (2025-06-13) |
| Buy & hold SOXL | 42.644× | 25.27% | 94.5% | 0.72 | −90.5% (2022-10-14) |
| Buy & hold SPY | 7.897× | 13.21% | 17.2% | 0.81 | −33.7% (2020-03-23) |

18 entradas, todas cerradas, 38.9% de aciertos, 72.3% del tiempo en
mercado, posición al corte: efectivo. Sensibilidad: CAGR 23.61%–31.22%
al mover el umbral de calma 3%→8% (fragilidad de parámetro, destacada
en el sitio); coste 0→50 pb mueve el múltiplo 65.43×→54.63×.

Decay 3x (2010-04-16→2026-12-11): SMH 33.48×, SOXL 42.69×, 3x diario
hipotético sobre SMH sin comisiones 351.52×.

Sectorial: XLK 13.12× (CAGR 9.64%, max DD −82.0%), XLP 6.47× (6.90%,
−35.9%), SPY 9.45×; ratio XLK/XLP en percentil 95.8; XLK ganó 56.5% de
ventanas rodantes de 12m; correlación 252d actual −0.35 (mediana 0.60).

## Metodología y supuestos

- Señales al cierre semanal; ejecución al cierre de la siguiente sesión.
- Entrada: SMH>MM200, distancia de SMH a su MM200 > la de SPY, y
  movimiento diario medio |ret| de SOXL (21 sesiones) < umbral.
- Salida: SMH<MM200, o mov. diario medio >10%, o SMH −10% en 5 sesiones.
- Coste por operación aplicado el día de ejecución; buy & hold paga un
  coste inicial equivalente. Efectivo gana 0%. Sin impuestos.
- Sharpe con tasa libre de riesgo 0; vol/Sharpe diarios anualizados √252;
  CAGR por años calendario. Gráficas web semanales; stats diarias.

## Límites conocidos

- SMH es proxy: SOXL sigue otro índice de semiconductores; la brecha de
  decay mezcla decay, comisiones del fondo y diferencia de índice.
- Slippage supuesto (rejilla 0–50 pb), ejecución al cierre, sin impuestos
  ni impacto de mercado; resultados pasados no predicen futuros.
- Un solo activo y un ciclo alcista dominante: pocas operaciones cargan
  el resultado; sensibilidad alta al umbral de entrada.
- Datos de un solo proveedor gratuito (Yahoo vía yfinance), sin contraste
  con una segunda fuente porque Stooq bloqueó la descarga.
- Sitio sin verificación visual en navegador (ver arriba).

## Reproducir

```bash
python3 -m venv .venv && .venv/bin/pip install pandas numpy matplotlib yfinance
.venv/bin/python strategies/soxl_timing.py --refresh
.venv/bin/python strategies/sector_rotation.py
.venv/bin/python tests/test_soxl_timing.py
python3 -m http.server -d docs 8000   # o abrir docs/index.html
```

Análisis y educación únicamente — no es asesoramiento de inversión.
