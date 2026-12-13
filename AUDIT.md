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

## Ola 2 — riesgo (2026-12-13, solo local, sin push)

### Datos

- **Fuente:** yfinance (Yahoo Finance), precios ajustados; tickers SPY,
  XLP, SOXL, SMH, TLT, IEF y ^VIX (nivel del índice). Caché separada
  gitignored: `data/cache_risk.csv` (la de la ola 1 no se tocó).
- **Corte:** 2026-12-11. Disponibilidad real verificada al descargar:
  ^VIX 1990-01-02, SPY 1993-01-29, XLP 1998-12-22, SMH 2000-06-05,
  TLT/IEF 2002-07-30, SOXL 2010-03-11. Por tanto 2008 está cubierto
  para SPY/XLP/SMH/TLT/IEF/VIX, pero NO para SOXL (se dice en el sitio;
  SMH hace de testigo de semiconductores en la GFC).
- **IV de SOXL:** comprobado 2026-12-13 — yfinance solo expone la cadena
  de opciones vigente de SOXL (11 vencimientos), sin historia de
  volatilidad implícita. No se inventó: SOXL aparece solo con RV
  realizada y el límite está escrito en la sección IX y en Riesgos.

### Qué se ejecutó (comandos exactos)

```bash
.venv/bin/python risk/drawdowns.py --refresh   # descarga + docs/drawdown-data.js
.venv/bin/python risk/correlations.py          # docs/correlation-data.js
.venv/bin/python risk/vol_premium.py           # docs/vol-data.js
.venv/bin/python tests/test_risk_wave2.py      # 5/5 OK (sintético + datos reales)
.venv/bin/python tests/test_soxl_timing.py     # 6/6 OK (ola 1 intacta)
node --check docs/app.js docs/risk.js docs/*-data.js
node tests/validate_wave2.js                   # stub DOM: ejecuta app+risk,
                                               # cifras renderizadas == outputs/*.json,
                                               # series, cursor/teclado/controles
```

Sin navegador en la VM (igual que la ola 1): pendiente ojo humano en
render real desktop + móvil. La validación web fue ejecución real del
JS con stub DOM/canvas, no solo sintaxis.

### Resultados principales (corte 2026-12-11)

Drawdowns (episodio = máximo → valle → primer cierre ≥ máximo previo;
dividendos reinvertidos):

| Activo | Peor DD | Valle | Años bajo el agua | Episodio más largo | Hoy vs máx |
|---|---|---|---|---|---|
| SPY (1993) | −55.2% | 2009-03-09 | 4.9 | 6.6 años (2000→2006, −47.5%) | −9.5% |
| XLP (1998) | −35.9% | 2003-03-10 | 5.8 | el mismo | −3.7% |
| SOXL (2010) | −90.5% | 2022-10-14 | 4.2 (recup. 2026-02-25) | el mismo | −88.8% (abierto desde 2026-06-22) |

% de sesiones con DD ≤ −20%: SPY 16.7%, XLP 7.9%, SOXL 65.7%.
Desde el valle de SOXL hacía falta +948% para empatar.

Correlaciones (Pearson, retornos diarios; ventanas documentadas en el
código, no optimizadas): GFC 2008-09-01→2009-03-31 SPY −36.6%, TLT
+14.2% (corr −0.44), XLP −24.2% (0.85); COVID 2020-02-19→2020-03-23
SPY −33.7%, TLT +14.2% (−0.50), XLP −24.2% (0.92), SOXL −78.6%;
2022 SPY −18.6%, TLT −29.4% (0.08), XLP −0.8% (0.73); 2017 en calma
SPY +20.8%, TLT corr −0.33. SPY–TLT corr 252 mediana −0.29, hoy +0.15;
SPY–XLP mediana 0.74, nunca negativa en ventana 252.

Prima de volatilidad (1993-03-02→2026-12-11, 8,505 obs. ex post):
VIX mediano 17.7 (máx 82.7 el 2020-03-16); prima mediana +4.4 puntos,
media +3.6, positiva 83.0% de los días, por décadas estable
(medianas 4.0–4.7); peor −66.5 el 2020-02-19. VIX vs RV pasada:
por encima 85.6% del tiempo. Corr VIX–RV pasada 0.87, VIX–RV futura
0.71. RV SOXL mediana 73.8% vs SPY 12.5% (mismo periodo). Al corte:
VIX 23.2, RV SPY 21s 27.0.

### Metodología y supuestos (ola 2)

- Episodios sobre cierres diarios ajustados; «recuperación» incluye
  dividendos. Gráficas semanales; tablas diarias.
- Correlación de Pearson sobre retornos diarios simples; cada activo en
  su propio calendario alineado a sesiones de SPY (el índice unión con
  huecos de ^VIX envenenaba ventanas rodantes: corregido y con test
  `vo["end"] == vo["cutoff"]`).
- RV = stdev de retornos log de 21 sesiones × √252; RV futura = las 21
  sesiones siguientes (ex post). 30 días naturales ≈ 21 sesiones.
- `makeChart` extendido de forma aditiva: valores null (activo aún no
  existía), bandas de crisis y línea cero; ola 1 sin cambios de salida.
- Bug ola 1 corregido: faltaba cerrar la llave de `.chart-wrap` en
  `docs/style.css`.

### Límites conocidos (ola 2)

- Un solo proveedor gratuito (Yahoo), sin segunda fuente (Stooq sigue
  bloqueado desde la ola 1).
- Ventanas de crisis elegidas a mano y documentadas; otra ventana da
  otros números (el código las expone para cambiarlas).
- Correlación dentro de ventana corta (COVID: 24 sesiones) es ruidosa;
  se muestra junto al retorno de cada pata, que es lo que importa.
- RV con cierres diarios ignora intradía; VIX es S&P 500, no SOXL.
- Tiempos de recuperación históricos de índices supervivientes: no
  garantizan recuperación futura de ningún activo concreto.
