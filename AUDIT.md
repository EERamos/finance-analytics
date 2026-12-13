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

## Ola 3 — DCF, opciones/IV, Kelly (2026-12-13, solo local, sin push)

### Datos y decisiones

- **DCF sin empresa real, a propósito:** no hay en el repo una fuente
  gratuita verificada de estados financieros con fecha de corte, así que
  `valuation/dcf_sensitivity.py` es un modelo ilustrativo etiquetado como
  tal en el sitio (empresa ficticia, FCF₀=100, g=8%×10 años, WACC=10%,
  gT=2.5%, 100 acciones, deuda neta 0). No se raspó ni inventó ningún FCF.
- **VIX term structure real:** yfinance, niveles de cierre ^VIX9D
  (desde 2011-01-04), ^VIX (1990-01-02), ^VIX3M (2006-07-17), ^VIX6M
  (2008-01-02); las cuatro patas descargaron sin fallo. Corte
  2026-12-11, periodo común 4,009 sesiones. Caché gitignored
  `data/cache_vix_term.csv`. Payoffs = matemática pura de vencimiento.
- **Kelly:** reutiliza `strategies/soxl_timing.py` sin tocarlo (caché
  ola 1, coste 10 pb, umbral 5%, corte 2026-12-11); r = retorno diario
  de la equity (27.5% días en efectivo con r=0). Monte Carlo bootstrap
  por bloques circulares de 21 sesiones, 4,000 trayectorias × 1,260
  sesiones, semilla 42, mismos bloques para cada f (pareado).

### Qué se ejecutó (comandos exactos)

```bash
.venv/bin/python valuation/dcf_sensitivity.py   # docs/dcf-data.js
.venv/bin/python risk/options_iv.py --refresh   # docs/vix-term-data.js
.venv/bin/python risk/kelly_soxl.py             # docs/kelly-data.js
.venv/bin/python tests/test_wave3.py            # 23/23 OK
node tests/validate_wave3.js                    # stub DOM; DCF JS == rejilla
                                                # Python (117 celdas), payoff
                                                # JS == referencia Python
.venv/bin/python tests/test_soxl_timing.py      # ola 1 intacta
.venv/bin/python tests/test_risk_wave2.py       # ola 2 intacta
node tests/validate_wave2.js                    # ola 2 intacta
```

Sin navegador en la VM (igual que olas 1–2): pendiente ojo humano en
render real desktop + móvil, en especial mapa de calor DCF y payoffs.

### Resultados principales (corte 2026-12-11)

DCF base: 20.43/acción (EV 2,043), valor terminal = 55.7% del EV.
Sensibilidad: WACC −1 pp +17.0% / +1 pp −12.9%; g +2 pp +15.9% /
−2 pp −13.7%; gT +1 pp +9.2% / −1 pp −7.0%.

VIX al corte: 9d 23.29 · 30d 23.25 · 3m 24.22 · 6m 24.89 (frente plano);
pendiente VIX3M−VIX +0.97, percentil 18.6, mediana histórica +2.07.
Contango (pendiente >0) 92.2% de días comunes; inversión 7.7%; curva
plenamente creciente 71.8%, plenamente decreciente 4.4%. Máximo VIX del
periodo común 82.69 el 2020-03-16 (VIX9D 106.66, VIX6M 55.40); mínimo
9.14 el 2017-11-03. Mediana de días invertidos: 29.62 → 25.15.

Kelly: f* in-sample 0.9864 (media 0.4932, cuarto 0.2466); sobre buy &
hold SOXL f*=0.7481. Peor día de la estrategia −38.65% (2020-03-16).
Historia: f=1 → 63.12×, CAGR 28.28%, DD −80.5%; media Kelly → 22.02×,
20.41%, −50.4%; cuarto → 6.02×, 11.39%, −27.8%. MC 5 años: mediana
f=1 3.57× con 20.8% de trayectorias bajo el inicio, 95.0% con DD>50%,
30.9% con DD>80%, 3.82% bajo el 10% del inicial; media Kelly mediana
2.55×, DD>80% en 0.8%; cuarto Kelly mediana 1.72×, DD>50% en 1.0%.

### Límites conocidos (ola 3)

- DCF ilustrativo con crecimiento constante y Gordon: no modela
  fade de crecimiento, reinversión ni deuda; sirve para sensibilidad,
  no para valorar ninguna empresa concreta.
- VIX = IV del S&P 500; no es IV de SOXL ni de una acción. Plazos
  9/30/90/180 días son aproximados (nomenclatura CBOE).
- Payoff solo a vencimiento: sin valor temporal, griegas, comisiones,
  asignación ni liquidez; prima igual para call y put en el straddle.
- Kelly f* es in-sample sobre un régimen alcista de semiconductores y
  asume rebalanceo diario sin coste de apalancamiento (f>1 no modelado
  con coste); el bootstrap remuestrea el pasado y no crea regímenes
  nuevos, así que la «ruina» MC es condicional a esa historia.

## Ola 4 + polish (2026-12-13, solo local, sin push)

### Análisis nuevos

- **Volatility targeting (XIII, datos reales):** caché ola 1 (yfinance,
  ajustados), corte 2026-12-11. Peso w_t = mín(1, objetivo/RV21 hasta
  t−1), RV = stdev retornos log 21 sesiones ×√252, sin apalancamiento,
  resto efectivo 0%, coste 10 pb sobre |Δw| (B&H paga coste inicial
  equivalente). Objetivos a priori: SPY 10/15/20% (desde 1993-03-03,
  primera sesión con RV válida, 8,504 días), SOXL 30/50/70% (desde
  2010-04-16, RV calentada con precios previos, 4,190 días).
  SPY: B&H 28.64×/CAGR 10.44%/vol 18.6%/Sharpe 0.63/DD −55.2%;
  obj.15% 16.70×/8.69%/13.2%/0.70/−45.1%, peso medio 0.88,
  turnover 2.6×/año; obj.10% 9.59×, DD −34.2%, Sharpe 0.71.
  SOXL: B&H 42.69×/25.28%/94.5%/0.72/−90.5%; obj.50% 80.22×/30.12%/
  52.5%/0.77/−61.3%, peso medio 0.67, turnover 5.0×/año; obj.30%
  26.42×, DD −41.4%; obj.70% 125.14×, DD −75.2%. Test anti-look-ahead:
  shock al precio de hoy no cambia el peso de hoy.
- **Griegas (XIV, modelo):** Black-Scholes europeo sin dividendos,
  matemática pura sin datos de mercado, etiquetado en el sitio.
  Base S=K=100, 90d, σ=30%, r=4%: call 6.412 (delta 0.556, gamma
  0.0265, theta −0.0381/día, vega 0.196/pp, rho 0.121/pp), put 5.431
  (delta −0.444). Paridad put-call y delta numérica verificadas;
  JS == Python en 27 escenarios × call/put (dif <1e-4; el JS usa
  aproximación de Abramowitz-Stegun para N(x)).
- **Concentración (XV, pesos del lector):** HHI/número efectivo/
  entropía/shocks, preset ilustrativo etiquetado (40·25·15·10·6·4 →
  HHI 0.2602, efectivas 3.84, top-3 80%, shock −30% en la mayor =
  −12% de cartera). JS == Python en 5 casos. HHI ignora correlaciones.

### Polish (docs/)

Skip-link + `main#contenido`, barra de progreso de lectura, índice
«En esta edición» en el hero, nav deslizable en móvil con sección
activa (IntersectionObserver), reveal de secciones (desactivado con
`prefers-reduced-motion`, contenido visible sin JS), objetivos
táctiles ≥44px, cabeceras fijas en tablas con scroll, barras de
concentración animadas, scripts con `defer` (orden preservado),
favicon SVG inline, theme-color, meta description actualizada,
estilos de impresión (sin nav/controles), `dt` antes que `dd` en
big-numbers (semántica), foco visible en canvas. Contraste calculado:
ink 14.7:1, ink-soft 8.9:1, verde 7.9:1, rojo 7.1:1 sobre papel.
Sin gradientes ni dependencias nuevas; identidad papel/tinta intacta.
Riesgos renumerados a XVI con tres límites nuevos (XIII–XV).

### Qué se ejecutó

```bash
.venv/bin/python risk/vol_targeting.py
.venv/bin/python risk/options_greeks.py
.venv/bin/python risk/concentration.py
.venv/bin/python tests/test_wave4.py        # 21/21 OK
node tests/validate_wave4.js                # 23/23 OK (stub DOM olas 1-4+polish)
.venv/bin/python tests/test_soxl_timing.py  # ola 1 intacta
.venv/bin/python tests/test_risk_wave2.py   # ola 2 intacta
.venv/bin/python tests/test_wave3.py        # 23/23 OK
node tests/validate_wave2.js && node tests/validate_wave3.js
node --check docs/*.js                      # todo OK
# HTML: ids sin duplicados, anclas y labels con destino
```

Sin navegador en la VM (igual que olas 1–3): pendiente ojo humano en
render real desktop + móvil, en especial reveal/nav móvil/print.

### Límites conocidos (ola 4)

- Vol targeting: RV21 reacciona con retraso (el primer golpe se come
  casi entero), turnover alto (hasta 5×/año en SOXL) con coste
  supuesto de 10 pb y sin impuestos; efectivo al 0% penaliza en
  épocas de tasas altas; el resultado SOXL es de un régimen alcista
  de semiconductores y no se extrapola. Un solo proveedor (Yahoo).
- Griegas: modelo con vol constante, sin dividendos/saltos/fricciones
  ni ejercicio americano; no son cotizaciones.
- Concentración: solo pesos, sin correlaciones ni liquidez.

## Ola 5 — momentum, curva, peso/dólar, retiro + polish 2 (2026-12-13, solo local, sin push)

### Datos

- **Fuente:** yfinance (Yahoo Finance), precios ajustados; caché
  gitignored `data/cache_wave5.csv` vía `common/market_data.py`
  (falla en voz alta sin caché ni red; nunca inventa datos).
- **Corte:** 2026-12-11 en las tres piezas con datos reales.
  Disponibilidad verificada: 9 sectores SPDR desde 1998-12-22, XLRE
  2015-10-08, XLC 2018-06-19; ^IRX 1960-01-04, ^FVX/^TNX 1962-01-02,
  ^TYX 1977-02-15; MXN=X 2003-12-01; SPY 1993-01-29.
- **Retiro (XIX) es modelo etiquetado**, sin datos de mercado.

### Análisis nuevos

- **Momentum sectorial (XVI, datos reales):** señal 12-1 al cierre de
  mes, top 3 equiponderados el mes siguiente, coste 10 pb sobre
  turnover con deriva intra-mes calculada, 324 meses
  (2000-01-31→2026-12-11; el mes parcial de diciembre se fecha en la
  sesión real, no 31-dic). XLRE/XLC entran con historia suficiente,
  sin backfill. Momentum 8.765×/CAGR 8.37%/Sharpe 0.61/DD mensual
  −41.4%, turnover 5.44×/año; equiponderado elegible 8.994×/8.48%/
  0.63/−49.2%, turnover 0.35×; SPY 7.675×/7.84%/0.58/−50.8%; baja vol
  sectorial 5.487×/6.51%/−37.6%. Bate a SPY 52.5% de meses.
  Subperiodos CAGR mom vs SPY: 2000s 2.9 vs −1.0; 2010s 9.6 vs 13.4;
  2020s 14.9 vs 13.4. Fragilidad lookback 6/9/12 × top 1/2/3/5:
  CAGR 7.28–8.65%; coste 0/10/25/50 pb → CAGR 8.96/8.37/7.50/6.05%.
  Ranking 12-1 al corte: XLE +41.9% primero, XLC −6.3% último.
  Veredicto publicado: la señal bruta existe, el turnover se la come.
- **Curva de tipos (XVII, datos reales):** ^IRX/^FVX/^TNX/^TYX en %.
  Al corte 4.24/4.73/4.88/5.27%, spread 10a−3m +0.64 pp (percentil
  29.9 desde 1962-01-02, mediana +1.39 pp).
  Invertido 12.6% de días; 17 episodios ≥20 sesiones + 50 amagos
  <20; más largo 2022-11-10→2024-11-11 (503 sesiones, mín −1.70 pp
  2023-05-04); más profundo −3.73 pp 1980-12-10; más empinada
  +5.41 pp el 1982-08-26. Forward SPY tras episodios ≥60 sesiones
  en era SPY: n=3 (2000: −37.2% a 24m; 2006: −2.0%; 2022: +55.8%;
  mediana todos los días +27.1% a 24m) — descriptivo, sin claim
  predictivo ni de recesión (sin datos NBER). ^IRX = descuento letra
  13 semanas, no DGS3MO FRED (declarado).
- **Peso/dólar (XVIII, datos reales, genérico):** SPY×MXN=X,
  2003-12-01→2026-12-11, 5,786 sesiones comunes. CAGR USD 10.50%,
  FX 2.49% (11.36→20.00), MXN 13.25%; vol 18.6/12.4/18.2%; max DD
  −55.2% USD vs −36.5% MXN; corr diaria activo-FX −0.37, beta −0.24.
  GFC −36.6% USD → −13.3% MXN; COVID −33.7→−11.8; 2022 −18.6→−22.7
  (peso apreció). Identidad (1+R_mxn)=(1+R_usd)(1+R_fx) verificada en
  todas las filas anuales/ventanas. Spot Yahoo, no FIX Banxico; sin
  comisiones de conversión ni impuestos. Sin datos personales.
- **Retiro Monte Carlo (XIX, modelo):** capital 100 real, retiro al
  inicio de año, lognormal ln(1+R)~N(ln(1+μ)−σ²/2,σ²), 4,000
  trayectorias, semilla 20261213, PRNG mulberry32+Box-Muller idéntico
  en Python y JS. Base μ5%/σ15%/4%/30a: éxito 74.2%, mediana final
  67.3, p10 0. Rejilla retiro 3/3.5/4/4.5/5% → éxito
  90.5/82.9/74.2/63.9/54.5%. Sensibilidad: σ25% → 47.8%; μ3% → 52.3%;
  σ10% → 90.9%. Sin impuestos/comisiones/pensión/ajuste de gasto.

### Polish 2

Hero viz (sparkline momentum vs SPY log con readout), tira «novedades
de la edición» XVI–XIX con cifras reales enlazadas, botón volver
arriba (≥44px, aparece tras scroll), micro-transiciones con
`prefers-reduced-motion` respetado, print sin tira/botón, nav y
contenidos ampliados, riesgos renumerados a XX con 4 límites nuevos.
Sin gradientes ni dependencias nuevas.

### Borradores sociales (NO publicados)

`content/drafts/2026-12-13-momentum-sectorial.md`,
`2026-12-13-peso-dolar.md`, `2026-12-13-curva-tipos.md` — listos
para aprobación de Eduardo, cifras contra outputs/*.json, con
disclaimer. Nada se publicó.

### Qué se ejecutó

```bash
.venv/bin/python strategies/sector_momentum.py --refresh
.venv/bin/python macro/yield_curve.py
.venv/bin/python macro/mxn_decomposition.py
.venv/bin/python risk/withdrawal_mc.py
.venv/bin/python tests/test_wave5.py        # 26/26 OK
node tests/validate_wave5.js                # 27/27 OK (stub DOM olas 1-5,
                                            # MC JS == Python exacto)
.venv/bin/python tests/test_soxl_timing.py  # ola 1 intacta
.venv/bin/python tests/test_risk_wave2.py   # ola 2 intacta
.venv/bin/python tests/test_wave3.py        # 23/23 OK
.venv/bin/python tests/test_wave4.py        # ola 4 intacta
node tests/validate_wave2.js && node tests/validate_wave3.js && node tests/validate_wave4.js
node --check docs/*.js                      # todo OK
```

Sin navegador en la VM (igual que olas 1–4): pendiente ojo humano en
render real desktop + móvil, en especial hero viz/tira y abanico MC.

### Límites conocidos (ola 5)

- Momentum: drawdown sobre cierres mensuales (intra-mes más
  profundo), sin impuestos, universo histórico más estrecho antes de
  XLRE/XLC, ejecución al cierre de mes supuesta.
- Curva: ^IRX ≠ DGS3MO; forward n=3; episodios definidos por umbral
  ≥20 sesiones (otra definición, otros conteos).
- Peso: spot Yahoo ≠ FIX; sin costes de conversión/SIC ni impuestos;
  correlación histórica no garantiza colchón futuro.
- Retiro: lognormal i.i.d. sin valoración inicial, inflación real,
  impuestos, pensión ni gasto flexible; el éxito es del modelo.

## Ola 6 — dividendos/recompra, oro/BTC, FOMC, TLH, reproducibilidad, polish 3 (2026-12-13, solo local, sin push)

### Datos

- **Fuente:** yfinance (Yahoo Finance), precios ajustados; caché
  gitignored `data/cache_wave6.csv` vía `common/market_data.py`
  (ahora acepta `cache_name`, defecto ola 5 intacto). Corte
  2026-12-11 en las tres piezas con datos reales.
- **Disponibilidad verificada al descargar:** NOBL 2013-10-10,
  PKW 2006-12-20, SCHD 2011-10-20, GLD 2004-11-18, BTC-USD
  2014-09-17 (BTC cotiza 7 días: se muestrea en sesiones SPY; su
  cierre de fin de semana posterior al corte no entra).
- **Fechas FOMC:** decisiones programadas 2021–2026 transcritas del
  calendario oficial de la Reserva Federal
  (federalreserve.gov/monetarypolicy/fomccalendars.htm, consultado
  2026-12-13). 48 fechas en código; 47 con ventana −5..+5 completa
  al corte (la de 2026-12-09 queda fuera, declarado en el sitio).
  2020 fuera por reuniones de emergencia.
- **TLH (XXIII) es modelo aritmético etiquetado**, sin datos.

### Análisis nuevos

- **Dividendos vs recompra (XX, datos reales):** periodo común
  2013-10-10→2026-12-11 (3,313 sesiones), retorno total. NOBL
  3.768×/CAGR 10.60%/vol 15.78%/Sharpe 0.72/DD −35.4%; PKW
  4.140×/11.39%/18.55%/0.68/−40.9%; SCHD 4.633×/12.35%/15.81%/0.82/
  −33.4%; SPY 5.187×/13.31%/17.1%/0.82/−33.7%. Ventanas 3a vs SPY:
  NOBL gana 14.7%, PKW 14.6%, SCHD 29.8% (2,557 ventanas). COVID:
  NOBL −35.0%, PKW −39.7%, SPY −33.7%. Bear 2022: NOBL −16.0%,
  PKW −19.4%, SPY −24.3%. Corr. vs SPY 0.85–0.90. PKW = proxy
  cotizado de recompra, NO buyback yield contable (sin fuente
  gratuita verificada; declarado). Sin 2008.
- **Oro/bitcoin (XXI, datos reales):** rebalanceo anual primera
  sesión, coste 10 pb sobre turnover, periodo común
  2014-09-17→2026-12-11 (3,078 sesiones). SPY 4.307×/12.68%/
  17.55%/0.77/−33.7%; 90/10 oro 4.209×/12.47%/15.87%/0.82/−30.7%;
  95/5 BTC 8.140×/18.70%/18.66%/1.01/−33.9%; 90/10 BTC 13.128×/
  23.43%/20.66%/1.12/−34.1%; 90/5/5 8.064×/18.61%/17.87%/1.05/
  −32.3%. BTC solo 102.617×/46.02%/65.53%/0.91/DD −83.0%, peor día
  −37.17%: el aviso de régimen de arranque va en intro, controles y
  riesgos. Oro largo 2004-11-18→2026-12-11: SPY 8.866×/10.40%/
  DD −55.2%; 90/10 oro 9.147×/10.55%/−49.5%; 80/20 9.342×/10.66%/
  −43.6%. Corr. diaria vs SPY: oro 0.085, BTC 0.232. COVID: oro
  −3.6%, BTC −33.4%, SPY −33.7%; 2022: oro −9.1%, BTC −58.7%,
  SPY −24.3%. Rejilla BTC 0–10% precalculada para el deslizador.
  Sin custodia, spreads de exchange ni impuestos.
- **FOMC (XXII, datos reales):** 47 eventos, SPY −5..+5. Día FOMC
  media +0.021% (mediana −0.015%, desv. 1.286%,
  t 0.11, positivas 46.8%); día −1 −0.004% (t −0.03); máximo |t|
  1.42 en +3 (+0.247%). Días no-FOMC del periodo: n 1,446, media
  +0.054%, desv. 1.056%. Acumulado medio −5..+5 +0.699%.
  Extremos día FOMC: +3.05% (2022-05-04), −2.98% (2024-12-18).
  Por año, 2026 media −0.615% (n 7, 14.3% positivas). Veredicto:
  sin deriva significativa en esta muestra; más volatilidad el día
  de la decisión. Sin costes: operar la ventana pagaría peaje.
- **TLH (XXIII, modelo):** base pérdida 20,000/ganancia 15,000/
  tipo 20%/límite ordinario 3,000 → compensa 15,000 + 3,000,
  arrastra 2,000, ahorro hoy 3,600, coste futuro si recupera
  3,600, neto al mismo tipo 0. Rejilla 27 casos; JS == Python.
  No es asesoramiento fiscal; wash sale/país no modelados.

### Reproducibilidad

- `Makefile`: setup/data/site/test/audit/clean-cache; `make data`
  regenera los 19 scripts en orden; `make test` corre olas 1–6 +
  validaciones web + auditoría.
- `requirements.txt`: pandas 3.1.2, numpy 2.5.5, matplotlib 3.11.2,
  yfinance 1.8.0 (versiones reales del venv que generó las cifras;
  nota de que pyproject declara extras que ningún script importa).
- `DATA_DICTIONARY.md`: fuentes, cachés, campos comunes y por
  análisis, convenciones (pb, Sharpe rf=0, % en puntos).
- `notebooks/README.md` + `notebooks/explorar_outputs.ipynb`
  (plantilla sin outputs guardados; scripts canónicos).
- README: índice de scripts por sección y aviso en español primero.

### Polish 3 + auditoría de accesibilidad

- `tests/audit_accessibility.py` (28 checks, sin navegador): lang,
  un h1, ids únicos (298), anclas con destino (40), labels,
  inputs etiquetados (46), canvas role=img + aria-label (22),
  scripts defer existentes, skip-link, aria-live, reduced-motion,
  foco visible, forced-colors, sin gradientes, contraste WCAG de
  la paleta calculado (ink 14.74:1, ink-soft 8.91:1, verde 7.86:1,
  rojo 7.14:1 sobre papel; papel sobre verde 7.86:1).
- CSS ola 6: barras FOMC (con `forced-colors`), números GB/TLH,
  scroll-margin, foco en enlaces/summary/botones, print.
- Tira de edición ampliada a 8 entradas (XVI–XXIII), nav e índice
  actualizados, riesgos renumerados a XXIV con 5 límites nuevos.

### Borradores sociales (NO publicados)

`content/drafts/2026-12-13-dividendos-recompra.md`,
`2026-12-13-oro-bitcoin.md`, `2026-12-13-fomc-deriva.md` — listos
para aprobación de Eduardo, cifras contra outputs/*.json, con
disclaimer. Nada se publicó.

### Qué se ejecutó

```bash
.venv/bin/python strategies/dividend_vs_buyback.py --refresh
.venv/bin/python risk/gold_bitcoin_diversification.py
.venv/bin/python macro/fomc_event_study.py
.venv/bin/python risk/tax_loss_harvesting.py
.venv/bin/python tests/test_wave6.py          # 23/23 OK
node tests/validate_wave6.js                  # 20/20 OK (stub DOM olas 1-6,
                                              # TLH JS == Python 27 casos)
.venv/bin/python tests/audit_accessibility.py # 28/28 OK
make test                                     # olas 1-6 completas, exit 0
node --check docs/*.js                        # todo OK
```

Sin navegador en la VM (igual que olas 1–5): pendiente ojo humano en
render real desktop + móvil, en especial barras FOMC y tira de 8.

### Límites conocidos (ola 6)

- Dividendos/recompra: un régimen alcista sin 2008; PKW proxy, no
  buyback yield; selección de ETF a posteriori (SCHD incluido como
  contraste, no como ganador elegido).
- Oro/BTC: BTC desde 2014 es arranque de activo nuevo (102.6× solo);
  rebalanceo anual supuesto sin fricción de exchange/custodia;
  GLD no es oro físico en mano (comisiones del ETF dentro del precio).
- FOMC: n=47, un régimen (inflación/subidas/bajadas), t sin corrección
  por comparaciones múltiples (aun así ninguno significativo);
  retornos de cierre a cierre, sin intradía de las 14:00 ET.
- TLH: aritmética genérica; reglas reales por país no modeladas.
- Un solo proveedor de precios (Yahoo vía yfinance), como en olas 1–5.

## Ola 7 — factores, escalera/prima realizada, Fed model, secuencia/glidepaths, notebooks, polish 4 (2026-12-13, solo local, sin push)

### Datos

- **Fuente precios/rendimientos:** yfinance (Yahoo Finance), precios
  ajustados; caché gitignored `data/cache_wave7.csv` vía
  `common/market_data.py`. Corte 2026-12-11. Disponibilidad verificada
  al descargar: IWM/IWD/IWF 2000-05-26, SHY/IEF/TLT 2002-07-30,
  ^IRX 1960-01-04, ^FVX/^TNX 1962-01-02, ^TYX 1977-02-15.
- **Fed model:** Robert Shiller, `ie_data.xls`
  (http://www.econ.yale.edu/~shiller/data/ie_data.xls, consultado
  2026-12-13; Last-Modified del servidor 2023-10-17). Hoja Data:
  P/D/E/CPI/GS10/Real TR/CAPE mensuales 1871-01→2023-09, con E solo
  hasta 2023-06 (1,830 meses con gap). Caché parseada gitignored
  `data/cache_shiller.csv`; lectura con `xlrd==2.0.2` (nueva
  dependencia fijada en requirements.txt, solo para este .xls).
  NO hay earnings yield actual verificado en el repo: lo único actual
  es ^TNX y la aritmética inversa P/E = 100/TNX. Declarado en sitio,
  README y borrador. multpl no se usó (descarga no verificable).
- **Escalera (XXV) repricing y secuencia (XXVII) son modelos
  etiquetados**; la prima por plazo es realizada ex post, no la
  esperada de modelos ACM/KW (no estimada).

### Análisis nuevos

- **Factores (XXIV, datos reales):** común 2000-05-26→2026-12-11
  (6,676 sesiones), retorno total. SPY 8.156×/CAGR 8.23%/vol 19.1%/
  Sharpe 0.51/DD −55.2%; IWM 8.099×/8.20%/23.8%/0.45/−58.6%
  (beta 1.104, alfa −0.02%/año, TE 11.22%); IWD 8.004×/8.15%/18.9%/
  0.51/−60.1% (beta 0.933, alfa +0.54%); IWF 7.166×/7.70%/21.0%/
  0.46/−64.2% (beta 1.037, alfa −0.48%). Eras: 2000–2009 IWM +53.5%,
  IWD +28.5%, IWF −30.0%, SPY −4.1%; 2010–2019 IWF +304% primero;
  2020–corte IWF +153%, IWM +73%. Últimos 10a: IWF +337.0%, SPY
  +265.0%, IWD +170.3%, IWM +118.0%. Rodantes 10a vs SPY: IWM gana
  39.4%, IWD 23.8%, IWF 88.8% (4,156 ventanas solapadas). Ratio
  IWD/IWF final 1.117, máximo 2.317 el 2006-08-08 (−51.8% desde ahí);
  IWM/SPY final 0.993, −45.1% desde su máximo 1.809 (2011-04-05). GFC: IWD −59.9%
  peor que SPY; 2022: IWD −16.9% amortigua, IWF −32.3%.
- **Escalera/prima realizada (XXV):** rendimientos reales al corte
  ^IRX 4.245 / ^FVX 4.734 / ^TNX 4.883 / ^TYX 5.267%, pendiente
  10a−3m +0.638 pp. Escalera equiponderada a la par (100,000,
  cupón anual, letra como cero a 0.25a con nominal ajustado a la
  par): ingreso aprox. 4,782/año, rendimiento medio 4.782%,
  Macaulay 7.166 años; shifts −2/−1/+1/+2 pp → 116,190 / 107,407 /
  93,684 (−6.32%) / 88,244 (−11.76%); bono único 10a +1 pp −7.40%,
  +2 pp −14.12%. Convexidad verificada en test. Historia común
  2002-07-30→corte: SHY 1.615×/1.99%/DD −5.7%, IEF 2.309×/3.49%/
  −23.9%, TLT 2.328×/3.53%/−48.4%, SPY 12.047×/10.75%. Corr. vs SPY
  −0.23/−0.29/−0.30. Prima realizada (exceso anualizado rodante 3a
  vs SHY, 5,377 ventanas): IEF mediana +1.97%/año, positiva 74.0%,
  ventana actual −1.00%; TLT mediana +2.87%, positiva 72.0%, peor
  −17.36%/año (terminada 2023-10-19), actual −4.58%. GFC TLT
  +25.1%, 2022 TLT −30.6%.
- **Fed model (XXVI):** gap E/P−GS10 1871-01→2023-06: mediana
  +2.76 pp, media +2.78, positivo 80.6%, p10 −1.50, p90 +6.62,
  mín −4.44 (1987-09), máx +14.87 (1949-06). Eras (mediana/%
  positivo): 1871–1945 +3.57/99.9; 1946–1981 +2.02/82.2;
  1982–1999 −1.69/0.5; 2000–2023 +1.57/78.0. Forward real total
  (Real TR Shiller) corr. gap: 1a 0.123, 5a 0.199, 10a 0.342
  (solapado). Quintiles 10a mediana real anual: Q1 +8.13, Q2 +5.27,
  Q3 +5.45, Q4 +7.47, Q5 +10.99 (no monótono: la crítica).
  Último Shiller 2023-06: E/P 4.17%, GS10 3.75%, gap +0.42 pp,
  P/E 24.0. Actual: ^TNX 4.883% (2026-12-11) ⇒ E/P necesario
  4.88%, P/E implícito 20.5×.
- **Secuencia/glidepaths (XXVII, modelo):** lognormal real acc.
  μ5%/σ17%, bonos μ1.5%/σ6%, ρ0.1, retiro inicio de año, 4,000
  trayectorias pareadas, semilla 20261214, PRNG compartido
  Python/JS. Retiro 4%/30a éxito/mediana final: eq100 69.4%/57.4,
  eq60 75.2%/42.8, eq40 75.6%/29.1, decreciente 80→40 73.3%/46.5,
  creciente 40→80 75.8%/38.5. Rejilla retiro 3–5% × 5 glidepaths
  (60/40: 3%→94.3%, 3.5%→86.7%, 4.5%→61.1%, 5%→46.8%).
  Secuencia determinista (−30%, −20%, +8%×28, retiro 4/año desde
  100): malo primero 24.32, constante 183.51, malo al final
  247.43; sin retiros 483.12 en los tres (identidad testeada).

### Notebooks, polish 4, borradores

- `notebooks/factores_y_escalera.ipynb` y
  `notebooks/fed_model_y_secuencia.ipynb`: sin outputs guardados,
  celdas ejecutadas contra `outputs/*.json` en `test_wave7.py`
  (no hay jupyter en el venv; se ejecutan las celdas de código
  extraídas, no se afirma render de notebook).
- Polish 4: tira de edición ampliada a 12 entradas (XXIV–XXVII),
  nav/índice actualizados, riesgos renumerados a XXVIII con 4
  límites nuevos, `focus-within` en controles, readout con altura
  mínima, print sin controles y tablas sin partir, meta description
  actualizada. Sin gradientes ni dependencias web nuevas.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-factores.md`,
  `2026-12-13-fed-model.md`, `2026-12-13-secuencia-glidepaths.md`
  — cifras contra outputs/*.json, con disclaimer.
- Makefile: `make data` regenera también los 4 scripts de la ola 7;
  `make test` incluye test/validate de la ola 7.
  DATA_DICTIONARY y README actualizados (fuente Shiller + campos).

### Qué se ejecutó

```bash
.venv/bin/pip install "xlrd==2.0.2"   # solo lectura ie_data.xls
.venv/bin/python strategies/factor_proxies.py --refresh
.venv/bin/python macro/bond_ladder.py
.venv/bin/python valuation/fed_model.py --refresh
.venv/bin/python risk/sequence_glidepath.py
.venv/bin/python tests/test_wave7.py   # 26/26 OK (incl. notebooks)
node tests/validate_wave7.js           # 19/19 OK (stub DOM olas 1-7,
                                       # escalera y MC JS == Python)
.venv/bin/python tests/audit_accessibility.py
make test                              # olas 1-7 completas
node --check docs/*.js
```

Sin navegador en la VM (igual que olas 1–6): pendiente ojo humano en
render real desktop + móvil, en especial tira de 12 y abanico XXVII.

### Límites conocidos (ola 7)

- Factores: proxies Russell con beta de mercado y reconstitución,
  no SMB/HML; inicio 2000 (sin años 90 ni pre-2000 small/value);
  ventanas rodantes solapadas dominadas por la última década;
  alfa OLS descriptiva con rf=0, sin significancia reportada.
- Escalera: repricing estático con cupón anual y desplazamiento
  paralelo; no modela reinversión del tramo vencido, curva no
  paralela, crédito, impuestos ni inflación. Prima realizada ex
  post de un periodo de tipos mayormente a la baja hasta 2021;
  no es la prima esperada ni garantiza compensación futura.
- Fed model: serie Shiller termina 2023-06 (E) — sin earnings yield
  actual verificado; E es beneficio reportado suavizado por la
  fuente, GS10 es tipo largo nominal; forward solapado con
  significancia ingenua exagerada; quintiles descriptivos.
- Secuencia/glidepaths: lognormal i.i.d. sin valoración inicial,
  inflación separada, impuestos, pensión ni gasto flexible; los
  μ/σ/ρ son supuestos del modelo, no estimaciones; éxito ≠ plan.
- Un solo proveedor de precios (Yahoo vía yfinance), como en olas
  1–6; Shiller es la segunda fuente, solo para la sección XXVI.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 8 — estacionalidad, REITs/commodities, híbridos, TIPS/breakeven, polish 5 (2026-12-13, solo local, sin push)

### Datos

- **Precios:** yfinance (Yahoo Finance), ajustados; caché gitignored
  `data/cache_wave8.csv`. Corte 2026-12-11. Disponibilidad verificada
  al descargar: SPY 1993-01-29, VNQ 2004-09-29, DBC 2006-02-06,
  AGG 2003-09-29, CWB 2009-04-16 (en Yahoo; el periodo común de la
  sección XXX NO incluye el valle GFC, declarado en sitio/README/
  borrador, con bloque largo PFF 2007-03-30/HYG 2007-04-11 que sí lo
  incluye), PFF 2007-03-30, HYG 2007-04-11, TIP 2003-12-05,
  IEF 2002-07-30.
- **FRED (segunda fuente de la ola):** CSV público sin clave
  `fredgraph.csv` (Federal Reserve Bank of St. Louis), series
  DFII10/DGS10/T10YIE/DFII5/DGS5/T5YIE (diarias) y CPIAUCSL
  (mensual, desde 1993), consultado 2026-12-13. Caché gitignored
  `data/cache_fred_wave8.csv`. Dos peticiones separadas: mezclar
  frecuencias en una sola devuelve ZIP, no CSV (comprobado).
  FRED frena a urllib con UA de navegador/genérico (timeout >45 s)
  y responde a curl en ~13 s (comprobado con tres UAs); el script
  usa curl si existe y urllib si no, documentado en el código.
  Última fecha común nominal/real/breakeven 10a: 2026-12-10
  (T10YIE del 2026-12-11 va un día por delante de sus patas y no se
  mezcla). Identidad DGS10 − DFII10 = T10YIE verificada (error máx.
  0.00 pp en la muestra común).
- `common/finance_stats.py` gana `rebalance_annual` (aditivo, misma
  lógica que la ola 6); las olas 1–7 no lo usan.

### Análisis nuevos

- **Estacionalidad (XXVIII, datos reales):** SPY, 406 meses
  (1993-02→2026-11; mes parcial dic-2026 excluido de medias).
  Nov–abr media +1.166%/mes (n 202) vs may–oct +0.708% (n 204),
  diferencia +0.457 pp, t Welch 1.09; subperiodos t 0.95
  (1993–2009) y 0.58 (2010–corte). Mejor mes noviembre +2.292%
  (t 3.15, único sobre Bonferroni |t|≳2.9), peor septiembre
  −0.468% (t −0.56). Enero +0.755% vs resto +0.952% (t −0.26): sin
  efecto enero. Día de semana: martes +7.07 pb (t 2.56), jueves
  +1.00 pb (t 0.35). Turn-of-month (últ. + 3 primeras sesiones,
  19.1% de días): +8.05 pb/día vs +3.84 pb resto, t Welch 1.34.
  Estrategia solo nov–abr (10 pb/cambio, efectivo 0%): 7.83×/
  CAGR 6.27%/vol ~12%/DD −36.8% vs buy & hold 29.32×/10.49%/−55.2%
  (inicio 1993-01-29); coste 0 → 8.38×; solo may–oct 3.27×.
  Bate a B&H en 7/32 años naturales completos.
- **REITs/commodities (XXIX, datos reales):** común
  2006-02-06→corte (5,246 sesiones), rebalanceo anual 10 pb.
  60/40 SPY/AGG 4.863×/7.88%/vol 11.29%/Sharpe 0.73/DD −34.0%;
  55/35/10 VNQ 4.861×/7.88%/12.46%/0.67/−38.8%; 55/35/10 DBC
  4.541×/7.53%/11.17%/0.71/−35.1%; 50/30/10/10 4.539×/7.53%/
  12.33%/0.65/−39.6%; SPY 8.133×/10.58%. Solos: VNQ 3.541×/6.25%/
  vol 28.82%/DD −73.1%/beta 1.108/corr SPY 0.741; DBC 1.498×/
  1.96%/19.31%/−76.4%/beta 0.380/corr 0.379. GFC: VNQ −69.3%,
  DBC −27.4%, SPY −55.2%, AGG +7.4%. Inflación 2021–2022: DBC
  +68.7%, VNQ +3.6%, AGG −14.6%. Corr. rodante 3a vs SPY mediana
  VNQ 0.762 (hoy 0.498), DBC 0.375 (hoy 0.084). VNQ largo desde
  2004: 4.908×/7.43% vs SPY 9.441×/10.64%. Rejillas 0–20%.
- **Convertibles/preferentes (XXX, datos reales):** común
  2009-04-16→corte (4,443 sesiones). CWB 5.771×/10.44%/vol 13.35%/
  Sharpe 0.81/DD −32.1%/beta 0.64/corr SPY 0.826/captura ↑73.3%/
  ↓73.2%/bate a AGG 95.0% ventanas 3a; PFF 2.979×/6.38%/11.72%/
  0.59/−34.1%/beta 0.424/captura 45.7%/45.8%; SPY 11.126×/14.62%;
  AGG 1.582×/2.63%; HYG 2.950×/6.32%/DD −22.0%. Carteras: 60/40
  5.358×/9.98%/DD −20.9%; 60/20AGG/20CWB 6.889×/11.55%/−27.1%;
  60/20/20 PFF 6.043×/10.73%/−26.8%; 50/10CWB/40 5.034×/9.59%/
  −20.8%. COVID: CWB −32.1%, PFF −30.9%, SPY −33.7%, AGG −1.3%.
  Bloque largo desde 2007-04-11: PFF 1.832×/3.13%/DD −65.5%,
  GFC PFF −63.7% vs HYG −32.9%, AGG +7.4%. Rejilla CWB 0–40% en
  la pata de bonos: CAGR 9.98→13.07%, vol 10.37→15.04%,
  DD −20.9→−33.0% (monótona en vol, testeado).
- **TIPS/breakeven (XXXI, FRED + datos reales):** al 2026-12-10
  nominal 10a 4.93%, real 2.80% (percentil 99.1 desde 2003-01-02,
  mediana 1.08%, mín −1.19% 2021-08-03, negativo 15.9% de días),
  breakeven 2.13% (Fisher exacto 2.072%; mediana histórica 2.23%,
  mín 0.04% 2008-11-20, máx 3.02% 2022-04-21); 5a nominal 4.78%,
  real 2.64% (percentil 98.8), breakeven 2.14%. Eras breakeven
  mediana: 2003–2007 2.37%, 2008–2019 2.00%, 2020–2021 2.00%,
  2022–corte 2.32%. Realizada vs breakeven (IPC 10a vs T10YIE de
  hace 10a, 166 meses solapados 2013-01→2026-11): realizada media
  2.238%, breakeven previo 2.105%, error medio +0.134 pp, MAE
  0.638 pp, mediana +0.026 pp, realizada > breakeven 52.4%,
  corr. −0.301. TIP vs IEF desde 2003-12-05: TIP 2.145×/3.37%/
  vol 6.11%/DD −14.5%/corr SPY −0.097; IEF 2.062×/3.19%/6.73%/
  −23.9%/−0.275; corr TIP–IEF 0.768. Ventanas: GFC TIP +3.7% vs
  IEF +20.2%; inflación 2021–2022 TIP −7.3% vs IEF −18.0%.
  Escenario (aritmética): exceso ≈ inflación − 2.13 pp/año.

### Notebooks, polish 5, borradores

- `notebooks/estacionalidad_y_diversificadores.ipynb` y
  `notebooks/hibridos_y_tips.ipynb`: sin outputs guardados, celdas
  ejecutadas contra `outputs/*.json` en `test_wave8.py`.
- Polish 5: barras mensuales de estacionalidad (con `forced-colors`
  y reduced-motion), tira de edición ampliada a 16 entradas
  (XXVIII–XXXI), nav/índice actualizados, riesgos renumerados a
  XXXII con 4 límites nuevos, primera columna fija en tablas en
  móvil, print sin tira, meta description actualizada. Sin
  gradientes ni dependencias web nuevas.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-estacionalidad.md`,
  `2026-12-13-reit-commodities-hibridos.md`,
  `2026-12-13-tips-breakeven.md` — cifras contra outputs/*.json,
  con disclaimer.
- Makefile: `make data` regenera también los 4 scripts de la ola 8;
  `make test` incluye test/validate de la ola 8.
  DATA_DICTIONARY y README actualizados (fuente FRED + campos).

### Qué se ejecutó

```bash
.venv/bin/python strategies/seasonality.py --refresh
.venv/bin/python risk/reit_commodity.py
.venv/bin/python strategies/convertible_preferred.py
.venv/bin/python macro/tips_breakeven.py --refresh   # FRED vía curl
.venv/bin/python tests/test_wave8.py   # 31/31 OK (incl. notebooks)
node tests/validate_wave8.js           # 20/20 OK (stub DOM olas 1-8,
                                       # escenario TIPS JS == Python)
.venv/bin/python tests/audit_accessibility.py
make test                              # olas 1-8 completas
node --check docs/*.js
```

Sin navegador en la VM (igual que olas 1–7): pendiente ojo humano en
render real desktop + móvil, en especial barras mensuales, tira de
16 y primera columna fija en tablas móviles.

### Límites conocidos (ola 8)

- Estacionalidad: un solo índice (SPY) y un país; medias mensuales
  con n≈34 por mes (ruido enorme, desv. ~4%); t sin corrección por
  autocorrelación ni por los efectos ya publicados que se
  seleccionaron a posteriori; efectivo al 0% penaliza a la
  estrategia estacional en épocas de tipos altos; sin impuestos.
- REITs/commodities: periodo común desde 2006 (un ciclo de tipos
  mayormente a la baja y luego subida); VNQ/DBC son proxies
  cotizados con comisiones dentro del precio; DBC fiscalidad
  especial en EE. UU. no modelada; rebalanceo anual supuesto.
- Híbridos: CWB sin GFC en Yahoo (el bloque largo lo compensa solo
  para PFF/HYG); captura mensual descriptiva; composición de CWB/
  PFF cambia con el índice; sin yield/spread actuales verificados,
  solo retorno total histórico.
- TIPS/breakeven: breakeven mezcla expectativa, prima de riesgo de
  inflación y liquidez (colapso 2008); realizada vs breakeven con
  ventanas solapadas de 10 años (166 meses ≈ pocas observaciones
  independientes); IPC CPIAUCSL sin ajuste estacional en el cálculo
  a 10 años (efecto menor a ese plazo); TIP/IEF duraciones no
  idénticas; escenario sin efecto precio ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance), como en olas
  1–7; FRED es la segunda fuente, solo para la sección XXXI
  (Shiller lo fue para la XXVI).

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 9 — internacional/emergentes, efectivo real, covered call, crédito, polish 6 (2026-12-13, solo local, sin push)

### Datos

- **Precios:** yfinance (Yahoo Finance), ajustados; caché gitignored
  `data/cache_wave9.csv` (+ `data/cache_wave9_dist.csv` con precio
  sin ajustar y distribuciones para la descomposición XXXIV).
  Corte 2026-12-11. Disponibilidad verificada al descargar: EFA
  2001-08-27, EEM 2003-04-14, AGG 2003-09-29 (limita el común
  XXXII), BIL 2007-05-30, JEPI 2020-05-21, QYLD 2013-12-12, JEPQ
  2022-05-04, HYG 2007-04-11, LQD/IEF 2002-07-30.
- **FRED:** CSV público sin clave `fredgraph.csv`, consultado
  2026-12-13, caché gitignored `data/cache_fred_wave9.csv`,
  cargador compartido nuevo `common/fred_data.py`. Series: TB3MS
  (mensual desde 1934), DTB3 (diaria desde 1954), CPIAUCSL,
  BAA10Y (desde 1986-01-02), AAA10Y (desde 1983-01-03) y OAS ICE
  BofA BAMLH0A0HYM2/BAMLC0A0CM/BAMLC0A4CBBB/BAMLH0A3HYC.
  **Licencia ICE:** fredgraph.csv solo sirve ~3 años de OAS
  (desde 2023-12-12, comprobado también con `cosd=1996`); se
  declara en sitio/README/borrador y la historia larga de crédito
  es Moody's Baa/Aaa (grado de inversión), no high yield.
  Tres peticiones separadas: mezclar frecuencias devuelve ZIP
  (ola 8) y mezclar series ICE con otras también (comprobado:
  DTB3+BAMLH0A0HYM2 devuelve ZIP; DTB3+BAA10Y y OAS entre sí, CSV).

### Análisis nuevos

- **Internacional/emergentes (XXXII, datos reales):** común
  2003-09-29→corte (5,839 sesiones, USD sin cobertura, rebalanceo
  anual 10 pb). 100% SPY 10.631×/CAGR 10.73%/vol 18.58%/DD
  −55.2%; 70/30 SPY/EFA 8.552×/9.69%/−56.8%; 60/30/10
  SPY/EFA/EEM 8.242×/9.52%/19.19%/Sharpe 0.57/−57.3%; 50% intl
  7.683×/9.19%/−58.0%; 60/40 5.879×/7.93%/Sharpe 0.76/−34.0%;
  60/40 global 5.252×/7.41%/−35.3%. Solos: EFA 4.782×/6.98%/
  vol 20.64%/DD −61.0%/beta 0.976/corr 0.878, bate a SPY 14.3%
  ventanas 3a y 0.8% a 10a; EEM 5.895×/7.95%/27.31%/−66.4%/
  beta 1.198/corr 0.815. GFC: EFA −60.2%, EEM −59.1%, SPY
  −55.2%, AGG +7.4%. Ratio EFA/SPY desde 2001: pico 1.543
  (2007-11-27) → 0.480 al corte (−68.9% relativo). EFA batió a
  SPY 9/23 años naturales, EEM 10/23. Rejilla intl 0–50%
  monótona decreciente en CAGR (testeado).
- **Efectivo/letras reales (XXXIII, FRED + datos reales):** al
  2026-11 nominal TB3MS 4.12%, inflación IPC i.a. 3.733%, real ex
  post +0.387 pp (Fisher +0.374%); DTB3 diaria 4.25% al
  2026-12-10. Desde 1948 (946 meses) real negativo 38.1% de
  meses, mediana +0.743 pp, mín −9.272 pp (1948-01), máx +6.884
  (1983-08); racha negativa más larga 62 meses. Eras (real medio
  / % meses <0): 1954–1969 +1.35/10.9%, 1970–1982 −0.15/57.1%,
  1983–2007 +1.93/15.3%, 2008–2021 −1.40/83.9%, 2022–corte
  −0.35/36.2%. Poder adquisitivo de 1 en letras (devengo
  TB3MS/12, deflactado IPC): desde 1954 1.675× (CAGR real
  +0.71%), desde 2000 0.843× (−0.63%), desde 2010 0.828×
  (−1.12%), peor DD real −23.7% (2022-10). Rodante 10a real:
  mediana +0.96% anual, negativo 36.2% de meses, mín −1.93%
  (hasta 2022-06), hoy −0.89%. BIL desde 2007: 1.317×/CAGR
  nominal 1.42%/DD −0.8%; SHY 1.430×/1.85%/−5.7%. Escenario
  Fisher JS == Python.
- **Covered call (XXXIV, datos reales):** JEPI desde 2020-05-21
  (sin GFC, declarado; hueco COVID como None) 1.930×/CAGR
  10.55%/vol 10.85%/Sharpe 0.98/DD −13.7%/beta 0.552/captura
  mensual ↑60.0%/↓53.8%, bate a SPY 2.6% ventanas 3a; SPY
  2.615×/15.79%/17.04%/−24.5%. QYLD desde 2013-12-12 2.658×/
  7.81%/14.98%/−24.8%/captura ↑50.3%/↓55.8%, bate a QQQ 0.0% a
  3a; QQQ 8.369×/17.76%/21.61%/−35.1%. JEPQ desde 2022-05-04
  CAGR 12.70% vs QQQ 16.21%. Descomposición (precio sin ajustar
  / yield 12m): QYLD 25.04→16.66 (−33.5%) con yield 13.82% y
  28.70 distribuciones acumuladas/acción; JEPI 49.94→55.23
  (+10.6%), yield 8.33%; JEPQ +3.5%, yield 13.31%. Bear 2022:
  JEPI −12.0% vs SPY −24.3%; 2023–corte JEPI +38.7% vs SPY
  +93.4%. Rejillas mezcla 0–100% monótonas en CAGR/vol.
- **Crédito (XXXV, FRED + datos reales):** al 2026-12-10 Baa
  1.56 pp (percentil 10.4 desde 1986, mediana 2.13, máx 6.16
  2008-12-04), Aaa 1.09 pp, Baa−Aaa 0.47 pp. OAS ICE (3a):
  HY 3.76 pp (percentil 97.6 de la ventana corta), IG 0.97,
  BBB 1.21, CCC 13.81. Baa >3 pp el 12.3% de días desde 1986
  (última vez 2020-06-03). ETF común desde 2007-04-11: HYG
  2.474×/CAGR 4.71%/vol 10.78%/DD −34.2%/corr SPY 0.679; LQD
  2.124×/3.90%/−25.0%/corr 0.201; IEF 1.841×/3.15%/−23.9%;
  SPY 6.992×/10.39%. GFC: HYG −32.9%, LQD −6.8%, IEF +20.2%.
  60/20/20 con HYG en bonos: CAGR 8.03%/DD −40.6%/Sharpe 0.66
  vs 60/40 7.76%/−34.0%/0.71. Forward mediano 1a por quintil
  Baa (meses desde 2007, solapado): HYG Q1 +6.75% → Q5
  +11.64%; a 3a Q1 +16.28% → Q5 +25.72%. Breakeven de impago
  HY (spread/LGD): LGD 60% → 6.267% anual; JS == Python.

### Notebooks, polish 6, borradores

- `notebooks/internacional_y_efectivo.ipynb` y
  `notebooks/covered_call_y_credito.ipynb`: sin outputs guardados,
  celdas ejecutadas contra `outputs/*.json` en `test_wave9.py`.
- Polish 6: tira de edición ampliada a 20 entradas (XXXII–XXXV),
  nav/índice actualizados, riesgos renumerados a XXXVI con 4
  límites nuevos, captions con medida de lectura (72ch), foco
  visible en canvas, números grandes sin desbordar en móvil,
  print sin tira, meta description actualizada. Sin gradientes
  ni dependencias web nuevas.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-internacional-efectivo.md`,
  `2026-12-13-covered-call.md`, `2026-12-13-spreads-credito.md`
  — cifras contra outputs/*.json, con disclaimer.
- Makefile: `make data` regenera también los 4 scripts de la ola
  9; `make test` incluye test/validate de la ola 9.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python risk/international_diversification.py --refresh
.venv/bin/python macro/cash_real_yields.py --refresh   # FRED vía curl
.venv/bin/python strategies/covered_call.py
.venv/bin/python macro/credit_spreads.py
.venv/bin/python tests/test_wave9.py   # 33/33 OK (incl. notebooks)
node tests/validate_wave9.js           # 20/20 OK (stub DOM olas 1-9,
                                       # escenarios efectivo/crédito JS == Python)
.venv/bin/python tests/audit_accessibility.py
make test                              # olas 1-9 completas, exit 0
node --check docs/*.js
```

Sin navegador en la VM (igual que olas 1–8): pendiente ojo humano
en render real desktop + móvil, en especial tira de 20 entradas.

### Límites conocidos (ola 9)

- Internacional: una sola muestra dominada por el ciclo alcista
  de EE. UU. y el dólar; EFA/EEM son proxies cotizados con
  comisiones y retenciones dentro del precio, sin cobertura de
  divisa; composición por país/sector cambiante; el común lo
  limita AGG (2003-09), no EEM. Que diversificar costara no
  prueba que sobre: punto de partida y valoraciones importan.
- Efectivo: real ex post aproximado (letra de hoy contra
  inflación de los últimos 12 meses, no la de los próximos 3);
  devengo TB3MS/12 simplificado, sin reinversión exacta ni
  impuestos (el interés tributa: real neto peor); IPC
  CPIAUCSL; BIL/SHY con comisión y algo de duración.
- Covered call: JEPI (2020) y JEPQ (2022) sin GFC ni bear largo;
  su Sharpe no está probado en crisis sistémica. Descomposición
  precio/distribuciones de yfinance (sin separar devolución de
  capital); sin impuestos, que suelen castigar la distribución;
  captura mensual descriptiva.
- Crédito: OAS ICE BofA solo ~3 años por licencia en FRED — los
  percentiles OAS son de ventana corta y no comparables con la
  historia Moody's; Baa/Aaa es grado de inversión, no HY.
  Forward por quintiles solapado y solo desde 2007 (meses con
  ETF), descriptivo. Breakeven spread/LGD sin efecto precio,
  recuperación variable ni correlación de impagos.
- Un solo proveedor de precios (Yahoo vía yfinance), como en olas
  1–8; FRED es la segunda fuente (XXXIII y XXXV).

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 10 — regímenes de inflación y dólar, prima de volatilidad, convexidad/inmunización, polish 7 (2026-12-13, solo local, sin push)

### Datos

- **Precios:** yfinance (Yahoo Finance), ajustados; caché gitignored
  `data/cache_wave10.csv`. Corte 2026-12-11. Disponibilidad
  verificada al descargar: DX-Y.NYB (DXY ICE) 1971-01-04,
  ^VIX 1990-01-02, SPY 1993-01-29, EFA 2001-08-27, IEF/TLT
  2002-07-30, EEM 2003-04-14, TIP 2003-12-05, GLD 2004-11-18,
  DBC 2006-02-06, UUP 2007-03-01, BIL 2007-05-30,
  SVXY/UVXY 2011-10-04.
- **FRED:** CSV público sin clave `fredgraph.csv`, consultado
  2026-12-13, caché gitignored `data/cache_fred_wave10.csv`,
  cargador nuevo `common/fred_wave10.py` (diarias y mensual en
  peticiones separadas). Series: CPIAUCSL (IPC, mensual, al
  2026-11), DTWEXBGS (dólar amplio, al 2026-12-04), DGS2/5/10/30
  y DFII5/10/30 (curvas nominal y real TIPS, última fecha común
  2026-12-10).

### Qué se construyó

- **XXXVI Regímenes de inflación** (`macro/inflation_regimes.py`):
  IPC interanual 3.73% al 2026-11 (moderado 2–4%; máx. histórico
  14.59% en 1980-03; >6% el 15.4% de meses desde 1948). Bloque
  común 2007-06 → 2026-11 (232 meses; régimen con IPC rezagado un
  mes): baja <2% (97 m) SPY real +21.7% anualizado (media mensual
  ×12), TLT −4.1%; moderada (97 m) GLD real +16.8%, TLT +10.0%;
  alta 4–6% (22 m) SPY real −17.9%; muy alta >6% (16 m,
  2021-11 → 2023-02) SPY −13.8%, IEF −17.6%, TLT −30.4%,
  TIP −14.3%, BIL −4.9%, GLD −4.2%, DBC +3.9% real. Forward 12m
  mediano tras >6%: SPY +11.5%, TLT −10.5% (solapado). Corr.
  mensual SPY-IPC −0.15, BIL-IPC +0.30. Escenario Fisher con
  nominal = media BIL en régimen moderado (2.3%); JS == Python.
- **XXXVII Dólar DXY** (`macro/dollar_regimes.py`): DXY 105.51 al
  2026-12-11, percentil 78.7 desde 1971, máx. 164.72
  (1985-02-25), mín. 71.33 (2008-04-22), −35.9% desde el máximo,
  +4.96% i.a. al cierre mensual 2026-11 (mes parcial excluido);
  dólar amplio FRED 124.59, percentil 96.9 (2026-12-04). Mayor
  subida 12m +29.8% hasta 1981-07, mayor caída −28.3% hasta
  1986-02. Régimen por DXY i.a. rezagado, bloque común
  2007-04 → 2026-11: débil (52 m) DBC +27.5% anualizado,
  GLD +17.5%; estable (125 m) SPY +14.5%; fuerte (59 m)
  DBC −6.8%, EEM +6.1%. Betas mensuales vs ΔDXY: EEM −1.773,
  EFA −1.535, DBC −1.194, GLD −1.037, SPY −0.925, TLT −0.174,
  UUP +0.996 (corr. diaria UUP-DXY 0.927; múltiplos 1.47× vs
  1.26× desde 2007). Escenario impacto = beta × shock; JS ==
  Python.
- **XXXVIII Prima de volatilidad a fondo** (`risk/vol_premium_deep.py`):
  desde 1993-03, prima ex post VIX − RV futura SPY por horizonte:
  5 ses. mediana +5.40 pp (positiva 81.7%, peor −94.8 el
  2020-03-10), 10 ses. +4.64 (82.6%), 21 ses. +4.38 (83.0%, peor
  −66.5 el 2020-02-19, varianza mediana +113.6 pp²), 42 ses.
  +4.10 (81.8%), 63 ses. +3.96 (79.6%, peor −51.9 en 2008-09).
  Por quintil de VIX: Q1 prima mediana +3.16 pp, Q5 +7.02 pp con
  SPY forward 21 ses. mediano +2.94%. Al corte VIX 23.25
  (percentil 76.4), RV21 pasada 26.95%. SVXY desde 2011-10-04:
  4.90×, CAGR 11.03%, vol 54.9%, DD −95.2%, peor día −83.0%
  (2018-02-06 según Yahoo; −1x hasta feb-2018, −0.5x después),
  sube el 58.6% de días. UVXY: múltiplo exacto ≈4e-11, CAGR
  −79.23%. SPY mismo periodo 8.15×. Escenario prima según RV
  supuesta (vol y varianza); JS == Python.
- **XXXIX Convexidad e inmunización** (`macro/bond_convexity_immunization.py`,
  MODELO etiquetado con rendimientos reales FRED): al 2026-12-10
  nominal 2a 4.78 / 5a 4.78 / 10a 4.93 / 30a 5.30%, real TIPS
  5a 2.64 / 10a 2.80 / 30a 3.18%, breakeven 10a 2.13 pp. Bonos
  par hipotéticos: duración modificada 1.87 / 7.75 / 14.86,
  convexidad 5.3 / 75.4 / 332.4, DV01 por 100 0.019 / 0.078 /
  0.149. Shock +200 pb: 30a exacto −24.09% vs duración sola
  −29.72% vs duración+convexidad −23.07%; −200 pb exacto
  +37.72%. Inmunización pasivo cero 10a PV 100 (nominal 161.81):
  barbell ceros 2a+30a con 71.43%/28.57% del PV, duración 10.0,
  convexidad 243.5 vs 99.9 bullet; superávit paralelo +100 pb
  +0.651, −100 pb +0.804, +200 pb +2.231, −200 pb +3.804 por 100;
  giros: empinamiento −5.671, aplanamiento +8.126, solo 30a
  +100 pb −7.054. Aproximación JS == Python.

### Notebooks, polish 7, borradores

- `notebooks/inflacion_y_dolar.ipynb` y
  `notebooks/prima_vol_y_convexidad.ipynb`: sin outputs guardados;
  celdas ejecutadas contra `outputs/*.json` en `test_wave10.py`.
- Polish 7: tira de edición ampliada a 24 entradas (XXXVI–XXXIX),
  nav/índice actualizados, riesgos renumerados a XL con 4
  límites nuevos, tablas con scroll enfocable (`tabindex=0` en
  las tablas nuevas), números grandes de la ola 10 sin desbordar
  en móvil, print sin tira, meta description actualizada. Sin
  gradientes ni dependencias web nuevas. Gráficas de una sola
  unidad por eje (umbrales IPC 2/6%, extremos DXY).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-inflacion-dolar.md`,
  `2026-12-13-prima-volatilidad.md`,
  `2026-12-13-convexidad-inmunizacion.md` — cifras contra
  outputs/*.json, con disclaimer.
- Makefile: `make data` regenera también los 4 scripts de la ola
  10; `make test` incluye test/validate de la ola 10.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/inflation_regimes.py --refresh  # yfinance + FRED vía curl
.venv/bin/python macro/dollar_regimes.py
.venv/bin/python risk/vol_premium_deep.py
.venv/bin/python macro/bond_convexity_immunization.py
.venv/bin/python tests/test_wave10.py   # incl. notebooks
node tests/validate_wave10.js           # stub DOM olas 1-10,
                                       # escenarios ola 10 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                              # olas 1-10 completas, exit 0
node --check docs/*.js
```

Sin navegador en la VM (igual que olas 1–9): pendiente ojo humano
en render real desktop + móvil, en especial tira de 24 entradas.
Sin push (instrucción de la ola 10): todo queda en local.

### Límites conocidos (ola 10)

- Inflación: el bloque ETF empieza en 2007; el régimen >6% son
  16 meses de 2021–2023, no los setenta. Régimen con IPC rezagado
  un mes (el IPC se publica a mitad del mes siguiente: ni así es
  operable en tiempo real exacto). Medias mensuales anualizadas
  (×12), no CAGR; forward solapado descriptivo. DBC es futuros
  (spot + roll + colateral), no materia prima física.
- Dólar: DXY es cesta de 6 divisas (57.6% euro), no el dólar
  amplio; percentiles muy distintos al corte (79 vs 97). Betas
  mensuales medias históricas inestables; el impacto de un shock
  por crisis no es la beta media. Bloque de activos desde 2007,
  mes en curso excluido.
- Prima de volatilidad: ex post con RV futura (no observable al
  vender); RV con cierres diarios; VIX del S&P 500 a 30 días
  naturales ≈ 21 sesiones. SVXY/UVXY cambiaron apalancamiento en
  feb-2018 (−1x→−0.5x, 2x→1.5x) y el peor día SVXY (−83.0% el
  2018-02-06) es según Yahoo ajustado. Sin costes de opciones ni
  de futuros en el escenario.
- Convexidad/inmunización: MODELO etiquetado — bonos hipotéticos
  par/cero a rendimientos FRED del corte, cupón anual, sin
  impuestos, costes ni rebalanceo; la inmunización clásica solo
  protege ante shocks paralelos y exige rebalancear (la duración
  deriva). Rendimientos reales de partida, precios de modelo.
- Un solo proveedor de precios (Yahoo vía yfinance), como en olas
  1–9; FRED es la segunda fuente (XXXVI, XXXVII, XXXIX).

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 11 — desempleo/recesión, vivienda, sentimiento, deuda de margen FINRA, polish 8 (2026-12-13, solo local, sin push)

### Datos

- **FRED:** CSV público sin clave `fredgraph.csv`, consultado
  2026-12-13, caché gitignored `data/cache_fred_wave11.csv`,
  cargador nuevo `common/fred_wave11.py`. Mensuales UNRATE,
  PAYEMS, SAHMREALTIME, USREC (al 2026-11), HOUST, PERMIT,
  UMCSENT (al 2026-10: rezago de publicación, declarado);
  semanales ICSA (al 2026-12-05) y MORTGAGE30US (al 2026-12-10).
  El CSV multi-serie de FRED agotó el timeout (curl exit 28 con
  3 y con 7 series); una petición por serie responde en ~10 s:
  el cargador pide serie a serie. SPY de la caché ola 10
  (corte 2026-12-11, mes parcial excluido en forwards).
- **FINRA:** margin statistics, XLSX público gratuito
  (`finra.org/sites/default/files/2021-03/margin-statistics.xlsx`,
  saldos en $ millones), consultado 2026-12-13, caché gitignored
  `data/cache_finra_margin.csv`; parseo con stdlib (zip+xml, sin
  openpyxl ni dependencia nueva). 359 meses, 1997-01 → 2026-11.
  La columna de saldos libres en cuentas de margen tiene huecos
  hasta 2010-01 (157 meses): la serie web lleva nulls ahí.

### Qué se construyó

- **XLI Desempleo/recesión** (`macro/recession_indicators.py`):
  paro 4.0% al 2026-11 (percentil 18.4 desde 1948; máx. 14.8%
  2020-04), Sahm −0.03 pp (umbral 0.50, distancia 0.53 pp),
  solicitudes 4s 191.8k (percentil 1.1; máx. 5,288k 2020-04),
  nóminas −6k en el mes, +47.0k/mes media 3m vs +63.3k 12m.
  14 episodios Sahm ≥0.50 desde 1959, 12 con recesión NBER en
  ±6 meses; falsas alarmas 1976-11 (0.50) y 2024-07→09 (0.57).
  Paro mediano en recesión 5.9% vs expansión 5.4%. SPY +12m
  mediano con Sahm en alerta +15.52% (58 meses solapados,
  72.4% positivos) vs +14.21% sin alerta. Escenario paro
  sostenido → Sahm aprox. (base 4.133%); JS == Python.
- **XLII Vivienda** (`macro/housing_starts.py`): inicios 1,309k
  SAAR al 2026-10 (+2.8% i.a., percentil 34.3), permisos 1,297k
  (−8.5% i.a., percentil 41.1); máximo histórico 2,494k en
  1972-01 (no 2006), valle 478k en 2009-04, hoy −47.5% bajo el
  pico. Hipoteca 30a 7.23% al 2026-12-10 (percentil 50.4; máx.
  18.63% 1981-10) → cuota modelo $680.82/mes por 100k. Corr.
  permisos-inicios i.a. 0.916 contemporánea, 0.782 rezago 3m;
  inicios i.a. vs Δ12m hipoteca −0.402. SPY +12m mediano con
  inicios i.a. ≥0: +15.29% (235 m) vs <0: +13.72% (160 m).
- **XLIII Sentimiento** (`macro/consumer_sentiment.py`): UMCSENT
  48.0 al 2026-10 (percentil 0.3 desde 1978; mediana 87.5; mín.
  44.8 en 2026-05; máx. 112.0 en 2000-01), 15 meses seguidos
  <60 (solo 6.8% de meses desde 1978), −5.6 puntos i.a. Forward
  SPY +12m mediano por régimen rezagado: <60 +20.01% (24 m,
  91.7% positivos), 60–80 +16.60% (110 m), 80–100 +12.53%
  (211 m), >100 +11.65% (50 m). Corr. vs paro −0.264, vs SPY
  i.a. +0.218, Δ12m vs SPY i.a. +0.415.
- **XLIV Margen FINRA** (`macro/margin_debt.py`): saldo deudor
  $1,360.7 mil M al 2026-11 (+12.1% i.a., −6.4% en 3m, −9.4%
  bajo el máximo $1,502.1 mil M de 2026-06; percentil nivel
  98.3, i.a. 44.7), efectivo libre $427.1 mil M, neto $933.6
  mil M. Corr. margen i.a. vs SPY i.a. 0.802. Peor caída desde
  máximo −54.6% (2002-09); i.a. extremo +80.5% (2000-03) y
  −47.1% (2009-02). SPY +12m mediano: margen i.a. <0 +16.08%
  (104 m), 0–20% +13.87% (113 m), ≥20% +10.54% (117 m).
  Escenario variación → nivel implícito; JS == Python.

### Notebooks, polish 8, borradores

- `notebooks/recesion_y_vivienda.ipynb` y
  `notebooks/sentimiento_y_margen.ipynb`: sin outputs guardados;
  celdas ejecutadas contra `outputs/*.json` en `test_wave11.py`.
- Polish 8: tira de edición ampliada a 28 entradas (XLI–XLIV),
  nav/índice actualizados, riesgos renumerados a XLV con 4
  límites nuevos, foco visible en sliders, readout con altura
  mínima, tablas nuevas con scroll enfocable, print sin tira,
  meta description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recesion-vivienda.md`,
  `2026-12-13-sentimiento-margen.md` — cifras contra
  outputs/*.json, con disclaimer.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 11; `make test` incluye test/validate de la ola 11.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/recession_indicators.py --refresh  # FRED serie a serie
.venv/bin/python macro/housing_starts.py
.venv/bin/python macro/consumer_sentiment.py
.venv/bin/python macro/margin_debt.py --refresh           # FINRA XLSX
.venv/bin/python tests/test_wave11.py   # incl. notebooks
node tests/validate_wave11.js           # stub DOM olas 1-11,
                                        # escenarios ola 11 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-11 completas, exit 0 (510 OK)
node --check docs/*.js
```

Sin navegador en la VM (igual que olas 1–10): pendiente ojo
humano en render real desktop + móvil, en especial tira de 28
entradas. Sin push (instrucción de la ola 11): todo queda en
local. Sin dinero ni publicación social.

### Límites conocidos (ola 11)

- Recesión: USREC/NBER se fecha ex post; Sahm en tiempo real
  usa paro revisado (SAHMREALTIME aproxima el tiempo real, no
  es vintage ALFRED). Episodios contiguos con ventana ±6 meses
  elegida a priori; otra ventana cambia el conteo de falsas
  alarmas. Forward solapado descriptivo.
- Vivienda: HOUST/PERMIT SAAR revisables y ruidosos (clima,
  permisos ≠ obra terminada); cuota modelo sin impuestos,
  seguros, precio ni entrada. Hipoteca Freddie Mac semanal,
  no tipo efectivo pagado.
- Sentimiento: Michigan mensual solo desde 1978 (antes
  trimestral); régimen <60 son 24 meses forward solapados de
  pocas crisis: el «contrarian» puede ser esos episodios, no
  una ley. Encuesta, no gasto observado.
- Margen: nominal sin deflactar ni escalar por capitalización
  o PIB (el nivel «récord» crece con el mercado); FINRA publica
  con ~3 semanas de rezago y solo cuentas de clientes de
  firmas FINRA (no todo el apalancamiento: faltan derivados,
  prime brokerage, etc.). Saldos libres con huecos pre-2010.
- Precios SPY de un solo proveedor gratuito (Yahoo vía
  yfinance, caché ola 10); FRED y FINRA son fuentes oficiales
  adicionales.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza
rentabilidad futura.

## Ola 12 — prima por plazo/curva, prima de riesgo CAPE/Gordon, small/value en vivo, shock petrolero, polish 9 (2026-12-13, solo local, sin push)

### Datos

- **FRED:** CSV público sin clave `fredgraph.csv`, consultado
  2026-12-13 serie a serie (multi-serie agota timeout, ola 11),
  caché gitignored `data/cache_fred_wave12.csv`, cargador nuevo
  `common/fred_wave12.py`. T10Y2Y/T10Y3M al 2026-12-11,
  THREEFYTP10 (prima por plazo ACM) al 2026-12-04, DGS10/DGS2/
  DFII10 al 2026-12-10, DCOILWTICO (WTI spot) al 2026-12-08,
  USREC mensual. Rezagos de publicación declarados en el sitio.
- **Shiller:** caché ola 7; reverificado 2026-12-13 descargando
  `ie_data.xls` a /tmp: el archivo público sigue terminando en
  2023-09 (CAPE) y 2023-06 (E/D). No se finge CAPE actual.
- **yfinance:** SPY/IWM/IWD/IWF/XLE ajustado, caché gitignored
  `data/cache_wave12.csv`, mensual al 2026-11 (parcial excluido);
  distribuciones SPY TTM + cierre sin ajustar, caché gitignored
  `data/cache_spy_payout.csv`, corte 2026-12-11. Sin buyback
  yield: ninguna fuente gratuita verificada en el repo.

### Qué se construyó

- **XLV Prima por plazo** (`macro/term_premium_curve.py`):
  10a−2a +0.14 pp, 10a−3m +0.51 pp al 2026-12-11. Descomposición
  ACM al 2026-12-04: 10a 5.01% = expectativas 4.105% + prima
  0.90% (percentil 58.2, mediana histórica 0.75%, negativa el
  12.8% de días, mín. −0.66% 2020-08-04, máx. 2.52% 1992-04-23).
  Episodios inversión media mensual <0 (huecos ≤3m fusionados):
  10a−3m 6 episodios desde 1982, 5 con recesión NBER en 24m,
  adelanto mediano 10m (rango 1–17); 2022-11→2025-08, 30 meses
  invertido (el más largo), falsa alarma en ventana 24m.
  10a−2a 8 episodios, falsas 1998 y 2022, adelanto mediano
  15.5m (5–23). Corr. prima–10a mensual 0.936. Escenario prima
  → 10a implícito; JS == Python.
- **XLVI Prima de riesgo** (`valuation/equity_risk_premium.py`):
  SPY D/P 1.075% TTM (distribuciones $7.583 / cierre $705.29 al
  2026-12-11; mediana histórica Shiller 4.22%) contra DGS10
  4.93% y DFII10 real 2.80% (breakeven 2.13 pp) al 2026-12-10.
  Gordon: g* para igualar al bono 3.855%, para prima 3 pp
  6.855%; prima a g=4% +0.145 pp, a g=5% +1.145 pp. CAPE
  detenido 30.8 (2023-09, percentil 94.8, mediana 16.5, máx.
  44.2 en 1999-12). Forward real +10a por quintil 1/CAPE:
  Q1 caro +4.15% anual mediano → Q5 barato +10.64% (1,593 meses
  solapados, corr. 0.53). Escenario g; JS == Python.
- **XLVII Small/value en vivo** (`strategies/small_value_live.py`):
  común 2000-05-31→2026-11-30 (319 meses). Múltiplos SPY 8.19×
  (CAGR 8.26%, vol 15.0%, DD mensual −50.8%), IWM 8.09× (8.21%,
  19.9%), IWD 8.11× (8.22%), IWF 7.11× (7.68%). Ratio IWM/SPY
  98.8, −44.7% bajo pico 178.6 de 2011-03, DD relativo −48.6%;
  IWD/IWF 114.1, −51.9% bajo pico 237.1 de 2006-12, DD relativo
  −65.3% (valle 2025-10). Rodante 3a hoy IWM −1.85 pp/año
  (positivo 40.3% de 283 ventanas), IWD +3.49 (30.4%). Eras:
  2000s +4.92/+6.59 pp, 2010s −1.62/−3.64, 2020–2026
  −4.96/−2.68. Mezcla IWM/SPY sin costes: vol sube con el peso,
  CAGR casi plano. Escenario peso; JS == Python.
- **XLVIII Shock petrolero** (`macro/oil_shock.py`): WTI $84.21
  al 2026-12-08 (percentil 83.5, máx. $145.31 2008-07-03, mín.
  diario −$36.98 2020-04-20, −42.0% vs máximo); mensual al
  2026-11, 335 meses comunes con SPY/XLE. Spike >15% mensual:
  22 meses, SPY mismo mes mediano +3.03% (77.3% positivos),
  +12m +15.68%; XLE mismo mes +10.44% (+6.67 pp sobre SPY),
  90/10 +3.80%. Spike >25%: 4 meses. Peor decil SPY: XLE
  −9.56% mediano. Corr. petróleo–SPY 0.258, petróleo–XLE 0.567,
  SPY–XLE 0.574. 90/10 CAGR 8.70% vs SPY 8.44%, DD −50.1% vs
  −50.8%. Segundo spike mayor 2026-03 (+53.6% WTI, SPY −4.9%,
  XLE +10.3%). Escenario shock → bucket; JS == Python.

### Notebooks, polish 9, borradores

- `notebooks/prima_plazo_y_riesgo.ipynb` y
  `notebooks/small_value_y_petroleo.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave12.py`.
- Polish 9: tira de edición ampliada a 32 entradas (XLV–XLVIII),
  nav/índice actualizados, riesgos renumerados a XLIX con 4
  límites nuevos, medida de lectura en intros, readout sin
  desbordar, reduced-motion, tablas nuevas con scroll enfocable,
  print sin tira, meta description actualizada. Sin gradientes
  ni dependencias nuevas. Gráficas de una sola unidad por eje
  (1/CAPE % y D/P % en XLVI).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-prima-plazo-riesgo.md`,
  `2026-12-13-small-value-petroleo.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 12; `make test` incluye test/validate de la ola 12.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/term_premium_curve.py --refresh  # FRED serie a serie
.venv/bin/python strategies/small_value_live.py --refresh # yfinance
.venv/bin/python valuation/equity_risk_premium.py --refresh
.venv/bin/python macro/oil_shock.py
.venv/bin/python tests/test_wave12.py   # 27 OK, incl. notebooks
node tests/validate_wave12.js           # stub DOM olas 1-12,
                                        # escenarios ola 12 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-12 completas, exit 0 (560 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–11): pendiente ojo
humano en render real desktop + móvil, en especial tira de 32
entradas. Sin push (aprobación expirada; el coordinador agrupa
pushes tras aprobación de Eduardo): todo queda en local, en cola.
Sin dinero ni publicación social.

### Límites conocidos (ola 12)

- Prima por plazo: estimación de modelo ACM, no observable;
  otro modelo da otra descomposición. Episodios sobre media
  mensual con fusión de huecos ≤3m y ventana de falsa alarma de
  24m elegidas a priori; otra ventana cambia el conteo. NBER
  ex post. T10Y3M empieza en 1982, T10Y2Y en 1976.
- Prima de riesgo: Gordon traslada la pregunta a g (no
  observable); D/P TTM de SPY no es D1/P exacto ni incluye
  buyback yield; CAPE detenido en 2023-09. Forward por quintil
  solapado: la década, no el año.
- Small/value: ETF proxy con beta de mercado y cambios de
  composición, mensual (DD intra-mes peor), mezcla sin costes ni
  impuestos; común desde 2000-05 por IWM.
- Petróleo: WTI spot fin de mes sin roll de futuros ni precio
  al consumidor; XLE es renta variable energética con corr.
  0.57 con SPY; spikes son 22 meses de regímenes mezclados
  (demanda y oferta), forward solapado descriptivo.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED y
  Shiller son fuentes adicionales.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 13 — amplitud laboral, SLOOS, equiponderado, cobre/oro (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED
  LNS12300060, CIVPART, JTSQUR, JTSJOR, CES0500000003, ECIALLCIV,
  DRTSCILM, DRTSCIS, BUSLOANS, USREC, DGS10 responden en
  fredgraph.csv sin clave; GOLDAMGBD228NLBM (oro LBMA) FALLA
  (serie retirada), así que el oro de LII es GC=F de yfinance,
  etiquetado futuro continuo. yfinance RSP (desde 2003-05-01),
  HG=F y GC=F (desde 2000-08-30) verificados; el mes parcial
  2000-08 de los futuros se excluye (común desde 2000-09).
- **FRED serie a serie** (`common/fred_wave13.py`, caché gitignored
  `data/cache_fred_wave13.csv`); yfinance RSP/SPY/HG=F/GC=F en
  `data/cache_wave13.csv`. Sin datos fabricados: pivotes dentro del
  espíritu pedidos (RSP vs SPY en vez de payout/NOBL ya cubierto;
  cobre/oro en vez de REITs ya cubiertos en ola 8).

### Qué se construyó

- **XLIX Amplitud laboral** (`macro/labor_breadth.py`): EPOP 25–54
  80.7% al 2026-11-30 (percentil 93.7 desde 1948, máx. 81.9%
  2000-04, +0.3 pp vs feb-2020); participación 61.8% (pct 39.5,
  −1.5 pp); quits 2.1% al 2026-10 (−0.9 pp bajo pico 3.0%
  2021-11), vacantes 4.6% (−2.9 pp bajo 7.5% 2022-03); salario
  medio +2.97% i.a., ECI +3.37% i.a. Lead-lag quits→salario:
  corr. 0.628 contemporánea, máx. 0.811 a 12 meses; ECI 0.658 y
  0.771 a 3T. Buckets quits: salario forward 12m mediano 2.09%
  (<2%) → 4.66% (2.5–3%). Escenario quits; JS == Python.
- **L SLOOS** (`macro/sloos_credit.py`): neto +1.7% grandes/
  medianas al 2026-10-01 (percentil 53.1 desde 1990, mediana
  0.0%, máx. 83.6% 2008-10), +5.1% pequeñas; crédito C&I +11.6%
  i.a. al 2026-11. Episodios ≥20% (hueco 1T fusionado): 6, solo
  3 con recesión NBER en 8T (1990, 2000, 2008); 1998 y 2022–23
  sin recesión detrás, 2020 endureció tras el inicio. Corr.
  endurecimiento–crédito i.a. 0.023 contemporánea, −0.776 a 4T
  (−0.795 a 5T). Bucket >30%: crédito forward 4T mediano −4.51%,
  recesión en 8T el 48.1% de trimestres (solapado). Escenario
  endurecimiento; JS == Python.
- **LI Equiponderado** (`strategies/equal_weight_concentration.py`):
  común 2003-05-31→2026-11-30 (282 meses). RSP 11.15× (CAGR
  10.81%, vol 16.4%, DD mensual −55.6%) vs SPY 11.59× (10.99%,
  14.4%, −50.8%). Ratio 96.2, −24.0% bajo pico 126.7 de 2014-06,
  DD relativo −30.2% (valle 2026-09). Exceso por era +2.57
  (2003–09), −0.37 (2010s), −2.50 pp/año (2020–26). Rodante 3a
  −2.55 pp/año (positivo 44.9%), exceso 12m +6.53%. Reversión:
  corr(pasado, forward) 0.063; cuartil líder forward +1.25%
  mediano (66.2% positivo) vs rezagado −0.63% (46.2%). Mezcla
  RSP sin costes: vol/DD suben con peso, CAGR casi plano.
  Escenario peso; JS == Python.
- **LII Cobre/oro** (`macro/copper_gold_ratio.py`): mensual
  2000-09-30→2026-11-30 (315 meses). Ratio ×1000 1.490
  (percentil 6.0, máx. 5.784 en 2006-05, mín. 1.144 en 2026-02),
  +22.3% en 12m; DGS10 media mensual 4.97% (+0.87 pp en 12m).
  Corr. niveles 0.428, cambios 12m 0.502 contemporánea; por era
  cambios 0.717/0.720/0.272 y niveles 2020s −0.380. Rodante 36m
  hoy 0.595 (mediana 0.740, negativa 7.1%). Forward: subida
  >20% (60 meses) → 10a forward 12m mediano +0.10 pp, falsa
  señal 42.1%; caída <−20% falsa 51.7%. Escenario cambio ratio;
  JS == Python.

### Notebooks, polish 10, borradores

- `notebooks/amplitud_laboral_y_sloos.ipynb` y
  `notebooks/equiponderado_y_cobre_oro.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave13.py`.
- Polish 10: tira de edición ampliada a 36 entradas (XLIX–LII),
  nav/índice actualizados, riesgos renumerados a LIII con 4
  límites nuevos, primeras columnas de tabla sin partir,
  reduced-motion, tablas nuevas con scroll enfocable, print sin
  tira, meta description actualizada. Sin gradientes ni
  dependencias nuevas. Gráficas de una sola unidad por eje.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-amplitud-laboral-sloos.md`,
  `2026-12-13-equiponderado-cobre-oro.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 13; `make test` incluye test/validate de la ola 13.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/labor_breadth.py --refresh   # FRED serie a serie
.venv/bin/python macro/sloos_credit.py
.venv/bin/python strategies/equal_weight_concentration.py --refresh # yfinance
.venv/bin/python macro/copper_gold_ratio.py
.venv/bin/python tests/test_wave13.py   # 25 OK, incl. notebooks
node tests/validate_wave13.js           # stub DOM olas 1-13,
                                        # escenarios ola 13 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-13 completas, exit 0 (608 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–12): pendiente ojo
humano en render real desktop + móvil, en especial tira de 36
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 13)

- Laboral: JOLTS desde 2000 (muestra corta, ciclo COVID
  dominante); AHE sesgado por composición; el suavizado
  interanual infla el rezago aparente quits→salario; EPOP
  ignora horas/calidad; participación mezcla envejecimiento.
- SLOOS: encuesta trimestral desde 1990 (pocos ciclos), % neto =
  dirección no magnitud, no separa oferta/demanda; NBER ex post;
  umbral 20% y ventana 8T elegidos a priori.
- Equiponderado: RSP desde 2003 (sin dot-com), sesgo a tamaño
  medio y rebalanceo trimestral; proxy de concentración, no
  medida pura; mensual, mezcla sin costes ni impuestos.
- Cobre/oro: futuros continuos con roll (no spot), oro responde
  a tipos reales/dólar; corr. de niveles con tendencia
  sospechosa; forward solapado descriptivo, buckets con pocos
  regímenes independientes.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 14 — hogares, manufactura sin ISM, carry del peso, VVIX/SKEW (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED TDSP,
  MDSP, DRSFRMACBS, DRCLACBS, HHMSDODNS (hipotecas 1-4 familias
  de hogares, Z.1, millones USD), DSPI, HDTGPDUSQ163N, USREC,
  IPMAN, TCU, CUMFNS, DGORDER, IR3TIB01MXM156N/IR3TIB01USM156N,
  IRLTLT01MXM156N/IRLTLT01USM156N y DEXMXUS responden en
  fredgraph.csv sin clave; **NAPM (ISM) FALLA (serie retirada)**,
  así que LV usa IPMAN/TCU/DGORDER como proxies etiquetados, sin
  fingir un ISM ni EPS. yfinance ^VVIX (desde 2007-01-03), ^SKEW
  y ^VIX (desde 1990), SPY y MXN=X verificados.
- **FRED serie a serie** (`common/fred_wave14.py`, caché
  gitignored `data/cache_fred_wave14.csv`); yfinance en
  `data/cache_wave14.csv`. Sin datos fabricados.

### Qué se construyó

- **LIV Hogares** (`macro/household_balance_sheet.py`): TDSP
  11.11% al 2026-04-01 (percentil 22.1 desde 2005, máx. 15.85%
  2007-10), MDSP 5.83%, deuda/PIB 67.57% (percentil 2.3),
  hipoteca/ingreso 58.43% al 2026-07-01 (máx. 99.88% 2007-07,
  historia desde 1959 por DSPI). Morosidad hipotecaria 1.81%
  (percentil 18.9) y tarjetas 2.62% (28.3). Recesiones desde
  1991 (primer mes de contracción NBER): pico hipotecario tras
  el inicio en 2 de 3 (GFC 3.68% → 11.48% a +8T); corr. cambio
  4T tarjetas–recesión 0.371 contemporánea, 0.284 a 8T forward.
  Buckets tarjetas no monótonos: 3.5–4.5% → recesión en 8T el
  43.2%; >4.5% solo 5 trimestres (GFC, recesión ya encima) →
  20.0%. Escenario morosidad; JS == Python.
- **LV Manufactura** (`macro/manufacturing_cycle.py`): IPMAN
  +1.97% i.a. al 2026-10-31 (percentil 48.3), TCU 76.8%
  (percentil 22.3, mediana 79.7%), CUMFNS 77.1%, DGORDER +10.52%
  i.a. media 3m. Común con SPY 1993-01→2026-10 (406 meses,
  macro rezagada 1 mes): corr. contemporánea 12m 0.544, forward
  −0.053, máxima a rezago −3 meses (0.589, SPY adelanta).
  Buckets: contracción <−5% (25 meses) SPY +12m mediano
  +20.57% vs expansión >+3% +13.42%. TCU tampoco separa.
  Escenario IPMAN; JS == Python.
- **LVI Carry MXN** (`macro/mxn_carry.py`): diferencial 3m
  2.69 pp al 2026-10-31 (MX 6.81%, US 4.12%; percentil 5.0
  desde 1997, mediana 5.57 pp, máx. 35.03 pp 1998-09),
  diferencial largo 4.12 pp, USDMXN 19.73 al 2026-11-30.
  Mensual 1997-03→2026-11 (355 meses, diferencial rezagado
  1 mes, sin apalancar): 3.116×, CAGR 3.92%, vol 10.7%, DD
  −33.4% (2017-01), peor mes −16.79% (2020-03), mejor +7.17%,
  asimetría −1.18, positivo 59.4% de meses; suma log carry
  +199.5, FX −85.8. Eras CAGR 6.48% (1998–2007), 0.23%
  (2008–2019), 5.40% (2020–2026). Corr. carry–SPY 0.568;
  carry mediano −1.19% en meses SPY negativos y −3.37% en su
  peor decil (enlace XVIII). Escenario diferencial−
  depreciación; JS == Python.
- **LVII VVIX/SKEW** (`risk/vol_of_vol_skew.py`): VVIX 106.25
  (percentil 80.2, mediana 91.2, máx. 207.6 2020-03-16), SKEW
  140.92 (percentil 89.6, mediana 119.9, máx. 183.1
  2025-02-18), VIX 23.25 al 2026-12-11. Mensual: VVIX 239
  meses, SKEW 407. Corr. forward 6m VVIX 0.155, SKEW 0.054;
  con peor caída 6m ~0.02–0.03. Buckets VVIX +6m medianos
  7.50/6.28/7.49/7.78% (sin separación); peor caída mediana
  −6.46% en VVIX >120 (13 meses) vs −4.34% en <80. Escenario
  VVIX; JS == Python.

### Notebooks, polish 11, borradores

- `notebooks/balance_hogar_y_manufactura.ipynb` y
  `notebooks/carry_mxn_y_colas.ipynb`: sin outputs guardados;
  celdas ejecutadas contra `outputs/*.json` en `test_wave14.py`.
- Polish 11: tira de edición ampliada a 40 entradas (LIV–LVII),
  nav/índice actualizados, riesgos renumerados a LVIII con 4
  límites nuevos, primeras columnas de tabla sin partir,
  reduced-motion, tablas nuevas con scroll enfocable, print
  sin tira, meta description actualizada. Sin gradientes ni
  dependencias nuevas. Gráficas de una sola unidad por eje.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-hogares-manufactura.md`,
  `2026-12-13-carry-mxn-colas.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 14; `make test` incluye test/validate de la ola 14.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/household_balance_sheet.py --refresh  # FRED serie a serie
.venv/bin/python macro/manufacturing_cycle.py --refresh      # yfinance SPY
.venv/bin/python macro/mxn_carry.py
.venv/bin/python risk/vol_of_vol_skew.py
.venv/bin/python tests/test_wave14.py   # 26 OK, incl. notebooks
node tests/validate_wave14.js           # stub DOM olas 1-14,
                                        # escenarios ola 14 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-14 completas, exit 0 (657 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–13): pendiente ojo
humano en render real desktop + móvil, en especial tira de 40
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 14)

- Hogares: TDSP/MDSP y deuda/PIB desde 2005 (pocos ciclos);
  morosidad = saldos en bancos comerciales, no todo el crédito
  (faltan no bancarios); media esconde distribución; NBER ex
  post; buckets solapados y extremo con 5 trimestres.
- Manufactura: proxies, no ISM (NAPM retirado); IPMAN/TCU
  revisables con rezago de publicación; DGORDER nominal y
  volátil; forward solapado de crisis concretas; sin EPS.
- Carry: interbancario OCDE, no TIIE/Cetes tradable; sin
  costes, impuestos, forwards ni apalancamiento; aproximación
  log mensual; el diferencial puede cerrarse por recortes MX.
- VVIX/SKEW: índices CBOE vía Yahoo, no precio ejecutable de
  puts (strike/vencimiento/spread mandan); VVIX mensual desde
  2007; buckets extremos con pocos meses solapados.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 15 — fiscal, comercio/pass-through, energía limpia, bono-acción (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED
  FYFSGDA188S (déficit % PIB anual, 2025 −5.75), GFDEGDQ188S
  (deuda % PIB trimestral, 2026-04 121.19), FYFRGDA188S (ingresos
  % PIB), A091RC1Q027SBEA/FGRECPT (intereses/ingresos SAAR),
  BOPGSTB/BOPTEXP/BOPTIMP (2026-10 −120,267 millones USD), IR
  (precios de importación, desde 1982-09 con huecos tempranos y
  oct-2025 sin dato, igual que CPIAUCSL), CPIAUCSL y GDP responden
  en fredgraph.csv sin clave; también respondieron FYOINT/FGEXPND/
  IMPCH/IMPGS (no usados). yfinance XLE (1998), ICLN (2008-06-25),
  TAN (2008-04-15), SPY, IEF/TLT (2002-07-30) y AGG verificados.
  Sin pivotes: las 4 secciones salieron como se pidieron.
- **FRED serie a serie** (`common/fred_wave15.py`, caché gitignored
  `data/cache_fred_wave15.csv`); yfinance en `data/cache_wave15.csv`.
  Sin datos fabricados. IR/CPI reindexados a calendario mensual
  para que el interanual sea de 12 meses y no de 12 filas.

### Qué se construyó

- **LIX Fiscal** (`macro/fiscal_sustainability.py`): deuda total
  121.19% PIB al 2026-04-01 (percentil 97.1 desde 1966, máx.
  132.66% 2020-04), déficit 5.75% PIB en 2025 (media 7.01% desde
  2021 vs 3.45% 2015–2019), intereses/ingresos 21.79% al
  2026-07-01 (percentil 79.6, máx. 28.6% 1985-04; +8.8 pp en 5a),
  intereses/PIB 4.02%, primario proxy 1.81% PIB. Sensibilidad
  aritmética etiquetada (repricing completo, cota superior): +1 pp
  de tipo medio = +1.21% PIB/año, intereses/ingresos 28.94%.
  Escenario Δtipo; JS == Python.
- **LX Comercio/pass-through** (`macro/trade_import_prices.py`):
  balanza −120.3 mil M USD al 2026-10-31, −921.7 mil M 12m,
  −3.61% PIB (mediana −2.74%, mín. −5.77% 2005-10); importaciones
  +25.7% i.a. media 3m vs exportaciones +10.5%. Precios de
  importación +8.1% i.a. al 2026-09-30 (percentil 86.9) vs IPC
  3.73%. Común 1983-09→2026-09 (466 meses): corr. interanual
  0.655 contemporánea, máxima 0.666 a 1 mes, ~0.17 a 12m; cambios
  3m anualizados máxima contemporánea 0.721. Pendiente OLS 0.174
  (lag0) / 0.126 (lag6). Buckets: importación >6% → IPC +6m
  mediano 3.68%. Escenario inflación importada; JS == Python.
- **LXI Energía limpia vs XLE** (`strategies/clean_energy_relative.py`):
  común 2008-06-30→2026-11-30 (221 meses). XLE 2.497× (CAGR 5.09%,
  vol 27.2%, DD −64.0%) vs ICLN 0.426× (−4.53%, 30.8%, −86.2%) y
  TAN 0.195× (−8.48%, 43.6%, −94.1%); SPY 7.981×. ICLN/XLE −86.2%
  bajo pico 2021-01-31, TAN/XLE −93.5%. Eras: 2020–2021 TAN
  +58.2% anualizado; 2022–2026 XLE +21.8% vs ICLN −5.8%. Mezcla
  XLE/cesta limpia monótona en CAGR (50% limpia: 1.194×, CAGR
  0.97%, DD −66.5%), sin costes. Escenario peso; JS == Python.
- **LXII Bono-acción** (`risk/bond_equity_correlation.py`): SPY-IEF
  mensual 2002-08→2026-11 (291 meses), régimen XXXVI rezagado.
  Corr. agrupada −0.303 en inflación 2–4% (141 meses) vs +0.636 en
  >6% (16 meses 2021–2023); 60/40 +8.6% anualizado/vol 7.7% en
  moderada vs −8.9%/15.6% en muy alta. Rodante 36m +0.34 al
  2026-11-30 (percentil 83.2, mediana −0.246, máx. 0.675
  2024-12); TLT +0.413, AGG +0.434. 60/40 total 6.832× (CAGR
  8.25%, DD −29.5%). Forward tras corr. >+0.3: 60/40 +12m mediano
  +13.6% (33 meses, rebote post-2022). Escenario inflación;
  JS == Python.

### Notebooks, polish 12, borradores

- `notebooks/fiscal_y_comercio.ipynb` y
  `notebooks/energia_limpia_y_correlacion.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave15.py`. `notebooks/README.md` actualizado (olas 13–15).
- Polish 12: tira de edición ampliada a 44 entradas (LIX–LXII),
  nav/índice actualizados, riesgos renumerados a LXIII con 4
  límites nuevos, primeras columnas de tabla sin partir,
  reduced-motion, tablas nuevas con scroll enfocable, print sin
  tira, meta description actualizada. Sin gradientes ni
  dependencias nuevas. Gráficas de una sola unidad por eje.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-fiscal-comercio.md`,
  `2026-12-13-energia-limpia-correlacion.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 15; `make test` incluye test/validate de la ola 15.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/fiscal_sustainability.py --refresh  # FRED serie a serie
.venv/bin/python macro/trade_import_prices.py
.venv/bin/python strategies/clean_energy_relative.py --refresh # yfinance
.venv/bin/python risk/bond_equity_correlation.py
.venv/bin/python tests/test_wave15.py   # 22 OK, incl. notebooks
node tests/validate_wave15.js           # stub DOM olas 1-15,
                                        # escenarios ola 15 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-15 completas, exit 0 (704 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–14): pendiente ojo
humano en render real desktop + móvil, en especial tira de 44
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 15)

- Fiscal: deuda total (intra-gobierno/Fed incluidos), no solo
  público; déficit anual con etiqueta de año; sensibilidad =
  repricing instantáneo completo (cota superior), sin vencimientos,
  crecimiento nominal ni respuesta de ingresos/gasto.
- Comercio: balanza bienes+servicios; IR con huecos tempranos y
  oct-2025 sin dato; interanual suaviza e infla correlaciones;
  regresión descriptiva no causal (energía/demanda común).
- Energía limpia: proxies cotizados desde 2008 (sin burbuja solar
  2007), ICLN/TAN concentrados con cambios de índice; mezcla sin
  costes/impuestos; retorno bursátil ≠ transición física.
- Bono-acción: bloque ETF desde 2002 (sin los setenta); régimen
  >6% = 16 meses 2021–2023; corr. agrupada con meses no contiguos;
  forward solapado dominado por el rebote post-2022; 60/40 sin
  costes.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 16 — productividad, liquidez, asequibilidad, rendimientos DE/JP (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED OPHNFB
  (1947→2026-07, 122.317), ULCNFB, COMPRNFB, COMPNFB, PRS85006173
  (responde, no usado), M2SL (1959→2026-10, 23,532.8 miles M),
  WALCL (2002-12-18→2026-12-09, millones USD), WRESBAL,
  RRPONTSYD (miles M USD, 0.376 al 2026-12-11), CSUSHPISA
  (1987→2026-09), DSPI, MEHOINUSA672N (1984→2025, dólares
  constantes), MSPUS (1963→2026-07, USD), CUSR0000SEHA (1981→
  2026-11), CUSR0000SEHC (1983→2026-11), CPIAUCSL,
  IRLTLT01DEM156N (1956→2026-10)/JPM (1989→2026-10)/USM y
  IR3TIB01DEM156N/JPM (2002→2026-09, rezago)/USM responden en
  fredgraph.csv sin clave; también DGS10 (no usado, se usa el 10a
  OCDE mensual por comparabilidad). yfinance SPY verificado
  (descarga --refresh, caché ola 16). Sin pivotes: las 4 secciones
  salieron como se pidieron.
- **FRED serie a serie** (`common/fred_wave16.py`, caché gitignored
  `data/cache_fred_wave16.csv`); yfinance en `data/cache_wave16.csv`.
  Sin datos fabricados. Correcciones durante la construcción:
  MEHOINUSA672N viene en dólares constantes y se pasa a nominal
  con IPC medio anual antes de dividir por el precio nominal (sin
  eso el ratio histórico salía ~1.3 en 1984, absurdo); asof de
  WALCL/reservas/ON RRP = fecha real de la última observación, no
  fin del mes parcial; ON RRP se publica en miles de millones
  (0.38) porque en billones redondea a 0.00.

### Qué se construyó

- **LXIV Productividad** (`macro/productivity_unit_labor.py`):
  productividad +2.39% i.a. al 2026-07-01 (CAGR 5a 1.92%, 10a
  2.18%), compensación real +0.73%, nominal +4.20%, ULC +1.77%
  (percentil 39.7), IPC trimestral 4.25%. Brecha desde 1947:
  productividad 5.5× vs compensación real 3.21×, ratio 58.5
  (1973 94.4, 2000 80.1, 2019 63.6). Corr. ULC–IPC 0.811
  contemporánea y máxima en rezago 0 (314 trimestres): coincide,
  no adelanta. Buckets: ULC >4% (73T) IPC +4T mediano 5.6%;
  0–2% (98T) 2.42%. Escenario identidad con compensación nominal
  media 5a 4.4%; JS == Python.
- **LXV Liquidez** (`macro/money_liquidity.py`): M2 23.53 billones
  USD +5.89% i.a. al 2026-10-31 (percentil 40.8; máx. +26.8%
  2021-02, mín. −4.7% 2023-04, negativo solo 1.9% de meses);
  balance Fed 6.74 billones al 2026-12-09 (−24.6% vs pico 8.94 de
  2022-04; 0.89 en 2007), reservas 2.99 billones, ON RRP 0.38 mil
  M (pico 2.55 billones 2022-12). Corr. M2–SPY 12m −0.017
  contemporánea / −0.084 forward; balance–SPY −0.429 / +0.234.
  Buckets QE/QT por signo: QT (<−5%, 45m) SPY +12m mediano
  +16.81%, QE (>10%, 84m) +15.17%, 0–10% (93m) +8.18%. M2 >10%
  (30m) +6.57% contra M2 <0% (15m) +26.23%. Escenario M2;
  JS == Python.
- **LXVI Asequibilidad** (`macro/housing_affordability.py`):
  precio/ingreso 4.75 años en 2025 (percentil 59.5 desde 1984,
  mediana 4.67, máx. 5.85 en 2022, mín. 4.00 en 1985, 5.29 en
  2006, 4.96 en 2012; precio 415,400 / ingreso 87,460 USD).
  Case-Shiller +2.1% i.a. al 2026-09 vs ingreso disponible
  +5.51% (brecha −3.41 pp); real +7.8% sobre pico 2006 y +66.5%
  sobre valle 2012. Alquiler +3.03% vs OER +3.54% al 2026-11
  (brecha −0.51 pp), corr. 0.89 con máximo contemporáneo entre
  −24/+24 meses (513 meses): el suavizado borra el rezago en
  interanual; bucket brecha >1 pp no monótono (22m). Escenario
  precio→ratio; JS == Python.
- **LXVII Rendimientos internacionales**
  (`macro/international_yields.py`): 10a US 5.13% / DE 3.42% /
  JP 2.75% al 2026-10-31; diferenciales US−DE 1.71 pp (percentil
  75.9, mediana 0.37) y US−JP 2.38 pp (percentil 46.3). Cubierto
  aprox.: Bund 4.90% (−0.23 pp vs Treasury, pickup 1.49 pp),
  JGB 5.31% (+0.32 pp, base 2026-09 por rezago del corto JP).
  Buckets: diferencial DE >2 pp (151m) cambio +12m mediano
  −0.43 pp; JP >3 pp (152m) −0.30 pp. Corr. cambios 12m DE–US
  0.601, JP–US 0.526; JP negativo 5.3% de meses (2016-02 a
  2020-04). Escenario pickup; JS == Python.

### Notebooks, polish 13, borradores

- `notebooks/productividad_y_liquidez.ipynb` y
  `notebooks/asequibilidad_y_rendimientos.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave16.py`. `notebooks/README.md` actualizado (ola 16).
- Polish 13: tira de edición ampliada a 48 entradas (LXIV–LXVII),
  nav/índice actualizados, riesgos renumerados a LXVIII con 4
  límites nuevos, primeras columnas de tabla sin partir,
  reduced-motion, tablas nuevas con scroll enfocable, print sin
  tira, meta description actualizada. Sin gradientes ni
  dependencias nuevas. Gráficas de una sola unidad por eje.
  `tests/validate_wave15.js`: su check de riesgos LXIII se ajustó
  (la renumeración lo dejaba sin destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-productividad-liquidez.md`,
  `2026-12-13-asequibilidad-rendimientos.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 16; `make test` incluye test/validate de la ola 16.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/productivity_unit_labor.py --refresh  # FRED serie a serie
.venv/bin/python macro/money_liquidity.py --refresh          # yfinance SPY
.venv/bin/python macro/housing_affordability.py
.venv/bin/python macro/international_yields.py
.venv/bin/python tests/test_wave16.py   # 24 OK, incl. notebooks
node tests/validate_wave16.js           # stub DOM olas 1-16,
                                        # escenarios ola 16 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-16 completas, exit 0 (751 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–15): pendiente ojo
humano en render real desktop + móvil, en especial tira de 48
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 16)

- Productividad: brecha mezcla deflactores (IPC vs producción) y
  cobertura (sector no agrícola, compensación total vs salario);
  ULC/IPC interanuales suavizados inflan correlación; buckets
  solapados dominados por los setenta en el extremo.
- Liquidez: M2 redefinida en 2020; QE/QT por signo, no etiqueta
  oficial; balance desde 2002 (sin historia previa comparable);
  forward solapado de crisis concretas, no causalidad; reservas
  y ON RRP son stocks semanales/diarios con ruido de fin de mes.
- Asequibilidad: vivienda nueva mediana, no todo el parque;
  ingreso anual con rezago (2025) pasado a nominal con CPI-U
  (aproxima CPI-U-RS); sin hipoteca/impuestos/seguros/entrada;
  alquiler y OER suavizados, sin alquiler de mercado en tiempo
  real en FRED.
- Rendimientos: OCDE mensual (media, no cierre); cubierto =
  paridad cubierta sin base cross-currency, duración/roll,
  convexidad ni costes de renovar cobertura; corto JP con un mes
  de rezago; diferencial ancho puede seguir ancho años.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 17 — crédito al consumo, beneficios, deuda emergente, bitcoin (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED REVOLSL
  (1968→2026-10), NONREVSL/TOTALSL (1943→2026-10; total = suma
  exacta de revolving + no revolving, residuo 0), SLOAS
  (2006→2024-10, trimestral) y MVLOAS (1943→2024-10, trimestral)
  responden pero terminan en 2024Q4: se usan como proxies de
  composición con su fecha declarada, no como foto actual. DSPI,
  DRCLACBS (1987→2026-07), DRALACBS, CP/CPATAX/GDP/GDI
  (1947→2026-07, SAAR) responden en fredgraph.csv sin clave;
  también DTCTHFNM y PCE (responden, no usados). yfinance
  verificado: EMB (2007-12-19→), EMLC (2010-07-23→, limita el
  bloque común), UUP, AGG, HYG, QQQ, BTC-USD (2014-09-17→) y SPY,
  todos al 2026-12-11. Sin pivotes: las 4 secciones salieron como
  se pidieron (BTC es vol/correlación/recuperación, no repetir la
  diversificación de la sección XXI).
- **FRED serie a serie** (`common/fred_wave17.py`, caché gitignored
  `data/cache_fred_wave17.csv`); yfinance en `data/cache_wave17.csv`.
  Sin datos fabricados. Correcciones durante la construcción:
  REVOLSL salta ×2,1 en 1977-01 (redefinición) → crecimiento y
  percentiles desde 1990, no desde 1968; CP lleva ajustes IVA/CCAdj
  y CPATAX puede superarlo en algunos años → CP−CPATAX no es el
  impuesto y no se publica esa resta; % SPY positivo por bucket
  corregido a denominador sin NaN; prefijo de ids `cc-` colisionaba
  con covered call (XXXIV) → renombrado a `ccr-` en la ola 17.

### Qué se construyó

- **LXIX Crédito al consumo** (`macro/consumer_credit.py`): total
  5.224 billones USD al 2026-10-31, revolving 1.361 (+3.36% i.a.,
  percentil 32.4 desde 1990, 26.06% del total), no revolving
  3.863 (+2.67%); crédito/ingreso disponible 21.33% (máx. 25.72%
  en 2015-11, 25.63% en 2019, 24.47% en 2007). Proxies 2024Q4:
  estudiantil 1.777 billones (48.68% del no revolving; 0.481 en
  2006) y vehículo 1.569 (42.97%). Morosidad tarjetas 2.62% al
  2026-07-01 (máx. 4.85% 2009-04, mín. 1.52% 2021-07), total
  1.39%. Corr. crecimiento revolving–morosidad 0.078
  contemporánea, máxima 0.558 a 10 trimestres (159 trimestres):
  el enlace con la ola 14 (LIV) es que llega tarde. Buckets:
  revolving >10% i.a. → morosidad +4T mediano +0.24 pp; <0% →
  −0.43 pp. Escenario por bucket; JS == Python.
- **LXX Beneficios corporativos** (`macro/corporate_profits.py`):
  cuota CPATAX/GDI 12.12% al 2026-07-01, máximo desde 1947
  (percentil 100, mediana 6.61%, mín. 4.15% en 1947; 1970 5.12%,
  2000 5.93%, 2007 8.21%, 2019 10.08%); CP 4.419 billones SAAR
  +23.08% i.a. vs PIB +6.02%, CP/PIB 13.37% también máximo.
  Forward honesto (cuota rezagada 1T, 130 trimestres SPY): corr.
  cuota–SPY +4T 0.143, +12T 0.100; bucket >10% SPY +4T mediano
  +15.99% (86.0% positivo) contra bucket <6% −13.21% (33.3%,
  casi solo crisis: la cuota se hundió con la bolsa). Reversión
  débil: corr. cuota con cambio +12T −0.208; bucket >10% cambio
  +12T mediano −0.13 pp. Escenario por bucket; JS == Python.
- **LXXI Deuda emergente** (`macro/em_debt_currency.py`): bloque
  común 2010-07-23→2026-11-30, 196 meses. EMB 1.826× CAGR 3.76%
  vol 9.14% DD mensual −26.7%; EMLC 1.147× CAGR 0.84% vol 11.08%
  DD −31.1% (−2.92 pp/año); UUP CAGR 2.53%, AGG 2.14%, HYG 4.89%.
  Beta mensual al dólar EMLC −1.105 (corr. −0.701) vs EMB −0.665
  (−0.511), AGG −0.210. Buckets contemporáneos: dólar >+2% en el
  mes (40 meses) EMLC mediano −2.45% y positivo 10.0%; dólar
  <−2% (23 meses) EMLC +3.23% y positivo 100%. Eras: 2010–2019
  EMB +62.0%/EMLC +9.1%; 2020–2022 −17.2%/−15.6%; 2023→corte
  +26.1%/+21.0%. Escenario beta × dólar; JS == Python.
- **LXXII Bitcoin** (`risk/crypto_vol_regimes.py`): BTC en sesiones
  QQQ 2014-09-17→2026-12-11 (3,078 sesiones); 46,930 USD,
  −62.4% vs ATH 124,753 del 2025-10-06, sin recuperar. Vol90
  51.6% (percentil 29.0, mediana 58.7%, máx. 120.6% 2018-03-14,
  mín. 26.1% 2016-12-21); corr90 QQQ 0.466 vs mediana 0.187
  (máx. 0.652 en 2022-05, mín. −0.323 en 2019-08; >0.5 solo
  15.8% de sesiones); corr. diaria completa 0.239, beta 0.71.
  Buckets vol: <40% → BTC +90s mediano +28.4%; >90% → −10.9%
  (solapado). Episodios: −83.0% (2017-12-18→2018-12-14) recuperó
  en 1,078 días; −76.6% en 847; actual −63.6% de valle y abierto
  (431 días y contando); 5 episodios peores que −50%.
  Escenario por bucket de vol; JS == Python.

### Notebooks, polish 14, borradores

- `notebooks/credito_consumo_y_beneficios.ipynb` y
  `notebooks/deuda_emergente_y_bitcoin.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave17.py`. `notebooks/README.md` actualizado (ola 17).
- Polish 14: tira de edición ampliada a 52 entradas (LXIX–LXXII),
  nav/índice actualizados, riesgos renumerados a LXXIII con 4
  límites nuevos, primeras columnas de tabla sin partir,
  reduced-motion, tablas nuevas con scroll enfocable, print sin
  tira, meta description actualizada. Sin gradientes ni
  dependencias nuevas. Gráficas de una sola unidad por eje (BTC:
  toggle correlación/volatilidad, nunca superpuestas).
  `tests/validate_wave16.js`: su check de riesgos LXVIII se ajustó
  a LXXIII (la renumeración lo dejaba sin destino; mismo nº de
  checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-credito-beneficios.md`,
  `2026-12-13-emergente-bitcoin.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 17; `make test` incluye test/validate de la ola 17.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/consumer_credit.py --refresh  # FRED serie a serie
.venv/bin/python macro/corporate_profits.py --refresh # + SPY yfinance
.venv/bin/python macro/em_debt_currency.py
.venv/bin/python risk/crypto_vol_regimes.py
.venv/bin/python tests/test_wave17.py   # 25 OK, incl. notebooks
node tests/validate_wave17.js           # stub DOM olas 1-17,
                                        # escenarios ola 17 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-17 completas, exit 0 (800 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–16): pendiente ojo
humano en render real desktop + móvil, en especial tira de 52
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 17)

- Crédito: excluye hipoteca; morosidad solo bancos comerciales;
  proxies auto/estudiantil terminan 2024Q4; REVOLSL redefinida
  en 1977; rezago crecimiento→morosidad mezcla ciclo y política
  (estímulos 2020 hunden ambas); buckets solapados.
- Beneficios: cuota macro BEA revisable, no margen S&P 500;
  CP/CPATAX con ajustes distintos; forward SPY solapado y era
  SPY (sin setenta); bucket <6% dominado por crisis.
- EM: bloque desde 2010 (sin 2008 para EMLC); ETF con costes y
  tracking; sin yield publicado; beta al dólar inestable por era
  (2020–2022 mandaron tipos US); buckets contemporáneos.
- BTC: historia desde 2014 en Yahoo (activo que sobrevivió);
  muestreo en sesiones QQQ; vol/corr 90 sesiones con ×√252;
  forward solapado a diario; episodio actual abierto; sin
  custodia, spreads de exchange ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 18 — ahorro, inventarios, municipales, high yield vs IG (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED PSAVERT/
  DSPIC96/DSPI/PMSAVE (1959→2026-10), ISRATIO y sectores
  RETAILIRSA/MNFCTRIRSA/WHLSLRIRSA/BUSINV (1992→2026-09), IPMAN
  (1972→2026-10) y USREC responden en fredgraph.csv sin clave.
  OAS ICE BofA BAMLH0A0HYM2/BAMLC0A0CM responden pero la historia
  descargable empieza 2023-12-12 (restricción del proveedor): se
  publica solo el nivel al corte con esa fecha declarada, sin
  serie larga fingida. yfinance verificado: MUB (2007-09-10→),
  AGG, HYG (2007-04-11→), LQD, IEF y SPY al 2026-12-11, con
  distribuciones mensuales para MUB/AGG/HYG/LQD/IEF. Sin pivotes:
  las 4 secciones salieron como se pidieron (preferentes/
  convertibles ya era la sección XXX; en su lugar HY vs IG).
- **FRED serie a serie** (`common/fred_wave18.py`, caché gitignored
  `data/cache_fred_wave18.csv`); yfinance ajustado en
  `data/cache_wave18.csv` y distribuciones/precio sin ajustar en
  `data/cache_wave18_dist*.csv` (`common/dist_wave18.py`). Sin
  datos fabricados. Corrección durante la construcción: el test
  sintético del excedente usaba la base redondeada 7,31 (95,7) y
  la rejilla la base sin redondear (95,8): se corrigió el test,
  no la cifra publicada.

### Qué se construyó

- **LXXIV Ahorro personal** (`macro/personal_savings.py`): tasa
  4.1% al 2026-10-31 (percentil 8.6 desde 1959, mediana 8.2%,
  máx. 31.8% en 2020-04, mín. 1.4% en 2005-07), ingreso real
  +1.61% i.a. (mediana 3.19%), nominal +5.51%. Excedente como
  aritmética etiquetada contra base 2019 (7.31%): pico 2.22
  billones USD en 2021-09-30, hoy 0.01. Corr. tasa–ingreso real
  +12m −0.062; bucket <4% ingreso +12m mediano +2.72% y 100%
  positivo. Escenario por tasa supuesta; JS == Python.
- **LXXV Inventarios** (`macro/inventories_cycle.py`): ISRATIO
  1.33 al 2026-09-30 (percentil 34.1 desde 1992, mediana 1.39,
  máx. 1.74 en 2020-04, −6.34% i.a.); manufactura 1.46,
  minorista 1.35, mayorista 1.21; BUSINV 2.87 billones; IPMAN
  +0.98% i.a. Ratio medio recesión 1.39 vs expansión 1.37 (28
  meses recesivos, 3 episodios). Corr. cambio ratio–IPMAN
  −0.579 contemporánea, mínima −0.614 a 1 mes (405 meses).
  Bucket ratio >+3% i.a.: IPMAN +6m mediano −0.32%, 16.4% de
  meses en recesión. Escenario por bucket; JS == Python.
- **LXXVI Municipales** (`strategies/municipal_bonds.py`): bloque
  común 2007-09-10→2026-11-30, 230 meses. MUB 1.759× CAGR 2.99%
  vol 5.27% DD mensual −11.6%; AGG 1.717× CAGR 2.86% vol 4.68%
  DD −17.1%. Yield de distribución TTM (no SEC/YTM) MUB 3.36%
  vs AGG 4.15%; tramo federal de equilibrio 19.0%; al 22%
  supuesto TEY 4.31% y AGG tras impuesto 3.24%. Corr. MUB-AGG
  0.745, MUB-SPY 0.264. Escenario por tramo; JS == Python.
- **LXXVII High yield vs IG** (`risk/high_yield_vs_ig.py`):
  bloque común 2007-04-11→2026-11-30, 235 meses. HYG 2.448×
  CAGR 4.68% vol 10.15% DD −30.2%; LQD 2.091× CAGR 3.84% vol
  8.23% DD −23.3%. Descomposición proxy: HYG carry +6.20%
  anual/precio −1.14%; LQD carry +3.94%/precio +0.15%. Beta a
  IEF LQD 0.788 vs HYG 0.131; corr. SPY 0.734 vs 0.448. Exceso
  HYG−LQD +0.98% anual, +3.13% tras retirar factor IEF (proxy
  empírico). OAS 2026-12-10: HY 3.76%, IG 0.97%. Escenario
  beta × IEF; JS == Python.

### Notebooks, polish 15, borradores

- `notebooks/ahorro_e_inventarios.ipynb` y
  `notebooks/municipales_y_high_yield.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave18.py`. `notebooks/README.md` actualizado (ola 18).
- Polish 15: tira de edición ampliada a 56 entradas
  (LXXIV–LXXVII), nav/índice actualizados, riesgos renumerados
  a LXXVIII con 4 límites nuevos, primeras columnas de tabla
  sin partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description actualizada. Sin
  gradientes ni dependencias nuevas. Gráficas de una sola
  unidad por eje. `tests/validate_wave16.js` y
  `validate_wave17.js`: su check de riesgos se ajustó a
  LXXVIII (la renumeración lo dejaba sin destino; mismo nº de
  checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-ahorro-inventarios.md`,
  `2026-12-13-municipales-high-yield.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 18; `make test` incluye test/validate de la ola 18.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/personal_savings.py --refresh  # FRED serie a serie
.venv/bin/python macro/inventories_cycle.py
.venv/bin/python strategies/municipal_bonds.py --refresh  # + distribuciones
.venv/bin/python risk/high_yield_vs_ig.py
.venv/bin/python tests/test_wave18.py   # 19 OK, incl. notebooks
node tests/validate_wave18.js           # stub DOM olas 1-18,
                                        # escenarios ola 18 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-18 completas, exit 0 (842 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–17): pendiente ojo
humano en render real desktop + móvil, en especial tira de 56
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 18)

- Ahorro: excedente depende de la base (2019) y es flujo, no
  riqueza; tasa residuo BEA revisable; agregado sin distribución
  por hogares; buckets solapados dominados por eras distintas.
- Inventarios: desde 1992 (3 recesiones, 28 meses); ratio
  nominal; IPMAN producción real, no encuesta; coincidencia no
  es causalidad y ratio bajo puede ser escasez.
- Municipales: yield de distribución ≠ SEC/YTM; tramo supuesto
  federal sin estatal/AMT/NIIT; MUB/AGG difieren en duración,
  crédito y calls; fuera de cuenta gravable US la exención no
  vale. No es asesoramiento fiscal.
- HY/IG: descomposición carry/precio proxy (no separa defaults,
  roll ni calls); beta a IEF ≠ duración publicada y es
  inestable por régimen; OAS solo nivel al corte por
  restricción de descarga FRED; ETF con costes/tracking.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 19 — NFCI, Phillips salarial, mineras de oro, SCHD vs SPY (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED NFCI/
  ANFCI/NFCICREDIT/NFCILEVERAGE/NFCIRISK semanal 1971-01-08→
  2026-12-04 (2.918 semanas), ECIALLCIV trimestral desde 2001
  (interanual desde 2002), CES0500000003 mensual desde 2006-03,
  UNRATE/CPIAUCSL/USREC responden en fredgraph.csv sin clave.
  yfinance verificado: GDX (2006-05-22→), GLD, GC=F, SCHD
  (2011-10-20→), SPY y VIG al 2026-12-11, con distribuciones
  para SCHD/SPY/VIG/GDX. Sin pivotes: las 4 secciones salieron
  como se pidieron (DFII10/TIPS ya era la sección XXXI, por eso
  NFCI; SCHD ya era proxy en la XX, aquí régimen/calidad).
- **FRED serie a serie** (`common/fred_wave19.py`, caché gitignored
  `data/cache_fred_wave19.csv`); yfinance ajustado en
  `data/cache_wave19.csv` y distribuciones/precio sin ajustar en
  `data/cache_wave19_dist*.csv` (`common/dist_wave19.py`). Sin
  datos fabricados. Corrección durante la construcción: el test
  sintético de mezcla esperaba 0,998 y el redondeo de 0,9975 da
  0,997: se corrigió el test, no la cifra publicada.

### Qué se construyó

- **LXXIX Condiciones NFCI** (`macro/financial_conditions.py`):
  NFCI −0,422 al 2026-12-04 (percentil 47,1 desde 1971, máx.
  5,23 en 1974-07), ANFCI −0,455, crédito +0,007 (percentil
  61,2). Buckets rezago 1 mes: SPY +12m mediano +13,28% (muy
  flojo), +16,17% (flojo), −4,96% (restrictivo, solo 12 meses
  era SPY), +11,73% (muy restrictivo, 18 meses): no monótono,
  corr. −0,041. Recesión en +12m sí ordena: 7,2% → 11,9% →
  34,2% → 67,5% (muestra desde 1971). Escenario por nivel;
  JS == Python.
- **LXXX Phillips salarial** (`macro/wage_phillips.py`): paro
  4,0% al 2026-11, ECI +3,37% i.a. al 2026-07 (mediana 2,84%,
  máx. 5,11% en 2022-04), AHE +2,97% vs IPC +3,73% (real
  −0,76%). Pendiente ECI −0,222 (2002–2019) y −0,249
  (2020–corte), intercepto 3,99→4,95, corr. −0,63 completa;
  AHE −0,161 → +0,188 (ruptura/composición). Régimen paro <4%:
  ECI mediano +4,10%; >6%: +1,98%. Escenario paro supuesto;
  JS == Python.
- **LXXXI Mineras GDX vs GLD** (`risk/gold_miners.py`): bloque
  común 2006-05-22→2026-11-30, 246 meses. GDX 2,366× CAGR
  4,29% vol 37,98% DD mensual −77,5%; GLD 5,171× CAGR 8,34%
  vol 17,46%. Beta a GLD 1,809 (rodante 36m 1,753, mediana
  1,967; GC=F 1,822), captura bajista mediana −6,84% vs
  −2,43%, ratio 0,457 y drawdown relativo −79,1%. Escenario
  beta × movimiento del oro; JS == Python.
- **LXXXII SCHD vs SPY** (`strategies/dividend_growth.py`):
  bloque común 2011-10-20→2026-11-30, 181 meses. SCHD 6,703×
  CAGR 13,44% vol 13,75% DD −21,5%; SPY 7,583× 14,38%; VIG
  6,177× 12,83%. Yield distribución 3,11% vs 1,08% (VIG
  1,53%), distribución/acción +10,6% anual 2015–2025 vs
  +5,64%. Beta 0,818, rodante 36m 0,450 = mínimo histórico;
  exceso 36m gana solo 24,0% de ventanas. Mezcla 50/50 CAGR
  14,00%/vol 13,17%/DD −20,5% sin costes. JS == Python.

### Notebooks, polish 16, borradores

- `notebooks/condiciones_y_phillips.ipynb` y
  `notebooks/mineras_y_schd.ipynb`: sin outputs guardados;
  celdas ejecutadas contra `outputs/*.json` en
  `test_wave19.py`. `notebooks/README.md` actualizado (ola 19).
- Polish 16: tira de edición ampliada a 60 entradas
  (LXXIX–LXXXII), nav/índice actualizados, riesgos renumerados
  a LXXXIII con 4 límites nuevos, primeras columnas de tabla
  sin partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description actualizada. Sin
  gradientes ni dependencias nuevas. Gráficas de una sola
  unidad por eje. `tests/validate_wave16.js`, `validate_wave17.js`
  y `validate_wave18.js`: su check de riesgos se ajustó a
  LXXXIII (la renumeración lo dejaba sin destino; mismo nº de
  checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-condiciones-phillips.md`,
  `2026-12-13-mineras-schd.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 19; `make test` incluye test/validate de la ola 19.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/financial_conditions.py --refresh  # FRED serie a serie
.venv/bin/python macro/wage_phillips.py
.venv/bin/python risk/gold_miners.py --refresh            # + distribuciones
.venv/bin/python strategies/dividend_growth.py
.venv/bin/python tests/test_wave19.py   # 16 OK, incl. notebooks
node tests/validate_wave19.js           # stub DOM olas 1-19,
                                        # escenarios ola 19 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-19 completas, exit 0 (882 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–18): pendiente ojo
humano en render real desktop + móvil, en especial tira de 60
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 19)

- NFCI: media 0 histórica, no neutral hoy; se revisa; buckets
  SPY restrictivos con 12–18 meses; forward solapado y rebote
  tras castigo; recesión +12m mezcla eras muy distintas.
- Phillips: descriptiva, no estructural/causal; ECI interanual
  desde 2002 (sin setenta); AHE con sesgo de composición;
  régimen 5–6% no monótono en ECI; intercepto post-2020 más
  alto puede ser expectativas o nivel, no pendiente.
- GDX: GLD no es spot (comisión) y GC=F lleva roll; beta
  mensual OLS inestable (rodante 1,22–2,57); mineras cargan
  costes/deuda/dilución y beta bursátil; bloque desde 2006 sin
  ciclo completo de oro de los setenta.
- SCHD: índice de reglas cambiantes, no «calidad» pura; beta
  rodante en mínimo puede ser desacoplo sectorial; yield de
  distribución ≠ SEC; mezcla sin costes/impuestos; bloque
  desde 2011 dominado por mega-cap growth.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 20 — PIB/GDPNow, Michigan, XLF/XLK ante tipos, cuota de letras (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED GDPC1
  (1947→2026-07), A191RL1Q225SBEA, GDPNOW (2011→2026-10, mismo
  trimestre que el realizado: 2020-04 −32,08 contra −28,0
  revisado), INDPRO/PAYEMS, MICH (1978→2026-10), CPIAUCSL/
  CPILFESL, DGS10/DGS2 (→2026-12-10), FEDFUNDS y USREC responden
  en fredgraph.csv sin clave. Letras: las series de deuda total
  FYGFDPUN/GFDEBTN/FDHBPIN responden pero no separan letras; la
  Z.1 sí — BOGZ1FL313161110Q (letras negociables) y
  BOGZ1FL313161275Q (resto negociable) trimestrales 1945→2026-07,
  cuota = letras/(letras+resto). Sin serie FRED verificada de
  buyback: no se finge, se publica la cuota (pivote parcial a la
  escalera TLT/SHY como complemento, no sustituto). yfinance
  verificado: SPY/XLF/XLK (1998-12-22→), TLT/SHY/IEF
  (2002-07-30→) al 2026-12-11, con distribuciones. Sin pivotes
  de tema: las 4 secciones salieron como se pidieron (curva ya
  era XVII/XLV, breakevens TIPS ya eran XXXI, beneficios
  sectoriales sin fuente gratuita: precio y tipo).
- **FRED serie a serie** (`common/fred_wave20.py`, caché gitignored
  `data/cache_fred_wave20.csv`); yfinance ajustado en
  `data/cache_wave20.csv` y distribuciones/precio sin ajustar en
  `data/cache_wave20_dist*.csv` (`common/dist_wave20.py`). Sin
  datos fabricados. Correcciones durante la construcción: el
  bucket de cuota mezclaba índices trimestrales Z.1/ETF
  (alineación con reindex, sin cambio de cifras) y el test
  sintético de cuota usaba la base redondeada (22,52) en vez de
  la exacta (22,51): se corrigió el test. El titular XLF/XLK se
  reescribió tras ver los datos: ambos sectores suben con el
  tipo en la muestra completa y la beta rodante tiene signo
  contrario a la completa.

### Qué se construyó

- **LXXXIV PIB/GDPNow** (`macro/gdp_nowcast_regimes.py`): PIB
  +4,3% anualizado, +2,29% i.a. al 2026-07 (percentil 32,4),
  GDPNow +1,51% trimestre en curso, INDPRO +1,66% i.a., empleo
  +0,48% i.a. MAE nowcast 1,38 pp/61 trimestres (1,27 sin
  2020T1–T3, sesgo +0,25). Regímenes rezago 1T: SPY +4T mediano
  +15,46% contracción (7T), +15,99% débil, +14,94% normal,
  +11,42% fuerte; corr. −0,139. Escenario por crecimiento;
  JS == Python.
- **LXXXV Michigan** (`macro/michigan_expectations.py`): espera
  4,7% al 2026-10 (percentil 86,9, mediana 3,1%, máx. 10,4% en
  1980) contra IPC 3,73%/núcleo 2,93%. Sesgo −0,11 pp, MAE
  1,29 pp, 574 meses; corr. realizado +12m 0,767 contra 0,897
  con IPC presente. Bucket 4–5%: realizado mediano 3,59%, error
  −0,96 pp; >5%: realizado 9,7%. Escenario por expectativa;
  JS == Python.
- **LXXXVI XLF/XLK y tipos** (`strategies/xlf_xlk_rates.py`):
  bloque común 1998-12→2026-11, 335 meses. XLF 5,103× CAGR
  6,01%; XLK 13,365× 9,73%; ratio 0,382 tras pico 2,573 (2006).
  Beta relativo a Δ10a +1,257%/pp, rodante −1,912, corr. 0,042,
  alfa −0,332% mensual; por era −3,774/+2,666/+11,788/−0,902.
  Bucket subida >0,25 pp: relativo mediano +1,54% (38 meses).
  10a media mensual 5,01%, curva +0,20 pp. Escenario beta;
  JS == Python.
- **LXXXVII Cuota de letras** (`macro/treasury_bill_share.py`):
  letras 7,12 billones USD, cuota 22,51% (percentil 33,0 desde
  1945, mediana 24,9%, máx. 45,81% en 1975-10, mín. 10,58% en
  2015-07), total negociable 31,62 billones al 2026-07; +0,72
  billones y +0,88 pp en 4T. Buckets TLT−SHY +4T no monótonos
  (+3,89/−7,86/+0,18/+3,60%). Escalera 2002→2026-11: SHY CAGR
  1,97%, IEF 3,44%, TLT 3,45% (vol 13,49%, DD mensual −47,6%,
  carry proxy +3,45%/precio +0,62%). Escenario por cuota;
  JS == Python.

### Notebooks, polish 17, borradores

- `notebooks/pib_y_michigan.ipynb` y
  `notebooks/bancos_tecnologia_y_letras.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave20.py`. `notebooks/README.md` actualizado (ola 20).
- Polish 17: tira de edición ampliada a 64 entradas
  (LXXXIV–LXXXVII), nav/índice actualizados, riesgos renumerados
  a LXXXVIII con 4 límites nuevos, primeras columnas de tabla
  sin partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description actualizada. Sin
  gradientes ni dependencias nuevas. Gráficas de una sola
  unidad por eje. `tests/validate_wave16.js` a `validate_wave19.js`:
  su check de riesgos se ajustó a LXXXVIII (la renumeración lo
  dejaba sin destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-pib-michigan.md`,
  `2026-12-13-bancos-letras.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 20; `make test` incluye test/validate de la ola 20.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/gdp_nowcast_regimes.py --refresh  # FRED serie a serie
.venv/bin/python macro/michigan_expectations.py
.venv/bin/python strategies/xlf_xlk_rates.py --refresh   # + distribuciones
.venv/bin/python macro/treasury_bill_share.py
.venv/bin/python tests/test_wave20.py   # 16 OK, incl. notebooks
node tests/validate_wave20.js           # stub DOM olas 1-20,
                                        # escenarios ola 20 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-20 completas, exit 0 (921 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–19): pendiente ojo
humano en render real desktop + móvil, en especial tira de 64
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 20)

- PIB/GDPNow: nowcast contra realizado revisado, no avance BEA
  (vintages mezcladas); GDPNow solo desde 2011 y su error crece
  en giros; proxies mensuales no son un nowcast propio; regímenes
  forward solapados con 7 trimestres de contracción en era SPY.
- Michigan: encuesta de hogares, no mercado; realizado +12m
  solapado y dibujado en fecha de encuesta (futuro declarado);
  bucket >5% dominado por los setenta/ochenta; sesgo medio casi
  cero esconde eras opuestas (1978–89 +0,93, 2010–19 −1,20 pp).
- XLF/XLK: beta descriptiva inestable (signo roto entre completa
  y rodante); XLF expulsó real estate en 2016; sin beneficios
  sectoriales verificados; Δ rendimiento mensual medio, no
  sorpresa de tipos; alfa negativo no incluido en el escenario.
- Letras: Z.1 trimestral con rezago de publicación y último dato
  2026-07; cuota sobre negociable Z.1, no sobre deuda total;
  buckets ETF con 18–30 trimestres solapados; carry/precio proxy
  no separa roll ni convexidad; sin datos de buyback.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 21 — Grupo de control/PCE, confianza sin NFIB, XLU ante tipos, VYMI vs VXUS (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED RSXFS
  (1992→2026-10) y componentes MRTSSM441/447/444/722USS
  (1992→2026-09: el detalle llega un mes detrás del avance),
  PCE/PCEDG/PCEND/PCES/PCEPI (1959→2026-10; duraderos + no
  duraderos + servicios = PCE, verificado), GACDFSA066MSFRBPHI
  (Filadelfia 1968→2026-11), GACDISA066MSFRBNY (Empire State
  2001→2026-11), BSCICP03USM665S OCDE (1950→2024-01, terminada),
  INDPRO/PAYEMS/USREC/UMCSENT/DGS10 responden en fredgraph.csv
  sin clave. **Pivote (b):** OPTIMISM, NFIB y SBOI devuelven HTML
  de error (no existen en FRED) y la confianza CEO de Conference
  Board no tiene fuente gratuita verificada; se publica el proxy
  manufacturero Filadelfia/Empire State declarado como tal, con
  la OCDE solo como contexto fechado. yfinance verificado:
  XLU/XLP (1998-12-22→), TLT (2002-07-30→), VYMI (2016-03-02→),
  VXUS (2011-01-28→), VEA/SPY al 2026-12-11, con distribuciones.
- **FRED serie a serie** (`common/fred_wave21.py`, caché gitignored
  `data/cache_fred_wave21.csv`); yfinance ajustado en
  `data/cache_wave21.csv` y distribuciones/precio sin ajustar en
  `data/cache_wave21_dist*.csv` (`common/dist_wave21.py`). Sin
  datos fabricados. Correcciones durante la construcción: el 10a
  «al corte» de XLU usaba la media del mes parcial de diciembre
  (5,01%) y se truncó a noviembre (4,97%); el prefijo de ids `iy-`
  de la sección XCII colisionaba con la LXVII y se renombró a
  `vd-` (lo cazó el validador de ids duplicados).

### Qué se construyó

- **LXXXIX Grupo de control/PCE** (`macro/retail_control_pce.py`):
  control 403,2 mil M USD al 2026-09, +0,53% m/m, +7,62%
  anualizado 3m, +5,52% i.a. (percentil 71,1); PCE +6,44%
  nominal, +2,50% real aprox. (nominal/PCEPI), servicios 68,8%.
  Corr. i.a. 0,692 pero 0,03 con el PCE real +3m; buckets
  recesión 36,1/14,1/6,5/5,1%. Gasolina +27,23% i.a. Escenario
  por crecimiento; JS == Python.
- **XC Confianza empresarial** (`macro/business_confidence_proxy.py`):
  Filadelfia +6,3 (percentil 39,7, media 3m +21,7), Empire +7,8
  (51,1), media +7,0, corr. 0,695; OCDE 99,0 al 2024-01;
  Michigan 48,0. Buckets INDPRO +6m +0,22/+0,98/+2,19/+3,54%
  anualizado y recesión 58,7/28,0/12,4/3,3%; SPY +6m +10,06%
  tras contracción. Escenario por nivel; JS == Python.
- **XCI XLU proxy de bono** (`strategies/utilities_bond_proxy.py`):
  bloque común 2002-07→2026-11, 292 meses. XLU 9,766× CAGR
  9,82%; SPY 12,488× 10,93%; TLT 2,283× 3,45%. Beta XLU a Δ10a
  −2,755%/pp, rodante −5,207, alfa +0,876% mensual; TLT −12,691,
  SPY +1,587, XLP −0,918. Por era −4,347/−1,179/−1,497/−7,297.
  Yield dist. 2,90% vs SPY 1,08%. Escenario beta; JS == Python.
- **XCII VYMI vs VXUS** (`strategies/intl_dividend_yield_trap.py`):
  bloque común 2016-03→2026-11, 128 meses. VYMI 2,812× CAGR
  10,18% (precio 1,827×, yield dist. 3,87%, distribución +5,57%
  anual 2017→2025, DD −30,1%, peor mes −19,14%) contra VXUS
  2,429× 8,67% (1,783×, 2,54%, +5,59%); beta 0,95, exceso 36m
  +12,14%. Sin trampa de yield en esta década. Escenario mezcla;
  JS == Python.

### Notebooks, polish 18, borradores

- `notebooks/ventas_pce_y_confianza.ipynb` y
  `notebooks/utilities_y_dividendo_internacional.ipynb`: sin
  outputs guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave21.py`. `notebooks/README.md` actualizado (ola 21).
- Polish 18: tira de edición ampliada a 68 entradas
  (LXXXIX–XCII), nav/índice actualizados, riesgos renumerados a
  XCIII con 4 límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll enfocable,
  print sin tira, meta description actualizada. Sin gradientes ni
  dependencias nuevas. Gráficas de una sola unidad por eje.
  `tests/validate_wave16.js` a `validate_wave20.js`: su check de
  riesgos se ajustó a XCIII (mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-ventas-confianza.md`,
  `2026-12-13-utilities-vymi.md` — cifras contra outputs/*.json,
  con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 21; `make test` incluye test/validate de la ola 21.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/retail_control_pce.py --refresh  # FRED serie a serie
.venv/bin/python macro/business_confidence_proxy.py
.venv/bin/python strategies/utilities_bond_proxy.py --refresh  # + distribuciones
.venv/bin/python strategies/intl_dividend_yield_trap.py
.venv/bin/python tests/test_wave21.py   # 16 OK, incl. notebooks
node tests/validate_wave21.js           # stub DOM olas 1-21,
                                        # escenarios ola 21 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-21 completas, exit 0 (960 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–20): pendiente ojo
humano en render real desktop + móvil, en especial tira de 68
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 21)

- Ventas/PCE: control nominal de bienes contra PCE dominado por
  servicios; PCE real aproximado nominal/PCEPI, no encadenado
  BEA; detalle minorista un mes detrás del avance; buckets con
  36 meses de contracción y forward solapado; gasolina/precios
  mueven el titular.
- Confianza: proxy manufacturero regional, no NFIB ni CEO; OCDE
  terminada en 2024; bucket de contracción mezcla recesiones en
  marcha con giros; SPY forward solapado y rebote tras castigo;
  dos distritos Fed no son el país.
- XLU: beta descriptiva inestable por era (signo estable, tamaño
  no); bloque desde 2002 sin los noventa; yield de distribución
  ≠ SEC ni cupón; regulación/capex/AI no están en la beta; alfa
  positivo no incluido en el escenario.
- VYMI: una década sin GFC ni crisis euro; yield bruto sin
  retenciones por país ni costes; índice de dividendo con reglas
  cambiantes; ratio relativo en máximo al corte; mezcla histórica
  sin impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 22 — JOLTS, amplitud IPC, PAVE/IGF, MTUM vs QUAL (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Verificación previa serie a serie (2026-12-13):** FRED
  JTSHIL/JTSLDL/JTSHIR/JTSLDR/JTSJOL/JTSQUR (2000-12→2026-10),
  UNRATE/PAYEMS/USREC, CPIAUCSL/CPILFESL y componentes
  CPIFABSL/CPIENGSL/CPIHOSSL/CPIMEDSL/CPITRNSL/CPIAPPSL
  (→2026-11) y CPIRECSL/CPIEDUSL (desde 1993), trimmed
  PCETRIM12M159SFRBDAL (1978→2026-10), mediano
  MEDCPIM158SFRBCLE, sticky CORESTICKM159SFRBATL, PCEPILFE y
  DGS10 responden en fredgraph.csv sin clave. **CPICOMSL
  devuelve HTML de error (no existe en FRED)**: el componente de
  comunicación no se finge; la amplitud es cuota sin ponderar de
  8 componentes solapados, declarada como proxy. yfinance
  verificado: PAVE (2017-03-08→), IGF (2007-12-12→), MTUM
  (2013-04-18→), QUAL (2013-07-18→), USMV/VLUE/SPY/TLT al
  2026-12-11, con distribuciones.
- **FRED serie a serie** (`common/fred_wave22.py`, caché
  gitignored `data/cache_fred_wave22.csv`); yfinance ajustado en
  `data/cache_wave22.csv` y distribuciones/precio sin ajustar en
  `data/cache_wave22_dist*.csv` (`common/dist_wave22.py`). Sin
  datos fabricados. Corrección durante la construcción: el
  bucket de amplitud ≥75% se etiquetó «Generalizada (≥75%)»
  (con 75,0% exacto al corte, «>75%» era falso); la beta rodante
  de PAVE coincide con su mediana histórica (−1,918, verificado:
  el último valor cruza la mediana de 81 ventanas).

### Qué se construyó

- **XCIV Rotación JOLTS** (`macro/labor_turnover_jolts.py`):
  contratación 5.365k (3,4%, percentil 31,5) y despidos 1.567k
  (1,0%, percentil 12,2) al 2026-10, 3,42 por despido, paro
  4,0%. Bucket frío Δ paro +6m −0,3 pp y recesión 11,8% contra
  caliente 31,6%; corr. contratación-Δparo −0,057. Escenario por
  tasa; JS == Python.
- **XCV Amplitud inflación** (`macro/inflation_breadth.py`):
  6/8 componentes >3% i.a. (75%, percentil 97,5) al 2026-11,
  mediana 3,71%, IPC 3,73%, subyacente 2,93%, mediano 3,49%,
  sticky 3,22%, trimmed PCE 2,37%. Bucket generalizada IPC +12m
  3,20% con cambio −3,47 pp; energía +14,07%, medicina +1,62%.
  Escenario por amplitud; JS == Python.
- **XCVI Infraestructura** (`strategies/infrastructure_rates.py`):
  bloque común 2017-03→2026-11, 116 meses. PAVE 3,776× CAGR
  14,73% (vol 22,67%, DD −30,9%, beta SPY 1,251); IGF 2,07×
  7,82%; SPY 3,604× 14,18%. Beta a Δ10a PAVE +0,31%/pp
  (rodante −1,918, era 2023–corte −4,028), IGF −2,335, TLT
  −14,301. IGF largo desde 2007 CAGR 4,70%, DD −53,2%.
  Escenario beta; JS == Python.
- **XCVII MTUM vs QUAL** (`strategies/momentum_quality_live.py`):
  bloque común 2013-07→2026-11, 160 meses. MTUM 5,573× CAGR
  13,75% contra QUAL 5,262× 13,26% y SPY 5,431× 13,53%; corr.
  0,818, betas a SPY 0,998/0,990, captura MTUM 0,961/0,873 y
  QUAL 0,979/0,973, exceso 36m +11,32%. Escenario mezcla;
  JS == Python.

### Notebooks, polish 19, borradores

- `notebooks/jolts_y_amplitud_inflacion.ipynb` y
  `notebooks/infraestructura_y_momentum_calidad.ipynb`: sin
  outputs guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave22.py`. `notebooks/README.md` actualizado (ola 22).
- Polish 19: tira de edición ampliada a 72 entradas
  (XCIV–XCVII), nav/índice actualizados, riesgos renumerados a
  XCVIII con 4 límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll enfocable,
  print sin tira, meta description actualizada. Sin gradientes
  ni dependencias nuevas. Gráficas de una sola unidad por eje
  (amplitud y tasas IPC comparten %; mediana/IPC desactivadas
  por defecto por escala). `tests/validate_wave16.js` a
  `validate_wave21.js`: su check de riesgos se ajustó a XCVIII
  (la renumeración lo dejaba sin destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-jolts-amplitud.md`,
  `2026-12-13-infraestructura-momentum-calidad.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 22; `make test` incluye test/validate de la ola 22.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/labor_turnover_jolts.py
.venv/bin/python macro/inflation_breadth.py
.venv/bin/python strategies/infrastructure_rates.py --refresh  # FRED serie a serie + yfinance
.venv/bin/python strategies/momentum_quality_live.py
.venv/bin/python tests/test_wave22.py   # 16 OK, incl. notebooks
node tests/validate_wave22.js           # stub DOM olas 1-22,
                                        # escenarios ola 22 JS == Python
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-22 completas, exit 0 (999 OK)
node --check docs/*.js                  # todos OK
```

Sin navegador en la VM (igual que olas 1–21): pendiente ojo
humano en render real desktop + móvil, en especial tira de 72
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 22)

- JOLTS: muestra desde 2000 con 3 recesiones y picos COVID que
  dominan flujos; rezago de publicación ~2 meses; despidos son
  parte de las separaciones; buckets no monótonos y forward
  solapado.
- Amplitud: proxy sin ponderar de 8 componentes solapados, no
  partición oficial ni pesos de gasto; energía infla la cuota;
  bucket generalizada con 30 meses dominados por el shock
  2021–23; trimmed PCE llega un mes detrás del IPC.
- Infraestructura: PAVE sin GFC y beta a tipos con cambio de
  signo por era; IGF global mezcla divisas/regulación; yield de
  distribución ≠ SEC ni cupón; alfa no incluido en el escenario.
- MTUM/QUAL: una década alcista sin GFC; ETF long-only con
  reglas cambiantes, no factores académicos; corr. 0,82 limita
  la diversificación; mezcla histórica sin costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 23 — capex core, pipeline PPI, defensa ITA/XAR, baja vol USMV/SPLV (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados en AUDIT antes de construir:**
  DGORDER ya se usó como proxy manufacturero en la sección LV
  y alquiler/OER (CUSR0000SEHA/SEHC, brecha -> OER +12m) en la
  LXVI; USMV solo fue contraste en la XCVII. Pivotes
  declarados: XCIX manda el core capex (NEWORDER pedidos /
  ANDEVS envíos, DGORDER solo contraste) y C es pipeline PPI
  en vez de repetir rent/OER.
- **Verificación previa serie a serie (2026-12-13):** FRED
  DGORDER/NEWORDER/ANDEVS/ACOGNO/AMTMNO (1992-02→2026-10),
  INDPRO, USREC, PPIACO (1913→2026-10), PPIFIS (2009-11→),
  PPIFES (2010-04→), CPIAUCSL/CPILFESL (→2026-11), DGS10
  (→2026-12-10) y CUSR0000SEHA responden en fredgraph.csv sin
  clave. **WPUFD49104 y WPUFD4 devuelven HTML de error** (no
  existen con ese id) y **PPIFGS termina en 2015-12**: ninguno
  se finge. yfinance verificado: ITA/XAR/SPY/TLT/USMV/SPLV con
  distribuciones, ajustado al 2026-12-11; en Yahoo ITA arranca
  en 2006-05 (no 2001), declarado en el bloque largo.
- **FRED serie a serie** (`common/fred_wave23.py`, caché
  gitignored `data/cache_fred_wave23.csv`); yfinance ajustado en
  `data/cache_wave23.csv` y distribuciones/precio sin ajustar en
  `data/cache_wave23_dist*.csv` (`common/dist_wave23.py`). Sin
  datos fabricados. Corrección durante la construcción: el
  lead-lag se alineó con la convención del repo
  corr(x hoy, y en t+rezago), positivo = x adelanta (el primer
  cálculo daba el signo contrario: SPY adelanta a los pedidos
  4 meses, no al revés).

### Qué se construyó

- **XCIX Pedidos core de capex** (`macro/capex_orders.py`):
  NEWORDER 89.477 M USD al 2026-10, +14,27% i.a. media 3m
  (percentil 96,8, máximo nominal), ANDEVS +8,34%, DGORDER
  +10,52%, brecha +5,92 pp. Corr. contemporánea con SPY i.a.
  0,496, máxima a rezago −4 meses (0,602, SPY adelanta),
  forward 12m −0,009; bucket plano SPY +12m mediano +18,39%
  contra boom +13,51%, recesión en 12m 5,2% en boom contra
  20,8–26,7% en el resto (391 meses). Escenario por régimen;
  JS == Python.
- **C Pipeline PPI** (`macro/ppi_pipeline.py`): PPIACO
  +12,79% i.a. al 2026-10 (percentil 90,0), PPIFIS +6,52%,
  PPIFES +5,04%, IPC +4,08% ese mes (+3,73% al 2026-11,
  subyacente +2,93%), brecha +8,71 pp. Corr. contemporánea
  0,756, mejor rezago +1 mes (0,77); bucket shock >6% (180
  meses) IPC +12m 5,90% con cambio −0,91 pp; deflación PPI
  IPC +12m 2,02%. Demanda final-subyacente corr. 0,695 (191
  meses). Escenario por bucket; JS == Python.
- **CI Defensa ITA/XAR** (`strategies/defense_rates.py`):
  bloque común 2011-09→2026-11, 182 meses. ITA 9,262× CAGR
  15,81% (vol 18,98%, DD mensual −37,0%, beta SPY 0,977,
  captura 0,958/0,787); XAR 10,59× 16,83% (beta 1,092); SPY
  8,411× 15,07%. Beta a Δ10a ITA +3,015%/pp completa, −4,64
  rodante 36m, −5,43 en 2023–corte; XAR +1,763; TLT −14,747.
  Yield dist. ITA 0,26%, XAR 0,18%. ITA largo 2006-05→ CAGR
  12,42%, DD −53,8%. Escenario beta; JS == Python.
- **CII Baja volatilidad** (`strategies/low_vol_live.py`):
  bloque común 2011-10→2026-11, 181 meses. USMV 5,208× CAGR
  11,56% vol 11,16% DD −19,1% contra SPLV 4,37× 10,27% vol
  11,86% DD −21,4% y SPY 7,583× 14,38% vol 13,84% DD −23,9%.
  Betas 0,683/0,611, captura USMV 0,727/0,638, SPLV
  0,638/0,534, ratio de vol USMV 0,806, peor decil SPY
  −6,01% contra USMV −4,13%, exceso 36m −15,63%. Escenario
  mezcla; JS == Python.

### Notebooks, polish 20, borradores

- `notebooks/capex_y_pipeline_ppi.ipynb` y
  `notebooks/defensa_y_baja_volatilidad.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave23.py`. `notebooks/README.md` actualizado (ola 23).
- Polish 20: tira de edición ampliada a 76 entradas
  (XCIX–CII), nav/índice actualizados, riesgos renumerados a
  CIII con 4 límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll enfocable,
  print sin tira, meta description actualizada. Sin gradientes
  ni dependencias nuevas. Gráficas de una sola unidad por eje
  (% i.a. en XCIX/C, índice 1 log en CI/CII).
  `tests/validate_wave16.js` a `validate_wave22.js`: su check
  de riesgos se ajustó a CIII (la renumeración lo dejaba sin
  destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-capex-pipeline-ppi.md`,
  `2026-12-13-defensa-baja-volatilidad.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 23; `make test` incluye test/validate de la ola 23.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/capex_orders.py --refresh      # FRED serie a serie + SPY
.venv/bin/python macro/ppi_pipeline.py
.venv/bin/python strategies/defense_rates.py --refresh  # yfinance + FRED
.venv/bin/python strategies/low_vol_live.py --refresh
.venv/bin/python tests/test_wave23.py   # 16 OK, incl. notebooks
node tests/validate_wave23.js           # stub DOM olas 1-23,
                                        # escenarios ola 23 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-23 completas, exit 0 (1038 OK)
node --check docs/*.js                  # 111 archivos, todos OK
```

Sin navegador en la VM (igual que olas 1–22): pendiente ojo
humano en render real desktop + móvil, en especial tira de 76
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 23)

- Capex: nominal sin deflactar ni escalar, revisable con
  rezago de publicación; interanual suavizado infla la
  correlación contemporánea; buckets forward solapados con
  pocas recesiones y boom dominado por 2021 y el corte actual.
- PPI: commodities pesan distinto en producción y consumo
  (servicios/vivienda dominan el IPC); muestra larga con
  regímenes incomparables (1913–2026 en percentiles, buckets
  con subyacente desde finales de los cincuenta); demanda
  final solo desde 2009, un episodio inflacionario.
- Defensa: bloque común sin GFC, concentración en contratistas
  (ITA) o sesgo equiponderado (XAR), beta a tipos con cambio
  de signo por era; yield de distribución ≠ SEC ni cupón;
  alfa no incluido en el escenario.
- Baja volatilidad: una década alcista sin GFC; SPLV concentra
  sectores defensivos y USMV depende del optimizador; mezcla
  histórica sin costes ni impuestos; menos vol no es menos
  pérdida garantizada en crisis de tipos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 24 — términos de intercambio, autos, SMH/SOXX + SOXL, DGRO/VIG (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados en AUDIT antes de construir:**
  precios de importación (IR, pass-through al IPC y balanza) ya
  se cubrieron en la sección LX; SMH ya fue proxy de señal/decay
  en I–V y SOXL estrategia/Kelly/vol targeting; SCHD mandó en
  la LXXXII (VIG contraste) y NOBL en la XX; sentimiento en
  XLIII/LXXXV y grupo de control sin vehículos en LXXXIX.
  Pivotes declarados: CIV manda el cociente IQ/IR (términos de
  intercambio), CVI es SMH contra SOXX con regresión diaria de
  SOXL por piezas y CVII es DGRO contra VIG con SCHD/NOBL solo
  contraste en la misma tabla.
- **Verificación previa serie a serie (2026-12-13):** FRED IQ
  (1983-09→2026-10, 172,9), IR (1982-09→2026-10), BOPGSTB,
  DTWEXBGS (diario hasta 2026-12-04), CPIAUCSL, USREC, TOTALSA/
  ALTSALES (1976→2026-11, 16,213/15,709 M SAAR), IPG3361T3S
  (1972→2026-10), UMCSENT (hasta 2026-10, 48,0), MRTSSM441USS
  (hasta 2026-09), CUSR0000SETA01/02 e INDPRO responden en
  fredgraph.csv sin clave. **EIUIQ, IRFUEL y MVPT devuelven
  HTML de error** (no existen con ese id en FRED): ninguno se
  finge. yfinance verificado: SMH (2000-06-05→), SOXX
  (2001-07-13→), SOXL (2010-03-11→), DGRO (2014-06-12→), VIG
  (2006-05-02→), SCHD/NOBL/SPY al 2026-12-11 ajustado, con
  distribuciones.
- **FRED serie a serie** (`common/fred_wave24.py`, caché
  gitignored `data/cache_fred_wave24.csv`); yfinance ajustado en
  `data/cache_wave24.csv` y distribuciones/precio sin ajustar en
  `data/cache_wave24_dist*.csv` (`common/dist_wave24.py`). Sin
  datos fabricados. Correcciones durante la construcción:
  oct-2025 falta en IQ/IR (hueco de publicación), así que el
  interanual de términos se publica al 2026-09 con nivel al
  2026-10 declarado (el primer cálculo daba NaN); interanuales
  de autos en calendario mensual completo (pct_change de 12
  filas con huecos daba otra cifra) y yield de precios de autos
  corregido a % (faltaba ×100).

### Qué se construyó

- **CIV Términos de intercambio** (`macro/terms_of_trade.py`):
  índice IQ/IR 112,42 al 2026-10 (percentil 99,8, máximo 112,6
  en 2026-04), +3,39% i.a. al 2026-09 (percentil 86,8) con
  exportación +11,76% contra importación +8,10% y balanza 12m
  −921,7 mil M USD. Corr. con IPC −0,281, con dólar amplio
  +0,542 y con balanza −0,049; bucket deterioro (76 meses)
  recesión en 12m 34,2% e IPC cambio −0,99 pp mediano, mejora
  fuerte (68) +0,89 pp (449 meses). Escenario por régimen;
  JS == Python.
- **CV Ventas de autos** (`macro/auto_sales.py`): 16,21 M SAAR
  al 2026-11 (media 3m 16,27, percentil 64,4, −0,7% i.a.),
  ligeros 96,9%, producción de vehículos +6,97% i.a. y
  sentimiento 48,0 (percentil 0,3). Corr. ventas-sentimiento
  0,461, con producción 0,613, forward SPY −0,231; bucket
  caliente SPY +12m mediano +9,43% contra flojo +18,27%,
  producción forward caliente −0,94% anualizada (395 meses).
  Precios nuevos +0,77% i.a., usados −4,92%. Escenario por
  nivel; JS == Python.
- **CVI Semiconductores** (`strategies/semiconductors_beta.py`):
  bloque común 2001-07→2026-11, 304 meses. SMH 22,70× CAGR
  13,12% (vol 29,64%, DD mensual −64,7%, beta SPY 1,514,
  captura 1,556/1,493); SOXX 20,467× 12,66% (beta 1,584); SPY
  9,509× 9,30%. Corr. SMH-SOXX 0,983. SOXL diario desde 2010
  (4.215 sesiones): beta 2,966 contra SOXX (alfa −2,3 pb/día,
  R² 0,995, residuo 0,44%, rodante 252 en 2,962) contra 3,064
  contra SMH (R² 0,966); SOXL mensual 61,5×, DD −86,9%.
  Escenario regresión diaria; JS == Python.
- **CVII DGRO vs VIG** (`strategies/dividend_growth_dgro.py`):
  bloque común 2014-06→2026-11, 149 meses. DGRO 4,219× CAGR
  12,29% vol 13,60% DD −21,9% contra VIG 3,989× 11,78% y SPY
  4,591× 13,06%. Betas 0,853/0,833, captura DGRO 0,888/0,841,
  corr. DGRO-VIG 0,976, exceso 36m +5,22%. Yield de
  distribución 1,92% contra 1,53% y crecimiento de distribución
  2015–2025 8,41% contra 6,94% (SCHD contraste 10,60%, yield
  3,11%; NOBL 10,35% CAGR). Escenario mezcla; JS == Python.

### Notebooks, polish 21, borradores

- `notebooks/terminos_y_autos.ipynb` y
  `notebooks/semiconductores_y_dgro.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave24.py`. `notebooks/README.md` actualizado (ola 24).
- Polish 21: tira de edición ampliada a 80 entradas
  (CIV–CVII), nav/índice actualizados, riesgos renumerados a
  CVIII con 4 límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll enfocable,
  print sin tira, meta description actualizada. Sin gradientes
  ni dependencias nuevas. Gráficas de una sola unidad por eje
  (% i.a. en CIV, millones SAAR en CV, índice 1 log en
  CVI/CVII). `tests/validate_wave16.js` a `validate_wave23.js`:
  su check de riesgos se ajustó a CVIII (la renumeración lo
  dejaba sin destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-terminos-autos.md`,
  `2026-12-13-semiconductores-dgro.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 24; `make test` incluye test/validate de la ola 24.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python strategies/semiconductors_beta.py --refresh  # yfinance
.venv/bin/python strategies/dividend_growth_dgro.py --refresh
.venv/bin/python macro/terms_of_trade.py --refresh      # FRED serie a serie
.venv/bin/python macro/auto_sales.py
.venv/bin/python tests/test_wave24.py   # 16 OK, incl. notebooks
node tests/validate_wave24.js           # stub DOM olas 1-24,
                                        # escenarios ola 24 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-24 completas, exit 0 (1077 OK)
node --check docs/*.js                  # 116 archivos, todos OK
```

Sin navegador en la VM (igual que olas 1–23): pendiente ojo
humano en render real desktop + móvil, en especial tira de 80
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 24)

- Términos: precios de comercio con composición cambiante, no
  volúmenes ni balanza; puede mejorar por desplome de
  importaciones en recesión; interanual suaviza e infla
  correlaciones y oct-2025 falta en IQ/IR.
- Autos: nivel SAAR no comparable entre décadas (población,
  parque, crédito); coincide con sentimiento/producción más que
  adelantar; buckets forward solapados con pocas recesiones y
  era SPY desde 1993 en el forward.
- Semiconductores: SMH/SOXX corr. 0,98 con betas >1,5 y DD
  mensuales ~−65% (concentración, no diversificación); regresión
  diaria de SOXL describe el día, no el mes (decay por
  rebalanceo en horizontes largos); alfa diaria negativa es
  descriptiva, no coste medido.
- DGRO/VIG: bloque sin GFC, reglas sobre el pasado de las
  empresas, distribución recortable; yield TTM ≠ SEC; mezcla
  histórica sin costes ni impuestos y corr. 0,976 entre ambos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.


## Ola 25 — construcción, e-commerce, CIBR/HACK, IQLT/VIGI (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados en AUDIT antes de construir:**
  inicios HOUST/PERMIT ya mandaron en la sección XLII y la
  asequibilidad en la LXVI; grupo de control/PCE en la LXXXIX y
  concesionarios en la CV; SMH/SOXX en la CVI; VYMI (alto
  dividendo internacional) en la XCII y VEA/EFA en la XXXII.
  Pivotes declarados: CIX manda el dólar residencial
  (TTLCONS/PRRESCONS) y la cuota PRFI/PIB, CX la cuota
  e-commerce en pp, CXI es CIBR contra HACK con IGV/QQQ de
  contraste y BUG en bloque propio, y CXII es calidad IQLT
  contra dividendo creciente VIGI (distinto de VYMI, sin
  reutilizarlo) con VEA/VXUS de mercado amplio.
- **Verificación previa serie a serie (2026-12-13):** FRED
  TTLCONS/PRRESCONS/PNRESCONS (1993→2026-10), PRFI/GDPC1
  (trimestral), USCONS, MORTGAGE30US (semanal), HOUST, INDPRO,
  USREC, ECOMPCTSA/ECOMSA (1999-10→2026-09, cuota 17,9%),
  RSAFS y MRTSSM454USS responden en fredgraph.csv sin clave.
  **ECOMPCT devuelve HTML de error** (no existe con ese id en
  FRED; la cuota SA es ECOMPCTSA): no se finge. yfinance
  verificado: CIBR (2015-07-07→), HACK (2014-11-12→), BUG
  (2019-11-01→), IGV/QQQ, IQLT (2015-01-21→), VIGI/VYMI
  (2016-03-02→), VEA/VXUS/SPY al 2026-12-11 ajustado, con
  distribuciones.
- **FRED serie a serie** (`common/fred_wave25.py`, caché
  gitignored `data/cache_fred_wave25.csv`); yfinance ajustado en
  `data/cache_wave25.csv` y distribuciones/precio sin ajustar en
  `data/cache_wave25_dist*.csv` (`common/dist_wave25.py`). Sin
  datos fabricados. Decisiones durante la construcción: cuota
  PRFI/GDPC1 de series encadenadas declarada aproximada (máximo
  5,56% en 2022-06, no la cuota nominal de 2005); BUG no trunca
  el bloque común CIBR/HACK; SPY trimestral de CX sin trimestre
  parcial (hasta 2026-09).

### Qué se construyó

- **CIX Construcción** (`macro/construction_spending.py`):
  total 2.215,7 miles M SAAR al 2026-10 (−1,88% i.a.),
  residencial 864,9 (−7,2%, cuota 39,0% p25,4 contra máximo
  56,8% en 2005-11), no residencial +2,0%; inversión
  residencial real 4,76% del PIB real al 2026-09 (p89,7),
  hipoteca 30a 7,2%, inicios +2,83% i.a. Corr. con inicios
  0,683, con empleo 0,627, forward SPY +0,140; bucket desplome
  (43 meses) recesión en 12m 67,4% y SPY +12m mediano +4,75%
  contra caída +16,47% (380 meses). Escenario por régimen;
  JS == Python.
- **CX E-commerce** (`macro/ecommerce_retail.py`): cuota 17,9%
  al 2026-09 (máximo, +0,8 pp i.a., +3,8 pp en 5 años), ventas
  347,3 miles M/trimestre (+10,4% i.a.), salto COVID 10,9% →
  16,0%. Corr. pp-minorista −0,353 (denominador), forward SPY
  +0,234; bucket salto (13 trimestres) SPY +4t mediano
  +18,33% contra retroceso (6) +5,80% (99 trimestres). Sin
  tienda 17,0% del minorista mensual. Escenario por pp;
  JS == Python.
- **CXI Ciberseguridad** (`strategies/cybersecurity_cibr_hack.py`):
  bloque común 2015-07→2026-11, 136 meses. CIBR 5,357× CAGR
  15,96% (vol 21,45%, DD mensual −28,3%, beta SPY 0,995,
  captura 1,051/0,872); HACK 4,397× 13,96% (beta 0,933); IGV
  15,07%, QQQ 17,76%, SPY 13,47%. Corr. CIBR-HACK 0,962, con
  IGV 0,823. BUG bloque propio desde 2019-11: 3,061×, 17,33%
  CAGR, vol 28,09% (no comparable). Escenario mezcla;
  JS == Python.
- **CXII Calidad/dividendo intl** (`strategies/intl_quality_dividend.py`):
  bloque común 2016-03→2026-11, 128 meses. IQLT 2,517× CAGR
  9,04% vol 14,67% DD −28,4% contra VIGI 2,320× 8,21% y VEA
  2,553× 9,18% (SPY 14,45%): ninguna etiqueta bate a VEA.
  Betas a VEA 0,937/0,820, captura VIGI 0,830/0,798, corr.
  IQLT-VIGI 0,959, exceso 36m +6,91%. Yield de distribución
  2,50% contra 2,19% y crecimiento de distribución 2017–2025
  5,31% contra 6,74%. Escenario mezcla; JS == Python.

### Notebooks, polish 22, borradores

- `notebooks/construccion_y_ecommerce.ipynb` y
  `notebooks/ciberseguridad_y_calidad_internacional.ipynb`: sin
  outputs guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave25.py`. `notebooks/README.md` actualizado (ola 25).
- Polish 22: tira de edición ampliada a 84 entradas
  (CIX–CXII), nav/índice actualizados, riesgos renumerados a
  CXIII con 4 límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll enfocable,
  print sin tira, meta description actualizada. Sin gradientes
  ni dependencias nuevas. Gráficas de una sola unidad por eje
  (miles M SAAR en CIX, %/pp en CX, índice 1 log en CXI/CXII).
  `tests/validate_wave16.js` a `validate_wave24.js`: su check
  de riesgos se ajustó a CXIII (la renumeración lo dejaba sin
  destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-construccion-ecommerce.md`,
  `2026-12-13-ciberseguridad-calidad-internacional.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 25; `make test` incluye test/validate de la ola 25.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/construction_spending.py --refresh  # FRED serie a serie
.venv/bin/python macro/ecommerce_retail.py
.venv/bin/python strategies/cybersecurity_cibr_hack.py --refresh  # yfinance
.venv/bin/python strategies/intl_quality_dividend.py
.venv/bin/python tests/test_wave25.py   # 16 OK, incl. notebooks
node tests/validate_wave25.js           # stub DOM olas 1-25,
                                        # escenarios ola 25 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-25 completas, exit 0 (1116 OK)
node --check docs/*.js                  # 121 archivos, todos OK
```

Sin navegador en la VM (igual que olas 1–24): pendiente ojo
humano en render real desktop + móvil, en especial tira de 84
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 25)

- Construcción: gasto nominal sin deflactar y revisable; cuota
  PRFI/PIB encadenada aproximada; buckets forward solapados y
  el desplome marca recesión porque ya estás en ella; corr.
  contemporánea con Δhipoteca positiva por rezagos de ciclo.
- E-commerce: cuota mezcla adopción y denominador (sube cuando
  la tienda cae); sin tienda incluye catálogo/TV; 99 trimestres
  y un solo salto COVID; buckets descriptivos, no señal.
- Ciberseguridad: corr. 0,962 entre CIBR/HACK y 0,823 con
  software, sin GFC en el bloque desde 2015; BUG en otro bloque
  no comparable; el nicho concentra tecnología, no diversifica.
- IQLT/VIGI: bloque sin GFC, divisa sin cubrir, retenciones por
  país no modeladas, yield TTM ≠ SEC; menos beta de VIGI no es
  prima y ninguna etiqueta batió a VEA en esta década.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.


## Ola 26 — inventarios/PIB, duraderos PCE, SKYY/WCLD, QEMM/DGRE (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados en AUDIT antes de construir:**
  ratio inventarios/ventas ISRATIO/sectoriales/BUSINV ya mandó
  en la sección LXXV (ola 18) y ahorro en la LXXIV; PCEDG ya se
  sumó como bienes contra el grupo de control en la LXXXIX y
  autos en la CV; ciberseguridad CIBR/HACK en la CXI con IGV
  (software) de contraste y SMH/SOXX en la CVI; deuda emergente
  EMLC en la LXXI y alto dividendo internacional VYMI en la
  XCII, calidad internacional IQLT/VIGI en la CXII. Pivotes
  declarados: CXIV manda el flujo de inventarios y su
  contribución al PIB (ISRATIO solo contraste), CXV la cuota
  duraderos/PCE, CXVI es nube SKYY contra WCLD con IGV/QQQ/CIBR
  de contraste y SKYY/CLOU en bloque propio, y CXVII es calidad
  QEMM contra dividendo creciente DGRE en emergentes con
  EEM/VWO de mercado amplio (sin reutilizar EMLC/VYMI).
- **Verificación previa serie a serie (2026-12-13):** FRED
  CBI/CBIC1/A014RE1Q156NBEA/GDPC1 (1947→2026-07, contribución
  +0,1 pp), INDPRO, USREC, ISRATIO/BUSINV (1992→2026-09),
  PCEDG/PCE/PCEND/PCES/PCEPI/DGDSRA3M086SBEA (1959→2026-10,
  cuota 10,82%) y PCEC96/PCEDGC96 (real encadenado desde 2007)
  responden en fredgraph.csv sin clave. **DPCERO3M086SBEA
  devuelve HTML de error** (no existe con ese id en FRED): no
  se finge. yfinance verificado: SKYY (2011-07-06→), WCLD
  (2019-09-06→, 0 distribuciones en Yahoo), CLOU (2019-04-16→),
  IGV/QQQ/CIBR, QEMM (2014-06-05→), DGRE (2013-08-01→),
  EEM/VWO/SPY al 2026-12-11 ajustado, con distribuciones
  (SKYY/CLOU yield TTM 0,0% declarado).
- **FRED serie a serie** (`common/fred_wave26.py`, caché
  gitignored `data/cache_fred_wave26.csv`); yfinance ajustado en
  `data/cache_wave26.csv` y distribuciones/precio sin ajustar en
  `data/cache_wave26_dist*.csv` (`common/dist_wave26.py`, admite
  WCLD sin distribuciones). Sin datos fabricados. Decisiones
  durante la construcción: buckets CXIV/CXV en historia
  completa con SPY como submuestra desde 1993 declarada
  (`spy_quarters`/`spy_months`), no truncando el bucket; real
  largo de duraderos aproximado deflactando por su índice de
  precios propio (el encadenado oficial empieza en 2007);
  SKYY/CLOU no truncan el bloque común de nube.

### Qué se construyó

- **CXIV Inventarios/PIB** (`macro/inventory_gdp_contribution.py`):
  contribución +0,1 pp al 2026-09 (antes −0,3 pp, percentil
  25,4; extremos +4,4 pp en 1950-12 y −1,9 pp en 1949-06),
  flujo nominal 26,2 miles M SAAR, real 22,2 (0,09% del PIB
  real encadenado), PIB +4,21% anualizado, ISRATIO contraste
  1,33. Liquidación el 18,8% de los trimestres. Corr. con
  crecimiento del PIB 0,415, con INDPRO 0,655, forward SPY
  +0,079; bucket liquidación (20 trimestres) PIB +4t mediano
  +5,72%, SPY +12,32% (6 trimestres SPY) y recesión 25,0%
  contra atracón (170) PIB +2,94% y recesión 29,4% (314
  trimestres). Escenario por contribución; JS == Python.
- **CXV Duraderos PCE** (`macro/pce_durables_share.py`): cuota
  10,82% al 2026-10 (percentil 17,9, máximo 16,38% en 1986-09,
  mínimo 9,68% en 2020-04), 2.440,9 miles M SAAR (+7,23%
  nominal, +4,01% real aprox. i.a.; precio +2,95% contra PCEPI
  +3,84%), no duraderos 20,4% y servicios 68,8%, cuota real
  encadenada 13,0%. Corr. cuota-PCE 0,599, forward SPY −0,106;
  bucket desplome real (17 meses) SPY +12m mediano +29,5% y
  recesión 41,2% contra boom (219 meses, 27 SPY) +0,27% y
  16,9% (787 meses). Escenario por interanual real;
  JS == Python.
- **CXVI Nube** (`strategies/cloud_skyy_wcld.py`): bloque común
  2019-09→2026-11, 86 meses. SKYY 2,658× CAGR 14,61% (vol
  26,02%, DD mensual −48,9%, beta SPY 1,187, captura
  1,191/1,276); WCLD 1,768× 8,27% (vol 31,14%, DD −59,9%,
  beta 1,124); IGV 12,63%, QQQ 19,72%, CIBR 20,56%, SPY
  15,04%. Corr. SKYY-WCLD 0,903, con IGV 0,936 y con CIBR
  0,851. SKYY propio desde 2011-07: 8,173×, 14,68% CAGR; CLOU
  desde 2019-04: 7,20% (no comparables). Escenario mezcla;
  JS == Python.
- **CXVII Calidad/dividendo emergente**
  (`strategies/em_quality_dividend.py`): bloque común
  2014-06→2026-11, 149 meses. QEMM 1,805× CAGR 4,87% vol
  14,56% DD −27,7% contra DGRE 1,827× 4,97% vol 17,32% y EEM
  1,800× 4,85% (SPY 13,06%): ninguna etiqueta bate a EEM por
  mucho. Betas a EEM 0,815/0,952, captura QEMM 0,829/0,797,
  corr. QEMM-DGRE 0,952, exceso 36m −6,75%. Yield de
  distribución 3,07% contra 1,61% y crecimiento de distribución
  2016–2025 13,74% contra −2,06%. Escenario mezcla;
  JS == Python.

### Notebooks, polish 23, borradores

- `notebooks/inventarios_pib_y_duraderos.ipynb` y
  `notebooks/nube_y_calidad_emergente.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave26.py`. `notebooks/README.md` actualizado (ola 26).
- Polish 23: tira de edición ampliada a 88 entradas
  (CXIV–CXVII), nav/índice actualizados (añadida la entrada
  CIX–CXII que faltaba en el índice), riesgos renumerados a
  CXVIII con 4 límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll enfocable,
  print sin tira, meta description actualizada. Sin gradientes
  ni dependencias nuevas. Gráficas de una sola unidad por eje
  (pp en CXIV, % del PCE en CXV, índice 1 log en CXVI/CXVII).
  `tests/validate_wave16.js` a `validate_wave25.js`: su check
  de riesgos se ajustó a CXVIII (la renumeración lo dejaba sin
  destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-inventarios-duraderos.md`,
  `2026-12-13-nube-calidad-emergente.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 26; `make test` incluye test/validate de la ola 26.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/inventory_gdp_contribution.py --refresh  # FRED serie a serie
.venv/bin/python macro/pce_durables_share.py
.venv/bin/python strategies/cloud_skyy_wcld.py --refresh        # yfinance
.venv/bin/python strategies/em_quality_dividend.py
.venv/bin/python tests/test_wave26.py   # 16 OK, incl. notebooks
node tests/validate_wave26.js           # stub DOM olas 1-26,
                                        # escenarios ola 26 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-26 completas, exit 0 (1155 OK)
node --check docs/*.js                  # 126 archivos, todos OK
```

Sin navegador en la VM (igual que olas 1–25): pendiente ojo
humano en render real desktop + móvil, en especial tira de 88
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

## Ola 27 — ingreso personal, patrimonio Z.1, ROBO/BOTZ, DGRS/XSHD (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados en AUDIT antes de construir:**
  DSPI/DSPIC96 ya escalaron deuda de hogares (LIV),
  asequibilidad (LXVI), crédito al consumo (LXIX) y ahorro
  personal (LXXIV, donde mandó la tasa y el excedente contra
  base 2019); balance de hogares/morosidad en la LIV;
  ciberseguridad CIBR/HACK en la CXI, nube SKYY/WCLD en la
  CXVI y semiconductores SMH/SOXX en la CVI; small/value
  IWM/IWD/IWF en la XLVII, factores IWM en la XXIV y
  dividendo/calidad SCHD (large) en la LXXXII. Pivotes
  declarados: CXIX manda la composición del ingreso personal
  (cuotas salarial/de transferencias, residuo etiquetado,
  cuña fiscal, real per cápita derivado), CXX manda el stock
  de patrimonio neto Z.1 y el efecto riqueza forward, CXXI es
  robótica ROBO contra BOTZ con IGV/QQQ de contraste y
  ROBO/ROBT en bloque propio, y CXXII es filtro
  calidad/dividendo creciente DGRS contra alto
  dividendo/baja vol XSHD dentro del small cap con IWM de
  mercado amplio.
- **Verificación previa serie a serie (2026-12-13):** FRED
  PI/DSPI/DSPIC96/W209RC1/A576RC1/PCTR/W055RC1/PCEPI/POPTHM
  (1959→2026-10, salarios 48,94% del PI, transferencias
  18,90%), TNWBSHNO/TFAABSHNO/TABSHNO/OEHRENWBSHNO/HOEREPHRE
  (1945→2026-07, patrimonio 196,26 billones), GDP y PCEC96
  responden en fredgraph.csv sin clave. **A067RP1M027SBEA y
  BOGZ1FL154090005 / BOGZ1FL154090005Q / BOGZ1FL154190005Q /
  BOGZ1FL155035005Q / BOGZ1FL155035065Q devuelven HTML de
  error** (no existen con ese id en FRED): no se fingen; real
  per cápita derivado DSPIC96/POPTHM y patrimonio con los id
  vigentes TNWBSHNO/TFAABSHNO/TABSHNO/OEHRENWBSHNO. yfinance
  verificado: ROBO (2013-10-22→), BOTZ (2016-09-13→), ROBT
  (2018-03-05→), IGV/QQQ/SPY, DGRS (2013-07-25→), XSHD
  (2016-12-08→), IWM al 2026-12-11 ajustado, con
  distribuciones; **IRBO devuelve 404 en Yahoo** (sin
  historia): no se finge, ROBT hace de tercer envoltorio.
- **FRED serie a serie** (`common/fred_wave27.py`, caché
  gitignored `data/cache_fred_wave27.csv`); yfinance ajustado
  en `data/cache_wave27.csv` y distribuciones/precio sin
  ajustar en `data/cache_wave27_dist*.csv`
  (`common/dist_wave27.py`). Sin datos fabricados. Decisiones
  durante la construcción: buckets CXIX/CXX en historia
  completa con SPY/PCE como submuestra declarada
  (`spy_months`/`pce_quarters`), no truncando el bucket; el
  bucket de transferencias <10% no tiene SPY (antes de 1993)
  y publica `null` declarado en JSON/JS/tabla en vez de NaN;
  residuo de ingreso y pasivos Z.1 derivados y etiquetados;
  ROBO/ROBT no truncan el bloque común de robótica.

### Qué se construyó

- **CXIX Ingreso personal**
  (`macro/personal_income_composition.py`): salarios 48,94%
  del PI al 2026-10, transferencias 18,90% (percentil 97,8,
  máximo 33,48% en 2021-03, mínimo 5,87% en 1960-01),
  compensación 59,42%, residuo 21,68%, cuña fiscal 12,23%
  (máximo 15,16% en 2022-04), disponible 87,77% del
  personal; real +1,27% i.a., per cápita derivado 53.790 USD
  (+1,03%, máximo 61.764 en 2021-03). Corr. cuota
  transferencias-salarios −0,965, con ingreso real i.a.
  −0,257, forward SPY +0,178; bucket >20% (11 meses) ingreso
  real +12m mediano −1,37%, SPY +29,95% y recesión 0,0%
  contra <10% (178 meses, sin SPY) +4,40% y recesión 31,5%
  (801 meses). Escenario por cuota de transferencias;
  JS == Python.
- **CXX Patrimonio neto Z.1** (`macro/household_net_worth.py`):
  196,26 billones USD al 2026-09 (−0,67% trimestral, +8,65%
  i.a., pico 197,59 en 2026-06), 810,5% del ingreso
  disponible (percentil 98,9, máximo 825,3% en 2026-06,
  mediana 541,2%), 593,7% del PIB, financieros 154,04
  billones (70,5% de activos), pasivos derivados 22,11
  billones (10,1%), equity inmobiliario 35,73 billones
  (71,7% del inmobiliario; mínimo 46,0% en 2012-03). Corr.
  riqueza-PCE 0,581 contemporánea contra forward PCE 0,122
  y SPY −0,163; bucket destrucción (16 trimestres) PCE +4t
  mediano +2,05%, SPY +15,06% y recesión 43,8% contra euforia
  (75) +2,72%, +12,30% y 29,3% (298 trimestres). Escenario
  por cambio interanual; JS == Python.
- **CXXI Robótica** (`strategies/robotics_robo_botz.py`):
  bloque común 2016-09→2026-11, 122 meses. ROBO 2,482× CAGR
  9,36% (vol 23,22%, DD mensual −41,0%, beta SPY 1,335,
  captura 1,116/1,453); BOTZ 2,124× 7,69% (vol 24,29%, DD
  −51,9%, beta 1,329); IGV 15,66%, QQQ 19,14%, SPY 14,52%.
  Corr. ROBO-BOTZ 0,944, con QQQ 0,872 y con IGV 0,669.
  ROBO propio desde 2013-10: 2,813×, 8,23% CAGR; ROBT desde
  2018-03: 7,03% (no comparables). Escenario mezcla;
  JS == Python.
- **CXXII Small cap calidad/dividendo**
  (`strategies/smallcap_quality_dividend.py`): bloque común
  2016-12→2026-11, 119 meses. DGRS 2,143× CAGR 7,99% vol
  20,67% DD −33,1% contra XSHD 0,864× −1,46% vol 21,56% DD
  −41,6% e IWM 2,290× 8,72% (SPY 14,47%): el filtro calidad
  casi empata al small amplio y el alto dividendo se paga en
  precio. Betas a IWM 0,942/0,912, captura XSHD 0,767/1,085,
  corr. DGRS-XSHD 0,933, exceso 36m +41,3%. Yield de
  distribución 2,25% contra 5,35% y crecimiento de
  distribución 2018–2025 7,14% contra −5,35%. Escenario
  mezcla; JS == Python.

### Notebooks, polish 24, borradores

- `notebooks/ingreso_personal_y_patrimonio.ipynb` y
  `notebooks/robotica_y_small_calidad.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave27.py`. `notebooks/README.md` actualizado (ola 27).
- Polish 24: tira de edición ampliada a 92 entradas
  (CXIX–CXXII), nav/índice actualizados, riesgos renumerados
  a CXXIII con 4 límites nuevos, primeras columnas de tabla
  sin partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description actualizada.
  Sin gradientes ni dependencias nuevas. Gráficas de una sola
  unidad por eje (% del PI en CXIX, % del flujo SAAR en CXX,
  índice 1 log en CXXI/CXXII). `tests/validate_wave16.js` a
  `validate_wave26.js`: su check de riesgos se ajustó a
  CXXIII (la renumeración lo dejaba sin destino; mismo nº de
  checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-ingreso-patrimonio.md`,
  `2026-12-13-robotica-small-calidad.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 27; `make test` incluye test/validate de la ola 27.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/personal_income_composition.py --refresh  # FRED serie a serie
.venv/bin/python macro/household_net_worth.py
.venv/bin/python strategies/robotics_robo_botz.py --refresh        # yfinance
.venv/bin/python strategies/smallcap_quality_dividend.py
.venv/bin/python tests/test_wave27.py   # 16 OK, incl. notebooks
node tests/validate_wave27.js           # stub DOM olas 1-27,
                                        # escenarios ola 27 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-27 completas, exit 0 (1195 OK)
node --check docs/*.js                  # 131 archivos, todos OK
```

Sin navegador en la VM (igual que olas 1–26): pendiente ojo
humano en render real desktop + móvil, en especial tira de 92
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

## Ola 28 — margen corporativo, inversión empresarial, ARKG/IDNA, XMHQ/DON (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados en AUDIT antes de construir:**
  cuota de beneficio CPATAX/GDI en la LXX (ola 17, donde
  mandó la cuota del ingreso), pedidos core de capex en la
  XCIX (encuesta de pedidos), robótica CXXI/nube CXVI/
  ciberseguridad CXI como nichos previos sin biotecnología,
  small calidad/dividendo DGRS/XSHD en la CXXII y SCHD large
  en la LXXXII. Pivotes declarados: CXXIV manda el margen no
  financiero sobre valor añadido bruto (denominador distinto,
  con compensación/tipo/payout dentro del VA), CXXV manda el
  gasto realizado equipo/estructuras/IP como cuota del PIB,
  CXXVI es genómica ARKG contra IDNA con XBI/IBB de contraste
  biotech amplio, y CXXVII es filtro calidad/dividendo
  XMHQ contra DON dentro del mid cap con IJH amplio y GFC
  incluida.
- **Verificación previa serie a serie (2026-12-13):** FRED
  A455RC1Q027SBEA/A463RC1Q027SBEA/W328RC1Q027SBEA/
  A460RC1Q027SBEA/B465RC1Q027SBEA/B467RC1Q027SBEA/
  A466RD3Q052SBEA/A454RC1Q027SBEA (1947→2026-07, margen tras
  impuestos 15,20% del VA), PNFI/Y033RC1Q027SBEA/
  B009RC1Q027SBEA/Y001RC1Q027SBEA (equipo+estructuras+IP =
  PNFI), Y033RE1Q156NBEA/Y033RX1Q020SBEA/GDP/GDPC1/USREC/
  CPATAX/GDI responden en fredgraph.csv sin clave.
  **Y032RC1Q027SBEA devuelve HTML de error** (no existe con
  ese id) **y PNFIC96 está discontinuada en 2017**: no se
  fingen ni se usan. yfinance verificado: ARKG
  (2014-10-31→), IDNA (2019-06-14→), XBI/IBB/QQQ/SPY, XMHQ
  (2006-12-01→), DON (2006-06-16→), IJH al 2026-12-11
  ajustado, con distribuciones; ARKG sin distribuciones
  desde 2022 (crecimiento 2020→2025 −100% declarado).
- **FRED serie a serie** (`common/fred_wave28.py`, caché
  gitignored `data/cache_fred_wave28.csv`); yfinance ajustado
  en `data/cache_wave28.csv` y distribuciones/precio sin
  ajustar en `data/cache_wave28_dist*.csv`
  (`common/dist_wave28.py`). Sin datos fabricados. Decisiones
  durante la construcción: buckets CXXIV/CXXV en historia
  completa con SPY como submuestra declarada
  (`spy_quarters`), no truncando el bucket; ARKG propio desde
  2014 no trunca el bloque común genómico; prefijo de ids
  mid cap `mc-` (el `mq-` ya era MTUM/QUAL de la XCVII,
  detectado por el validador de ids duplicados).

### Qué se construyó

- **CXXIV Margen corporativo**
  (`macro/corporate_margin_valueadded.py`): tras impuestos
  15,20% del VA al 2026-09 (percentil 99,7, máximo 15,49% en
  2021-06, mínimo 4,48% en 2001-12, mediana 8,83%), antes
  19,60%, compensación 53,96%, tipo efectivo 22,43%, payout
  56,65%, cuota GDI contraste 12,12%, beneficio +21,00%
  interanual contra VA +8,54%. Corr. margen-compensación
  −0,832, forward SPY +0,244 y PIB real +0,034; bucket >13%
  (19 trimestres) PIB +4t mediano +2,60%, SPY +17,72% y
  recesión 0,0% contra <8% (110) +3,25%, +1,27% y 34,5%
  (314 trimestres). Escenario por margen; JS == Python.
- **CXXV Inversión empresarial**
  (`macro/business_investment_equipment.py`): PNFI 15,01% del
  PIB (percentil 99,4), equipo 6,22% (percentil 57,1, máximo
  8,05% en 1979-03, mínimo 4,53% en 2009-06), estructuras
  2,95%, IP 5,85% (récord), mezcla 41,4/19,7/38,9; equipo
  nominal +20,16% interanual, real +14,29%, contribución
  aprox. +1,11 pp. Corr. cuota equipo-IP −0,156, forward SPY
  −0,138; bucket >7% (48 trimestres) recesión 41,7% contra
  5–6% (118) 22,0%. Escenario por cuota de equipo;
  JS == Python.
- **CXXVI Genómica** (`strategies/genomics_arkg_idna.py`):
  bloque común 2019-06→2026-11, 89 meses. ARKG 1,318× CAGR
  3,80% (vol 40,75%, DD mensual −79,5%, beta XBI 1,256,
  captura 1,234/1,320); IDNA 1,597× 6,51% (vol 25,89%, DD
  −65,9%, beta 0,846); XBI 8,59%, IBB 10,22%, QQQ 19,20%,
  SPY 14,76%. Corr. ARKG-IDNA 0,848, con XBI 0,821/0,871.
  ARKG propio desde 2014-10: 2,337×, 7,28% CAGR (no
  comparable). Escenario mezcla; JS == Python.
- **CXXVII Mid cap calidad/dividendo**
  (`strategies/midcap_quality_dividend.py`): bloque común
  2006-12→2026-11, 239 meses, con GFC. XMHQ 5,870× CAGR
  9,29% vol 17,61% DD −52,3% contra DON 5,226× 8,66% vol
  18,30% DD −56,2% e IJH 6,013× 9,43% (SPY 10,59%): el
  filtro casi empata al mid amplio con menos beta. Betas a
  IJH 0,924/0,955, corr. 0,907, exceso 36m +4,28%. Yield de
  distribución 0,57% contra 2,51% y crecimiento de
  distribución 2010–2025 7,90% contra 6,93%. Escenario
  mezcla; JS == Python.

### Notebooks, polish 25, borradores

- `notebooks/margen_e_inversion_empresarial.ipynb` y
  `notebooks/genomica_y_midcap_calidad.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave28.py`. `notebooks/README.md` actualizado (ola 28).
- Polish 25: tira de edición ampliada a 96 entradas
  (CXXIV–CXXVII), nav/índice actualizados, riesgos
  renumerados a CXXVIII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del VA en
  CXXIV, % del PIB en CXXV, índice 1 log en CXXVI/CXXVII).
  `tests/validate_wave16.js` a `validate_wave27.js`: su check
  de riesgos se ajustó a CXXVIII (la renumeración lo dejaba
  sin destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-margen-inversion.md`,
  `2026-12-13-genomica-midcap.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 28; `make test` incluye test/validate de la ola 28.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/corporate_margin_valueadded.py --refresh  # FRED serie a serie
.venv/bin/python macro/business_investment_equipment.py
.venv/bin/python strategies/genomics_arkg_idna.py --refresh       # yfinance
.venv/bin/python strategies/midcap_quality_dividend.py
.venv/bin/python tests/test_wave28.py   # 16 OK, incl. notebooks
node tests/validate_wave28.js           # stub DOM olas 1-28,
                                        # escenarios ola 28 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-28 completas, exit 0 (1234 OK)
node --check docs/*.js                  # 136 archivos, todos OK
```

Sin navegador en la VM (igual que olas 1–27): pendiente ojo
humano en render real desktop + móvil, en especial tira de 96
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

## Ola 29 — ingresos/gasto público, apertura comercial, UFO/ARKX, QUAL/SPHQ (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados en AUDIT antes de construir:**
  deuda/déficit/intereses ya en la LIX (ola 15, donde
  FGRECPT solo escaló intereses), balanza/pass-through en
  la LX y términos de intercambio IQ/IR en la CIV,
  defensa ITA/XAR en la CI y nichos robótica CXXI/genómica
  CXXVI, MTUM vs QUAL ya en la XCVII (ola 22), small
  calidad CXXII, mid calidad CXXVII y SCHD large LXXXII.
  Pivotes declarados: CXXIX manda los flujos brutos
  federal y estatal/local como cuota del PIB (tamaño del
  Estado, no deuda/déficit), CXXX manda la apertura bruta
  (X+M)/PIB con composición bienes/servicios (no la
  balanza neta), CXXXI es espacio UFO contra ARKX con ROKT
  de contraste indexado, y CXXXII es QUAL contra SPHQ con
  MTUM solo contraste en la misma tabla y JQUA/SPHQ en
  bloques propios.
- **Verificación previa serie a serie (2026-12-13):** FRED
  FGRECPT/FGEXPND/W006RC1Q027SBEA/W023RC1Q027SBEA/SLEXPND/
  GCE/FGCE/SLCE/FYFRGDA188S/FYONGDA188S (1947→2026-09,
  gasto federal 23,91% del PIB), EXPGS/IMPGS/NETEXP/
  A253RC1Q027SBEA/A255RC1Q027SBEA/EXPGSC1/IMPGSC1/GDP/
  GDPC1/USREC responden en fredgraph.csv sin clave.
  **SLRECPT, W068RC1Q027SBEA, A823RC1Q027SBEA,
  W021RC1Q027SBEA y W019RC1Q027SBEA devuelven HTML de
  error** (no existen con ese id en FRED): no se fingen;
  estatal/local usa W023RC1Q027SBEA/SLEXPND y W006 es
  ingreso fiscal federal (no estatal/local, verificado).
  yfinance verificado: UFO (2019-04-11→), ARKX
  (2021-03-30→, sin distribuciones), ROKT (2018-10-23→),
  QUAL (2013-07-18→), SPHQ (2005-12-06→), MTUM
  (2013-04-18→), JQUA (2017-11-09→), QQQ/SPY al 2026-12-11
  ajustado, con distribuciones.
- **FRED serie a serie** (`common/fred_wave29.py`, caché
  gitignored `data/cache_fred_wave29.csv`); yfinance
  ajustado en `data/cache_wave29.csv` y distribuciones/
  precio sin ajustar en `data/cache_wave29_dist*.csv`
  (`common/dist_wave29.py`). Sin datos fabricados.
  Decisiones durante la construcción: suma federal +
  estatal/local etiquetada bruta (duplica grants-in-aid,
  no consolidada); servicios = residuo etiquetado total
  menos bienes; buckets CXXIX/CXXX en historia completa
  con SPY como submuestra declarada (`spy_quarters`), el
  bucket de apertura <18% no tiene SPY (antes de 1993) y
  publica `null` declarado; ARKX sin distribuciones
  publica crecimiento `null` (no −100% fingido) y su
  columna vacía obligó a convertir el índice de
  distribuciones a fecha en `dist_growth`.

### Qué se construyó

- **CXXIX Ingresos/gasto público**
  (`macro/government_receipts_outlays.py`): ingresos
  federales 18,44% del PIB al 2026-09 (percentil 74,6),
  gasto federal 23,91% (percentil 91,8, máximo 44,55% en
  2020-06, mínimo 13,70% en 1950-09, mediana 20,91%),
  estatal/local 12,93%/14,00%, suma bruta de gasto
  37,91%, consumo público 17,45%, fiscal 62,98% de los
  ingresos federales, consumo 26,03% del gasto federal
  contra 80,16% del estatal/local, ahorro corriente
  federal −5,47% del PIB. Corr. gasto-ingresos 0,246,
  forward SPY +0,124 y PIB real −0,070; bucket >26% (6
  trimestres) SPY +4t mediano +2,42% y recesión 0,0%
  contra 23–26% (37) +17,56% y 5,4% (314 trimestres).
  Escenario por gasto federal; JS == Python.
- **CXXX Apertura comercial**
  (`macro/trade_openness_gdp.py`): exportaciones 11,36%
  del PIB, importaciones 15,02%, apertura 26,38%
  (percentil 83,7, máximo 31,19% en 2011-09, mínimo 7,55%
  en 1950-03, mediana 19,05%), neto −3,66% (bienes
  −4,78%, servicios +1,12%), volumen real +2,06%/+10,18%
  interanual. Corr. apertura-neto −0,837, X-M 0,951,
  forward SPY −0,115; bucket >28% (24 trimestres) SPY +4t
  +10,49% contra 18–24% (77) +18,77% y <18% (151) sin
  SPY. Escenario por apertura; JS == Python.
- **CXXXI Espacio** (`strategies/space_ufo_arkx.py`):
  bloque común 2021-03→2026-11, 68 meses. UFO 1,511× CAGR
  7,56% (vol 32,67%, DD mensual −48,1%, beta ROKT 1,259,
  captura 1,112/1,499); ARKX 1,343× 5,34% (vol 27,65%,
  DD −41,2%, beta 1,022); ROKT 17,69%, QQQ 14,27%, SPY
  12,91%. Corr. UFO-ARKX 0,844, con ROKT 0,920/0,882.
  UFO propio desde 2019-04: 1,681×, 7,08% CAGR (no
  comparable). Yield UFO 0,39%, ARKX 0,00% sin
  distribuciones. Escenario mezcla; JS == Python.
- **CXXXII Calidad large**
  (`strategies/largecap_quality_qual_sphq.py`): bloque
  común 2013-07→2026-11, 160 meses. QUAL 5,262× CAGR
  13,26% vol 14,48% DD −27,8% contra SPHQ 5,380× 13,45%
  vol 13,76% DD −24,3%, MTUM solo contraste 13,75% y SPY
  13,53% (QQQ 18,55%): dos definiciones de calidad, mismo
  beta large. Betas a SPY 0,990/0,904, corr. QUAL-SPHQ
  0,958 y con MTUM 0,818, exceso 36m −3,11%. Yield de
  distribución 0,90% contra 1,07% y crecimiento 2016–2025
  6,69% contra 7,20%. SPHQ propio desde 2005-12 con GFC
  (7,063×, 9,80%, DD −53,8%) y JQUA propio 14,54%.
  Escenario mezcla; JS == Python.

### Notebooks, polish 26, borradores

- `notebooks/gobierno_y_apertura_comercial.ipynb` y
  `notebooks/espacio_y_calidad_large.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave29.py`. `notebooks/README.md` actualizado (ola 29).
- Polish 26: tira de edición ampliada a 100 entradas
  (CXXIX–CXXXII), nav/índice actualizados, riesgos
  renumerados a CXXXIII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PIB
  en CXXIX/CXXX, índice 1 log en CXXXI/CXXXII).
  `tests/validate_wave16.js` a `validate_wave28.js`: su
  check de riesgos se ajustó a CXXXIII (la renumeración lo
  dejaba sin destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-gobierno-apertura.md`,
  `2026-12-13-espacio-calidad-large.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 29; `make test` incluye test/validate de la ola 29.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/government_receipts_outlays.py --refresh  # FRED serie a serie
.venv/bin/python macro/trade_openness_gdp.py
.venv/bin/python strategies/space_ufo_arkx.py --refresh           # yfinance
.venv/bin/python strategies/largecap_quality_qual_sphq.py
.venv/bin/python tests/test_wave29.py   # 16 OK, incl. notebooks
node tests/validate_wave29.js           # stub DOM olas 1-29,
                                        # escenarios ola 29 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-29 completas, exit 0 (1273 OK)
node --check docs/*.js                  # 141 archivos, todos OK
```

Sin navegador en la VM (igual que olas 1–28): pendiente ojo
humano en render real desktop + móvil, en especial tira de 100
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 29)

- Gobierno: flujos corrientes NIPA, no presupuesto ni
  deuda (LIX); suma federal+estatal/local duplica
  grants-in-aid; bucket >26% son 6 trimestres de crisis y
  los buckets solapados no anuncian bolsa ni recesión.
- Apertura: (X+M)/PIB sube con precios de importación y
  PIB débil; servicios residuo etiquetado; bucket <18%
  sin SPY no comparable; balanza ya en LX, términos CIV.
- Espacio: bloque común desde 2021 sin GFC ni dot-com,
  nicho concentrado con captura bajista >1 contra ROKT;
  ARKX activo sin distribuciones; UFO propio no comparable.
- Calidad large: común desde 2013 sin GFC (SPHQ propio
  desde 2005 sí), corr. 0,96 entre definiciones y ~0,95+
  con SPY; MTUM solo contraste (XCVII); yield TTM, no SEC;
  mezcla histórica sin costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 30 — impuestos E/L, precios comercio, cannabis, valor large (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados en AUDIT antes de construir:**
  flujos de gobierno federal/estatal-local ya en la CXXIX
  (ola 29), apertura bruta en la CXXX, términos BLS IQ/IR en
  la CIV y pass-through en la LX, sin sección previa de
  cannabis, valor Russell IWD en XXIV/XLVII y calidad large
  en la CXXXII. Pivotes declarados: CXXXIV manda la
  composición fiscal estatal/local (propiedad/ventas/
  personales), CXXXV manda precios BEA bienes contra
  servicios con términos por bloque, CXXXVI es cannabis
  MSOS contra YOLO con MJ de contraste antiguo y CNBS
  propio, y CXXXVII es VTV contra IVE con IWD solo contraste
  en la misma tabla y VUG crecimiento.
- **Verificación previa serie a serie (2026-12-13):** FRED
  W070RC1Q027SBEA/W071RC1Q027SBEA/W072RC1Q027SBEA/
  B248RC1Q027SBEA/B249RC1Q027SBEA/W023RC1Q027SBEA/SLEXPND
  (1947→2026-09, impuestos 8,51% del PIB; ventas/propiedad
  desde 1958), B020RG3Q086SBEA/B253RG3Q086SBEA/
  B646RG3Q086SBEA/B021RG3Q086SBEA/B255RG3Q086SBEA/
  B656RG3Q086SBEA/GDP/GDPC1/USREC responden en fredgraph.csv
  sin clave y cuadran con tablas BEA 3.3/4.2.4.
  **B250RC1Q027SBEA, A253RG3Q086SBEA, A255RG3Q086SBEA,
  D253RG3Q086SBEA y A020RG3Q086SBEA devuelven HTML de
  error** (no existen con ese id) **y B647RG3Q086SBEA no es
  importaciones de servicios** (128,19 contra 130,89 de la
  tabla; la correcta es B656RG3Q086SBEA): no se fingen.
  yfinance verificado: MSOS (2020-09-02→, 1 distribución),
  YOLO (2019-04-18→), MJ (2015-12-03→), CNBS (2019-07-23→),
  VTV/VUG (2004-01-30→), IVE/IWD (2000-05-26→), SPY/QQQ al
  2026-12-11 ajustado, con distribuciones.
- **FRED serie a serie** (`common/fred_wave30.py`, caché
  gitignored `data/cache_fred_wave30.csv`); yfinance ajustado
  en `data/cache_wave30.csv` y distribuciones/precio sin
  ajustar en `data/cache_wave30_dist*.csv`
  (`common/dist_wave30.py`). Sin datos fabricados. Decisiones
  durante la construcción: corporativo y otros de producción
  residuos etiquetados (identidad NIPA); buckets CXXXIV/
  CXXXV en historia completa con SPY como submuestra
  declarada (`spy_quarters`), buckets de impuestos <7,5%
  sin SPY publican `null` declarado; prefijo de ids valor
  `vv-` (el `vt-` era vol targeting y el `vl-` también,
  detectado por el validador de ids duplicados); IWD no se
  duplica en la carga de precios de la CXXXVII.

### Qué se construyó

- **CXXXIV Impuestos estatales/locales**
  (`macro/state_local_taxes.py`): 8,51% del PIB al 2026-09
  (percentil 42,3, máximo 9,69% en 2022-03, mínimo 4,72% en
  1947-03, mediana 8,64%), 65,83% de ingresos corrientes;
  propiedad 29,34% del total (máximo 45,33% en 1958-06),
  personales 23,87%, ventas 23,34%, corporativo residuo
  7,03%, otros de producción 16,42%. Corr. cuota
  propiedad-personales −0,955, forward SPY −0,125 y PIB real
  −0,181; bucket >8,5% (184 trimestres) PIB +4t mediano
  +2,76%, SPY +15,03% y recesión 19,0% contra 7,5–8,5%
  (47, solo 4 con SPY) +3,01%, +18,92% y 46,8% (314
  trimestres). Escenario por impuestos/PIB; JS == Python.
- **CXXXV Precios de comercio**
  (`macro/trade_prices_goods_services.py`): X bienes
  +9,95% i.a., M bienes +8,94% (percentil 86,3), X
  servicios +5,96%, M servicios +4,37%, brecha M
  bienes−servicios 4,57 pp; términos bienes 111,13
  (percentil 58,3, máximo 169,04 en 1947-03), servicios
  106,91, total 111,41. Corr. M bienes-servicios 0,752,
  X−M bienes 0,861, forward SPY −0,210; bucket M bienes
  >5% (83 trimestres) SPY +4t +10,97% y recesión 38,6%
  contra −5–0% (93) +18,23% y 15,1% (310 trimestres).
  Escenario por inflación M bienes; JS == Python.
- **CXXXVI Cannabis** (`strategies/cannabis_msos_yolo.py`):
  bloque común 2020-09→2026-11, 74 meses. MSOS 0,157× CAGR
  −25,93% (vol 71,25%, DD mensual −95,0%, beta SPY 1,433,
  captura 0,625/1,754); YOLO 0,236× −20,89% (vol 55,47%,
  DD −92,4%, beta 1,448); MJ −23,74%, QQQ 15,67%, SPY
  15,04%. Corr. MSOS-YOLO 0,931, con MJ 0,901. YOLO propio
  desde 2019-04: 0,105×, −25,73% CAGR (no comparable);
  CNBS propio −26,59%. Yield MSOS/YOLO 0,00%, crecimiento
  MSOS `null` declarado. Escenario mezcla; JS == Python.
- **CXXXVII Valor large** (`strategies/value_large_vtv_ive.py`):
  bloque común 2004-01→2026-11, 274 meses, con GFC. VTV
  8,173× CAGR 9,64% vol 14,46% DD −54,8% contra IVE 7,023×
  8,91% vol 15,07% DD −56,7%, IWD solo contraste 9,04%,
  SPY 10,50% y VUG 11,70%: dos definiciones de valor, mismo
  beta large. Betas a SPY 0,928/0,978, corr. VTV-IVE 0,987
  y con IWD 0,992, exceso 36m +9,83%. Yield de
  distribución 1,91% contra 1,57% y crecimiento 2010–2025
  7,85% contra 6,98%. IVE propio desde 2000-05 (6,978×,
  7,61%, DD −56,7%). Escenario mezcla; JS == Python.

### Notebooks, polish 27, borradores

- `notebooks/impuestos_y_precios_comercio.ipynb` y
  `notebooks/cannabis_y_valor_large.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave30.py`. `notebooks/README.md` actualizado (ola 30).
- Polish 27: tira de edición ampliada a 104 entradas
  (CXXXIV–CXXXVII), nav/índice actualizados, riesgos
  renumerados a CXXXVIII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del total
  en CXXXIV, % interanual en CXXXV, índice 1 log en
  CXXXVI/CXXXVII). `tests/validate_wave16.js` a
  `validate_wave29.js`: su check de riesgos se ajustó a
  CXXXVIII (la renumeración lo dejaba sin destino; mismo nº
  de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-impuestos-precios-comercio.md`,
  `2026-12-13-cannabis-valor-large.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 30; `make test` incluye test/validate de la ola 30.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/state_local_taxes.py --refresh       # FRED serie a serie
.venv/bin/python macro/trade_prices_goods_services.py
.venv/bin/python strategies/cannabis_msos_yolo.py --refresh  # yfinance
.venv/bin/python strategies/value_large_vtv_ive.py
.venv/bin/python tests/test_wave30.py   # 16 OK, incl. notebooks
node tests/validate_wave30.js           # stub DOM olas 1-30,
                                        # escenarios ola 30 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-30 completas, exit 0 (1312 OK)
node --check docs/*.js                  # 146 archivos, todos OK
```

Sin navegador en la VM (igual que olas 1–29): pendiente ojo
humano en render real desktop + móvil, en especial tira de 104
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 30)

- Impuestos E/L: agregado NIPA de estados/municipios muy
  distintos, no carga de un hogar; corporativo/otros
  residuos etiquetados; ventas/propiedad desde 1958;
  buckets <7,5% sin SPY no comparables; flujos ya en CXXIX.
- Precios comercio: índices BEA encadenados con composición
  y revisiones, no aranceles; apertura ya en CXXX, términos
  BLS en CIV; buckets solapados no anuncian bolsa.
- Cannabis: bloque común desde 2020 sin GFC ni dot-com,
  nicho regulatorio con DD >90% y captura bajista >1; MSOS
  vía swaps y casi sin distribuciones; MJ/CNBS no
  comparables.
- Valor large: común desde 2004 con GFC, corr. 0,99 entre
  definiciones y ~0,93+ con SPY; IWD solo contraste
  (XXIV/XLVII); yield TTM, no SEC; mezcla sin costes ni
  impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 31 — impuestos federales, volúmenes comercio, apuestas, crecimiento large (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados antes de construir:** flujos de
  gobierno ya en la CXXIX (ola 29), impuestos estatales/
  locales en la CXXXIV (ola 30), apertura bruta en la CXXX,
  precios BEA en la CXXXV, sin sección previa de apuestas,
  crecimiento Russell IWF en la XXIV (factores) y valor
  large en la CXXXVII. Pivotes declarados: CXXXIX manda la
  composición fiscal federal (personales/corporativo/
  producción/aduanas), CXL manda volúmenes reales BEA bienes
  contra servicios con ratio de volumen por bloque, CXLI es
  apuestas BETZ contra PEJ con XLY de contraste, y CXLII es
  VUG contra IVW con IWF solo contraste en la misma tabla y
  VTV valor.
- **Verificación previa serie a serie (2026-12-13):** FRED
  W006RC1Q027SBEA/A074RC1Q027SBEA/W007RC1Q027SBEA/
  B234RC1Q027SBEA/B235RC1Q027SBEA/B075RC1Q027SBEA/
  W008RC1Q027SBEA/W780RC1Q027SBEA/FGRECPT (1947→2026-09,
  impuestos 11,62% del PIB; excise/aduanas/resto desde
  1959; identidad personales+producción+corporativo+resto
  = total 3839,72 verificada), B020RA3Q086SBEA/
  B253RA3Q086SBEA/B646RA3Q086SBEA/B021RA3Q086SBEA/
  B255RA3Q086SBEA/B656RA3Q086SBEA/GDP/GDPC1/USREC responden
  en fredgraph.csv sin clave; media 2017 de los seis índices
  de cantidad = 100,0 verificada. **LCA no existe en Yahoo**
  (SPAC Landcadia Holdings II que pasó a GNOG en 2020) **y
  BJK devuelve vacío** (posiblemente deslistado): no se
  fingen, pivote declarado a PEJ. yfinance verificado: BETZ
  (2020-06-04→, 4 distribuciones irregulares), PEJ
  (2005-06-23→), XLY (1998-12-22→), VUG/VTV (2004-01-30→),
  IVW/IWF (2000-05-26→), SPY/QQQ al 2026-12-11 ajustado,
  con distribuciones.
- **FRED serie a serie** (`common/fred_wave31.py`, caché
  gitignored `data/cache_fred_wave31.csv`); yfinance ajustado
  en `data/cache_wave31.csv` y distribuciones/precio sin
  ajustar en `data/cache_wave31_dist*.csv`
  (`common/dist_wave31.py`). Sin datos fabricados. Decisiones
  durante la construcción: otros de producción residuo
  etiquetado (identidad NIPA); contribuciones a la seguridad
  social separadas del impuesto corriente; buckets CXXXIX/
  CXL en historia completa con SPY como submuestra declarada
  (`spy_quarters`), bucket federal >12,5% con solo 6
  trimestres de SPY declarado; prefijos de ids `ft-`/`tv-`/
  `bt-`/`gg-` sin colisión (validador de ids duplicados);
  un error transitorio de nombre de archivo
  (volúmenes escribiendo sobre `tradeprices-data.js`) se
  detectó por el validador y se regeneraron ambos archivos
  desde caché antes de publicar cifras.

### Qué se construyó

- **CXXXIX Impuestos federales**
  (`macro/federal_tax_composition.py`): 11,62% del PIB al
  2026-09 (percentil 52,4, máximo 17,15% en 1951-03, mínimo
  7,64% en 2009-09, mediana 11,47%), 62,98% de ingresos
  corrientes (seguridad social 34,01%); personales 71,32%
  del total, corporativo 17,55%, producción/importaciones
  9,95% (aduanas 7,17%, máximo 9,75% en 2025-12; excise
  2,75%), resto del mundo 1,18%. Corr. cuota personal-
  corporativa −0,970, forward SPY −0,198 y PIB real +0,051;
  bucket >12,5% (91 trimestres, 6 con SPY) PIB +4t mediano
  +3,22%, SPY −6,17% y recesión 42,9% contra 9,5–11% (113)
  +2,82%, +17,52% y 13,3% (314 trimestres). Escenario por
  impuestos/PIB; JS == Python.
- **CXL Volúmenes de comercio**
  (`macro/trade_volumes_goods_services.py`): X bienes
  +4,40% i.a., M bienes +13,71% (percentil 82,2), X
  servicios −1,82%, M servicios −2,30%, brecha M
  bienes−servicios 16,02 pp; ratio de volumen bienes 83,52
  (percentil 2,2, máximo 262,96 en 1947-09), servicios
  86,72, total 83,33. Corr. M bienes-servicios 0,321,
  X−M bienes 0,192, forward SPY −0,077; bucket M bienes
  >5% (173 trimestres) SPY +4t +13,62% y recesión 19,7%
  contra −5–0% (26) +24,89% y 46,2% (310 trimestres).
  Escenario por crecimiento M bienes; JS == Python.
- **CXLI Apuestas** (`strategies/sports_betting_betz_pej.py`):
  bloque común 2020-06→2026-11, 77 meses. BETZ 1,106× CAGR
  1,58% (vol 28,99%, DD mensual −59,0%, beta SPY 1,270,
  captura 0,918/1,534); PEJ 2,413× 14,72% (vol 23,05%,
  DD −33,4%, beta 1,107); XLY 11,24%, QQQ 17,10%, SPY
  15,97%. Corr. BETZ-PEJ 0,793, con XLY 0,614. PEJ propio
  desde 2005-06: 5,430×, 8,22% CAGR (no comparable). Yield
  BETZ 6,10% irregular (4 distribuciones), PEJ 0,48%.
  Escenario mezcla; JS == Python.
- **CXLII Crecimiento large** (`strategies/growth_large_vug_ivw.py`):
  bloque común 2004-01→2026-11, 274 meses, con GFC. VUG
  12,512× CAGR 11,70% vol 16,50% DD −47,2% contra IVW
  11,939× 11,47% vol 15,49% DD −45,4%, IWF solo contraste
  11,46%, SPY 10,50% y VTV 9,64%: dos definiciones de
  crecimiento, mismo beta large. Betas a SPY 1,080/1,022,
  corr. VUG-IVW 0,987 y con IWF 0,994, exceso 36m −6,28%.
  Yield de distribución 0,44% contra 0,40% y crecimiento
  2010–2025 7,29% contra 5,34%. IVW propio desde 2000-05
  (8,317×, 8,32%, DD −53,4%). Escenario mezcla; JS == Python.

### Notebooks, polish 28, borradores

- `notebooks/impuestos_federales_y_volumenes_comercio.ipynb` y
  `notebooks/apuestas_y_crecimiento_large.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave31.py`. `notebooks/README.md` actualizado (ola 31).
- Polish 28: tira de edición ampliada a 108 entradas
  (CXXXIX–CXLII), nav/índice actualizados, riesgos
  renumerados a CXLIII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del total
  en CXXXIX, % interanual en CXL, índice 1 log en
  CXLI/CXLII). `tests/validate_wave16.js` a
  `validate_wave30.js`: su check de riesgos se ajustó a
  CXLIII (la renumeración lo dejaba sin destino; mismo nº
  de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-impuestos-federales-volumenes-comercio.md`,
  `2026-12-13-apuestas-crecimiento-large.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 31; `make test` incluye test/validate de la ola 31.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/federal_tax_composition.py --refresh       # FRED serie a serie
.venv/bin/python macro/trade_volumes_goods_services.py
.venv/bin/python strategies/sports_betting_betz_pej.py --refresh  # yfinance
.venv/bin/python strategies/growth_large_vug_ivw.py
.venv/bin/python tests/test_wave31.py   # 16 OK, incl. notebooks
node tests/validate_wave31.js           # stub DOM olas 1-31,
                                        # escenarios ola 31 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-31 completas, exit 0 (1351 OK)
node --check docs/*.js                  # 151 archivos, todos OK
```

Sin navegador en la VM (igual que olas 1–30): pendiente ojo
humano en render real desktop + móvil, en especial tira de 108
entradas. Sin push (el coordinador agrupa pushes tras aprobación
de Eduardo): todo queda en local, en cola. Sin dinero ni
publicación social.

### Límites conocidos (ola 31)

- Impuestos federales: agregado NIPA con devengo contable,
  no caja del Tesoro ni carga de un hogar; otros de
  producción residuo etiquetado; excise/aduanas desde 1959;
  bucket >12,5% con 6 trimestres de SPY no comparable;
  flujos ya en CXXIX, E/L en CXXXIV.
- Volúmenes comercio: índices de cantidad BEA encadenados
  no sumables entre bloques y con revisiones, ratio X/M de
  índices no de dólares; apertura ya en CXXX, precios en
  CXXXV; buckets solapados no anuncian bolsa.
- Apuestas: bloque común desde 2020 sin GFC ni dot-com,
  nicho con DD mensual −59% y captura bajista >1,5;
  distribuciones BETZ irregulares; LCA/BJK muertos en Yahoo
  no fingidos; PEJ propio no comparable.
- Crecimiento large: común desde 2004 con GFC, corr. 0,99
  entre definiciones y ~0,95+ con SPY, betas >1; IWF solo
  contraste (XXIV); yield TTM, no SEC; mezcla sin costes ni
  impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 32 — gasto federal, exportaciones netas, esports, mercado total (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados antes de construir:** flujos de
  gobierno ya en la CXXIX (ola 29), impuestos federales en
  la CXXXIX (ola 31), apertura bruta en la CXXX, precios
  BEA en la CXXXV, volúmenes en la CXL, sin sección previa
  de esports ni de mercado total. Pivotes declarados:
  CXLIII manda la composición por función con proxies,
  CXLIV manda la contribución pp al PIB real solo total,
  CXLV es NERD contra HERO con ESPO de contraste, y CXLVI
  es VTI contra ITOT con SPY de contraste y SCHB propio.
- **Verificación previa serie a serie (2026-12-13):** FRED
  FGEXPND/FDEFX/W823RC1Q027SBEA/W824RC1Q027SBEA/
  W729RC1Q027SBEA/A091RC1Q027SBEA/B087RC1Q027SBEA/
  W014RC1Q027SBEA (1947→2026-09, gasto 23,91% del PIB;
  defensa consumo+inversión 15,59% del gasto, SS 20,98%,
  salud Medicare+Medicaid 30,96%, intereses 16,81%),
  A019RY2Q224SBEA/A020RY2Q224SBEA/A021RY2Q224SBEA/
  A191RL1Q225SBEA/DPCERY2Q224SBEA/A006RY2Q224SBEA/
  A822RY2Q224SBEA/GDP/GDPC1/USREC responden en
  fredgraph.csv sin clave; identidad X+M−netas error
  máximo 0,01 pp verificada. **A824RC1Q027SBEA (consumo de
  defensa nominal) y B253RY/B646RY/B255RY/B656RY
  (contribuciones bienes/servicios) devuelven HTML de
  error**: no se fingen, defensa es FDEFX y netas solo
  total. yfinance verificado: NERD (2019-06-04→, 7
  distribuciones), HERO (2019-10-31→, 14), ESPO
  (2018-10-17→, 8), VTI (2001-06-15→), ITOT (2004-01-23→),
  SCHB (2009-11-03→), SPY/QQQ al 2026-12-11 ajustado, con
  distribuciones. Comisiones netExpenseRatio Yahoo
  verificadas: NERD/HERO 0,50%, ESPO 0,55%, VTI/ITOT
  0,03%, declaradas en sitio/scripts.
- **FRED serie a serie** (`common/fred_wave32.py`, caché
  gitignored `data/cache_fred_wave32.csv`); yfinance ajustado
  en `data/cache_wave32.csv` y distribuciones/precio sin
  ajustar en `data/cache_wave32_dist*.csv`
  (`common/dist_wave32.py`). Sin datos fabricados. Decisiones
  durante la construcción: salud = Medicare+Medicaid cota
  alta federal (Medicaid compartido) y defensa incluye
  inversión, suma asignada 84,34% aproximada etiquetada, no
  identidad; buckets CXLIII/CXLIV en historia completa con
  SPY como submuestra declarada (`spy_quarters`), bucket
  intereses <8% con solo 4 trimestres declarado; prefijos
  de ids `fe-`/`nx-`/`gm-`/`tm-` sin colisión (validador de
  ids duplicados); tracking error VTI-ITOT 1,028% inflado
  por diferencias mensuales 2012-08/09 en Yahoo, declarado
  en sitio y límites; crecimiento de distribución HERO
  110,21% desde base pequeña irregular, declarado.

### Qué se construyó

- **CXLIII Gasto federal por función**
  (`macro/federal_expenditure_composition.py`): 23,91% del
  PIB al 2026-09 (percentil 91,8), salud 30,96% del gasto,
  SS 20,98%, intereses 16,81% (percentil 72,1, máximo
  23,48% en 1991-03), defensa 15,59% (máximo 85,63% en
  1953-03), intereses-defensa +1,22 pp; sobre PIB salud
  7,40%, SS 5,02%, intereses 4,02%, defensa 3,73%. Corr.
  defensa-salud −0,865, forward SPY 0,068; bucket >16%
  (96 trimestres) SPY +4t mediano +18,32% y recesión 28,1%
  contra 12–16% (139) +12,30% y 33,1% (314 trimestres).
  Escenario por intereses/gasto; JS == Python.
- **CXLIV Exportaciones netas**
  (`macro/net_exports_contribution.py`): −3,21 pp al
  2026-09 (percentil 1,3, X −0,63 pp, M −2,58 pp) con PIB
  real +4,3% SAAR y doméstico +7,51 pp; mediana histórica
  −0,11 pp, positivas 43,1%, |netas| mediana 0,63 pp,
  máximo +4,49 pp en 2025-06, mínimo −4,23 en 1947-12.
  Corr. netas-PIB −0,175, forward SPY −0,007; bucket
  <-0,5 pp (105 trimestres) SPY +4t +12,30% y recesión
  18,1% contra >0,5 pp (73) +15,71% y 42,5% (313
  trimestres). Escenario por contribución neta; JS ==
  Python.
- **CXLV Esports** (`strategies/esports_gaming_nerd_hero.py`):
  bloque común 2019-10→2026-11, 85 meses, sin GFC. NERD
  1,684× CAGR 7,64% (vol 22,99%, DD mensual −59,8%, beta
  SPY 0,880, captura 0,754/0,850); HERO 2,033× 10,54%
  (vol 20,80%, DD −45,9%, beta 0,763); ESPO contraste
  17,97%, QQQ 19,25%, SPY 14,88%. Corr. NERD-HERO 0,905,
  con ESPO 0,883. ESPO propio desde 2018-10: 3,971×,
  18,60% CAGR (no comparable). Comisiones 0,50%/0,50%/
  0,55% declaradas; yield NERD 0,62%, HERO 1,56% irregular.
  Escenario mezcla; JS == Python.
- **CXLVI Mercado total** (`strategies/total_market_vti_itot.py`):
  bloque común 2004-01→2026-11, 274 meses, con GFC. VTI
  9,911× CAGR 10,57% vol 15,02% DD mensual −50,8% contra
  ITOT 9,624× 10,43% vol 14,92% DD −50,8%, SPY 10,50% y
  QQQ 14,28%: mismo mercado, dos envoltorios. Betas a SPY
  1,029/1,021, corr. VTI-ITOT 0,998, exceso 36m +0,15%,
  VTI ganó el 54,7% de meses. Comisiones 0,03% ambos
  declaradas; yield 1,13% contra 1,09% y crecimiento
  2010–2025 8,22% contra 8,74%. VTI propio desde 2001-06
  (9,45%, DD −50,8%), SCHB propio desde 2009-11 (13,59%).
  Escenario mezcla; JS == Python.

### Notebooks, polish 29, borradores

- `notebooks/gasto_federal_y_exportaciones_netas.ipynb` y
  `notebooks/esports_y_mercado_total.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave32.py`. `notebooks/README.md` actualizado (ola 32).
- Polish 29: tira de edición ampliada a 112 entradas
  (CXLIII–CXLVI), nav/índice actualizados, riesgos
  renumerados a CXLVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del gasto
  en CXLIII, pp SAAR en CXLIV, índice 1 log en CXLV/CXLVI).
  `tests/validate_wave16.js` a `validate_wave31.js`: su
  check de riesgos se ajustó a CXLVII (la renumeración lo
  dejaba sin destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-gasto-federal-exportaciones-netas.md`,
  `2026-12-13-esports-mercado-total.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de la
  ola 32; `make test` incluye test/validate de la ola 32.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/federal_expenditure_composition.py --refresh  # FRED serie a serie
.venv/bin/python macro/net_exports_contribution.py
.venv/bin/python strategies/esports_gaming_nerd_hero.py --refresh    # yfinance
.venv/bin/python strategies/total_market_vti_itot.py --refresh
.venv/bin/python tests/test_wave32.py   # 16 OK, incl. notebooks
node tests/validate_wave32.js           # stub DOM olas 1-32,
                                        # escenarios ola 32 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-32 completas, exit 0 (1390 OK)
node --check docs/*.js                  # 156 archivos, todos OK
python3 -m http.server 18732 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave32 + css 200
```

Sin navegador en la VM (igual que olas 1–31): pendiente ojo
humano en render real desktop + móvil, en especial tira de 112
entradas. Sin push (aprobación expirada; el coordinador agrupa
pushes tras aprobación de Eduardo): todo queda en local, en
cola. Sin dinero ni publicación social.

### Límites conocidos (ola 32)

- Gasto por función: proxies NIPA declarados, defensa
  consumo+inversión y salud con Medicaid estatal dentro, no
  suman 100 ni son caja del Tesoro por función OMB; bucket
  intereses <8% con 4 trimestres no comparable; flujos ya
  en CXXIX, impuestos en CXXXIX.
- Exportaciones netas: aritmética BEA pp SAAR con
  revisiones, importar más resta aunque sea inversión;
  extremos de importaciones adelantadas/pandemia; bienes/
  servicios no existen con código RY en FRED; apertura ya
  en CXXX, precios CXXXV, volúmenes CXL; buckets solapados
  no anuncian bolsa.
- Esports: bloque común desde 2019 sin GFC ni dot-com,
  nicho con DD mensual −59,8% y captura bajista NERD 0,85;
  distribuciones irregulares y crecimiento HERO desde base
  pequeña; comisiones declaradas de Yahoo, pueden cambiar.
- Mercado total: común desde 2004 con GFC, corr. 0,998
  entre envoltorios y ~0,996 con SPY, betas >1; tracking
  error inflado por 2012-08/09 en Yahoo; yield TTM, no
  SEC; mezcla sin costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 33 — gasto estatal/local, contribuciones domésticas, cuántica, mercado extendido (2026-12-13, solo local, sin push)

### Datos y decisiones

- **Duplicados comprobados antes de construir:** flujos de
  gobierno ya en la CXXIX (ola 29), impuestos E/L en la
  CXXXIV (ola 30), gasto federal por función en la CXLIII y
  contribución neta en la CXLIV (ola 32), semiconductores
  SMH/SOXX en la CVI y mercado total VTI/ITOT en la CXLVI;
  sin sección previa de cuántica ni de mercado extendido.
  Pivotes declarados: CXLVII manda la composición E/L
  consumo/beneficios (Medicaid dentro)/intereses, CXLVIII
  manda C/I/G doméstico con netas solo como identidad,
  CXLIX es QTUM contra QQQ con WQTM vivo en bloque corto
  propio y SOXX solo contraste, y CL es VXF contra SPTM con
  SPY de contraste y VTI propio ya en CXLVI.
- **Verificación previa serie a serie (2026-12-13):** FRED
  SLEXPND/A991RC1Q027SBEA/B109RC1Q027SBEA/W729RC1Q027SBEA
  (desde 1966)/B111RC1Q027SBEA/B251RC1Q027SBEA
  (1947→2026-09, gasto E/L 14,00% del PIB; consumo 65,29%
  del gasto, beneficios 28,74% con Medicaid 83,16% de
  beneficios, intereses 5,95%), DPCERY2Q224SBEA/
  A006RY2Q224SBEA/A822RY2Q224SBEA/A019RY2Q224SBEA/
  A191RL1Q225SBEA/GDP/GDPC1/USREC responden en
  fredgraph.csv sin clave; identidad C+I+G+netas−PIB error
  máximo 0,07 pp verificada. **B110RC1Q027SBEA devuelve
  HTML de error**: no se finge, el residuo subsidios
  (0,03%) se declara calculado. yfinance verificado: QTUM
  (2018-09-05→, 32 distribuciones), WQTM (2025-10-09→, 0
  distribuciones, vivo), VXF (2002-01-04→), SPTM
  (2000-10-10→), VTI (2001-06-15→), SPY/QQQ/SOXX al
  2026-12-11 ajustado, con distribuciones. Comisiones
  netExpenseRatio Yahoo verificadas: QTUM 0,40%, WQTM
  0,45%, VXF 0,05%, SPTM 0,03%, declaradas en
  sitio/scripts.
- **FRED serie a serie** (`common/fred_wave33.py`, caché
  gitignored `data/cache_fred_wave33.csv`); yfinance
  ajustado en `data/cache_wave33.csv` y distribuciones/
  precio sin ajustar en `data/cache_wave33_dist*.csv`
  (`common/dist_wave33.py`). Sin datos fabricados.
  Decisiones durante la construcción: Medicaid dentro de
  beneficios con financiación federal parcial declarado y
  consumo NIPA sin separar educación; buckets CXLVII/
  CXLVIII en historia completa con SPY como submuestra
  declarada (`spy_quarters`), bucket beneficios >28% con
  solo 9 trimestres y <20% con 6 de SPY declarados;
  prefijos de ids `sx-`/`dc-`/`qt-`/`xm-` sin colisión
  (validador de ids duplicados); WQTM con ~13 meses no
  trunca el común QTUM/QQQ y su CAGR no se compara;
  volatilidad de la diferencia VXF−SPTM 7,359% etiquetada
  como tal, no tracking error de un mismo índice;
  crecimiento de distribución QTUM 24,66% desde base
  pequeña irregular, declarado.

### Qué se construyó

- **CXLVII Gasto estatal/local por función**
  (`macro/state_local_expenditure_composition.py`): 14,00%
  del PIB al 2026-09 (percentil 80,9), consumo 65,29% del
  gasto, beneficios 28,74% (percentil 98,4, máximo 29,45%
  en 2025-12; Medicaid 83,16% de beneficios), intereses
  5,95% (máximo 14,03% en 1986-06); sobre PIB consumo
  9,14%, beneficios 4,02%, intereses 0,83%. Corr.
  consumo-beneficios −0,923, forward SPY 0,135; bucket
  >28% (9 trimestres) SPY +4t mediano +21,57% y recesión
  0,0% contra 25–28% (34) +14,62% y 14,7% (314
  trimestres). Escenario por beneficios/gasto; JS ==
  Python.
- **CXLVIII Contribuciones domésticas C/I/G**
  (`macro/domestic_contributions_gdp.py`): +7,49 pp al
  2026-09 (percentil 86,8, C +2,78, I +3,74, G +0,97) con
  netas −3,21 pp y PIB real +4,3% SAAR; medianas C/I/G
  2,04/0,69/0,40 pp, consumo mayor el 59,4% de trimestres.
  Corr. doméstico-PIB 0,971, forward SPY −0,051; bucket
  <0 pp (48 trimestres) SPY +4t +15,06% y recesión 54,2%
  contra >3,5 pp (145) +14,38% y 15,9% (313 trimestres).
  Escenario por contribución doméstica; JS == Python.
- **CXLIX Cuántica** (`strategies/quantum_qtum_qqq.py`):
  bloque común 2018-09→2026-11, 98 meses, sin GFC. QTUM
  5,380× CAGR 22,88% (vol 26,44%, DD mensual −34,5%, beta
  SPY 1,279, captura 1,330/1,021); QQQ contraste 3,725×
  17,47% (vol 20,76%, DD −32,6%, beta 1,143); SOXX solo
  contraste 27,36%, SPY 13,64%. Corr. QTUM-QQQ 0,876, con
  SOXX 0,913. WQTM propio desde 2025-10: 0,790×, vol
  48,75%, DD −39,2%, sin distribuciones (no comparable).
  Comisiones 0,40%/0,45% declaradas; yield QTUM 1,14%
  irregular. Escenario mezcla; JS == Python.
- **CL Mercado extendido**
  (`strategies/extended_market_vxf_sptm.py`): bloque común
  2002-01→2026-11, 298 meses, con GFC. VXF 10,369× CAGR
  9,88% vol 18,67% DD mensual −52,6% contra SPTM 10,081×
  9,75% vol 15,08% DD −50,2%, SPY 9,77% y QQQ 12,89%:
  completar no descorrelaciona. Betas a SPY 1,154/1,012,
  corr. VXF-SPTM 0,927, exceso 36m −4,76%, VXF ganó el
  51,7% de meses. Comisiones VXF 0,05%/SPTM 0,03%
  declaradas; yield 1,10% contra 1,14% y crecimiento
  2010–2025 10,38% contra 9,40%. SPTM propio desde
  2000-10 (8,57%), VTI propio desde 2001-06 (9,45%, ya en
  CXLVI). Escenario mezcla; JS == Python.

### Notebooks, polish 30, borradores

- `notebooks/gasto_estatal_y_contribuciones_domesticas.ipynb`
  y `notebooks/cuantica_y_mercado_extendido.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave33.py`. `notebooks/README.md`
  actualizado (ola 33).
- Polish 30: tira de edición ampliada a 116 entradas
  (CXLVII–CL), nav/índice actualizados, riesgos
  renumerados a CLI con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del gasto
  en CXLVII, pp SAAR en CXLVIII, índice 1 log en CXLIX/CL).
  `tests/validate_wave16.js` a `validate_wave32.js`: su
  check de riesgos se ajustó a CLI (la renumeración lo
  dejaba sin destino; mismo nº de checks).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-gasto-estatal-contribuciones-domesticas.md`,
  `2026-12-13-cuantica-mercado-extendido.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 33; `make test` incluye test/validate de la ola
  33. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/state_local_expenditure_composition.py --refresh  # FRED serie a serie
.venv/bin/python macro/domestic_contributions_gdp.py
.venv/bin/python strategies/quantum_qtum_qqq.py --refresh                # yfinance
.venv/bin/python strategies/extended_market_vxf_sptm.py --refresh
.venv/bin/python tests/test_wave33.py   # 16 OK, incl. notebooks
node tests/validate_wave33.js           # stub DOM olas 1-33,
                                        # escenarios ola 33 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-33 completas, exit 0 (1429 OK)
node --check docs/*.js                  # 161 archivos, todos OK
python3 -m http.server 18733 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave33 + css 200
```

Sin navegador en la VM (igual que olas 1–32): pendiente ojo
humano en render real desktop + móvil, en especial tira de
116 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 33)

- Gasto E/L por función: NIPA agregado estados+municipios
  con devengo, Medicaid con financiación federal parcial
  dentro de beneficios y consumo sin separar educación; no
  es el presupuesto de ningún estado; bucket >28% con 9
  trimestres y <20% con 6 de SPY no comparables; flujos ya
  en CXXIX, impuestos E/L en CXXXIV, federal en CXLIII.
- Contribuciones domésticas: aritmética BEA pp SAAR con
  revisiones, inversión incluye inventarios que revierten;
  extremos de pandemia; netas ya en CXLIV; buckets
  solapados no anuncian bolsa.
- Cuántica: bloque común desde 2018 sin GFC ni dot-com,
  nicho con beta rodante 1,784 y DD mensual −34,5%; WQTM
  vivo pero con ~13 meses y sin distribuciones, no
  comparable; distribuciones QTUM irregulares y
  crecimiento desde base pequeña.
- Mercado extendido: común desde 2002 con GFC, corr. 0,927
  entre VXF/SPTM y betas 1,154/1,012; quitar el S&P 500
  añade vol/DD, no diversifica; yield TTM, no SEC; mezcla
  sin costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 34 — composición PCE, inventarios/fija, blockchain, small cap (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CL, riesgos CLI, tira de 116
entradas, `make test` 1429 OK. FRED verificado serie a serie
antes de escribir (pivote si muerta); yfinance ajustado con
corte mensual 2026-11 (último cierre 2026-12-11).

### Pivotes declarados

- Duraderos solos ya en CXV y ventas/control en LXXXIX: CLI
  manda las tres cuotas nominales del PCE.
- Inventarios/PIB ya en CXIV y C/I/G doméstico en CXLVIII:
  CLII manda el detalle dentro de I. A010RY2Q224SBEA (equipo)
  muere en 2013-01 y A012/A013RY2Q224SBEA devuelven error en
  FRED (verificado serie a serie): no se fingen; equipo+IP
  se declara residuo calculado no residencial − estructuras.
- Bitcoin vol/corr. ya en LXXII: CLIII manda el envoltorio
  cotizado BLOK/BKCH, ambos vivos verificados 2026-12-13
  (2018-01-25/2021-07-14), BITQ vivo desde 2021-05-12 en
  bloque propio, QQQ contraste.
- Small/value ya en XLVII y calidad small en CXXII: CLIV
  manda small puro IJR/VB, IWM contraste.

### Resultados (datos reales, corte FRED 2026-10/2026-09, ETF 2026-11)

- **CLI Composición del PCE** (`macro/pce_composition.py`):
  servicios 68,78% del PCE nominal al 2026-10 (percentil
  97,8, máximo 69,33% en 2026-01), no duraderos 20,40%
  (percentil 2,5, máximo 40,87% en 1959-01), duraderos
  10,82% (percentil 17,9); bienes 31,22%. Mediana servicios
  48,09% (1959–1969) → 67,52% (2020–corte). Nominal i.a.
  total +6,44%, servicios +5,96%. Corr. duraderos-no
  duraderos 0,706, forward SPY 0,122; bucket >68% (79
  meses) SPY +12m mediano +16,81% y recesión 24,1% contra
  65–68% (159) +13,71% y 14,5% (802 meses; <60% sin SPY).
  Escenario por cuota de servicios; JS == Python.
- **CLII Inventarios contra inversión fija**
  (`macro/inventory_fixed_investment.py`): fija +2,10 pp al
  2026-09 (no residencial +2,22 = estructuras +0,27 +
  equipo/IP +1,95 residuo; residencial −0,13) +
  inventarios +1,64 pp (percentil 80,5, no agrícola +1,60)
  = I +3,74 pp, PIB real +4,3% SAAR. Medianas
  fija/inventarios +0,75/−0,02 pp, |inventarios| mediana
  1,17 pp, positivos el 49,4%. Corr. inventarios-fija
  0,243, forward SPY 0,002; bucket >0,5 pp (118
  trimestres) SPY +4t +13,76% y recesión 21,2% contra
  0–0,5 pp (38) +17,83% y 26,3% (313 trimestres).
  Escenario por contribución de inventarios; JS == Python.
- **CLIII Blockchain** (`strategies/blockchain_blok_bkch.py`):
  bloque común 2021-07→2026-11, 64 meses, sin GFC. BLOK
  1,254× CAGR 4,33% (vol 44,57%, DD mensual −69,0%, beta
  SPY 2,195, captura 1,858/2,397); BKCH 0,457× −13,65%
  (vol 80,62%, DD −89,6%, beta 3,656); QQQ contraste
  12,36%, SPY 11,57%. Corr. BLOK-BKCH 0,958. BLOK propio
  desde 2018-01: 2,830×, CAGR 12,50%; BITQ propio desde
  2021-05: 0,721×, vol 70,83%, DD −88,1% (no comparable).
  Comisiones 0,70%/0,50% declaradas; yield BLOK 1,15%,
  BKCH 3,59% irregular. Escenario mezcla; JS == Python.
- **CLIV Small cap** (`strategies/smallcap_ijr_vb.py`):
  bloque común 2004-01→2026-11, 274 meses, con GFC. IJR
  8,050× CAGR 9,57% vol 19,21% DD mensual −51,8% contra VB
  8,105× 9,60% vol 18,82% DD −53,7%, SPY 10,50% e IWM
  8,45%: tras large. Betas a SPY 1,138/1,177, corr.
  IJR-VB 0,978, exceso 36m −2,61%, IJR ganó el 49,3% de
  meses. Comisiones IJR 0,06%/VB 0,03% declaradas; yield
  1,29% contra 1,31% y crecimiento 2010–2025 10,85% contra
  9,80%. IJR propio desde 2000-05 (9,66%), IWM propio
  desde 2000-05 (8,21%). Escenario mezcla; JS == Python.

### Notebooks, polish 31, borradores

- `notebooks/composicion_pce_e_inventarios_fija.ipynb` y
  `notebooks/blockchain_y_smallcap.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave34.py`. `notebooks/README.md` actualizado (ola 34).
- Polish 31: tira de edición ampliada a 120 entradas
  (CLI–CLIV), nav/índice actualizados, riesgos renumerados
  a CLV con 4 límites nuevos, primeras columnas de tabla
  sin partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description actualizada.
  Sin gradientes ni dependencias nuevas. Gráficas de una
  sola unidad por eje (% del PCE en CLI, pp SAAR en CLII,
  índice 1 log en CLIII/CLIV). Prefijos de id nuevos
  pc/ifx/blk/sml (iv/bc/sc ya usados en secciones previas).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-composicion-pce-inventarios-fija.md`,
  `2026-12-13-blockchain-smallcap.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 34; `make test` incluye test/validate de la ola
  34. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_composition.py --refresh        # FRED serie a serie
.venv/bin/python macro/inventory_fixed_investment.py
.venv/bin/python strategies/blockchain_blok_bkch.py --refresh  # yfinance
.venv/bin/python strategies/smallcap_ijr_vb.py --refresh
.venv/bin/python tests/test_wave34.py   # 16 OK, incl. notebooks
node tests/validate_wave34.js           # stub DOM olas 1-34,
                                        # escenarios ola 34 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-34 completas, exit 0 (1468 OK)
node --check docs/*.js                  # 166 archivos, todos OK
python3 -m http.server 18734 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave34 + css 200
```

Sin navegador en la VM (igual que olas 1–33): pendiente ojo
humano en render real desktop + móvil, en especial tira de
120 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 34)

- Composición PCE: cuotas nominales con precio relativo
  incluido (salud/vivienda inflan servicios), no volumen
  real; bucket <60% sin SPY y >68% con 79 meses no
  comparables; tendencia de décadas, no ciclo.
- Inventarios/fija: aritmética BEA pp SAAR con revisiones,
  inventarios revierten y oscilan alrededor de cero;
  equipo+IP residuo calculado (serie de equipo muerta en
  2013); buckets solapados no anuncian bolsa.
- Blockchain: bloque común desde 2021 sin GFC ni ciclo
  completo, betas 2,2/3,7 y DD mensual −69%/−90%; BITQ vivo
  pero en bloque propio no comparable; distribuciones
  irregulares y yield TTM no es renta.
- Small cap: común desde 2004 con GFC, corr. 0,978 entre
  IJR/VB y betas 1,138/1,177; cambiar de índice small no
  diversifica y ambos quedaron tras SPY; yield TTM, no
  SEC; mezcla sin costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 35 — detalle servicios PCE, residencial/no residencial, fintech, mid cap (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLIV, riesgos CLV, tira de
120 entradas, `make test` 1468 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Composición PCE ya en CLI: CLV manda dentro de servicios
  (salud/vivienda/finanzas). DHLCRC1Q027SBEA (salud),
  DHUTRC1Q027SBEA (vivienda y suministros) y
  DIFSRC1Q027SBEA (finanzas) vivos trimestrales desde 1959;
  los códigos mensuales DHLCRC1M027SBEA/DHUTRC1M027SBEA y
  DHSGRC1Q027SBEA (vivienda sola) devuelven error en FRED
  (verificado serie a serie): no se fingen; denominadores
  PCE/PCES mensuales promediados al trimestre, declarado.
- PNFI/PIB ya en CXXV y PRFI en CIX (mezclado con GDPC1):
  CLVI manda ambas nominales contra GDP. PRFI nominal vivo
  desde 1947; A011RC1Q027SBEA/A007RC1Q027SBEA devuelven
  error: no se fingen; fija = residencial + no residencial,
  identidad declarada.
- Blockchain ya en CLIII: CLVII manda fintech FINX/IPAY,
  ambos vivos verificados 2026-12-13 (2016-09-13/
  2015-07-16), XLF contraste tradicional, IPAY propio.
- Duplicado comprobado: IJH solo fue contraste en CXXVII
  (XMHQ/DON) y VO no aparecía en el repo: CLVIII manda mid
  puro IJH/VO, MDY contraste, IJH propio.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLV Detalle de servicios PCE**
  (`macro/pce_services_detail.py`): salud 17,13% del PCE
  nominal al 2026-09 (percentil 98,2, máximo 17,24% en
  2025-12), vivienda 17,97% (percentil 50,6), juntas 35,10%
  del PCE y 50,96% de servicios; finanzas 8,04%, resto
  37,37% residuo. Mediana salud 5,68% (1959–1969) → 16,63%
  (2020–corte), vivienda ~17–18% plana. Nominal i.a. salud
  +5,84%, vivienda +4,76%, finanzas +7,62%. Forward SPY
  0,249; bucket >33% (86 trimestres) SPY +4t mediano
  +14,68% y recesión 16,3%, buckets <30% sin SPY (267
  trimestres). Escenario por cuota salud+vivienda;
  JS == Python.
- **CLVI Residencial contra no residencial**
  (`macro/residential_nonresidential_investment.py`):
  residencial 3,55% del PIB nominal al 2026-09 (percentil
  11,3; máximo 7,32% en 1950-09, suelo 2,39% en 2010-09) +
  no residencial 15,01% (percentil 99,4; máximo 15,35% en
  1981-12) = fija 18,56%; residencial 19,13% de la fija,
  ratio 4,23×. I.a. residencial −0,50%, no residencial
  +12,48%. Forward SPY −0,166, PIB 0,097; bucket 3,5–4,5%
  (105 trimestres) SPY +4t +18,23% contra 4,5–5,5% −4,20%
  (315 trimestres). Escenario por cuota residencial;
  JS == Python.
- **CLVII Fintech** (`strategies/fintech_finx_ipay.py`):
  bloque común 2016-09→2026-11, 122 meses, sin GFC. FINX
  1,578× CAGR 4,59% (vol 27,06%, DD mensual −61,5%, beta
  SPY 1,429, captura 1,158/1,784); IPAY 1,984× 6,97%
  (vol 23,72%, DD −50,3%, beta 1,262); SPY contraste
  14,52%, XLF 13,25%. Corr. FINX-IPAY 0,920. IPAY propio
  desde 2015-07: 1,964×, CAGR 6,14% (no comparable).
  Comisiones 0,68%/0,75% declaradas; yield FINX 1,00%,
  IPAY 0,89% irregular (crecimiento FINX 48,71% desde base
  mínima, IPAY no calculable). Escenario mezcla;
  JS == Python.
- **CLVIII Mid cap** (`strategies/midcap_ijh_vo.py`):
  bloque común 2004-01→2026-11, 274 meses, con GFC. IJH
  8,467× CAGR 9,81% vol 17,43% DD mensual −49,5% contra VO
  9,049× 10,13% vol 16,84% DD −54,0%, SPY 10,50% e MDY
  9,59%: tras large. Betas a SPY 1,101/1,088, corr.
  IJH-VO 0,979, exceso 36m −4,66%, IJH ganó el 48,2% de
  meses. Comisiones IJH 0,05%/VO 0,03% declaradas; yield
  1,27% contra 1,41% y crecimiento 2010–2025 10,84% contra
  11,31%. IJH propio desde 2000-05 (9,42%), MDY propio
  desde 1995-05 (10,93%). Escenario mezcla; JS == Python.

### Notebooks, polish 32, borradores

- `notebooks/servicios_pce_e_inversion_residencial.ipynb` y
  `notebooks/fintech_y_midcap.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave35.py`. `notebooks/README.md` actualizado (ola 35).
- Polish 32: tira de edición ampliada a 124 entradas
  (CLV–CLVIII), nav/índice actualizados, riesgos renumerados
  a CLIX con 4 límites nuevos, primeras columnas de tabla
  sin partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description actualizada.
  Sin gradientes ni dependencias nuevas. Gráficas de una
  sola unidad por eje (% del PCE en CLV, % del PIB en CLVI,
  índice 1 log en CLVII/CLVIII). Prefijos de id nuevos
  psd/rni/ftx/mdc (mc ya usado en CXXVII).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-servicios-pce-inversion-residencial.md`,
  `2026-12-13-fintech-midcap.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 35; `make test` incluye test/validate de la ola
  35. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_services_detail.py --refresh   # FRED serie a serie
.venv/bin/python macro/residential_nonresidential_investment.py
.venv/bin/python strategies/fintech_finx_ipay.py --refresh  # yfinance
.venv/bin/python strategies/midcap_ijh_vo.py --refresh
.venv/bin/python tests/test_wave35.py   # 16 OK, incl. notebooks
node tests/validate_wave35.js           # stub DOM olas 1-35,
                                        # escenarios ola 35 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-35 completas, exit 0 (1507 OK)
node --check docs/*.js                  # 171 archivos, todos OK
python3 -m http.server 18735 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave35 + css 200
```

Sin navegador en la VM (igual que olas 1–34): pendiente ojo
humano en render real desktop + móvil, en especial tira de
124 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 35)

- Detalle servicios PCE: cuotas nominales trimestrales con
  precio relativo incluido (salud pagada por terceros,
  alquiler imputado), no volumen real; denominadores
  mensuales promediados; buckets <30% sin SPY no
  comparables; tendencia de décadas, no ciclo.
- Residencial/no residencial: cuotas nominales del PIB con
  precio de equipo/IP incluido en la no residencial en
  percentil extremo; cuota residencial baja puede seguir
  baja con tipos altos; buckets solapados no anuncian bolsa.
- Fintech: bloque común desde 2016 sin GFC ni ciclo
  completo, betas 1,43/1,26 y DD mensual −62%/−50%;
  distribuciones irregulares y yield TTM no es renta;
  crecimiento FINX desde base mínima no es tendencia.
- Mid cap: común desde 2004 con GFC, corr. 0,979 entre
  IJH/VO y betas 1,101/1,088; cambiar de índice mid no
  diversifica y ambos quedaron tras SPY; yield TTM, no
  SEC; mezcla sin costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 36 — detalle bienes PCE, equipo/IP, seguros, large cap (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLVIII, riesgos CLIX, tira de
124 entradas, `make test` 1507 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Composición PCE ya en CLI y detalle de servicios en CLV:
  CLIX manda dentro de bienes (vehículos/alimentos).
  DMOTRC1Q027SBEA (vehículos y piezas) y DFXARC1Q027SBEA
  (alimentos fuera del hogar) vivos trimestrales desde
  1947; el código mensual DMOTRC1M027SBEA devuelve 404 en
  FRED y DFXARC1M027SBEA (alimentos mensual) vive pero no
  se usa: ambos trimestrales por comparabilidad,
  denominadores PCE/PCEDG/PCEND mensuales promediados al
  trimestre, declarado.
- Equipo/IP/estructuras como cuota del PIB ya en CXXV
  (duplicado comprobado): CLX manda composición interna
  de PNFI y de equipo+IP, ratio y cruce; cuota del PIB
  solo como contexto. Y033RC1Q027SBEA/Y001RC1Q027SBEA/
  B009RC1Q027SBEA/PNFI vivos desde 1947.
- Duplicado comprobado: KIE e IAK no aparecían en el repo
  y fintech ya en CLVII: CLXI manda seguros tradicionales
  KIE/IAK (no insurtech), XLF contraste, KIE propio.
  Ambos vivos verificados 2026-12-13 (2005-11-15/
  2006-05-05).
- Duplicado comprobado: IVV/VOO no eran titulares en el
  repo (SPY contraste habitual, mercado total en CXLVI):
  CLXII manda large puro IVV/VOO, SPY contraste, IVV
  propio con GFC. Vivos 2000-05-19/2010-09-09.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLIX Detalle de bienes PCE**
  (`macro/pce_goods_detail.py`): alimentos 7,03% del PCE
  nominal al 2026-09 (mínimo histórico, percentil 0,4,
  máximo 19,79% en 1959-03), vehículos 3,58% (percentil
  8,1), juntos 10,61% del PCE y 34,10% de bienes;
  vehículos 32,94% de duraderos, alimentos 34,73% de no
  duraderos, resto 65,90% residuo. Mediana juntos 23,48%
  (1959–1969) → 11,63% (2020–corte). Nominal i.a.
  vehículos +4,17%, alimentos +2,50%. Forward SPY
  −0,107; bucket 3–4% (55 trimestres) SPY +4t mediano
  +15,64% y recesión 14,5%, bucket <3% con 1 trimestre
  (267 trimestres). Escenario por cuota vehículos;
  JS == Python.
- **CLX Equipo contra IP**
  (`macro/equipment_ip_investment.py`): equipo 41,40% de
  PNFI nominal al 2026-09 + IP 38,94% + estructuras
  19,65%; IP 48,47% de equipo+IP (percentil 91,8; máximo
  52,38% en 2022-06, suelo 10,32% en 1948-12), ratio
  0,941×, primer cruce IP>equipo 2020-06 y sostenido
  2021-03. I.a. equipo +20,16%, IP +10,41%, estructuras
  +2,48%. Forward SPY 0,052, PIB −0,204; bucket >50%
  (22 trimestres) SPY +4t +17,72% y recesión 0,0%,
  bucket <25% sin SPY (315 trimestres). Escenario por
  cuota IP; JS == Python.
- **CLXI Seguros** (`strategies/insurance_kie_iak.py`):
  bloque común 2006-05→2026-11, 246 meses, con GFC. KIE
  5,458× CAGR 8,63% (vol 21,20%, DD mensual −70,5%, beta
  SPY 1,095, captura 0,998/1,049); IAK 4,578× 7,70%
  (vol 20,35%, DD −72,9%, beta 1,039); SPY contraste
  10,91%, XLF 5,85%. Corr. KIE-IAK 0,981. KIE propio
  desde 2005-11: 5,305×, CAGR 8,27% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KIE 1,64%,
  IAK 2,53% y crecimiento 2010–2025 9,92%/8,79%.
  Escenario mezcla; JS == Python.
- **CLXII Large cap** (`strategies/largecap_ivv_voo.py`):
  bloque común 2010-09→2026-11, 194 meses, sin GFC en el
  común. IVV 8,524× CAGR 14,17% vol 13,99% DD mensual
  −23,9% contra VOO 8,536× 14,18% vol 14,01% DD −23,9%,
  SPY 14,16%: mismo índice, mismo retorno. Betas a SPY
  1,000/1,001, corr. IVV-VOO 1,000, exceso 36m +0,03%,
  IVV ganó el 45,4% de meses. Comisiones IVV 0,03%/VOO
  0,03% declaradas; yield 1,19% contra 1,15% y
  crecimiento 2012–2025 7,88% contra 7,28%. IVV propio
  desde 2000-05 (8,28%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 33, borradores

- `notebooks/bienes_pce_y_equipo_ip.ipynb` y
  `notebooks/seguros_y_largecap.ipynb`: sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json` en
  `test_wave36.py`. `notebooks/README.md` actualizado (ola 36).
- Polish 33: tira de edición ampliada a 128 entradas
  (CLIX–CLXII), nav/índice actualizados, riesgos renumerados
  a CLXIII con 4 límites nuevos, primeras columnas de tabla
  sin partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description actualizada.
  Sin gradientes ni dependencias nuevas. Gráficas de una
  sola unidad por eje (% del PCE en CLIX, % de PNFI en CLX,
  índice 1 log en CLXI/CLXII). Prefijos de id nuevos
  pgd/eip/ins/lgc.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-bienes-pce-equipo-ip.md`,
  `2026-12-13-seguros-largecap.md` — cifras contra
  outputs/*.json, con disclaimer. Calendario actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 36; `make test` incluye test/validate de la ola
  36. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_goods_detail.py --refresh   # FRED serie a serie
.venv/bin/python macro/equipment_ip_investment.py
.venv/bin/python strategies/insurance_kie_iak.py --refresh  # yfinance
.venv/bin/python strategies/largecap_ivv_voo.py
.venv/bin/python tests/test_wave36.py   # 16 OK, incl. notebooks
node tests/validate_wave36.js           # stub DOM olas 1-36,
                                        # escenarios ola 36 JS == Python (23 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-36 completas, exit 0 (1546 OK)
node --check docs/*.js                  # 176 archivos, todos OK
python3 -m http.server 18736 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave36 + css 200
```

Sin navegador en la VM (igual que olas 1–35): pendiente ojo
humano en render real desktop + móvil, en especial tira de
128 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 36)

- Detalle bienes PCE: cuotas nominales trimestrales con
  precio relativo incluido, no volumen real; denominadores
  mensuales promediados; bucket <3% con 1 trimestre no
  comparable; tendencia de décadas, no ciclo.
- Equipo/IP: composición interna nominal con precio de
  equipo/IP incluido y software/I+D capitalizados medidos
  distinto que máquinas; cuota IP alta es tendencia, no
  señal; buckets solapados no anuncian bolsa.
- Seguros: bloque común desde 2006 con GFC, corr. 0,981
  entre KIE/IAK, betas 1,10/1,04 y DD mensual −71%/−73%;
  yield TTM no es renta; no es insurtech.
- Large cap: común desde 2010 sin GFC, corr. 1,000 entre
  IVV/VOO y betas 1,000/1,001; mezclar el mismo índice no
  diversifica; yield TTM, no SEC; mezcla sin costes ni
  impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

## Ola 37 — recreación/transporte PCE, estructuras, bancos regionales, aristócratas (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 (overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push local).
Estado previo: secciones hasta CLXII, riesgos CLXIII, tira de
128 entradas, `make test` 1546 OK. FRED verificado serie a
serie antes de escribir (pivote si muerta); yfinance
ajustado con corte mensual 2026-11 (último cierre
2026-12-11).

### Pivotes declarados

- Salud/vivienda/financieros PCE ya en CLV, bienes en CLIX
  y composición en CLI: CLXIII manda recreación/transporte
  dentro de servicios. DRCARC1Q027SBEA (recreación) y
  DTRSRC1Q027SBEA (transporte) vivos trimestrales desde
  1959 verificados serie a serie (códigos DRECRC/DTRANRC
  devuelven 404); denominadores PCE/PCES mensuales
  promediados al trimestre, declarado.
- Equipo/IP ya en CLX y cuotas del PIB en CXXV: CLXIV
  manda dentro de estructuras (manufactura contra
  comercial y salud, resto residuo calculado).
  C307RC1Q027SBEA/W001RC1Q027SBEA vivos desde 1958,
  B009RC1Q027SBEA/PNFI desde 1947.
- Duplicado comprobado: KRE e IAT no aparecían en el repo
  y seguros ya en CLXI/fintech en CLVII: CLXV manda banca
  regional KRE/IAT, XLF contraste, IAT propio. Vivos
  verificados 2026-12-13 (2006-06-22/2006-05-05).
- Duplicado comprobado: VIG/DGRO ya en CVII y SCHD ya
  usado en el repo: pivote declarado a SDY/DVY en CLXVI,
  SPY contraste, DVY propio con GFC. Vivos
  2005-11-15/2003-11-07.

### Resultados (datos reales, corte FRED 2026-09, ETF 2026-11)

- **CLXIII Recreación/transporte PCE**
  (`macro/pce_recreation_transport.py`): recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4,
  máximo 4,23% en 2017-03), transporte 3,45% (percentil
  87,8), juntos 7,31% del PCE y 10,61% de servicios;
  recreación 5,60% de servicios, transporte 5,01%,
  resto 89,39% residuo. Mediana juntos 4,83%
  (1959–1969) → 7,18% (2020–corte). Nominal i.a.
  recreación +6,57%, transporte +8,85%. Forward SPY
  0,006; bucket 3,5–4% (99 trimestres) SPY +4t mediano
  +15,00% y recesión 15,2%, bucket <3% con 1 trimestre
  SPY (267 trimestres). Escenario por cuota recreación;
  JS == Python.
- **CLXIV Estructuras** (`macro/structures_detail.py`):
  manufactura 17,16% de estructuras nominal al 2026-09
  + comercial 33,00% + resto 49,85%; lo comercial es
  65,80% de manufactura+comercial (percentil 29,8;
  máximo 85,50% en 2004-06, suelo 53,43% en 2024-09),
  ratio 1,924×. I.a. manufactura −19,88%, comercial
  +8,93%, resto +8,66%. Forward SPY −0,312, PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y recesión
  24,6%, bucket <55% con 5 trimestres (271 trimestres).
  Escenario por cuota comercial; JS == Python.
- **CLXV Bancos regionales**
  (`strategies/regional_banks_kre_iat.py`): bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% (vol 26,21%, DD mensual −60,3%, beta
  SPY 1,072, captura 0,931/1,130); IAT 1,986× 3,42%
  (vol 25,35%, DD −69,5%, beta 1,092); SPY contraste
  10,94%, XLF 5,90%. Corr. KRE-IAT 0,964. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable).
  Comisiones 0,35%/0,37% declaradas; yield KRE 2,58%,
  IAT 3,18% y crecimiento 2010–2025 10,31%/12,59%.
  Escenario mezcla; JS == Python.
- **CLXVI Aristócratas**
  (`strategies/dividend_aristocrats_sdy_dvy.py`): bloque
  común 2005-11→2026-11, 252 meses, con GFC. SDY
  6,242× CAGR 9,11% vol 14,84% DD mensual −49,3% contra
  DVY 5,507× 8,46% vol 15,20% DD −57,4%, SPY 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. SDY-DVY 0,961, exceso 36m −7,89%,
  SDY ganó el 52,8% de meses. Comisiones SDY 0,35%/DVY
  0,38% declaradas; yield 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%. DVY propio
  desde 2003-11 (8,89%, con GFC), SPY propio desde
  1993-01 (10,63%). Escenario mezcla; JS == Python.

### Notebooks, polish 34, borradores

- `notebooks/recreacion_transporte_y_estructuras.ipynb` y
  `notebooks/bancos_regionales_y_aristocratas.ipynb`: sin
  outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave37.py`.
  `notebooks/README.md` actualizado (ola 37).
- Polish 34: tira de edición ampliada a 132 entradas
  (CLXIII–CLXVI), nav/índice actualizados, riesgos
  renumerados a CLXVII con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni dependencias
  nuevas. Gráficas de una sola unidad por eje (% del PCE
  en CLXIII, % de estructuras en CLXIV, índice 1 log en
  CLXV/CLXVI). Prefijos de id nuevos prt/est/rbn/dva.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-transporte-estructuras.md`,
  `2026-12-13-bancos-regionales-aristocratas.md` — cifras
  contra outputs/*.json, con disclaimer. Calendario
  actualizado.
- Makefile: `make data` regenera también los 4 scripts de
  la ola 37; `make test` incluye test/validate de la ola
  37. DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_detail.py
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # yfinance
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py
.venv/bin/python tests/test_wave37.py   # 16 OK, incl. notebooks
node tests/validate_wave37.js           # stub DOM olas 1-37,
                                        # escenarios ola 37 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py
make test                               # olas 1-37 completas, exit 0 (1584 OK)
node --check docs/*.js                  # 181 archivos, todos OK
python3 -m http.server 18737 -d docs    # HTTP local puerto nuevo:
                                        # index + 4 data + wave37 + css 200
```

Sin navegador en la VM (igual que olas 1–36): pendiente ojo
humano en render real desktop + móvil, en especial tira de
132 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 37)

- Recreación/transporte PCE: cuotas nominales
  trimestrales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados; bucket <3%
  con 1 trimestre SPY no comparable; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido y resto residuo calculado (energía, minería,
  comunicaciones y otras); manufactura cae tras boom de
  fábricas, no es señal; buckets solapados no anuncian
  bolsa.
- Bancos regionales: bloque común desde 2006 con GFC y
  2023, corr. 0,964 entre KRE/IAT, betas 1,07/1,09 y DD
  mensual −60%/−70%; yield TTM no es renta.
- Aristócratas: común desde 2005 con GFC, corr. 0,961
  entre SDY/DVY y betas 0,82/0,82; yield mayor de DVY no
  pagó más retorno total; yield TTM, no SEC; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance); FRED es
  fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 38 — comida PCE, IP software/I+D, mercados de capitales, alto dividendo (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push (local).
Impeccable, español, disclaimer. Estado previo: secciones
hasta CLXVI, riesgos CLXVII, tira 132, make test 1584 OK.

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi):
  DFSARC1Q027SBEA viva 1959→2026-07-01 (1587,795),
  DFXARC1Q027SBEA 1947→2026-07-01 (1570,234),
  B985RC1Q027SBEA 1959→2026-07-01 (835,757),
  Y006RC1Q027SBEA 1947→2026-07-01 (976,858),
  Y001RC1Q027SBEA 1947→2026-07-01 (1932,735),
  PCE/PCES/PCEND/GDP/GDPC1/USREC vivos. Subserie pura
  de restaurantes: DFSER/DFSMR/DMEAR muertos (curl
  --fail), DFSARC incluye alojamiento, declarado en
  script, sitio, README y DATA_DICTIONARY. Comida en
  casa ya en CLIX, equipo/IP en CLX.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: KCE desde 2005-11-15 (83 distribuciones,
  comisión 0,35%), IAI desde 2006-05-05 (83, 0,37%),
  SPHD desde 2012-10-26 (166, 0,30%), HDV desde
  2011-03-31 (67, 0,08%), netExpenseRatio Yahoo
  2026-12-13 declaradas. Duplicado comprobado: KCE/IAI
  ninguno aparecía en el repo (bancos regionales en
  CLXV); PFF ya titular en ola 8 y SPLV en CII
  (USMV vs SPLV), pivote declarado a SPHD vs HDV,
  ninguno titular antes, común sin GFC declarado.

### Secciones nuevas CLXVII–CLXX, riesgos CLXXI, polish 35

- **CLXVII Comida PCE** (`macro/pce_food_services_home.py`):
  servicios+alojamiento 7,11% del PCE nominal al
  2026-09, 50,28% del total comida (máximo desde
  1959, percentil 100, ratio 1,011×), en casa 7,03%
  (percentil 0,4, mínimo), juntos 14,14% del PCE
  contra mediana 23,12% en 1959–1969 (servicios
  26,38% de la comida). Servicios 10,32% de
  servicios PCE, en casa 34,73% de no duraderos.
  Nominal i.a. servicios +5,33%, en casa +2,50%.
  Forward SPY 0,008; bucket 45–55% (53 trimestres)
  SPY +4t mediano +15,85% y recesión 13,2%, bucket
  <35% con 1 trimestre SPY, >55% sin trimestres
  (null, 267 trimestres). Escenario por cuota
  servicios; JS == Python.
- **CLXVIII IP por dentro** (`macro/ip_software_rd.py`):
  software 43,24% de IP nominal al 2026-09 + I+D
  50,54% + originals 6,22% residuo; I+D es 53,89%
  de software+I+D (percentil 7,0; mínimo 52,91% en
  2018-09), ratio 1,169×. I.a. software +9,57%,
  I+D +11,85%, originals +4,94%, IP +10,41% (5,85%
  del PIB). Forward SPY 0,168, PIB 0,266; bucket
  50–60% (111 trimestres) SPY +4t +13,68% y
  recesión 18,0%, buckets <50% sin trimestres
  (null, 267 trimestres). Escenario por cuota I+D;
  JS == Python.
- **CLXIX Mercados de capitales**
  (`strategies/capital_markets_kce_iai.py`): bloque
  común 2006-05→2026-11, 246 meses, con GFC. IAI
  5,140× CAGR 8,31% (vol 22,53%, DD mensual −69,4%,
  beta SPY 1,229, captura 1,172/1,365); KCE 4,048×
  7,06% (vol 23,06%, DD −69,1%, beta 1,307); SPY
  contraste 10,91%, XLF 5,85%. Corr. KCE-IAI 0,958.
  KCE propio desde 2005-11: 4,398×, CAGR 7,31% (no
  comparable). Comisiones 0,35%/0,37% declaradas;
  yield KCE 1,85%, IAI 1,26% y crecimiento
  2010–2025 9,14%/8,99%. Escenario mezcla;
  JS == Python.
- **CLXX Alto dividendo**
  (`strategies/high_dividend_sphd_hdv.py`): bloque
  común 2012-10→2026-11, 169 meses, sin GFC. HDV
  4,164× CAGR 10,66% vol 13,62% DD mensual −26,0%
  contra SPHD 3,644× 9,62% vol 14,46% DD −31,0%,
  SPY 14,33%: el yield mayor no pagó más retorno y
  SPHD tuvo más vol pese al nombre. Betas a SPY
  0,751/0,708, corr. SPHD-HDV 0,919, exceso 36m
  −14,11%, SPHD ganó el 46,2% de meses. Comisiones
  SPHD 0,30%/HDV 0,08% declaradas; yield 4,92%
  contra 3,46% y crecimiento 2013–2025 5,27% contra
  4,79%. HDV propio desde 2011-03 (11,08%, sin
  GFC), SPY propio desde 1993-01 (10,63%).
  Escenario mezcla; JS == Python.

### Notebooks, polish 35, borradores

- `notebooks/comida_pce_y_ip.ipynb` y
  `notebooks/mercados_capitales_y_alto_dividendo.ipynb`:
  sin outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave38.py`.
  `notebooks/README.md` actualizado (ola 38).
- Polish 35: tira de edición ampliada a 136 entradas
  (CLXVII–CLXX), nav/índice actualizados, riesgos
  renumerados a CLXXI con 4 límites nuevos,
  titulares CLXV/CLXVI corregidos (quedaban textos
  de la ola 36: seguros/IVV-VOO), primeras columnas
  de tabla sin partir, reduced-motion, tablas nuevas
  con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni
  dependencias nuevas. Gráficas de una sola unidad
  por eje (% del PCE en CLXVII, % de IP en CLXVIII,
  índice 1 log en CLXIX/CLXX). Prefijos de id nuevos
  pfd/ipd/cap/sph. `validate_wave37.js` tira pasa a
  >=132 (la ola 38 amplía a 136).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-comida-pce-ip.md`,
  `2026-12-13-mercados-capitales-alto-dividendo.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (57–58).
- Makefile: `make data` regenera también los 4
  scripts de la ola 38; `make test` incluye
  test/validate de la ola 38. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_food_services_home.py --refresh  # FRED serie a serie
.venv/bin/python macro/ip_software_rd.py
.venv/bin/python strategies/capital_markets_kce_iai.py --refresh  # yfinance
.venv/bin/python strategies/high_dividend_sphd_hdv.py
.venv/bin/python tests/test_wave38.py   # 16 OK, incl. notebooks
node tests/validate_wave38.js           # stub DOM olas 1-38,
                                        # escenarios ola 38 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 2693 ids, 150 canvas
make test                               # olas 1-38 completas, exit 0, 1622 OK
python3 -m http.server -d docs 8765     # HTTP 200 index/wave38/data/style
```

Sin navegador en la VM (igual que olas 1–37): pendiente ojo
humano en render real desktop + móvil, en especial tira de
136 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 38)

- Comida PCE: servicios incluye alojamiento (subserie
  pura inexistente en FRED), cuotas nominales
  trimestrales con precio relativo incluido, no
  volumen real; denominadores mensuales promediados;
  bucket <35% con 1 trimestre SPY y >55% sin
  trimestres; tendencia de décadas, no ciclo.
- IP por dentro: composición interna nominal con
  precio incluido y originals residuo calculado;
  software/I+D capitalizados se miden distinto que
  máquinas; buckets <50% sin trimestres, solapados
  no anuncian bolsa.
- Mercados de capitales: bloque común desde 2006 con
  GFC, corr. 0,958 entre KCE/IAI, betas 1,31/1,23 y
  DD mensual −69%/−69%; yield TTM no es renta.
- Alto dividendo: común desde 2012 sin GFC, corr.
  0,919 entre SPHD/HDV y betas 0,75/0,71; yield
  mayor de SPHD no pagó más retorno total; yield
  TTM, no SEC; mezcla sin costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 39 — salud PCE detalle, equipo detalle, REIT hipotecarios, cash cows (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push (local).
Impeccable, español, disclaimer. Estado previo: secciones
hasta CLXX, riesgos CLXXI, tira 136, make test 1622 OK.

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi):
  salud detalle nominal ANUAL DHSPRC1A027NBEA viva
  1929→2025 (1612,004), DPHYRC1A027NBEA (839,233),
  DHPNRC1A027NBEA (1879,430), DDENRC1A027NBEA
  (198,248), DHLCRC1A027NBEA (3569,081); detalle
  trimestral nominal/real/precio/precio anual muerto
  para DHSP/DPHY/DHPN/DDEN (sufijos RC1Q027SBEA,
  RX1Q020SBEA, RG3Q086SBEA, RA3Q086SBEA, curl --fail
  404), pivote anual declarado en script, sitio,
  README y DATA_DICTIONARY. Equipo A681RC1Q027SBEA
  viva 1947→2026-07-01 (354,746), A680RC1Q027SBEA
  (403,441), Y034RC1Q027SBEA (940,159),
  A862RC1Q027SBEA (356,424), Y033RC1Q027SBEA
  (2054,770; los cuatro componentes suman el total),
  PCE/PCES/GDP/GDPC1/USREC vivos. Total salud ya en
  CLV, equipo/IP en CLX, IP por dentro en CLXVIII.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: REM desde 2007-05-04 (79 distribuciones,
  comisión 0,48%), MORT desde 2011-08-17 (60, 0,43%),
  COWZ desde 2016-12-22 (39, 0,49%), CALF desde
  2017-06-19 (35, 0,59%), netExpenseRatio Yahoo
  2026-12-13 declaradas. Duplicado comprobado:
  REM/MORT/COWZ/CALF ninguno aparecía en el repo;
  gestores de activos ya en CLXIX (KCE/IAI), pivote
  declarado a REIT hipotecarios con VNQ contraste (ya
  en XXIX); baja volatilidad SPLV/USMV ya en CII y
  calidad SPHQ en CXXXII, pivote declarado a cash
  cows con IJR contraste (ya en CLIV), comunes sin
  GFC declarados.

### Secciones nuevas CLXXI–CLXXIV, riesgos CLXXV, polish 36

- **CLXXI Salud PCE por dentro**
  (`macro/pce_health_detail.py`): hospitales 45,17%
  de la salud nominal anual 2025, 65,76% de
  hospitales+médicos (percentil 89,7 desde 1929,
  ratio 1,921×, máximo 67,36% en 1982), médicos
  23,51%, resto 31,32% residuo (residencias 267,4 y
  dental 198,2 miles M dentro); salud 17,10% del PCE
  contra mediana 5,88% en 1929–1969 (médicos 40,03%).
  Nominal i.a. hospitales +7,05%, médicos +5,79%.
  Forward SPY 0,245; bucket 60–70% (54 años) SPY +1
  año mediano +15,92% y recesión 22,2%, buckets <60%
  sin años SPY, >70% sin años (null, 96 años).
  Escenario por cuota hospitalaria; JS == Python.
- **CLXXII Equipo por dentro**
  (`macro/equipment_transport_industrial.py`):
  información 45,75% del equipo nominal al 2026-09 +
  industrial 19,63% + transporte 17,26% + otro
  17,35% (suman Y033); transporte es 46,79% de
  transporte+industrial (percentil 28,2; mínimo
  30,44% en 2009-06), ratio 0,879×. I.a. información
  +41,74%, industrial +14,26%, transporte −1,90%,
  equipo +20,16% (6,22% del PIB). Forward SPY
  −0,096, PIB 0,044; bucket 45–50% (150 trimestres)
  SPY +4t +15,99% (315 trimestres). Escenario por
  cuota transporte; JS == Python.
- **CLXXIII REIT hipotecarios**
  (`strategies/mortgage_reit_rem_mort.py`): bloque
  común 2011-08→2026-11, 183 meses, sin GFC. REM
  1,400× CAGR 2,23% (vol 23,84%, DD mensual −57,3%,
  beta SPY 1,156, captura 0,843/1,364); MORT 1,394×
  2,20% (vol 24,40%, DD −59,7%, beta 1,176); SPY
  contraste 14,45%, VNQ 7,51%. Corr. REM-MORT 0,997.
  REM propio desde 2007-05: 0,606×, CAGR −2,53% con
  GFC (no comparable). Comisiones 0,48%/0,43%
  declaradas; yield REM 12,27%, MORT 19,90% y
  crecimiento 2012–2025 −9,34%/−5,40%. Escenario
  mezcla; JS == Python.
- **CLXXIV Cash cows**
  (`strategies/cash_cows_cowz_calf.py`): bloque común
  2017-06→2026-11, 113 meses, sin GFC. COWZ 3,183×
  CAGR 13,08% vol 19,18% DD mensual −27,9% contra
  CALF 2,521× 10,32% vol 23,47% DD −40,1%, SPY
  14,21%, IJR contraste 9,03%: flujo libre con beta
  plena. Betas a SPY 0,992/1,146, corr. COWZ-CALF
  0,884, exceso 36m +6,54%, COWZ ganó el 54,0% de
  meses. Comisiones COWZ 0,49%/CALF 0,59%
  declaradas; yield de distribución 2,03% contra
  1,16% y crecimiento 2018–2025 17,40% contra
  10,14%. COWZ propio desde 2016-12 (13,13%, sin
  GFC). Escenario mezcla; JS == Python.

### Notebooks, polish 36, borradores

- `notebooks/salud_pce_y_equipo_detalle.ipynb` y
  `notebooks/reit_hipotecarios_y_cash_cows.ipynb`:
  sin outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave39.py`.
  `notebooks/README.md` actualizado (ola 39).
- Polish 36: tira de edición ampliada a 140 entradas
  (CLXXI–CLXXIV), nav principal con olas 37–39 (faltaban
  en la nav) e índice actualizado, riesgos
  renumerados a CLXXV con 4 límites nuevos, primeras
  columnas de tabla sin partir, reduced-motion, tablas
  nuevas con scroll enfocable, print sin tira, meta
  description actualizada. Sin gradientes ni
  dependencias nuevas. Gráficas de una sola unidad
  por eje (% de la salud en CLXXI, % del equipo en
  CLXXII, índice 1 log en CLXXIII/CLXXIV). Prefijos de
  id nuevos phd/eqd/mrt/cow. `validate_wave38.js` tira
  pasa a >=136 (la ola 39 amplía a 140).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-salud-pce-equipo-detalle.md`,
  `2026-12-13-reit-hipotecarios-cash-cows.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (59–60).
- Makefile: `make data` regenera también los 4
  scripts de la ola 39; `make test` incluye
  test/validate de la ola 39. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_health_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/equipment_transport_industrial.py
.venv/bin/python strategies/mortgage_reit_rem_mort.py --refresh  # yfinance
.venv/bin/python strategies/cash_cows_cowz_calf.py
.venv/bin/python tests/test_wave39.py   # 16 OK, incl. notebooks
node tests/validate_wave39.js           # stub DOM olas 1-39,
                                        # escenarios ola 39 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 2770 ids, 154 canvas
make test                               # olas 1-39 completas, exit 0, 1660 OK
python3 -m http.server -d docs 8765     # HTTP 200 index/wave39/data/style
```

Sin navegador en la VM (igual que olas 1–38): pendiente ojo
humano en render real desktop + móvil, en especial tira de
140 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 39)

- Salud PCE: detalle solo anual en FRED (trimestral
  muerto, pivote declarado), cuotas nominales con
  precio relativo incluido, no volumen real;
  denominadores mensuales promediados al año; buckets
  <60% sin años SPY y >70% sin años; tendencia de
  décadas, no ciclo.
- Equipo por dentro: composición interna nominal con
  precio incluido; información mezcla servidores y
  ordenadores y su +41,74% i.a. es nominal; buckets
  solapados no anuncian bolsa.
- REIT hipotecarios: común desde 2011 sin GFC, corr.
  0,997 entre REM/MORT, betas 1,16/1,18 y DD mensual
  −57%/−60%; yield TTM de dos dígitos no es renta y
  la distribución cae.
- Cash cows: común desde 2017 sin GFC, corr. 0,884
  entre COWZ/CALF y betas 0,99/1,15; el criterio de
  flujo libre no quitó beta; yield TTM, no SEC;
  mezcla sin costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.


## Ola 40 — vivienda PCE detalle, estructuras energía/minería, madera, shareholder yield (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push (local).
Impeccable, español, disclaimer. Estado previo: secciones
hasta CLXXIV, riesgos CLXXV, tira 140, make test 1660 OK.

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi):
  vivienda detalle nominal ANUAL DHSGRC1A027NBEA viva
  1929→2025 (3326,284), DUTLRC1A027NBEA (487,685),
  DTENRC1A027NBEA (771,628), DOWNRC1A027NBEA
  (2521,870), DELCRC1A027NBEA (269,938),
  DHUTRC1A027NBEA (3813,968; vivienda+suministros
  suman el total); detalle trimestral muerto para
  DHSG/DUTL/DTEN/DOWN/DELC (sufijo RC1Q027SBEA sin
  serie), pivote anual declarado en script, sitio,
  README y DATA_DICTIONARY. Estructuras
  W003RC1Q027SBEA viva 1958→2026-07-01 (195,149),
  E318RC1Q027SBEA (115,997), W004RC1Q027SBEA
  (174,993), W001RC1Q027SBEA, C307RC1Q027SBEA,
  B009RC1Q027SBEA (975,293; los cinco componentes
  suman el total), PCE/PCES/GDP/GDPC1/USREC vivos.
  Total vivienda ya en CLV, manufactura/comercial en
  CLXIV, cuotas del PIB en CXXV.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: WOOD desde 2008-06-25 (34 distribuciones,
  comisión 0,39%), CUT desde 2007-11-09 (19, 0,76%),
  SYLD desde 2013-05-14 (32, 0,59%), FYLD desde
  2013-12-03 (45, 0,59%), netExpenseRatio Yahoo
  2026-12-13 declaradas. Duplicado comprobado:
  WOOD/CUT/SYLD/FYLD ninguno aparecía en el repo;
  XLB contraste ya en XVI. PKW recompra ya titular en
  la sección XX y TTAC muerto en Yahoo (404, sin
  historia, verificado 2026-12-13): pivote declarado
  a shareholder yield SYLD contra FYLD con EFA
  contraste, común sin GFC declarado; WOOD/CUT común
  con cola GFC declarada.

### Secciones nuevas CLXXV–CLXXVIII, riesgos CLXXIX, polish 37

- **CLXXV Vivienda PCE por dentro**
  (`macro/pce_housing_detail.py`): propietario
  imputado 66,12% de vivienda+suministros nominal
  anual 2025, 76,57% de propietario+inquilino
  (percentil 83,5 desde 1929, ratio 3,268×, máximo
  78,88% en 2006), inquilino 20,23%, suministros
  12,79% (electricidad 55,35% de suministros); total
  18,27% del PCE. Nominal i.a. propietario +5,81%,
  inquilino +5,07%, suministros +8,25%. Forward SPY
  −0,29; bucket >75% (29 años) SPY +1 año mediano
  +15,45% y recesión 13,8%, buckets <70% sin años SPY
  (96 años). Escenario por cuota propietario; JS ==
  Python.
- **CLXXVI Estructuras energía/minería**
  (`macro/structures_power_mining.py`):
  energía+comunicaciones 20,01% de estructuras al
  2026-09 + minería 11,89% + comercial 33,00% +
  manufactura 17,16% + otras 17,94% (suman B009).
  Energía 62,72% de energía+minería (percentil 50,2,
  ratio 1,682×); i.a. energía +8,94%, minería
  +21,67%, manufactura −19,88%. Forward SPY 0,058,
  forward PIB 0,199; bucket 60–70% (109 trimestres)
  SPY +4t +17,52% (271 trimestres, solapado).
  Escenario por cuota energía; JS == Python.
- **CLXXVII Madera WOOD/CUT**
  (`strategies/timber_wood_cut.py`): común
  2008-06→2026-11, 221 meses, cola GFC. WOOD 1,881×
  CAGR 3,49% vol 22,47% DD mensual −56,9% contra CUT
  2,184× 4,33% vol 22,68% DD −53,8%, SPY 11,94%, XLB
  7,34%. Corr. 0,956, betas SPY 1,155/1,169, captura
  bajada 1,372/1,368. Comisiones declaradas WOOD
  0,39% y CUT 0,76%. CUT propio desde 2007-11 con GFC
  entera 1,694×/2,81%/DD −64,2%; yield TTM 2,75%
  contra 2,69%, crecimiento 2015–2025 6,37% contra
  7,18%. Escenario mezcla; JS == Python.
- **CLXXVIII Shareholder yield SYLD/FYLD**
  (`strategies/shareholder_yield_syld_fyld.py`):
  común 2013-12→2026-11, 155 meses, sin GFC. SYLD
  3,454× CAGR 10,07% vol 20,26% DD −37,1% contra FYLD
  2,583× 7,63% vol 16,10% DD −34,3%, SPY 13,11%, EFA
  6,21%. Corr. 0,799, betas SPY 1,105/0,819, exceso
  36m −18,01%. Comisiones declaradas 0,59%/0,59%;
  yield de distribución 1,84% contra 3,06% y
  crecimiento 2019–2025 10,99% contra 6,44% (SYLD sin
  distribuciones en Yahoo hasta 2018). SYLD propio
  desde 2013-05 (10,88%, sin GFC). Escenario mezcla;
  JS == Python.

### Notebooks, polish 37, borradores

- `notebooks/vivienda_pce_y_estructuras_energia.ipynb` y
  `notebooks/madera_y_shareholder_yield.ipynb`:
  sin outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave40.py`.
  `notebooks/README.md` actualizado (ola 40).
- Polish 37: tira de edición ampliada a 144 entradas
  (CLXXV–CLXXVIII), nav principal con ola 40 e índice
  actualizado, riesgos renumerados a CLXXIX con 4
  límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description
  actualizada. Sin gradientes ni dependencias nuevas.
  Gráficas de una sola unidad por eje (% del total en
  CLXXV, % de estructuras en CLXXVI, índice 1 log en
  CLXXVII/CLXXVIII). Prefijos de id nuevos
  hsg/pwr/tim/shy. `validate_wave39.js` tira pasa a
  >=140 (la ola 40 amplía a 144).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-vivienda-pce-estructuras-energia.md`,
  `2026-12-13-madera-shareholder-yield.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (61–62).
- Makefile: `make data` regenera también los 4
  scripts de la ola 40; `make test` incluye
  test/validate de la ola 40. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_housing_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_power_mining.py
.venv/bin/python strategies/timber_wood_cut.py --refresh  # yfinance
.venv/bin/python strategies/shareholder_yield_syld_fyld.py
.venv/bin/python tests/test_wave40.py   # 16 OK, incl. notebooks
node tests/validate_wave40.js           # stub DOM olas 1-40,
                                        # escenarios ola 40 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 2848 ids, 158 canvas
make test                               # olas 1-40 completas, exit 0, 1698 OK
python3 -m http.server -d docs 8765     # HTTP 200 index/wave40/data/style
```

Sin navegador en la VM (igual que olas 1–39): pendiente ojo
humano en render real desktop + móvil, en especial tira de
144 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 40)

- Vivienda PCE: detalle solo anual en FRED (trimestral
  muerto, pivote declarado), alquiler imputado no es
  caja, cuotas nominales con precio relativo incluido,
  no volumen real; denominadores mensuales promediados
  al año; buckets <70% sin años SPY; tendencia de
  décadas, no ciclo.
- Estructuras: composición interna nominal con precio
  incluido; energía mezcla comunicaciones y minería es
  cíclica con el petróleo; buckets solapados no
  anuncian bolsa.
- Madera: común desde 2008 con cola GFC, corr. 0,956
  entre WOOD/CUT, betas ~1,16 y DD mensual ~−55%; el
  bosque cotizado no diversificó; yield TTM, no SEC.
- Shareholder yield: común desde 2013 sin GFC, corr.
  0,799 entre SYLD/FYLD y betas 1,11/0,82; el criterio
  dividendo+recompra no batió a SPY; SYLD sin
  distribuciones en Yahoo hasta 2018; mezcla sin
  costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de inversión
ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 41 — transporte PCE detalle, IP originals, agua, momentum cuantitativo (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 overnight, sin dinero, sin
publicación social, sin datos fabricados, sin push (local).
Impeccable, español, disclaimer. Estado previo: secciones
hasta CLXXVIII, riesgos CLXXIX, tira 144, make test 1698 OK.

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi):
  transporte detalle nominal ANUAL DMVSRC1A027NBEA viva
  1929→2025 (398,910), DVMRRC1A027NBEA (283,802),
  DOVSRC1A027NBEA (115,108; mantenimiento+otros suman
  vehículo), DPUBRC1A027NBEA (304,344), DAITRC1A027NBEA
  (193,975), DGRDRC1A027NBEA (102,911),
  DTRSRC1A027NBEA (703,254; vehículo+público suman el
  total); detalle trimestral muerto para
  DMVS/DVMR/DOVS/DPUB (sufijo RC1Q027SBEA sin serie,
  404 verificado), pivote anual declarado en script,
  sitio, README y DATA_DICTIONARY. IP
  Y020RC1Q027SBEA viva 1947→2026-07-01 (120,121,
  originals directo; en CLXVIII era residuo),
  B985RC1Q027SBEA (835,757), Y006RC1Q027SBEA
  (976,858), Y001RC1Q027SBEA (1932,735; los tres
  componentes suman el total), PCE/PCES/GDP/GDPC1/USREC
  vivos. Total transporte ya en CLXIII, software/I+D en
  CLXVIII, equipo/IP en CLX.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: PHO desde 2005-12-06 (73 distribuciones,
  comisión 0,59%), FIW desde 2007-05-11 (68, 0,50%),
  QMOM desde 2015-12-02 (13, 0,28%), SPMO desde
  2015-10-12 (40, 0,13%), netExpenseRatio Yahoo
  2026-12-13 declaradas. Duplicado comprobado:
  PHO/FIW/QMOM/SPMO ninguno aparecía en el repo;
  XLU contraste ya en XVI. MTUM momentum ya titular en
  la sección XCVII y VMOT muerto en Yahoo (404, sin
  historia, verificado 2026-12-13): pivote declarado
  a momentum QMOM contra SPMO con MTUM contraste,
  común sin GFC declarado; PHO/FIW común con GFC
  declarada.

### Secciones nuevas CLXXIX–CLXXXII, riesgos CLXXXIII, polish 38

- **CLXXIX Transporte PCE por dentro**
  (`macro/pce_transport_detail.py`): vehículo 56,72%
  del transporte anual 2025 (percentil 28,9 desde
  1929, ratio 1,311×, máximo 75,57% en 2020),
  público 43,28%, mantenimiento 71,14% de vehículo,
  aéreo 63,74% de público; total 3,37% del PCE.
  Nominal i.a. vehículo +6,93%, público +5,12%.
  Forward SPY −0,253; bucket >70% un solo año y
  buckets <50% sin años SPY (96 años). Escenario por
  cuota vehículo; JS == Python.
- **CLXXX IP originals**
  (`macro/ip_originals_detail.py`): originals 6,22%
  de IP al 2026-09, mínimo de la serie (percentil
  0,4, ratio 0,144× sobre software) + software
  43,24% + I+D 50,54% (suman Y001). I.a. originals
  +4,94%, software +9,57%, I+D +11,85%. Forward SPY
  0,027, forward PIB 0,273; buckets >20% sin
  trimestres SPY (267 trimestres, solapado).
  Escenario por cuota originals; JS == Python.
- **CLXXXI Agua PHO/FIW**
  (`strategies/water_pho_fiw.py`): común
  2007-05→2026-11, 234 meses, GFC dentro. PHO 4,192×
  CAGR 7,63% vol 19,15% DD mensual −50,3% contra FIW
  6,509× 10,08% vol 18,84% DD −46,1%, SPY 10,35%,
  XLU 7,49%. Corr. 0,974, betas SPY 1,058/1,039.
  Comisiones declaradas PHO 0,59% y FIW 0,50%. PHO
  propio desde 2005-12 con GFC entera 5,706×/8,68%/
  DD −50,3%; yield TTM 0,49% contra 0,88%,
  crecimiento 2015–2025 8,83% contra 12,60%.
  Escenario mezcla; JS == Python.
- **CLXXXII Momentum QMOM/SPMO**
  (`strategies/momentum_qmom_spmo.py`): común
  2015-12→2026-11, 131 meses, sin GFC. QMOM 2,960×
  CAGR 10,45% vol 21,77% DD −27,8% contra SPMO
  5,539× 16,98% vol 17,92% DD −21,6%, SPY 14,23%,
  MTUM 13,59%. Corr. 0,751, betas SPY 1,134/1,004,
  exceso 36m −30,04%. Comisiones declaradas
  0,28%/0,13%; yield de distribución 0,55% contra
  0,89% y crecimiento 2022–2025 −21,40% contra
  −2,61% (QMOM irregular, casi cero en 2019). SPMO
  propio desde 2015-10 (16,58%, sin GFC). Escenario
  mezcla; JS == Python.

### Notebooks, polish 38, borradores

- `notebooks/transporte_pce_y_ip_originals.ipynb` y
  `notebooks/agua_y_momentum_cuantitativo.ipynb`:
  sin outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave41.py`.
  `notebooks/README.md` actualizado (ola 41).
- Polish 38: tira de edición ampliada a 148 entradas
  (CLXXIX–CLXXXII), nav principal con ola 41 e índice
  actualizado, riesgos renumerados a CLXXXIII con 4
  límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description
  actualizada. Sin gradientes ni dependencias nuevas.
  Gráficas de una sola unidad por eje (% del
  transporte en CLXXIX, % de IP en CLXXX, índice 1 log
  en CLXXXI/CLXXXII). Prefijos de id nuevos
  trn/ipo/wat/mmq. `validate_wave40.js` tira pasa a
  >=144 (la ola 41 amplía a 148).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-transporte-pce-ip-originals.md`,
  `2026-12-13-agua-momentum-cuantitativo.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (63–64).
- Makefile: `make data` regenera también los 4
  scripts de la ola 41; `make test` incluye
  test/validate de la ola 41. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_transport_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/ip_originals_detail.py
.venv/bin/python strategies/water_pho_fiw.py --refresh  # yfinance
.venv/bin/python strategies/momentum_qmom_spmo.py
.venv/bin/python tests/test_wave41.py   # 16 OK, incl. notebooks
node tests/validate_wave41.js           # stub DOM olas 1-41,
                                        # escenarios ola 41 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 2925 ids, 162 canvas
make test                               # olas 1-41 completas, exit 0, 1736 OK
python3 -m http.server -d docs 8765     # HTTP 200 index/wave41/data/style
```

Sin navegador en la VM (igual que olas 1–40): pendiente ojo
humano en render real desktop + móvil, en especial tira de
148 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 41)

- Transporte PCE: detalle solo anual en FRED
  (trimestral muerto, pivote declarado), cuotas
  nominales con precio relativo incluido, no volumen
  real; denominadores mensuales promediados al año;
  bucket >70% un solo año (2020) y buckets <50% sin
  años SPY; tendencia de décadas, no ciclo.
- Originals IP: composición interna nominal con
  precio incluido; la cuota en mínimo refleja el
  crecimiento de software/I+D, no un hundimiento
  nominal; buckets >20% sin trimestres SPY y
  solapados no anuncian bolsa.
- Agua: común desde 2007 con GFC, corr. 0,974 entre
  PHO/FIW, betas ~1,05 y DD mensual ~−50%; el agua
  cotizada no fue utility defensiva; yield TTM, no
  SEC.
- Momentum: común desde 2015 sin GFC, corr. 0,751
  entre QMOM/SPMO y betas 1,13/1,00; el envoltorio
  mandó en este régimen y QMOM quedó tras SPY;
  distribución QMOM irregular; mezcla sin costes ni
  impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

## Ola 42 — recreación PCE detalle, estructuras oficina/alojamiento, energía limpia, multifactor (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 continue 90%, sin dinero, sin
publicación social, sin datos fabricados, sin push (local).
Impeccable, español, disclaimer. Estado previo: secciones
hasta CLXXXII, riesgos CLXXXIII, tira 148, make test 1736 OK.

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi):
  recreación bienes DREQRC1Q027SBEA viva
  1947→2026-07-01 (766,990) y servicios
  DRCARC1Q027SBEA viva 1959→2026-07-01 (862,109);
  total bienes+servicios calculado declarado (no
  serie FRED única; servicios/PCE ya en CLXIII).
  PCE/PCES/GDP/GDPC1/USREC vivos; PCED muerto en
  FRED (sin serie, verificado), duraderos es PCEDG
  vivo: pivote de denominador declarado en script,
  sitio, README y DATA_DICTIONARY. Estructuras
  oficina W031RC1A027NBEA viva 1929→2025 (119,932;
  dentro de comercial/salud W001RC1A027NBEA
  296,993) y alojamiento W045RC1A027NBEA viva
  (31,429; dentro de otras W004RC1A027NBEA
  172,766), total B009RC1A027NBEA (957,385);
  detalle trimestral muerto para W031/W045 (sufijo
  RC1Q027SBEA sin serie, verificado), pivote anual
  declarado. Manufactura/comercial ya en CLXIV,
  energía/minería en CLXXVI.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: PBW desde 2005-03-03 (57 distribuciones,
  comisión 0,63%), QCLN desde 2007-02-14 (51,
  0,59%), GSLC desde 2015-09-21 (42, 0,09%), LRGF
  desde 2015-04-30 (47, 0,08%), netExpenseRatio
  Yahoo 2026-12-13 declaradas. Duplicado/pivotes
  declarados: TAN solar e ICLN limpia global ya
  titulares en LXI (viento FAN/ICLN ya hecho), par
  PBW contra QCLN ninguno titular antes, ICLN
  contraste en bloque propio desde 2008-06-25 sin
  truncar el común (común con GFC declarada); QUAL
  calidad ya titular en XCVII y CXXXII, par
  multifactor GSLC contra LRGF ninguno titular
  antes, QUAL contraste, común sin GFC declarado.

### Secciones nuevas CLXXXIII–CLXXXVI, riesgos CLXXXVII, polish 39

- **CLXXXIII Recreación PCE por dentro**
  (`macro/pce_recreation_detail.py`): bienes 47,08%
  del total calculado al 2026-09 (percentil 40,2
  desde 1959, ratio 0,890×, máximo 59,15% en
  1973-03), servicios 52,92%; total 7,29% del PCE,
  bienes 31,58% de duraderos. I.a. bienes +9,67%,
  servicios +6,57%. Forward SPY −0,169, forward
  PIB 0,103; bucket >52% solo 4 trimestres SPY
  (267 trimestres, solapado). Escenario por cuota
  bienes; JS == Python.
- **CLXXXIV Estructuras oficina/alojamiento**
  (`macro/structures_office_lodging.py`): oficina
  79,24% de oficina+alojamiento anual 2025
  (percentil 72,2 desde 1929, ratio 3,816×, máximo
  85,97% en 1977), alojamiento 20,76%; oficina
  40,38% de comercial, alojamiento 18,19% de
  otras. Nominal i.a. oficina +13,76%,
  alojamiento −0,59%. Forward SPY 0,089; bucket
  >82% un solo año SPY (96 años). Escenario por
  cuota oficina; JS == Python.
- **CLXXXV Energía limpia PBW/QCLN**
  (`strategies/clean_energy_pbw_qcln.py`): común
  2007-02→2026-11, 237 meses, GFC dentro. PBW
  0,341× CAGR −5,30% vol 36,08% DD mensual −85,6%
  contra QCLN 2,295× 4,30% vol 33,31% DD −73,8%,
  SPY 10,70%, ICLN propio −4,53%. Corr. 0,953,
  betas SPY 1,657/1,597. Comisiones declaradas PBW
  0,63% y QCLN 0,59%. PBW propio desde 2005-03
  0,438×/−3,73%/DD −85,6%; yield TTM 3,15% contra
  0,23%, crecimiento 2015–2025 −4,07% contra
  −0,26%. Escenario mezcla; JS == Python.
- **CLXXXVI Multifactor GSLC/LRGF**
  (`strategies/multifactor_gslc_lrgf.py`): común
  2015-09→2026-11, 134 meses, sin GFC. GSLC 4,180×
  CAGR 13,66% vol 14,74% DD −24,5% contra LRGF
  3,859× 12,85% vol 15,11% DD −22,8%, SPY 14,59%,
  QUAL 13,80%. Corr. 0,982, betas SPY 0,978/0,987,
  exceso 36m −3,59%. Comisiones declaradas
  0,09%/0,08%; yield de distribución 1,09% contra
  1,15% y crecimiento 2016–2025 9,64% contra
  10,70%. LRGF propio desde 2015-04 (11,76%, sin
  GFC). Escenario mezcla; JS == Python.

### Notebooks, polish 39, borradores

- `notebooks/recreacion_pce_y_estructuras_oficina.ipynb` y
  `notebooks/energia_limpia_y_multifactor.ipynb`:
  sin outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave42.py`.
  `notebooks/README.md` actualizado (ola 42).
- Polish 39: tira de edición ampliada a 152 entradas
  (CLXXXIII–CLXXXVI), nav principal con ola 42 e índice
  actualizado, riesgos renumerados a CLXXXVII con 4
  límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description
  actualizada. Sin gradientes ni dependencias nuevas.
  Gráficas de una sola unidad por eje (% en
  CLXXXIII/CLXXXIV, índice 1 log en CLXXXV/CLXXXVI).
  Prefijos de id nuevos rcr/ofl/cln/mlt.
  `validate_wave41.js` tira pasa a >=148 (la ola 42
  amplía a 152).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-recreacion-pce-estructuras-oficina.md`,
  `2026-12-13-energia-limpia-multifactor.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (65–66).
- Makefile: `make data` regenera también los 4
  scripts de la ola 42; `make test` incluye
  test/validate de la ola 42. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_recreation_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_office_lodging.py
.venv/bin/python strategies/clean_energy_pbw_qcln.py --refresh  # yfinance
.venv/bin/python strategies/multifactor_gslc_lrgf.py
.venv/bin/python tests/test_wave42.py   # 16 OK, incl. notebooks
node tests/validate_wave42.js           # stub DOM olas 1-42,
                                        # escenarios ola 42 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3002 ids, 166 canvas
make test                               # olas 1-42 completas, exit 0, 1774 OK
python3 -m http.server -d docs 8765     # HTTP 200 index/wave42/data/style
```

Sin navegador en la VM (igual que olas 1–41): pendiente ojo
humano en render real desktop + móvil, en especial tira de
152 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 42)

- Recreación PCE: total bienes+servicios calculado
  declarado, cuotas nominales con precio relativo
  incluido, no volumen real; denominadores
  mensuales promediados al trimestre; bucket >52%
  con solo 4 trimestres SPY y solapados no anuncian
  bolsa.
- Oficina/alojamiento: detalle solo anual en FRED
  (trimestral muerto, pivote declarado), cuotas
  nominales con precio dentro; bucket >82% un solo
  año SPY; tendencia de décadas, no ciclo.
- Energía limpia: común desde 2007 con GFC, corr.
  0,953 entre PBW/QCLN, betas ~1,6 y DD mensual
  ~−86%/−74%; PBW perdió dinero en el común; yield
  TTM, no SEC.
- Multifactor: común desde 2015 sin GFC, corr.
  0,982 entre GSLC/LRGF y betas ~0,98; ambos tras
  SPY en este régimen; mezcla sin costes ni
  impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 43 — finanzas PCE detalle, estructuras salud/educación, China internet, foso ancho (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 continue 90%, sin dinero, sin
publicación social, sin datos fabricados, sin push (local).
Impeccable, español, disclaimer. Estado previo: secciones
hasta CLXXXVI, riesgos CLXXXVII, tira 152, make test 1774 OK.

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi):
  finanzas PCE anual DIFSRC1A027NBEA viva
  1929→2025 (1.649,282), seguros DINSRC1A027NBEA
  (542,263), imputados sin pago DIMPRC1A027NBEA
  (576,111) y cargos DOFIRC1A027NBEA (530,908);
  identidad total = seguros + imputados + cargos
  exacta (residuo máximo 0,001 miles M). Detalle
  trimestral DINS/DIMP/DOFI muerto en FRED (sufijo
  RC1Q027SBEA sin serie, verificado serie a serie
  2026-12-13); solo el total DIFS trimestral vive
  (ya en CLV): pivote anual declarado en script,
  sitio, README y DATA_DICTIONARY. DIMP es
  imputado/depositario y otros sin pago
  (instituciones de depósito, sociedades de
  inversión reguladas y pensiones), no depósito
  puro: no se finge el subcomponente. PCE/PCES/
  USREC vivos. Estructuras salud W032RC1A027NBEA
  viva 1929→2025 (66,753; dentro de comercial y
  salud W001RC1A027NBEA 296,993) y educación
  W044RC1A027NBEA viva (27,344; dentro de otras
  W004RC1A027NBEA 172,766), total B009RC1A027NBEA
  (957,385); detalle trimestral muerto para
  W032/W044 (sufijo RC1Q027SBEA sin serie,
  verificado), anual declarado. Oficina/
  alojamiento ya en CLXXXIV, manufactura/comercial
  en CLXIV, energía/minería en CLXXVI.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: KWEB desde 2013-08-01 (14
  distribuciones, comisión 0,69%), CQQQ desde
  2010-01-22 (15, 0,65%), MOAT desde 2012-04-25
  (14, 0,46%), MOTI desde 2015-07-14 (11, 0,58%),
  netExpenseRatio Yahoo 2026-12-13 declaradas.
  Duplicado verificado: KWEB/CQQQ/MOAT/MOTI/FXI
  ninguno titular antes en el repo; FXI contraste
  en el común China y CQQQ bloque propio (común
  sin GFC declarado); alternativa wide-moat MOTI
  internacional contra MOAT EE. UU., QUAL contraste
  en el común (ya titular en XCVII/CXXXII) y COWZ
  contraste en bloque propio desde 2016-12-22 sin
  truncar el común (ya titular en CLXXIV):
  declarado, común sin GFC.

### Secciones nuevas CLXXXVII–CLXXXX, riesgos CLXXXXI, polish 40

- **CLXXXVII Finanzas PCE por dentro**
  (`macro/pce_financial_detail.py`): seguros
  32,88% del total anual 2025, mínimo histórico
  (percentil 1,0 desde 1929, ratio 0,490×,
  máximo 64,33% en 1942), imputados 34,93%,
  cargos 32,19%; total 7,90% del PCE, 11,47% de
  servicios. I.a. seguros +4,88%, imputados
  +9,74%, cargos +11,94%. Forward SPY 0,150;
  bucket >55% sin años SPY (96 años). Escenario
  por cuota seguros; JS == Python.
- **CLXXXVIII Estructuras salud/educación**
  (`macro/structures_health_education.py`): salud
  70,94% de salud+educación anual 2025
  (percentil 66,0 desde 1929, ratio 2,441×,
  máximo 87,16% en 1975), educación 29,06%;
  salud 22,48% de comercial, educación 15,83% de
  otras. Nominal i.a. salud +6,89%, educación
  −0,99%. Forward SPY 0,158; buckets extremos sin
  años SPY (96 años). Escenario por cuota salud;
  JS == Python.
- **CLXXXIX China internet KWEB/CQQQ**
  (`strategies/china_internet_kweb_cqqq.py`): común
  2013-08→2026-11, 159 meses, sin GFC. KWEB
  1,051× CAGR 0,38% vol 33,37% DD mensual −77,1%
  contra CQQQ 1,434× 2,76% vol 28,88% DD −69,4%,
  SPY 13,89%, FXI 1,57%. Corr. 0,870, betas SPY
  0,683/0,803. Comisiones declaradas KWEB 0,69%
  y CQQQ 0,65%. CQQQ propio desde 2010-01
  1,855×/3,74%/DD −69,4%; yield TTM 9,36%
  irregular contra 2,95%, crecimiento 2016–2025
  19,75% contra 7,34%. Escenario mezcla;
  JS == Python.
- **CLXXXX Foso ancho MOAT/MOTI**
  (`strategies/wide_moat_moat_moti.py`): común
  2015-07→2026-11, 136 meses, sin GFC. MOAT
  4,260× CAGR 13,64% vol 16,95% DD −21,2% contra
  MOTI 1,768× 5,16% vol 16,67% DD −30,2%, SPY
  13,47%, QUAL 12,90%, COWZ propio 13,13%. Corr.
  0,805, betas SPY 1,002/0,790, exceso 36m
  +13,73%. Comisiones declaradas 0,46%/0,58%;
  yield de distribución 1,25% contra 3,19% y
  crecimiento 2016–2025 14,72% contra 13,77%.
  MOAT propio desde 2012-04 (13,82%, sin GFC).
  Escenario mezcla; JS == Python.

### Notebooks, polish 40, borradores

- `notebooks/finanzas_pce_y_estructuras_salud_educacion.ipynb` y
  `notebooks/china_internet_y_foso_ancho.ipynb`:
  sin outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave43.py`.
  `notebooks/README.md` actualizado (ola 43).
- Polish 40: tira de edición ampliada a 156 entradas
  (CLXXXVII–CLXXXX), nav principal con ola 43 e índice
  actualizado, riesgos renumerados a CLXXXXI con 4
  límites nuevos, primeras columnas de tabla sin
  partir, reduced-motion, tablas nuevas con scroll
  enfocable, print sin tira, meta description
  actualizada. Sin gradientes ni dependencias nuevas.
  Gráficas de una sola unidad por eje (% en
  CLXXXVII/CLXXXVIII, índice 1 log en CLXXXIX/CLXXXX).
  Prefijos de id nuevos pfn/hde/kwb/moa.
  `validate_wave42.js` tira pasa a >=152 (la ola 43
  amplía a 156).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-finanzas-pce-estructuras-salud-educacion.md`,
  `2026-12-13-china-internet-foso-ancho.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (67–68).
- Makefile: `make data` regenera también los 4
  scripts de la ola 43; `make test` incluye
  test/validate de la ola 43. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_financial_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_health_education.py
.venv/bin/python strategies/china_internet_kweb_cqqq.py --refresh  # yfinance
.venv/bin/python strategies/wide_moat_moat_moti.py
.venv/bin/python tests/test_wave43.py   # 16 OK, incl. notebooks
node tests/validate_wave43.js           # stub DOM olas 1-43,
                                        # escenarios ola 43 JS == Python (22 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3079 ids, 170 canvas
make test                               # olas 1-43 completas, exit 0, 1812 OK
python3 -m http.server -d docs 8765     # HTTP 200 index/wave43/data/style
```

Sin navegador en la VM (igual que olas 1–42): pendiente ojo
humano en render real desktop + móvil, en especial tira de
156 entradas. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 43)

- Finanzas PCE: detalle solo anual en FRED
  (trimestral muerto, pivote declarado), DIMP
  imputado/depositario y otros sin pago, no
  depósito puro; cuotas nominales con precio
  dentro; bucket >55% sin años SPY no anuncia
  bolsa.
- Salud/educación: detalle solo anual en FRED
  (trimestral muerto), cuotas nominales con precio
  dentro; buckets extremos sin años SPY; tendencia
  de décadas, no ciclo.
- China internet: común desde 2013 sin GFC, corr.
  0,870 entre KWEB/CQQQ, vol ~29–33% y DD mensual
  ~−77%/−69%; ambos tras SPY por mucho; yield TTM
  KWEB irregular, no SEC.
- Foso ancho: común desde 2015 sin GFC, corr.
  0,805 entre MOAT/MOTI y beta MOAT ~1,00; la
  brecha es geografía/régimen, no prima de foso
  aislada; mezcla sin costes ni impuestos.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 44 — otros servicios PCE, energía/comunicación, China amplia, dividendo calidad (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 continue 90%, sin dinero, sin
publicación social, sin datos fabricados, sin push (local).
Impeccable, español, disclaimer. Estado previo: secciones
hasta CLXXXX, riesgos CLXXXXI, tira 156, make test 1812 OK.
Steers 09:40/09:45 CST: sitio más visual e interactivo y
copy humanizada (skill humanizer leída y aplicada a
titulares, takeaways, intros nuevas, borradores y CTAs;
cifras/fechas/fuentes/disclaimers intactos).

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi): otros
  servicios PCE anual DOTSRC1A027NBEA vivo 1929→2025
  (1.734,0 miles M), comunicación DCOMRC1A027NBEA
  (319,9), educación DTEDRC1A027NBEA (363,8) y
  profesionales DPRSRC1A027NBEA (301,9); resto residuo
  calculado 748,4, declarado, no serie FRED única.
  Detalle trimestral DCOM/DTED/DPRS muerto en FRED
  (sufijo RC1Q027SBEA sin serie, verificado serie a
  serie 2026-12-13); solo el total DOTS trimestral vive:
  pivote anual declarado en script, sitio, README y
  DATA_DICTIONARY. PCE/PCES/USREC vivos. Estructuras
  energía W028RC1A027NBEA viva 1929→2025 (152,022) y
  comunicación C314RC1A027NBEA viva (27,044), padre
  W003RC1A027NBEA (179,066; identidad exacta, residuo
  máximo 0,0), total B009RC1A027NBEA (957,4); detalle
  trimestral muerto para W028/C314 (verificado), anual
  declarado. Padre trimestral contra minería ya en
  CLXXVI, salud/educación en CLXXXVIII.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: FXI desde 2004-10-08 (40 distribuciones,
  comisión 0,74%), MCHI desde 2011-03-31 (31, 0,59%),
  DGRW desde 2013-05-22 (162, 0,28%), DGRO desde
  2014-06-12 (49, 0,08%), netExpenseRatio Yahoo
  2026-12-13 declaradas. Duplicado verificado: FXI solo
  contraste antes en CLXXXIX y MCHI nuevo, EEM contraste
  ya en CXVII; DGRO ya titular en CVII contra VIG con
  SCHD contraste y DGRW nuevo, SPY/VIG/SCHD contraste
  en el común: declarado, comunes sin GFC (FXI propio
  sí la incluye).

### Secciones nuevas CLXXXXI–CLXXXXIV, riesgos CLXXXXV, polish 41

- **CLXXXXI Otros servicios PCE por dentro**
  (`macro/pce_other_detail.py`): educación 20,98% del
  total anual 2025 (percentil 64,9 desde 1929, ratio
  1,137× sobre comunicación, máximo 26,35% en 2013),
  comunicación 18,45%, profesionales 17,41%, resto
  residuo 43,16%; total 8,31% del PCE, 12,06% de
  servicios. I.a. educación +3,19%, comunicación
  +2,79%, profesionales +8,18%. Correlación con SPY del
  año siguiente 0,03; solo bucket >21% con años SPY
  (96 años). Escenario por cuota educación; JS == Python.
- **CLXXXXII Estructuras energía/comunicación**
  (`macro/structures_power_communication.py`): energía
  84,9% de energía+comunicación anual 2025 (percentil
  99,0 desde 1929, ratio 5,621×, máximo 85,17% en
  2014), comunicación 15,1%; par 18,7% de estructuras.
  Nominal i.a. energía +3,6%, comunicación +1,06%.
  Correlación con SPY del año siguiente 0,215; identidad
  exacta (96 años). Escenario por cuota energía;
  JS == Python.
- **CLXXXXIII China amplia FXI/MCHI**
  (`strategies/china_broad_fxi_mchi.py`): común
  2011-03→2026-11, 188 meses, sin GFC en el común. FXI
  1,034× CAGR 0,21% vol 23,78% DD mensual −56,8% contra
  MCHI 1,255× 1,46% vol 23,28% DD −58,7%, SPY 13,48%,
  EEM 3,49%. Corr. 0,972, betas SPY 0,657/0,681.
  Comisiones declaradas FXI 0,74% y MCHI 0,59%. FXI
  propio desde 2004-10 con GFC 2,97×/5,05%/DD −65,6%;
  yield TTM 2,16% contra 2,31%, crecimiento 2016–2025
  −0,1% contra 6,45%. Escenario mezcla; JS == Python.
- **CLXXXXIV Dividendo calidad DGRW/DGRO**
  (`strategies/dividend_quality_dgrw_dgro.py`): común
  2014-06→2026-11, 149 meses, sin GFC. DGRW 4,138×
  CAGR 12,11% vol 13,64% DD −19,3% contra DGRO 4,219×
  12,29% vol 13,6% DD −21,9%, SPY 13,06%, VIG 11,78%,
  SCHD 12,14%. Corr. 0,962, betas SPY 0,893/0,853,
  exceso 36m −10,86%. Comisiones declaradas 0,28%/0,08%;
  yield de distribución 1,3% contra 1,92% y crecimiento
  2016–2025 6,73% contra 12,62%. DGRW propio desde
  2013-05 (12,63%, sin GFC). Escenario mezcla;
  JS == Python.

### Notebooks, polish 41, borradores

- `notebooks/otros_servicios_pce_y_estructuras_energia_comunicacion.ipynb` y
  `notebooks/china_amplia_y_dividendo_calidad.ipynb`:
  sin outputs guardados; celdas ejecutadas contra
  `outputs/*.json` en `test_wave44.py`.
  `notebooks/README.md` actualizado (ola 44).
- Polish 41 (steers visual/interactivo + humanizer):
  tira de edición ampliada a 160 entradas
  (CLXXXXI–CLXXXXIV), nav principal sticky de una línea
  deslizable con progreso de lectura y sección activa,
  índice actualizado, riesgos renumerados a CLXXXXV con
  4 límites nuevos. Hero con animación de entrada,
  count-up de cifras grandes y contadores derivados del
  DOM (secciones/gráficas/titulares reales), ticker
  pausable con los últimos titulares reales de la tira
  (pausa en hover/foco y botón de pausa de movimiento),
  tema claro/oscuro persistente con canvas adaptado,
  draw-in de gráficas al entrar, descarga PNG/CSV por
  gráfica desde su propio cfg, crosshair/tooltip/toggles/
  sliders existentes, smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin ticker/tira.
  Sin gradientes ni dependencias nuevas. Secciones
  nuevas con takeaway en llano primero (dato concreto),
  números grandes y metodología plegada en
  `<details>`; copy nueva humanizada sin cambiar cifras.
  Gráficas de una sola unidad por eje (% en
  CLXXXXI/CLXXXXII, índice 1 log en CLXXXXIII/CLXXXXIV).
  Prefijos de id nuevos pot/spc/fxm/dgw.
  `validate_wave43.js` tira pasa a >=156 (la ola 44
  amplía a 160).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-otros-servicios-pce-estructuras-energia-comunicacion.md`,
  `2026-12-13-china-amplia-dividendo-calidad.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (69–70).
- Makefile: `make data` regenera también los 4
  scripts de la ola 44; `make test` incluye
  test/validate de la ola 44. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_other_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_power_communication.py
.venv/bin/python strategies/china_broad_fxi_mchi.py --refresh  # yfinance
.venv/bin/python strategies/dividend_quality_dgrw_dgro.py
.venv/bin/python tests/test_wave44.py   # 16 OK, incl. notebooks
node tests/validate_wave44.js           # stub DOM olas 1-44 + polish41,
                                        # escenarios ola 44 JS == Python (26 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3162 ids, 174 canvas
make test                               # olas 1-44 completas, exit 0, 1854 OK
python3 -m http.server -d docs 8765     # HTTP 200 index/wave44/data/style
```

Sin navegador en la VM (igual que olas 1–43): pendiente ojo
humano en render real desktop + móvil, en especial tira de
160 entradas, ticker, tema oscuro y nav sticky. Sin push
(aprobación expirada; el coordinador agrupa pushes tras
aprobación de Eduardo): todo queda en local, en cola. Sin
dinero ni publicación social.

### Límites conocidos (ola 44)

- Otros servicios PCE: detalle solo anual en FRED
  (trimestral muerto, pivote declarado), resto residuo
  calculado que mezcla varias partidas; cuotas
  nominales con precio dentro; solo bucket >21% con
  años SPY no anuncia bolsa.
- Energía/comunicación: detalle solo anual en FRED
  (trimestral muerto), cuotas nominales con precio de
  construcción dentro; percentil 99 describe inversión
  nominal, no capacidad física.
- China amplia: común desde 2011 sin GFC, corr. 0,972
  entre FXI/MCHI, vol ~23–24% y DD mensual
  ~−57%/−59%; ambos tras SPY por mucho; FXI propio con
  GFC no comparable.
- Dividendo calidad: común desde 2014 sin GFC, corr.
  0,962 entre DGRW/DGRO y betas ~0,89/0,85; DGRO ya
  titular en CVII, la brecha es envoltorio/comisión,
  no prima aislada; mezcla sin costes ni impuestos.
- Polish 41: tema/ticker/count-up/descargas verificados
  en stub DOM y helpers puros; render real, contraste
  oscuro en canvas y ticker en móvil pendientes de ojo
  humano. Copy humanizada en lo nuevo y hero; el resto
  del archivo histórico no se reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 45 — PCE sin fines de lucro, alojamiento/salud, India, VIG/VYM (2026-12-13, solo local, sin push)

Autorización: Eduardo 2026-12-13 continue 90%, sin dinero, sin
publicación social, sin datos fabricados, sin push (local).
Impeccable, español, disclaimer. Estado previo: secciones
hasta CLXXXXIV, riesgos CLXXXXV, tira 160, make test 1854 OK,
polish 41. Steers visual/interactivo + humanizer: copy nueva
humanizada y lote histórico (29 titulares + 12 intros del
índice reescritos, cifras/fechas/fuentes/disclaimers intactos).

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi): NPISH
  anual DNPIRC1A027NBEA vivo 1929→2025 (610,622 miles M),
  producción bruta DNPERC1A027NBEA e ingresos
  DNPSRC1A027NBEA detalle anual 1959→2025 (2.312,512 y
  1.701,891; identidad bruta − ingresos = final, residuo
  máximo 0,001). Pivote verificado al revés: el detalle
  trimestral SÍ existe en FRED (DNPIRC/DNPERC/DNPSRC
  sufijo RC1Q027SBEA, 1959→2026T3, final 685,473 SAAR);
  se usa el anual para identidad y cuota larga y se
  declara en script, sitio, README y DATA_DICTIONARY, no
  se afirma que falte. PCE/PCES/USREC vivos. Estructuras
  alojamiento W045RC1A027NBEA viva 1929→2025 (31,429,
  dentro de otras W004RC1A027NBEA 172,766) y salud
  W032RC1A027NBEA viva (66,753, dentro de comercial y
  salud W001RC1A027NBEA 296,993), total B009RC1A027NBEA
  (957,385); detalle trimestral W045/W032 muerto en FRED
  (verificado serie a serie), anual declarado.
  Duplicado verificado: alojamiento ya contra oficina en
  CLXXXIV y salud contra educación en CLXXXVIII; el par
  alojamiento/salud es nuevo y cruza padres distintos.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: INDA desde 2012-02-03 (22 distribuciones,
  comisión 0,61%), INDY desde 2009-11-20 (30, 0,65%),
  VIG desde 2006-05-02 (82, 0,04%), VYM desde
  2006-11-16 (80, 0,04%), netExpenseRatio Yahoo
  2026-12-13 declaradas. Duplicado verificado: INDA e
  INDY nuevos en el repo, EEM contraste ya en CXVII;
  VIG ya titular en CVII contra DGRO y contraste en
  CLXXXXIV, VYM nuevo, SCHD contraste desde 2011-10-20
  sin truncar el común 2006 (ya en LXXXII y contraste en
  CVII/CLXXXXIV): declarado. India común sin GFC;
  VIG/VYM común con GFC.

### Secciones nuevas CLXXXXV–CLXXXXVIII, riesgos CLXXXXIX, polish 42

- **CLXXXXV PCE sin fines de lucro por dentro**
  (`macro/pce_nonprofit_detail.py`): final 610,6 miles M
  anual 2025, 2,93% del PCE (percentil 83,6 desde 1959,
  máximo 3,39% en 2020) y 4,25% de servicios; bruta
  2.312,5 (11,08% del PCE), ingresos 1.701,9 (73,59%
  de la bruta), final/bruta 26,41%. I.a. final −0,6%,
  bruta +4,99%, ingresos +7,15%. Correlación con SPY
  del año siguiente −0,064 (66 años; bucket <1,8% sin
  años SPY). Escenario por cuota NPISH/PCE; JS == Python.
- **CLXXXXVI Estructuras alojamiento/salud**
  (`macro/structures_lodging_health.py`): salud 67,99%
  de alojamiento+salud anual 2025 (percentil 77,3 desde
  1929, ratio 2,124×, máximo 83,47% en 1976),
  alojamiento 32,01%; par 10,26% de estructuras
  (salud 6,97%, alojamiento 3,28%). Nominal i.a. salud
  +6,89%, alojamiento −0,59%. Correlación con SPY del
  año siguiente 0,196 (96 años). Escenario por cuota
  salud; JS == Python.
- **CLXXXXVII India INDA/INDY**
  (`strategies/india_inda_indy.py`): común
  2012-02→2026-11, 177 meses, sin GFC en el común.
  INDA 2,367× CAGR 6,01% vol 18,49% DD mensual −34,0%
  contra INDY 2,45× 6,26% vol 18,92% DD −34,0%, SPY
  13,99%, EEM 4,23%. Corr. 0,984, betas SPY
  0,678/0,688. Comisiones declaradas INDA 0,61% e INDY
  0,65%. INDY propio desde 2009-11 (5,45%); yield TTM
  INDA 0,0% e INDY 8,54% irregular, no estable.
- **CLXXXXVIII VIG/VYM**
  (`strategies/dividend_growth_yield_vig_vym.py`):
  común 2006-11→2026-11, 240 meses, con GFC. VIG 6,88×
  CAGR 10,12% vol 13,41% DD mensual −41,1% contra VYM
  5,799× 9,19% vol 14,52% DD −51,8%, SPY 10,61%, SCHD
  contraste 13,44% desde 2011. Betas a SPY
  0,833/0,867, corr. 0,946. Comisiones declaradas
  0,04%/0,04%; yield distribución 1,53% contra 2,35%
  y crecimiento 2016–2025 7,69% contra 5,27%.
- Notebooks nuevos
  (`notebooks/npish_pce_y_estructuras_alojamiento_salud.ipynb`,
  `notebooks/india_y_vig_vym.ipynb`) sin outputs guardados;
  celdas ejecutadas contra `outputs/*.json` en
  `test_wave45.py`. `notebooks/README.md` actualizado (ola 45).
- Polish 42 (steers visual/interactivo + humanizer):
  tira de edición ampliada a 164 entradas
  (CLXXXXV–CLXXXXVIII), nav principal sticky de una línea
  deslizable con progreso de lectura y sección activa
  (ahora también marcada en la tira), índice actualizado,
  riesgos renumerados a CLXXXXIX con 4 límites nuevos.
  Hero con animación de entrada, count-up de cifras
  grandes y contadores derivados del DOM
  (secciones/gráficas/titulares reales), ticker pausable
  con los últimos titulares reales de la tira (pausa en
  hover/foco y botón de pausa de movimiento), tema
  claro/oscuro persistente con canvas adaptado, draw-in
  de gráficas al entrar, descarga PNG/CSV por gráfica
  desde su propio cfg, crosshair/tooltip/toggles/sliders
  existentes, smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin ticker/tira.
  Nuevo en polish 42: botón para copiar el enlace de
  cada sección y distintivo «nuevo» en las 4 secciones
  de la ola. Sin gradientes ni dependencias nuevas.
  Secciones nuevas con takeaway en llano primero (dato
  concreto), números grandes y metodología plegada en
  `<details>`; copy nueva humanizada sin cambiar cifras.
  Lote histórico humanizado: 29 titulares y 12 intros
  del índice reescritos (skill humanizer leída), números
  y fuentes intactos. Gráficas de una sola unidad por
  eje (% en CLXXXXV/CLXXXXVI, índice 1 log en
  CLXXXXVII/CLXXXXVIII). Prefijos de id nuevos
  npf/slh/ind/vvy. `validate_wave44.js` tira pasa a
  >=160 (la ola 45 amplía a 164).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-npish-pce-estructuras-alojamiento-salud.md`,
  `2026-12-13-india-vig-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (71–72).
- Makefile: `make data` regenera también los 4
  scripts de la ola 45; `make test` incluye
  test/validate de la ola 45. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_nonprofit_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_lodging_health.py
.venv/bin/python strategies/india_inda_indy.py --refresh  # yfinance
.venv/bin/python strategies/dividend_growth_yield_vig_vym.py
.venv/bin/python tests/test_wave45.py   # 16 OK, incl. notebooks
node tests/validate_wave45.js           # stub DOM olas 1-45 + polish42,
                                        # escenarios ola 45 JS == Python (26 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3240 ids, 178 canvas
make test                               # olas 1-45 completas, exit 0, 1897 OK
python3 -m http.server -d docs 8765     # HTTP 200 index/wave45/polish42/data/style
```

Sin navegador en la VM (igual que olas 1–44): pendiente ojo
humano en render real desktop + móvil, en especial tira de
164 entradas, ticker, tema oscuro, nav sticky y botón de
copiar enlace. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 45)

- NPISH: anual por identidad y cuota larga aunque el
  trimestral existe en FRED (declarado); final no es
  gasto directo de hogares, cuotas nominales con precio
  dentro; bucket <1,8% sin años SPY.
- Alojamiento/salud: detalle solo anual en FRED
  (trimestral muerto), padres distintos, cuotas
  nominales con precio de construcción dentro; el par
  describe inversión nominal, no capacidad física.
- India: común desde 2012 sin GFC, corr. 0,984 entre
  INDA/INDY, vol ~18–19% y DD mensual −34%; ambos tras
  SPY por mucho; distribuciones irregulares, yield TTM
  no estable.
- VIG/VYM: común con GFC desde 2006, corr. 0,946 y
  betas ~0,83/0,87; VIG ya titular en CVII, SCHD
  contraste desde 2011 no comparable con el común;
  mezcla sin costes ni impuestos.
- Polish 42: tema/ticker/count-up/descargas/copiar
  enlace verificados en stub DOM y helpers puros;
  render real, contraste oscuro en canvas y ticker en
  móvil pendientes de ojo humano. Copy humanizada en lo
  nuevo, hero y lote histórico (29 titulares + 12
  intros); el resto del archivo histórico no se
  reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 46 — 2026-12-13 (local, sin push)

Estado al empezar: secciones hasta CLXXXXVIII, riesgos
CLXXXXIX, tira 164, make test 1897 OK, polish 42.
Steers visual/interactivo + humanizer: copy nueva
humanizada y lote histórico (24 titulares + 12 intros del
índice reescritos, cifras/fechas/fuentes/disclaimers intactos).

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi): PCE
  social/religioso DSOCRC1A027NBEA anual vivo
  1929→2025 (352,602 miles M) dentro de otros servicios
  DOTSRC1A027NBEA (1.734,046). Pivote verificado: el
  detalle trimestral DSOC no existe en FRED (devuelve
  HTML de error, verificado 2026-12-13) y el reparto
  religioso contra bienestar tampoco es serie PCE en
  FRED; solo vive el agregado. El detalle que sí existe
  es el NPISH por tipo, anual 1959→2025: religiosas
  bruta DREORC1A027NBEA (120,439) e ingresos
  DRELRC1A027NBEA (9,118), servicios sociales bruta
  DSSGRC1A027NBEA (250,731) e ingresos
  DSSRRC1A027NBEA (121,310); final calculado, declarado
  como clasificación distinta de DSOC y no sumable.
  PCE/PCES/USREC vivos. Estructuras oficina
  W031RC1A027NBEA viva 1929→2025 (119,9) y salud
  W032RC1A027NBEA viva (66,753), ambas dentro de
  comercial y salud W001RC1A027NBEA (296,993), total
  B009RC1A027NBEA (957,385); detalle trimestral
  W031/W032 muerto en FRED (verificado olas 42/45),
  anual declarado. Duplicado verificado: oficina ya
  contra alojamiento en CLXXXIV y salud contra
  educación en CLXXXVIII y contra alojamiento en
  CLXXXXVI; el par oficina/salud es nuevo y comparte
  padre.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: EWJ desde 1996-03-18 (50 distribuciones,
  comisión 0,49%), DXJ desde 2006-06-16 (53, 0,48%),
  HDV desde 2011-03-31 (67, 0,08%), VYM desde
  2006-11-16 (80, 0,04%), netExpenseRatio Yahoo
  2026-12-13 declaradas. Duplicado verificado: EWJ y
  DXJ nuevos en el repo, EFA contraste ya en XXXII;
  HDV ya titular en CLXX contra SPHD y VYM titular en
  CLXXXXVIII contra VIG, el par HDV/VYM es nuevo, SCHD
  contraste desde 2011-10-20 sin truncar el común 2011
  (ya en LXXXII y contraste en CVII/CLXXXXIV/
  CLXXXXVIII): declarado. Japón común con GFC;
  HDV/VYM común sin GFC.

### Secciones nuevas CLXXXXIX–CCII, riesgos CCIII, polish 43

- **CLXXXXIX PCE social y religioso por dentro**
  (`macro/pce_social_religious_detail.py`): 352,6 miles
  M anual 2025, 20,33% de otros servicios (percentil
  100 desde 1929, máximo en 2025, mínimo 5,16% en
  1929) y 1,69% del PCE, 2,45% de servicios. Detalle
  NPISH: final religioso 111,3 (46,24% del par) contra
  social 129,4 (53,76%); ingresos/bruta 7,57% contra
  48,38%. I.a. rubro +6,94%, final religioso +1,06%,
  social +4,88%. Correlación con SPY del año siguiente
  0,183 (96 años; bucket >25% sin años). Escenario por
  cuota en otros servicios; JS == Python.
- **CC Estructuras oficina/salud**
  (`macro/structures_office_health.py`): oficina
  64,24% de oficina+salud anual 2025, salud 35,76%
  (ratio salud/oficina 0,557×, percentil 56,7 desde
  1929, máximo 54,72% en 1944); par 19,5% de
  estructuras (oficina 12,53%, salud 6,97%). Nominal
  i.a. oficina +13,76%, salud +6,89%. Correlación con
  SPY del año siguiente 0,142 (96 años). Escenario por
  cuota salud; JS == Python.
- **CCI Japón EWJ/DXJ** (`strategies/japan_ewj_dxj.py`):
  común 2006-06→2026-11, 245 meses, con GFC. EWJ
  2,324× CAGR 4,22% vol 15,17% DD mensual −48,9%
  contra DXJ 5,825× 9,01% vol 16,81% DD −45,6%, SPY
  10,94%, EFA 5,18%. Corr. 0,83, betas SPY
  0,731/0,700. Comisiones declaradas EWJ 0,49% y DXJ
  0,48%. EWJ propio desde 1996 (2,67%, DD −57,8%);
  yield TTM EWJ 4,08% y DXJ 0,95%, crecimiento
  2016–2025 16,13%/7,4%.
- **CCII HDV/VYM** (`strategies/high_dividend_hdv_vym.py`):
  común 2011-03→2026-11, 188 meses, sin GFC. HDV
  5,186× CAGR 11,08% vol 13,21% DD mensual −26,0%
  contra VYM 5,799× 11,87% vol 12,93% DD −24,0%, SPY
  13,48%, SCHD contraste 13,44% desde 2011. Betas a
  SPY 0,671/0,815, corr. 0,919. Comisiones declaradas
  0,08%/0,04%; yield de distribución 3,46% contra
  2,35% y crecimiento 2016–2025 4,2% contra 5,27%.
- Notebooks nuevos
  (`notebooks/social_religioso_pce_y_estructuras_oficina_salud.ipynb`,
  `notebooks/japon_ewj_dxj_y_hdv_vym.ipynb`) sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave46.py`. `notebooks/README.md`
  actualizado (ola 46).
- Polish 43 (steers visual/interactivo + humanizer):
  tira de edición ampliada a 168 entradas
  (CLXXXXIX–CCII), nav principal sticky de una línea
  deslizable con progreso de lectura y sección activa
  (también marcada en la tira), índice actualizado,
  riesgos renumerados a CCIII con 4 límites nuevos.
  Hero con animación de entrada, count-up de cifras
  grandes y contadores derivados del DOM
  (secciones/gráficas/titulares reales), ticker pausable
  con los últimos titulares reales de la tira (pausa en
  hover/foco y botón de pausa de movimiento), tema
  claro/oscuro persistente con canvas adaptado, draw-in
  de gráficas al entrar, descarga PNG/CSV por gráfica
  desde su propio cfg, crosshair/tooltip/toggles/sliders
  existentes, smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin ticker/tira.
  Nuevo en polish 43: buscador de la tira de edición
  (filtra sin acentos, conteo en vivo, tecla «/» para
  enfocar, Esc limpia), filtro «solo nuevas» y
  distintivo «nuevo» movido a las 4 secciones de la
  ola. Sin gradientes ni dependencias nuevas. Secciones
  nuevas con takeaway en llano primero (dato concreto),
  números grandes y metodología plegada en `<details>`;
  copy nueva humanizada sin cambiar cifras. Lote
  histórico humanizado: 24 titulares y 12 intros del
  índice reescritos (skill humanizer leída), números y
  fuentes intactos. Gráficas de una sola unidad por eje
  (% en CLXXXXIX/CC, índice 1 log en CCI/CCII).
  Prefijos de id nuevos psr/soh/jap/hvv.
  `validate_wave45.js` tira pasa a >=164 (la ola 46
  amplía a 168).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-social-religioso-pce-estructuras-oficina-salud.md`,
  `2026-12-13-japon-ewj-dxj-hdv-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (73–74).
- Makefile: `make data` regenera también los 4
  scripts de la ola 46; `make test` incluye
  test/validate de la ola 46. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_social_religious_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_office_health.py
.venv/bin/python strategies/japan_ewj_dxj.py --refresh  # yfinance
.venv/bin/python strategies/high_dividend_hdv_vym.py
.venv/bin/python tests/test_wave46.py   # 16 OK, incl. notebooks
node tests/validate_wave46.js           # stub DOM olas 1-46 + polish43,
                                        # escenarios ola 46 JS == Python (26 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3318 ids, 182 canvas
make test                               # olas 1-46 completas, exit 0, 1939 OK
python3 -m http.server -d docs 8766     # HTTP 200 index/wave46/polish43/data/style
```

Sin navegador en la VM (igual que olas 1–45): pendiente ojo
humano en render real desktop + móvil, en especial tira de
168 entradas, buscador de la tira, ticker, tema oscuro y
nav sticky. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 46)

- Social/religioso: agregado anual sin reparto
  religioso/bienestar en FRED y sin trimestral (pivote
  declarado); el detalle NPISH es otra clasificación y
  no se suma con el rubro; cuotas nominales con precio
  dentro; bucket >25% sin años.
- Oficina/salud: detalle solo anual en FRED
  (trimestral muerto), mismo padre, cuotas nominales
  con precio de construcción dentro; el par describe
  inversión nominal, no metros ni camas.
- Japón: común desde 2006 con GFC, corr. 0,83 entre
  EWJ/DXJ y DD mensual ~−49%/−46%; la ventaja de DXJ
  es en buena parte la depreciación del yen en este
  tramo y se invertiría con un yen fuerte; yield TTM
  no SEC.
- HDV/VYM: común sin GFC desde 2011, corr. 0,919 y
  betas ~0,67/0,82; HDV ya titular en CLXX y VYM en
  CLXXXXVIII, SCHD contraste desde 2011; VYM propio
  con GFC cayó −51,8% mensual; mezcla sin costes ni
  impuestos.
- Polish 43: buscador/filtro de la tira verificados en
  stub DOM y helpers puros; render real, contraste
  oscuro en canvas y buscador en móvil pendientes de
  ojo humano. Copy humanizada en lo nuevo y lote
  histórico (24 titulares + 12 intros); el resto del
  archivo histórico no se reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 47 — 2026-12-13 (local, sin push)

Estado al empezar: secciones hasta CCII, riesgos
CCIII, tira 168, make test 1939 OK, polish 43.
Steers visual/interactivo + humanizer: copy nueva
humanizada y lote histórico (24 titulares + 12 intros del
índice reescritos, cifras/fechas/fuentes/disclaimers intactos).

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi): PCE
  profesional y otros DPRSRC1A027NBEA anual vivo
  1929→2025 (301,9 miles M) dentro de otros servicios
  DOTSRC1A027NBEA (1.734,0); detalle legal
  DGALRC1A027NBEA vivo 1959→2025 (159,2) y
  contabilidad y otros empresariales DPRORC1A027NBEA
  vivo 1959→2025 (77,7), títulos FRED/BEA
  verificados; resto residuo calculado (65,0),
  declarado. Pivote verificado 2026-12-13: el detalle
  trimestral DGAL/DPRO/DPRS devuelve HTML de error en
  FRED; anual declarado. PCE/PCES/USREC vivos.
  Estructuras comercial y salud W001RC1A027NBEA viva
  1929→2025 (297,0) y otras W004RC1A027NBEA viva
  (172,8), total B009RC1A027NBEA (957,4); el par
  trimestral de los padres sí vive desde 1958
  (contexto en CLXXVI), anual desde 1929 declarado.
  Duplicado verificado: otros servicios en CLXXXXI con
  profesional como cuota; comercial contexto en
  CLXIV/CLXXVI y otras padre en CLXXXIV/CLXXXVIII; el
  par directo comercial/otras es nuevo.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: EWG desde 1996-03-18 (42 distribuciones,
  comisión 0,49%), HEZU desde 2014-09-23 (27, 0,53%),
  EZU desde 2000-07-31 (48), SPYD desde 2015-10-22
  (43, 0,07%), VYM desde 2006-11-16 (80, 0,04%),
  netExpenseRatio Yahoo 2026-12-13 declaradas. Pivote
  verificado: HEWG (Alemania con euro cubierto) está
  muerto en Yahoo (sin historia) y el fondo se liquidó
  en agosto de 2024 (dejó de cotizar el 2024-08-12);
  DBGR y DXGE también están muertos en Yahoo. El
  cubierto pasa a HEZU (eurozona, no solo Alemania),
  declarado en script/sitio/README, con EZU contraste
  en el común para aislar la cobertura. Duplicado
  verificado: EWG/HEZU/SPYD nuevos en el repo; VYM ya
  titular en CLXXXXVIII contra VIG y en CCII contra
  HDV, el par SPYD/VYM es nuevo, SCHD contraste desde
  2011-10-20 sin truncar el común 2015 (ya en LXXXII y
  contraste en CVII/CLXXXXIV/CLXXXXVIII/CCII):
  declarado. Ambos comunes sin GFC.

### Secciones nuevas CCIII–CCVI, riesgos CCVII, polish 44

- **CCIII PCE profesional y otros por dentro**
  (`macro/pce_professional_detail.py`): 301,9 miles M
  anual 2025, legal 52,75% del rubro (percentil 31,3
  desde 1959, máximo 60,59% en 1989), contabilidad
  25,72% y resto residuo 21,53%; 17,41% de otros
  servicios y 1,45% del PCE. Ratio legal/contabilidad
  2,05×. I.a. legal +10,23%, contabilidad +4,74%.
  Correlación con SPY del año siguiente −0,077
  (66 años; bucket <40% sin años). Escenario por cuota
  legal; JS == Python.
- **CCIV Estructuras comercial/otras**
  (`macro/structures_commercial_other.py`): comercial
  63,22% de comercial+otras anual 2025, otras 36,78%
  (ratio 1,719×, percentil 61,9 desde 1929, máximo
  72,64% en 1988, mínimo 5,1% en 1943); par 49,07% de
  estructuras (comercial 31,02%, otras 18,05%).
  Nominal i.a. comercial +3,46%, otras +3,05%, total
  −1,15%. Correlación con SPY del año siguiente
  −0,053 (96 años). Escenario por cuota comercial;
  JS == Python.
- **CCV Alemania EWG/HEZU**
  (`strategies/germany_ewg_hezu.py`): común
  2014-09→2026-11, 146 meses, sin GFC. EWG 1,921× CAGR
  5,51% vol 19,23% DD mensual −41,7% contra HEZU
  3,235× 10,13% vol 15,74% DD −25,7%, SPY 13,24%, EZU
  6,96%. Corr. 0,883, betas SPY 1,021/0,837.
  Comisiones declaradas EWG 0,49% y HEZU 0,53%. EWG
  propio desde 1996 (6,07%, DD −64,2%); yield TTM EWG
  2,11% y HEZU 2,64%, crecimiento 2016–2025
  0,98%/4,95%.
- **CCVI SPYD/VYM** (`strategies/high_dividend_spyd_vym.py`):
  común 2015-10→2026-11, 133 meses, sin GFC. SPYD
  2,705× CAGR 9,39% vol 17,8% DD mensual −36,6%
  contra VYM 3,296× 11,36% vol 13,81% DD −24,0%, SPY
  13,86%, SCHD contraste 13,44% desde 2011. Betas a
  SPY 0,89/0,811, corr. 0,924. Comisiones declaradas
  0,07%/0,04%; yield de distribución 4,34% contra
  2,35% y crecimiento 2016–2025 2,89% contra 5,27%.
- Notebooks nuevos
  (`notebooks/profesional_pce_y_estructuras_comercial_otras.ipynb`,
  `notebooks/alemania_ewg_hezu_y_spyd_vym.ipynb`) sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave47.py`. `notebooks/README.md`
  actualizado (ola 47).
- Polish 44 (steers visual/interactivo + humanizer):
  tira de edición ampliada a 172 entradas
  (CCIII–CCVI), nav principal sticky de una línea
  deslizable con progreso de lectura y sección activa
  (también marcada en la tira), índice actualizado,
  riesgos renumerados a CCVII con 4 límites nuevos.
  Hero con animación de entrada, count-up de cifras
  grandes y contadores derivados del DOM
  (secciones/gráficas/titulares reales), ticker pausable
  con los últimos titulares reales de la tira (pausa en
  hover/foco y botón de pausa de movimiento), tema
  claro/oscuro persistente con canvas adaptado, draw-in
  de gráficas al entrar, descarga PNG/CSV por gráfica
  desde su propio cfg, crosshair/tooltip/toggles/sliders
  existentes, smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin ticker/tira.
  Nuevo en polish 44: barra de la tira rehecha
  (buscador sin acentos con conteo en vivo y tecla
  «/», filtro «solo nuevas» ya con las 4 de la ola 47,
  botón y tecla «n» para saltar de una nueva a la
  siguiente) y distintivo «nuevo» movido a las 4
  secciones de la ola. Sin gradientes ni dependencias
  nuevas. Secciones nuevas con takeaway en llano
  primero (dato concreto), números grandes y
  metodología plegada en `<details>`; copy nueva
  humanizada sin cambiar cifras. Lote histórico
  humanizado: 24 titulares y 12 intros del índice
  reescritos (skill humanizer leída), números y
  fuentes intactos; incluye la corrección del titular
  CLXII, que repetía el de aristócratas SDY/DVY sobre
  la sección IVV/VOO (también aria-label y etiquetas
  de series de esa sección). Gráficas de una sola
  unidad por eje (% en CCIII/CCIV, índice 1 log en
  CCV/CCVI). Prefijos de id nuevos ppd/sco/ger/spv.
  `validate_wave46.js` tira pasa a >=168 (la ola 47
  amplía a 172).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-profesional-pce-estructuras-comercial-otras.md`,
  `2026-12-13-alemania-ewg-hezu-spyd-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (75–76).
- Makefile: `make data` regenera también los 4
  scripts de la ola 47; `make test` incluye
  test/validate de la ola 47. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_professional_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_commercial_other.py
.venv/bin/python strategies/germany_ewg_hezu.py --refresh  # yfinance
.venv/bin/python strategies/high_dividend_spyd_vym.py
.venv/bin/python tests/test_wave47.py   # 16 OK, incl. notebooks
node tests/validate_wave47.js           # stub DOM olas 1-47 + polish44,
                                        # escenarios ola 47 JS == Python (27 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3396 ids, 186 canvas
make test                               # olas 1-47 completas, exit 0, 1982 OK
python3 -m http.server -d docs 8767     # HTTP 200 index/wave47/polish44/data/style
```

Sin navegador en la VM (igual que olas 1–46): pendiente ojo
humano en render real desktop + móvil, en especial tira de
172 entradas, barra rehecha con salto entre nuevas, ticker,
tema oscuro y nav sticky. Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 47)

- Profesional: detalle solo anual desde 1959 en FRED
  (trimestral muerto), resto residuo calculado que
  absorbe cualquier error de medición, cuotas
  nominales con precio dentro; bucket <40% sin años.
- Comercial/otras: anual desde 1929 aunque el par
  trimestral vive desde 1958; comercial es 63% del par
  pero 31% del total, cuotas nominales con precio de
  construcción dentro; el par describe inversión
  nominal, no metros.
- Alemania: HEWG liquidado en 2024 y muerto en Yahoo
  (DBGR/DXGE también), HEZU es eurozona cubierta y no
  solo Alemania; el par mezcla país, región y divisa,
  común sin GFC y corr. 0,883; la ventaja de cubrir el
  euro se invierte con un euro fuerte; yield TTM no SEC.
- SPYD/VYM: común sin GFC desde 2015, corr. 0,924 y
  betas ~0,89/0,81; SPYD nuevo y VYM ya titular en
  CLXXXXVIII/CCII, SCHD contraste desde 2011; VYM
  propio con GFC cayó −51,8% mensual; mezcla sin
  costes ni impuestos.
- Polish 44: barra rehecha y salto entre nuevas
  verificados en stub DOM y helpers puros; render real,
  contraste oscuro en canvas y barra en móvil
  pendientes de ojo humano. Copy humanizada en lo nuevo
  y lote histórico (24 titulares + 12 intros); el resto
  del archivo histórico no se reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 48 — 2026-12-13 (local, sin push)

Estado al empezar: secciones hasta CCVI, riesgos
CCVII, tira 172, make test 1982 OK, polish 44.
Steers visual/interactivo + humanizer + rutas
limpias: copy nueva humanizada, lote histórico
(24 titulares XCIV–CXXII reescritos, cifras/fechas/
fuentes/disclaimers intactos) y landings `/macro/`
y `/estrategias/` que enlazan a las anclas de
siempre sin romper URLs.

### Verificación serie a serie / duplicados / pivotes

- FRED serie a serie (fredgraph.csv, nunca multi):
  comunicación PCE DCOMRC1A027NBEA anual vivo
  1929→2025 (319,939 miles M) dentro de otros
  servicios DOTSRC1A027NBEA (1.734,046); detalle
  telecomunicación DTCSRC1A027NBEA (187,533),
  postal/entrega DPSSRC1A027NBEA (15,798) e internet
  DINTRC1A027NBEA (116,608, desde 1987 con 0,000),
  identidad telecom+postal+internet = comunicación
  verificada 2025, títulos FRED/BEA verificados.
  Pivote verificado 2026-12-13: el detalle trimestral
  DTCS/DPSS/DINT/DCOM devuelve HTML de error en
  FRED; anual declarado. PCE/PCES/USREC vivos.
  Estructuras manufactura C307RC1A027NBEA anual viva
  1929→2025 (213,786) y comercial W001RC1A027NBEA
  (296,993), total B009RC1A027NBEA (957,385).
  Duplicado verificado: comunicación ya cuota en
  CLXXXXI; manufactura/comercial trimestral ya en
  CLXIV desde 1958 (C307 trimestral vivo en FRED),
  aquí anual desde 1929 declarado.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: EWU desde 1996-03-18 (56 distribuciones,
  comisión 0,50%), FLGB desde 2017-11-06 (18, 0,09%),
  EWUS desde 2012-01-26 (28), DIV desde 2013-03-12
  (163 mensuales, 0,45%), VYM desde 2006-11-16 (80,
  0,04%), netExpenseRatio Yahoo 2026-12-13
  declaradas. Pivote verificado: HEWU (Reino Unido
  con libra cubierta) está muerto en Yahoo (sin
  historia) y el fondo se liquidó en 2023 (último día
  de cotización 2023-10-30, liquidación hacia
  2023-11-02); DBGB también está muerto en Yahoo y
  se liquidó en 2019 (último día 2019-04-30). Sin
  fondo cubierto vivo, el par pasa a EWU/FLGB, mismo
  país sin cubrir MSCI contra FTSE, declarado en
  script/sitio/README, con EWUS contraste en el
  común. Duplicado verificado: EWU/FLGB/DIV nuevos en
  el repo; VYM ya titular en CLXXXXVIII/CCII/CCVI,
  el par DIV/VYM es nuevo, SCHD contraste desde
  2011-10-20 sin truncar el común 2013 (ya en LXXXII
  y contraste en CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI):
  declarado. Ambos comunes sin GFC.

### Secciones nuevas CCVII–CCX, riesgos CCXI, polish 45

- **CCVII Comunicación PCE por dentro**
  (`macro/pce_communication_detail.py`): 319,9 miles M
  anual 2025, telecom 58,62%, internet 36,45%
  (percentil 100 desde 1929, en máximo) y postal
  4,94%; 18,45% de otros servicios y 1,53% del PCE.
  Ratio telecom/internet 1,608×. I.a. internet
  +5,46%, telecom +2,24%, postal −8,48%. Correlación
  con SPY del año siguiente 0,069 (96 años; régimen
  internet >35% con 1 año). Escenario por cuota de
  internet; JS == Python.
- **CCVIII Estructuras manufactura/comercial**
  (`macro/structures_manufacturing_commercial.py`):
  comercial 58,15% de manufactura+comercial anual
  2025, manufactura 41,85% (ratio 1,389×, percentil
  26,8 desde 1929, máximo 84,37% en 2004, mínimo
  22,0% en 1943); par 53,35% de estructuras.
  Nominal i.a. manufactura −12,14%, comercial
  +3,46%, total −1,15%. Correlación con SPY del año
  siguiente −0,279 (96 años). Escenario por cuota
  comercial; JS == Python.
- **CCIX Reino Unido EWU/FLGB**
  (`strategies/uk_ewu_flgb.py`): común
  2017-11→2026-11, 108 meses, sin GFC. EWU 1,880×
  CAGR 7,27% vol 16,26% DD mensual −30,0% contra
  FLGB 1,965× 7,79% vol 16,74% DD −30,1%, SPY
  13,70%, EWUS 3,03%. Corr. 0,993, betas SPY
  0,741/0,787. Comisiones declaradas EWU 0,50% y
  FLGB 0,09%. EWU propio desde 1996 (5,98%, DD
  −59,9% con GFC); yield TTM EWU 3,23% y FLGB
  2,96%, crecimiento 2019–2025 2,56%/1,32%.
- **CCX DIV/VYM** (`strategies/high_dividend_div_vym.py`):
  común 2013-03→2026-11, 164 meses, sin GFC. DIV
  1,788× CAGR 4,34% vol 16,63% DD mensual −44,9%
  contra VYM 4,405× 11,46% vol 13,25% DD −24,0%,
  SPY 13,84%, SCHD contraste 13,44% desde 2011.
  Betas a SPY 0,828/0,825, corr. 0,838. Comisiones
  declaradas 0,45%/0,04%; yield de distribución
  7,01% contra 2,35% y crecimiento 2016–2025
  −0,25% contra 5,27%.
- Notebooks nuevos
  (`notebooks/comunicacion_pce_y_estructuras_manufactura_comercial.ipynb`,
  `notebooks/reino_unido_ewu_flgb_y_div_vym.ipynb`) sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave48.py`. `notebooks/README.md`
  actualizado (ola 48).
- Polish 45 (steers visual/interactivo + humanizer +
  rutas limpias): tira de edición ampliada a 176
  entradas (CCVII–CCX), nav principal sticky de una
  línea deslizable con progreso de lectura y sección
  activa (también marcada en la tira), índice
  actualizado, riesgos renumerados a CCXI con 4
  límites nuevos. Hero con animación de entrada,
  count-up de cifras grandes y contadores derivados
  del DOM (secciones/gráficas/titulares reales),
  ticker pausable con los últimos titulares reales
  de la tira (pausa en hover/foco y botón de pausa
  de movimiento), tema claro/oscuro persistente con
  canvas adaptado, draw-in de gráficas al entrar,
  descarga PNG/CSV por gráfica desde su propio cfg,
  crosshair/tooltip/toggles/sliders existentes,
  smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin ticker/tira.
  Nuevo en polish 45: barra de la tira con buscador
  sin acentos con conteo en vivo y tecla «/», filtro
  «solo nuevas» ya con las 4 de la ola 48, botón
  para limpiar la búsqueda y botones/teclas «p»/«n»
  para saltar a la nueva anterior/siguiente, y
  distintivo «nuevo» movido a las 4 secciones de la
  ola. Rutas limpias: `docs/macro/index.html` y
  `docs/estrategias/index.html` como landings
  estáticas enlazadas desde nav y footer que apuntan
  a las anclas existentes (`../#seccion`); ninguna
  sección se mueve ni se renombra, las URLs con ancla
  de siempre siguen vivas (declarado en
  DATA_DICTIONARY/README). Sin gradientes ni
  dependencias nuevas. Secciones nuevas con takeaway
  en llano primero (dato concreto), números grandes
  y metodología plegada en `<details>`; copy nueva
  humanizada sin cambiar cifras. Lote histórico
  humanizado: 24 titulares (XCIV–CXXII) reescritos
  (skill humanizer leída), números y fuentes
  intactos. Gráficas de una sola unidad por eje
  (% en CCVII/CCVIII, índice 1 log en CCIX/CCX).
  Prefijos de id nuevos pcd/smc/ukf/dvv.
  `validate_wave47.js` tira pasa a >=172 (la ola 48
  amplía a 176).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-comunicacion-pce-estructuras-manufactura-comercial.md`,
  `2026-12-13-reino-unido-ewu-flgb-div-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (77–78).
- Makefile: `make data` regenera también los 4
  scripts de la ola 48; `make test` incluye
  test/validate de la ola 48. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_communication_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_manufacturing_commercial.py
.venv/bin/python strategies/uk_ewu_flgb.py --refresh  # yfinance
.venv/bin/python strategies/high_dividend_div_vym.py
.venv/bin/python tests/test_wave48.py   # 18 OK, incl. notebooks y landings
node tests/validate_wave48.js           # stub DOM olas 1-48 + polish45,
                                        # escenarios ola 48 JS == Python (27 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3474 ids, 190 canvas
make test                               # olas 1-48 completas, exit 0, 2029 OK
python3 -m http.server -d docs 8768     # HTTP 200 /, /macro/, /estrategias/,
                                        # wave48/polish45/data/style
```

Sin navegador en la VM (igual que olas 1–47): pendiente ojo
humano en render real desktop + móvil, en especial tira de
176 entradas, barra con limpiar y saltos p/n, landings
/macro/ y /estrategias/, ticker, tema oscuro y nav sticky.
Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 48)

- Comunicación: detalle solo anual en FRED
  (trimestral muerto), internet contabilizado desde
  1987 con cero antes, cuotas nominales con precio
  dentro; régimen internet >35% con 1 año, bucket sin
  SPY cerrado.
- Manufactura/comercial: anual desde 1929 aunque el
  par trimestral ya está en CLXIV desde 1958;
  comercial es 58% del par pero 31% del total, cuotas
  nominales con precio de construcción dentro; la
  caída manufacturera 2025 es nominal tras boom, no
  metros ni capacidad.
- Reino Unido: HEWU liquidado en 2023 y muerto en
  Yahoo (DBGB también, liquidado en 2019), sin fondo
  cubierto vivo; EWU/FLGB mismo país sin cubrir,
  corr. 0,993, común sin GFC desde 2017; la ventaja
  FLGB mezcla índice FTSE/MSCI y comisión 0,09%/0,50%;
  yield TTM no SEC.
- DIV/VYM: común sin GFC desde 2013, corr. 0,838 y
  betas ~0,83; DIV nuevo y VYM ya titular en
  CLXXXXVIII/CCII/CCVI, SCHD contraste desde 2011;
  VYM propio con GFC cayó −51,8% mensual; yield TTM
  7,01% con distribución cayendo 2016–2025; mezcla
  sin costes ni impuestos.
- Polish 45: barra con limpiar, saltos p/n y landings
  /macro/ y /estrategias/ verificados en stub DOM,
  helpers puros y HTTP local; render real, contraste
  oscuro en canvas y barra en móvil pendientes de ojo
  humano. Copy humanizada en lo nuevo y lote
  histórico (24 titulares); el resto del archivo
  histórico no se reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 49 — 2026-12-13 (local, sin push)

Autorización: Eduardo, seguir hasta consumir el 90% de
la reserva de tokens; nada que cueste dinero, sin
publicación social. Sin push: todo queda en local, en
cola. Estado al empezar: secciones hasta CCX, riesgos
CCXI, tira de 176 entradas, polish 45, rutas limpias
/macro/ y /estrategias/, make test 2029 OK.

### Verificación previa (pivotes y duplicados)

- FRED serie a serie (fredgraph.csv, nunca multi):
  educación PCE DTEDRC1A027NBEA anual viva
  1929→2025 (363,845 miles M) dentro de otros
  servicios DOTSRC1A027NBEA (1.734,046); detalle
  superior DHEDRC1A027NBEA (209,494),
  guardería/primaria/secundaria DNEHRC1A027NBEA
  (66,455) y comercial/vocacional DVEDRC1A027NBEA
  (87,895), identidad verificada 2025 (residuo
  0,001), títulos FRED/BEA verificados. Pivote
  verificado 2026-12-13: el detalle trimestral
  DTED/DHED devuelve HTML de error en FRED; anual
  declarado. PCE/PCES/USREC vivos. Estructuras
  minería E318RC1A027NBEA anual viva 1929→2025
  (94,774) y manufactura C307RC1A027NBEA (213,786),
  total B009RC1A027NBEA (957,385). Duplicado
  verificado: educación ya cuota en CLXXXXI; minería
  contra energía trimestral ya en CLXXVI y
  manufactura contra comercial en CLXIV/CCVIII, el
  par directo minería/manufactura anual es nuevo,
  declarado.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: EWA desde 1996-03-18 (57 distribuciones,
  comisión 0,50%), FLAU desde 2017-11-06 (19,
  0,09%), FLAX desde 2018-02-08 (17, 0,19%), PEY
  desde 2004-12-09 (256 mensuales, 0,68%), VYM
  desde 2006-11-16 (80, 0,04%), netExpenseRatio
  Yahoo 2026-12-13 declaradas. Pivote verificado:
  FLAX no es Australia, es Franklin FTSE Asia ex
  Japan; el Franklin de Australia es FLAU, así que
  el par pasa a EWA/FLAU, mismo país sin cubrir MSCI
  contra FTSE, declarado en script/sitio/README, con
  FLAX contraste regional desde 2018 sin truncar el
  común. Duplicado verificado: EWA/FLAU/FLAX/PEY
  nuevos en el repo; VYM ya titular en
  CLXXXXVIII/CCII/CCVI/CCX, el par PEY/VYM es nuevo,
  SCHD contraste desde 2011-10-20 sin truncar el
  común 2006 (ya en LXXXII y contraste en
  CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI/CCX):
  declarado. Común Australia sin GFC; común PEY/VYM
  con GFC.

### Secciones nuevas CCXI–CCXIV, riesgos CCXV, polish 46

- **CCXI Educación PCE por dentro**
  (`macro/pce_education_detail.py`): 363,8 miles M
  anual 2025, superior 57,58% (percentil 55,7 desde
  1929), vocacional 24,16% y guardería/primaria/
  secundaria 18,26%; 20,98% de otros servicios y
  1,74% del PCE. Ratio superior/guardería-primaria-
  secundaria 3,152×. I.a. guardería/primaria/
  secundaria +6,53%, vocacional +6,14%, superior
  +1,01%. Correlación con SPY del año siguiente
  −0,109 (96 años). Escenario por cuota superior;
  JS == Python.
- **CCXII Estructuras minería/manufactura**
  (`macro/structures_mining_manufacturing.py`):
  minería 30,71% de minería+manufactura anual 2025,
  manufactura 69,29% (ratio 2,256×, percentil 12,4
  desde 1929, máximo 76,58% en 2012, mínimo 27,2%
  en 1966); par 32,23% de estructuras. Nominal i.a.
  manufactura −12,14%, minería −2,27%, total
  −1,15%. Correlación con SPY del año siguiente
  −0,046 (96 años). Escenario por cuota minera;
  JS == Python.
- **CCXIII Australia EWA/FLAU**
  (`strategies/australia_ewa_flau.py`): común
  2017-11→2026-11, 108 meses, sin GFC. EWA 1,766×
  CAGR 6,53% vol 19,82% DD mensual −31,4% contra
  FLAU 1,846× 7,05% vol 20,11% DD −31,7%, SPY
  13,70%, FLAX 5,67% desde 2018. Corr. 0,994,
  betas SPY 0,973/1,013. Comisiones declaradas EWA
  0,50% y FLAU 0,09%. EWA propio desde 1996
  (7,50%, DD −63,8% con GFC); yield TTM EWA 3,10%
  y FLAU 3,27%, crecimiento 2019–2025
  −1,11%/−1,78%.
- **CCXIV PEY/VYM** (`strategies/high_dividend_pey_vym.py`):
  común 2006-11→2026-11, 240 meses, con GFC. PEY
  3,513× CAGR 6,48% vol 18,39% DD mensual −67,5%
  contra VYM 5,799× 9,19% vol 14,52% DD −51,8%,
  SPY 10,61%, SCHD contraste 13,44% desde 2011.
  Betas a SPY 0,873/0,867, corr. 0,879. Comisiones
  declaradas 0,68%/0,04%; yield de distribución
  4,64% contra 2,35% y crecimiento 2016–2025
  7,19% contra 5,27%.
- Notebooks nuevos
  (`notebooks/educacion_pce_y_estructuras_mineria_manufactura.ipynb`,
  `notebooks/australia_ewa_flau_y_pey_vym.ipynb`) sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave49.py`. `notebooks/README.md`
  actualizado (ola 49).
- Polish 46 (steers visual/interactivo + humanizer +
  rutas limpias): tira de edición ampliada a 180
  entradas (CCXI–CCXIV), nav principal sticky de una
  línea deslizable con progreso de lectura y sección
  activa (también marcada en la tira), índice
  actualizado, riesgos renumerados a CCXV con 4
  límites nuevos. Hero con animación de entrada,
  count-up de cifras grandes y contadores derivados
  del DOM (secciones/gráficas/titulares reales),
  ticker pausable con los últimos titulares reales
  de la tira (pausa en hover/foco y botón de pausa
  de movimiento), tema claro/oscuro persistente con
  canvas adaptado, draw-in de gráficas al entrar,
  descarga PNG/CSV por gráfica desde su propio cfg,
  crosshair/tooltip/toggles/sliders existentes,
  smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin ticker/tira.
  Barra de la tira con buscador sin acentos con
  conteo en vivo y tecla «/», filtro «solo nuevas»
  ya con las 4 de la ola 49, botón para limpiar la
  búsqueda y botones/teclas «p»/«n» para saltar a la
  nueva anterior/siguiente, y distintivo «nuevo»
  movido a las 4 secciones de la ola. Rutas limpias:
  `docs/macro/index.html` y
  `docs/estrategias/index.html` actualizadas a la
  ola 49, enlazadas desde nav y footer, que apuntan
  a las anclas existentes (`../#seccion`); ninguna
  sección se mueve ni se renombra, las URLs con ancla
  de siempre siguen vivas (declarado en
  DATA_DICTIONARY/README). Sin gradientes ni
  dependencias nuevas. Secciones nuevas con takeaway
  en llano primero (dato concreto), números grandes
  y metodología plegada en `<details>`; copy nueva
  humanizada sin cambiar cifras. Lote histórico
  humanizado: 24 titulares (CXXIV–CL) reescritos
  (skill humanizer leída), números y fuentes
  intactos. Gráficas de una sola unidad por eje
  (% en CCXI/CCXII, índice 1 log en CCXIII/CCXIV).
  Prefijos de id nuevos ped/smm/aus/pyv.
  `validate_wave48.js` tira pasa a >=176 (la ola 49
  amplía a 180).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-educacion-pce-estructuras-mineria-manufactura.md`,
  `2026-12-13-australia-ewa-flau-pey-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (79–80).
- Makefile: `make data` regenera también los 4
  scripts de la ola 49; `make test` incluye
  test/validate de la ola 49. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_education_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_mining_manufacturing.py
.venv/bin/python strategies/australia_ewa_flau.py --refresh  # yfinance
.venv/bin/python strategies/high_dividend_pey_vym.py
.venv/bin/python tests/test_wave49.py   # 18 OK, incl. notebooks y landings
node tests/validate_wave49.js           # stub DOM olas 1-49 + polish46,
                                        # escenarios ola 49 JS == Python (29 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3552 ids, 194 canvas
make test                               # olas 1-49 completas, exit 0, 2076 OK
python3 -m http.server -d docs 8769     # HTTP 200 /, /macro/, /estrategias/,
                                        # wave49/polish46/data/style
```

Sin navegador en la VM (igual que olas 1–48): pendiente ojo
humano en render real desktop + móvil, en especial tira de
180 entradas, barra con limpiar y saltos p/n, landings
/macro/ y /estrategias/, ticker, tema oscuro y nav sticky.
Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 49)

- Educación: detalle solo anual en FRED (trimestral
  muerto), cuotas nominales con precio de matrícula
  dentro; regímenes de cuota superior baja sin años
  SPY cerrados.
- Minería/manufactura: anual desde 1929; minería
  contra energía ya en CLXXVI y manufactura contra
  comercial en CLXIV/CCVIII; minería es 31% del par
  pero 10% del total, cuotas nominales con precio de
  construcción dentro; el máximo de 2012 es el boom
  de shale en dólares, no pozos ni producción.
- Australia: FLAX es Asia ex Japan, no Australia
  (pivote declarado), el par es EWA/FLAU mismo país
  sin cubrir, corr. 0,994, común sin GFC desde 2017;
  la ventaja FLAU mezcla índice FTSE/MSCI y comisión
  0,09%/0,50%; yield TTM no SEC.
- PEY/VYM: común con GFC desde 2006, corr. 0,879 y
  betas ~0,87; PEY nuevo y VYM ya titular en
  CLXXXXVIII/CCII/CCVI/CCX, SCHD contraste desde
  2011; PEY cayó −67,5% mensual en la GFC; yield TTM
  4,64% con distribución creciendo 2016–2025; mezcla
  sin costes ni impuestos.
- Polish 46: barra con limpiar, saltos p/n y landings
  /macro/ y /estrategias/ actualizadas, verificados
  en stub DOM, helpers puros y HTTP local; render
  real, contraste oscuro en canvas y barra en móvil
  pendientes de ojo humano. Copy humanizada en lo
  nuevo y lote histórico (24 titulares); el resto del
  archivo histórico no se reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 50 — 2026-12-13 (local, sin push)

Autorización: Eduardo, seguir hasta consumir el 90% de
la reserva de tokens; nada que cueste dinero, sin
publicación social. Sin push: todo queda en local, en
cola. Estado al empezar: secciones hasta CCXIV, riesgos
CCXV, tira de 180 entradas, polish 46, rutas limpias
/macro/ y /estrategias/, make test 2076 OK.

### Verificación previa (pivotes y duplicados)

- FRED serie a serie (fredgraph.csv, nunca multi):
  seguro neto de salud PCE DHINRC1A027NBEA anual vivo
  1929→2025 (283,828 miles M); detalle desde 1959
  médica DMINRC1A027NBEA (242,375), compensación
  laboral DPWCRC1A027NBEA (36,593) y pérdida de
  ingresos DIINRC1A027NBEA (4,860), identidad
  verificada 2025 (residuo 0,000), títulos FRED/BEA
  verificados. Pivote verificado 2026-12-13: el
  detalle trimestral DHIN devuelve HTML de error en
  FRED; anual declarado, y el detalle solo desde
  1959 aunque el total es desde 1929. Salud
  DHLCRC1A027NBEA (3.569,081), seguros
  DINSRC1A027NBEA, PCE/PCES/USREC vivos. Estructuras
  energía W003RC1Q027SBEA trimestral viva
  1958→2026-Q3 (195,149) y manufactura
  C307RC1Q027SBEA (167,314), total B009RC1Q027SBEA
  (975,293) con comercial/minería/otras sumando el
  total. Duplicado verificado: salud por dentro ya
  en CLXXI y seguros en CLXXXVII; energía contra
  minería ya en CLXXVI, manufactura/comercial en
  CLXIV/CCVIII y minería/manufactura anual en
  CCXII, el par directo energía/manufactura
  trimestral es nuevo, declarado.
- yfinance ajustado al 2026-12-11, mensual sin mes
  parcial: EWC desde 1996-03-18 (56 distribuciones,
  comisión 0,50%), FLCA desde 2017-11-06 (19,
  0,09%), BBCA desde 2018-08-09 (33, 0,19%), FVD
  desde 2003-08-27 (97, 0,62%), VYM desde
  2006-11-16 (80, 0,04%), netExpenseRatio Yahoo
  2026-12-13 declaradas. Pivote verificado: FLCN no
  es el ETF de Canadá de Franklin (muerto en Yahoo,
  sin historia); el Franklin FTSE Canada es FLCA,
  así que el par pasa a EWC/FLCA, mismo país sin
  cubrir MSCI contra FTSE, declarado en
  script/sitio/README, con BBCA contraste desde 2018
  sin truncar el común; HEWC cubierto también muerto
  en Yahoo. Duplicado verificado: EWC/FLCA/BBCA/FVD
  nuevos en el repo; VYM ya titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV, el par FVD/VYM es
  nuevo, SCHD contraste desde 2011-10-20 sin truncar
  el común 2006 (ya en LXXXII y contraste en
  CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI/CCX/CCXIV):
  declarado. Común Canadá sin GFC; común FVD/VYM
  con GFC.

### Secciones nuevas CCXV–CCXVIII, riesgos CCXIX, polish 47

- **CCXV Seguro neto de salud PCE por dentro**
  (`macro/pce_health_insurance_detail.py`): 283,8
  miles M anual 2025, médica 85,4% (percentil 98,5
  desde 1959), compensación laboral 12,89% y
  pérdida de ingresos 1,71%; 7,95% de la salud PCE
  y 1,36% del PCE. Ratio médica/compensación
  6,624×. I.a. médica +6,01%, pérdida de ingresos
  +4,99%, compensación laboral −1,23%. Prima menos
  prestaciones, no gasto médico bruto. Correlación
  con SPY del año siguiente +0,013 (32 años SPY).
  Escenario por cuota médica; JS == Python.
- **CCXVI Estructuras energía/manufactura**
  (`macro/structures_power_manufacturing.py`):
  energía 53,84% de energía+manufactura trimestral
  2026-Q3, manufactura 46,16% (ratio 1,166×,
  percentil 29,8 desde 1958, máximo 73,99% en
  2010-Q4, mínimo 41,14% en 2024-Q3); par 37,16%
  de estructuras. Nominal i.a. energía +8,94%,
  manufactura −19,88%, total +2,48%. Correlación
  con SPY a 4 trimestres −0,265. Escenario por
  cuota de energía; JS == Python.
- **CCXVII Canadá EWC/FLCA**
  (`strategies/canada_ewc_flca.py`): común
  2017-11→2026-11, 108 meses, sin GFC. EWC 2,405×
  CAGR 10,24% vol 18,12% DD mensual −26,9% contra
  FLCA 2,549× 10,96% vol 17,66% DD −25,7%, SPY
  13,70%, BBCA 11,47% desde 2018. Corr. 0,993,
  betas SPY 0,962/0,935. Comisiones declaradas EWC
  0,50% y FLCA 0,09%. EWC propio desde 1996
  (8,75%, DD −56,6% con GFC); yield TTM EWC 1,32%
  y FLCA 1,81%, crecimiento 2019–2025
  3,19%/6,76%.
- **CCXVIII FVD/VYM** (`strategies/dividend_fvd_vym.py`):
  común 2006-11→2026-11, 240 meses, con GFC. FVD
  5,133× CAGR 8,52% vol 13,44% DD mensual −45,4%
  contra VYM 5,799× 9,19% vol 14,52% DD −51,8%,
  SPY 10,61%, SCHD contraste 13,44% desde 2011.
  Betas a SPY 0,760/0,867, corr. 0,952. Comisiones
  declaradas 0,62%/0,04%; yield de distribución
  2,27% contra 2,35% y crecimiento 2016–2025
  10,44% contra 5,27%.
- Notebooks nuevos
  (`notebooks/seguro_salud_pce_y_estructuras_energia_manufactura.ipynb`,
  `notebooks/canada_ewc_flca_y_fvd_vym.ipynb`) sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave50.py`. `notebooks/README.md`
  actualizado (ola 50).
- Polish 47 (steers visual/interactivo + humanizer +
  rutas limpias): tira de edición ampliada a 184
  entradas (CCXV–CCXVIII), nav principal sticky de
  una línea deslizable con progreso de lectura y
  sección activa (también marcada en la tira),
  índice actualizado, riesgos renumerados a CCXIX
  con 4 límites nuevos. Hero con animación de
  entrada, count-up de cifras grandes y contadores
  derivados del DOM (secciones/gráficas/titulares
  reales), ticker pausable con los últimos
  titulares reales de la tira (pausa en hover/foco
  y botón de pausa de movimiento), tema
  claro/oscuro persistente con canvas adaptado,
  draw-in de gráficas al entrar, descarga PNG/CSV
  por gráfica desde su propio cfg,
  crosshair/tooltip/toggles/sliders existentes,
  smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin
  ticker/tira. Barra de la tira con buscador sin
  acentos con conteo en vivo y tecla «/», filtro
  «solo nuevas» ya con las 4 de la ola 50, botón
  para limpiar la búsqueda y botones/teclas «p»/«n»
  para saltar a la nueva anterior/siguiente, y
  distintivo «nuevo» movido a las 4 secciones de la
  ola. Rutas limpias: `docs/macro/index.html` y
  `docs/estrategias/index.html` actualizadas a la
  ola 50, enlazadas desde nav y footer, que apuntan
  a las anclas existentes (`../#seccion`); ninguna
  sección se mueve ni se renombra, las URLs con
  ancla de siempre siguen vivas (declarado en
  DATA_DICTIONARY/README). Sin gradientes ni
  dependencias nuevas. Secciones nuevas con
  takeaway en llano primero (dato concreto), números
  grandes y metodología plegada en `<details>`; copy
  nueva humanizada sin cambiar cifras. Lote
  histórico humanizado: 24 titulares (CLI–CLXXIV)
  reescritos (skill humanizer leída), números y
  fuentes intactos. Gráficas de una sola unidad por
  eje (% en CCXV/CCXVI, índice 1 log en
  CCXVII/CCXVIII). Prefijos de id nuevos
  hsi/spm/can/fvv (phi ya era Phillips: colisión
  detectada por el validador y corregida).
  `validate_wave49.js` tira pasa a >=180 (la ola 50
  amplía a 184).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-seguro-salud-pce-estructuras-energia-manufactura.md`,
  `2026-12-13-canada-ewc-flca-fvd-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (81–82).
- Makefile: `make data` regenera también los 4
  scripts de la ola 50; `make test` incluye
  test/validate de la ola 50. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_health_insurance_detail.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_power_manufacturing.py
.venv/bin/python strategies/canada_ewc_flca.py --refresh  # yfinance
.venv/bin/python strategies/dividend_fvd_vym.py
.venv/bin/python tests/test_wave50.py   # 18 OK, incl. notebooks y landings
node tests/validate_wave50.js           # stub DOM olas 1-50 + polish47,
                                        # escenarios ola 50 JS == Python (30 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3631 ids, 198 canvas
make test                               # olas 1-50 completas, exit 0, 2124 OK
python3 -m http.server -d docs 8770     # HTTP 200 /, /macro/, /estrategias/,
                                        # wave50/polish47/data/style
```

Sin navegador en la VM (igual que olas 1–49): pendiente ojo
humano en render real desktop + móvil, en especial tira de
184 entradas, barra con limpiar y saltos p/n, landings
/macro/ y /estrategias/, ticker, tema oscuro y nav sticky.
Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 50)

- Seguro neto de salud: detalle solo anual en FRED
  (trimestral muerto) y solo desde 1959; prima menos
  prestaciones, no gasto médico bruto; régimen de
  cuota médica baja sin años SPY cerrados.
- Energía/manufactura: trimestral desde 1958;
  energía incluye comunicaciones y contra minería ya
  en CLXXVI, manufactura/comercial en CLXIV/CCVIII;
  cuotas nominales con precio de construcción
  dentro; la caída manufacturera de 2026 es nominal
  tras un boom, no capacidad.
- Canadá: FLCN no es el ETF de Canadá (pivote
  declarado), el par es EWC/FLCA mismo país sin
  cubrir, corr. 0,993, común sin GFC desde 2017; la
  ventaja FLCA mezcla índice FTSE/MSCI y comisión
  0,09%/0,50%; BBCA contraste desde 2018, HEWC
  cubierto muerto en Yahoo; yield TTM no SEC.
- FVD/VYM: común con GFC desde 2006, corr. 0,952 y
  betas 0,76/0,87; FVD nuevo y VYM ya titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV, SCHD contraste
  desde 2011; FVD cayó menos (−45,4% mensual) pero
  rindió menos y cobra 0,62% contra 0,04%; yield
  TTM 2,27% con distribución creciendo 2016–2025;
  mezcla sin costes ni impuestos.
- Polish 47: barra con limpiar, saltos p/n y
  landings /macro/ y /estrategias/ actualizadas,
  verificados en stub DOM, helpers puros y HTTP
  local; render real, contraste oscuro en canvas y
  barra en móvil pendientes de ojo humano. Copy
  humanizada en lo nuevo y lote histórico (24
  titulares); el resto del archivo histórico no se
  reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 51 (2026-12-13): hospitales PCE, alojamiento/manufactura, Taiwán, RDVY/VYM

Verificación previa (2026-12-13): hospitales PCE
detalle nominal ya en CLXXI (DHSP/DPHY/DHPN/DDEN
anual, trimestral muerto en FRED) y seguro neto en
CCXV; vivos serie a serie DHSPRC1A027NBEA nominal
(1.612,004 miles M en 2025), DHSPRA3A086NBEA
cantidad (125,800) y DHSPRG3A086NBEA precios
(125,297), DHPN nominal/cantidad/precio y DPHY
nominal/cantidad/precio: la descomposición precio/
volumen es nueva, declarada. Estructuras comercial
contra manufactura ya en CLXIV (trimestral) y CCVIII
(anual): pivote verificado a alojamiento contra
manufactura anual (W045/C307, alojamiento en
CLXXXIV/CLXXXXVI, manufactura en CCXII/CCXVI).
EWT/FLTW/RDVY nuevos en el repo, vivos en yfinance
ajustado al corte 2026-12-11: EWT desde 2000-06-23
(comisión 0,59%), FLTW desde 2017-12-18 (0,19%),
RDVY desde 2014-01-07 (0,47%), VYM 0,04%; EWJ
contraste regional desde 1996 (titular en CCI) y
SCHD contraste desde 2011 sin truncar. Duplicado
verificado: VYM titular en
CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII, par
RDVY/VYM nuevo. Común Taiwán y RDVY/VYM sin GFC.

### Secciones nuevas CCXIX–CCXXII, riesgos CCXXIII, polish 48

- **CCXIX Hospitales PCE precio/volumen**
  (`macro/pce_hospitals_price_volume.py`): 1.612,0
  miles M anual 2025, 7,72% del PCE, 45,17% de la
  salud PCE. Nominal +7,05% i.a. = precio +3,26% +
  volumen +3,67%. Desde 2019 nominal ×1,414 con
  precio 52,3% y volumen 47,7% del crecimiento
  (log); médicos precio 27,0%. Desde 2000 precio
  50,8% contra médicos 25,0%. Residencias residuo
  267,4 miles M. Correlación inflación hospitalaria
  con SPY del año siguiente −0,041 (32 años SPY).
  Escenario por inflación hospitalaria; JS == Python.
- **CCXX Estructuras alojamiento/manufactura**
  (`macro/structures_lodging_manufacturing.py`):
  manufactura 87,18% de alojamiento+manufactura
  anual 2025, alojamiento 12,82% (ratio 6,802×,
  percentil 76,3 desde 1929, máximo 94,61% en 1947,
  mínimo 54,17% en 2007); par 25,61% de estructuras.
  Nominal i.a. manufactura −12,14%, alojamiento
  −0,59%, total −1,15%. Correlación con SPY del año
  siguiente +0,337. Escenario por cuota de
  manufactura; JS == Python.
- **CCXXI Taiwán EWT/FLTW**
  (`strategies/taiwan_ewt_fltw.py`): común
  2017-12→2026-11, 107 meses, sin GFC. EWT 3,984×
  CAGR 16,77% vol 23,42% DD mensual −37,5% contra
  FLTW 4,155× 17,32% vol 23,71% DD −36,5%, SPY
  13,68%, EWJ contraste regional desde 1996 en su
  propio bloque. Corr. 0,995, betas SPY
  0,991/0,996. Comisiones declaradas EWT 0,59% y
  FLTW 0,19%. EWT propio desde 2000 (6,89%, DD
  −60,3% con GFC); yield TTM EWT 3,42% y FLTW
  2,07%, crecimiento 2019–2025 18,38%/9,86%.
- **CCXXII RDVY/VYM** (`strategies/dividend_rdvy_vym.py`):
  común 2014-01→2026-11, 154 meses, sin GFC. RDVY
  4,970× CAGR 13,31% vol 17,61% DD mensual −28,3%
  contra VYM 3,941× 11,28% vol 13,43% DD −24,0%,
  SPY 13,52%, SCHD contraste 13,44% desde 2011.
  Betas a SPY 1,086/0,821, corr. 0,914. Comisiones
  declaradas 0,47%/0,04%; yield de distribución
  0,92% contra 2,35% y crecimiento 2016–2025
  10,90% contra 5,27%.
- Notebooks nuevos
  (`notebooks/hospitales_pce_y_estructuras_alojamiento_manufactura.ipynb`,
  `notebooks/taiwan_ewt_fltw_y_rdvy_vym.ipynb`) sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave51.py`. `notebooks/README.md`
  actualizado (ola 51).
- Polish 48 (steers visual/interactivo + humanizer +
  rutas limpias): tira de edición ampliada a 188
  entradas (CCXIX–CCXXII), nav principal sticky de
  una línea deslizable con progreso de lectura y
  sección activa (también marcada en la tira),
  índice actualizado, riesgos renumerados a CCXXIII
  con 4 límites nuevos. Hero con animación de
  entrada, count-up de cifras grandes y contadores
  derivados del DOM (secciones/gráficas/titulares
  reales), ticker pausable con los últimos
  titulares reales de la tira (pausa en hover/foco
  y botón de pausa de movimiento), tema
  claro/oscuro persistente con canvas adaptado,
  draw-in de gráficas al entrar, descarga PNG/CSV
  por gráfica desde su propio cfg,
  crosshair/tooltip/toggles/sliders existentes,
  smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin
  ticker/tira. Barra de la tira con buscador sin
  acentos con conteo en vivo y tecla «/», filtro
  «solo nuevas» ya con las 4 de la ola 51, botón
  para limpiar la búsqueda y botones/teclas «p»/«n»
  para saltar a la nueva anterior/siguiente, y
  distintivo «nuevo» movido a las 4 secciones de la
  ola. Rutas limpias: `docs/macro/index.html` y
  `docs/estrategias/index.html` actualizadas a la
  ola 51, enlazadas desde nav y footer, que apuntan
  a las anclas existentes (`../#seccion`); ninguna
  sección se mueve ni se renombra, las URLs con
  ancla de siempre siguen vivas (declarado en
  DATA_DICTIONARY/README). Sin gradientes ni
  dependencias nuevas. Secciones nuevas con
  takeaway en llano primero (dato concreto), números
  grandes y metodología plegada en `<details>`; copy
  nueva humanizada sin cambiar cifras. Lote
  histórico humanizado: 24 titulares
  (CLXXV–CLXXXXVIII) reescritos (skill humanizer
  leída), números y fuentes intactos. Gráficas de
  una sola unidad por eje (% i.a. en CCXIX, % en
  CCXX, índice 1 log en CCXXI/CCXXII). Prefijos de
  id nuevos hos/ldm/tai/rdv sin colisión.
  `validate_wave50.js` tira pasa a >=184 (la ola 51
  amplía a 188).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-hospitales-pce-estructuras-alojamiento-manufactura.md`,
  `2026-12-13-taiwan-ewt-fltw-rdvy-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (83–84).
- Makefile: `make data` regenera también los 4
  scripts de la ola 51; `make test` incluye
  test/validate de la ola 51. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_hospitals_price_volume.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_lodging_manufacturing.py
.venv/bin/python strategies/taiwan_ewt_fltw.py --refresh  # yfinance
.venv/bin/python strategies/dividend_rdvy_vym.py
.venv/bin/python tests/test_wave51.py   # 18 OK, incl. notebooks y landings
node tests/validate_wave51.js           # stub DOM olas 1-51 + polish48,
                                        # escenarios ola 51 JS == Python (30 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3709 ids, 202 canvas
make test                               # olas 1-51 completas, exit 0, 2172 OK
python3 -m http.server -d docs 8771     # HTTP 200 /, /macro/, /estrategias/,
                                        # wave51/polish48/data/style
```

Sin navegador en la VM (igual que olas 1–50): pendiente ojo
humano en render real desktop + móvil, en especial tira de
188 entradas, barra con limpiar y saltos p/n, landings
/macro/ y /estrategias/, ticker, tema oscuro y nav sticky.
Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 51)

- Hospitales PCE: anual porque el trimestral no
  existe en FRED; nominal en CLXXI y seguro neto en
  CCXV; descomposición log de índices encadenados
  2017=100 con residuo, volumen mezcla cantidad e
  intensidad, residencias es residuo nominal.
- Alojamiento/manufactura: anual desde 1929;
  comercial/manufactura ya en CLXIV/CCVIII (pivote
  declarado), alojamiento dentro de «otras»; cuotas
  nominales con precio de construcción dentro; la
  caída manufacturera de 2025 es nominal tras un
  boom, no capacidad.
- Taiwán: mismo país sin cubrir, corr. 0,995, común
  sin GFC desde 2017; la ventaja FLTW mezcla índice
  FTSE/MSCI y comisión 0,19%/0,59%; EWJ contraste
  regional desde 1996 en bloque propio; yield TTM
  no SEC.
- RDVY/VYM: común sin GFC desde 2014, corr. 0,914 y
  betas 1,086/0,821; RDVY nuevo y VYM ya titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII, SCHD
  contraste desde 2011; RDVY rindió más con más
  vol y beta, cobra 0,47% contra 0,04%; yield TTM
  0,92% con distribución creciendo 2016–2025;
  mezcla sin costes ni impuestos.
- Polish 48: barra con limpiar, saltos p/n y
  landings /macro/ y /estrategias/ actualizadas,
  verificados en stub DOM, helpers puros y HTTP
  local; render real, contraste oscuro en canvas y
  barra en móvil pendientes de ojo humano. Copy
  humanizada en lo nuevo y lote histórico (24
  titulares); el resto del archivo histórico no se
  reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 52 (2026-12-13): médicos PCE, salud/manufactura, México, REGL/VYM

Secciones CCXXIII–CCXXVI (riesgos renumerados a
CCXXVII), datos reales FRED/yfinance, corte macro
anual 2025 y ETF mensual 2026-11 (ajustado al
2026-12-11). Sin dinero, sin publicación social, sin
push: todo en local.

- **CCXXIII Médicos PCE precio/volumen** (FRED anual
  serie a serie, `common/fred_wave52.py`): DPHY
  nominal 839,2 miles M en 2025, 4,02% del PCE,
  nominal +5,79% i.a. = precio +1,50% + volumen
  +4,23%; desde 2019 ×1,406 con volumen 73,0% del
  crecimiento y precio 27,0% (hospitales precio
  52,3% en CCXIX); corr. inflación de médicos con
  SPY +1 año +0,178. Hospitales precio/volumen en
  CCXIX y nominal en CLXXI, declarado; trimestral
  inexistente en FRED.
- **CCXXIV Estructuras salud/manufactura** (FRED
  anual): manufactura 76,21% de salud+manufactura
  (ratio 3,203×, p67,0), salud 23,79%, par 29,30% de
  estructuras; manufactura −12,14% i.a., salud
  +6,89%; corr. SPY +1 año +0,204. Salud en
  CLXXXVIII/CLXXXXVI/CC y manufactura en
  CLXIV/CCVIII/CCXII/CCXVI/CCXX: par nuevo declarado.
- **CCXXV México EWW/FLMX** (yfinance ajustado,
  común 2017-11→2026-11, 108 meses, sin GFC): EWW
  1,876× CAGR 7,24% vol 24,45% DD mensual −43,8%
  contra FLMX 1,869× 7,20% vol 24,22% DD −43,3%, SPY
  13,70%; corr. 0,993, betas 0,912/0,917; comisiones
  EWW 0,50% y FLMX 0,19%; yield TTM 3,51%/4,12%.
  Pivote verificado 2026-12-13: EWM es iShares MSCI
  Malaysia (Malasia), no México; el par es EWW/FLMX
  y EWM queda de contraste declarado desde 1996.
- **CCXXVI REGL/VYM** (común 2015-02→2026-11, 141
  meses, sin GFC): REGL 2,941× CAGR 9,61% vol 15,10%
  DD mensual −24,5% contra VYM 3,271× 10,61% vol
  13,81% DD −24,0%, SPY 13,04%, SCHD contraste
  13,44% desde 2011; corr. 0,912, betas 0,799/0,818;
  comisiones REGL 0,40% y VYM 0,04%; yield TTM
  2,25%/2,35%, crecimiento dist. 2016–2025
  16,94%/5,27%. REGL nuevo; VYM titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII,
  declarado.
- **Notebooks:** `medicos_pce_y_estructuras_salud_manufactura.ipynb`
  y `mexico_eww_flmx_y_regl_vym.ipynb` sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave52.py`. `notebooks/README.md`
  actualizado (ola 52).
- Polish 49 (steers visual/interactivo + humanizer +
  rutas limpias): tira de edición ampliada a 192
  entradas (CCXXIII–CCXXVI), nav principal sticky de
  una línea deslizable con progreso de lectura y
  sección activa (también marcada en la tira),
  índice actualizado, riesgos renumerados a CCXXVII
  con 4 límites nuevos. Hero con animación de
  entrada, count-up de cifras grandes y contadores
  derivados del DOM (secciones/gráficas/titulares
  reales), ticker pausable con los últimos titulares
  reales de la tira (pausa en hover/foco y botón de
  pausa de movimiento), tema claro/oscuro persistente
  con canvas adaptado, draw-in de gráficas al entrar,
  descarga PNG/CSV por gráfica desde su propio cfg,
  crosshair/tooltip/toggles/sliders existentes,
  smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin
  ticker/tira. Barra de la tira con buscador sin
  acentos con conteo en vivo y tecla «/», filtro
  «solo nuevas» ya con las 4 de la ola 52, botón para
  limpiar la búsqueda y botones/teclas «p»/«n» para
  saltar a la nueva anterior/siguiente, y distintivo
  «nuevo» movido a las 4 secciones de la ola. Rutas
  limpias: `docs/macro/index.html` y
  `docs/estrategias/index.html` actualizadas a la ola
  52, enlazadas desde nav y footer, que apuntan a las
  anclas existentes (`../#seccion`); ninguna sección
  se mueve ni se renombra, las URLs con ancla de
  siempre siguen vivas (declarado en
  DATA_DICTIONARY/README). Sin gradientes ni
  dependencias nuevas. Secciones nuevas con takeaway
  en llano primero (dato concreto), números grandes y
  metodología plegada en `<details>`; copy nueva
  humanizada sin cambiar cifras. Lote histórico
  humanizado: 24 titulares (CLXXXXIX–CCXXII)
  reescritos (skill humanizer leída), números y
  fuentes intactos. Gráficas de una sola unidad por
  eje (% i.a. en CCXXIII, % en CCXXIV, índice 1 log
  en CCXXV/CCXXVI). Prefijos de id nuevos
  phy/shm/mex/rgv sin colisión. `validate_wave51.js`
  tira pasa a >=188 (la ola 52 amplía a 192).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-medicos-pce-estructuras-salud-manufactura.md`,
  `2026-12-13-mexico-eww-flmx-regl-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (85–86).
- Makefile: `make data` regenera también los 4
  scripts de la ola 52; `make test` incluye
  test/validate de la ola 52. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_physicians_price_volume.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_health_manufacturing.py
.venv/bin/python strategies/mexico_eww_flmx.py --refresh  # yfinance
.venv/bin/python strategies/dividend_regl_vym.py
.venv/bin/python tests/test_wave52.py   # 18 OK, incl. notebooks y landings
node tests/validate_wave52.js           # stub DOM olas 1-52 + polish49,
                                        # escenarios ola 52 JS == Python (31 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3787 ids, 206 canvas
make test                               # olas 1-52 completas, exit 0, 2221 OK
python3 -m http.server -d docs 8772     # HTTP 200 /, /macro/, /estrategias/,
                                        # wave52/polish49/data/style
```

Sin navegador en la VM (igual que olas 1–51): pendiente ojo
humano en render real desktop + móvil, en especial tira de
192 entradas, barra con limpiar y saltos p/n, landings
/macro/ y /estrategias/, ticker, tema oscuro y nav sticky.
Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 52)

- Médicos PCE: anual porque el trimestral no existe
  en FRED; nominal en CLXXI y hospitales
  precio/volumen en CCXIX; descomposición log de
  índices encadenados 2017=100 con residuo, volumen
  mezcla cantidad e intensidad, residencias es
  residuo nominal.
- Salud/manufactura: anual desde 1929; salud dentro
  de comercial y salud; cuotas nominales con precio
  de construcción dentro; la caída manufacturera de
  2025 es nominal tras un boom, no capacidad.
- México: pivote verificado, EWM es Malasia y no
  México; par EWW/FLMX mismo país sin cubrir, corr.
  0,993, común sin GFC desde 2017; la ventaja de
  comisión FLMX 0,19% contra EWW 0,50% no se tradujo
  en ventaja de CAGR; EWM contraste declarado desde
  1996 en bloque propio; yield TTM no SEC.
- REGL/VYM: común sin GFC desde 2015, corr. 0,912 y
  betas 0,799/0,818; REGL nuevo y VYM ya titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII,
  SCHD contraste desde 2011; REGL rindió menos con
  más vol, cobra 0,40% contra 0,04%; yield TTM 2,25%
  con distribución creciendo 2016–2025; mezcla sin
  costes ni impuestos.
- Polish 49: barra con limpiar, saltos p/n y
  landings /macro/ y /estrategias/ actualizadas,
  verificados en stub DOM, helpers puros y HTTP
  local; render real, contraste oscuro en canvas y
  barra en móvil pendientes de ojo humano. Copy
  humanizada en lo nuevo y lote histórico (24
  titulares); el resto del archivo histórico no se
  reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 53 (2026-12-13): residencias PCE, educación/manufactura, Singapur, SMDV/VYM

Secciones CCXXVII–CCXXX (riesgos renumerados a
CCXXXI), datos reales FRED/yfinance, corte macro
anual 2025 y ETF mensual 2026-11 (ajustado al
2026-12-11). Sin dinero, sin publicación social, sin
push: todo en local.

- **CCXXVII Residencias PCE precio/volumen** (FRED
  anual serie a serie, `common/fred_wave53.py`):
  DNRS nominal 267,4 miles M en 2025, 1,28% del PCE,
  nominal +7,52% i.a. = precio +3,35% + volumen
  +4,04%; desde 2019 ×1,357 con precio 69,2% del
  crecimiento y volumen 30,8% (hospitales precio
  52,3% en CCXIX, médicos 27,0% en CCXXIII); corr.
  inflación de residencias con SPY +1 año +0,043.
  Hospitales precio/volumen en CCXIX y médicos en
  CCXXIII, declarado; trimestral inexistente en FRED.
- **CCXXVIII Estructuras educación/manufactura**
  (FRED anual): manufactura 88,66% de
  educación+manufactura (ratio 7,818×, p71,1),
  educación 11,34%, par 25,19% de estructuras;
  manufactura −12,14% i.a., educación −0,99%; corr.
  SPY +1 año +0,239. Educación en CLXXXVIII/CLXXXIV
  y manufactura en CLXIV/CCVIII/CCXII/CCXVI/CCXX/
  CCXXIV: par nuevo declarado.
- **CCXXIX Singapur EWS/ASEA** (yfinance ajustado,
  común 2011-02→2026-11, 189 meses, sin GFC): EWS
  2,048× CAGR 4,65% vol 17,90% DD mensual −32,1%
  contra ASEA 2,030× 4,60% vol 16,61% DD −35,0%,
  SPY 13,40%; corr. 0,876, betas 0,854/0,750;
  comisiones EWS 0,50% y ASEA 0,65%; yield TTM
  4,33%/4,24%. Pivote verificado 2026-12-13: FLSG
  no existe en Yahoo (404, sin historia; no hay
  Franklin FTSE Singapore cotizado en EE. UU.), así
  que EWS es el único ETF USA puro de Singapur y
  ASEA queda de contraste regional declarado.
- **CCXXX SMDV/VYM** (común 2015-02→2026-11, 141
  meses, sin GFC): SMDV 2,352× CAGR 7,55% vol 16,02%
  DD mensual −24,7% contra VYM 3,271× 10,61% vol
  13,81% DD −24,0%, SPY 13,04%, SCHD contraste
  13,44% desde 2011; corr. 0,845, betas 0,765/0,818;
  comisiones SMDV 0,40% y VYM 0,04%; yield TTM
  2,50%/2,35%, crecimiento dist. 2016–2025
  13,40%/5,27%. SMDV nuevo; VYM titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
  CCXXVI, declarado.
- **Notebooks:** `residencias_pce_y_estructuras_educacion_manufactura.ipynb`
  y `singapur_ews_asea_y_smdv_vym.ipynb` sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave53.py`. `notebooks/README.md`
  actualizado (ola 53).
- Polish 50 (steers visual/interactivo + humanizer +
  rutas limpias): tira de edición ampliada a 196
  entradas (CCXXVII–CCXXX), nav principal sticky de
  una línea deslizable con progreso de lectura y
  sección activa (también marcada en la tira),
  índice actualizado, riesgos renumerados a CCXXXI
  con 4 límites nuevos. Hero con animación de
  entrada, count-up de cifras grandes y contadores
  derivados del DOM (secciones/gráficas/titulares
  reales), ticker pausable con los últimos titulares
  reales de la tira (pausa en hover/foco y botón de
  pausa de movimiento), tema claro/oscuro persistente
  con canvas adaptado, draw-in de gráficas al entrar,
  descarga PNG/CSV por gráfica desde su propio cfg,
  crosshair/tooltip/toggles/sliders existentes,
  smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin
  ticker/tira. Barra de la tira con buscador sin
  acentos con conteo en vivo y tecla «/», filtro
  «solo nuevas» ya con las 4 de la ola 53, botón para
  limpiar la búsqueda y botones/teclas «p»/«n» para
  saltar a la nueva anterior/siguiente, y distintivo
  «nuevo» movido a las 4 secciones de la ola. Rutas
  limpias: `docs/macro/index.html` y
  `docs/estrategias/index.html` actualizadas a la ola
  53, enlazadas desde nav y footer, que apuntan a las
  anclas existentes (`../#seccion`); ninguna sección
  se mueve ni se renombra, las URLs con ancla de
  siempre siguen vivas (declarado en
  DATA_DICTIONARY/README). Sin gradientes ni
  dependencias nuevas. Secciones nuevas con takeaway
  en llano primero (dato concreto), números grandes y
  metodología plegada en `<details>`; copy nueva
  humanizada sin cambiar cifras. Lote histórico
  humanizado: 24 takeaways (CCIII–CCXXVI)
  reescritos (skill humanizer leída), números y
  fuentes intactos; además corregida la frase de
  hospitales en `wave52.js`. Gráficas de una sola
  unidad por eje (% i.a. en CCXXVII, % en CCXXVIII,
  índice 1 log en CCXXIX/CCXXX). Prefijos de id
  nuevos nur/sem/sgp/sdv sin colisión.
  `validate_wave52.js` tira pasa a >=192 (la ola 53
  amplía a 196).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-residencias-pce-estructuras-educacion-manufactura.md`,
  `2026-12-13-singapur-ews-asea-smdv-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (87–88).
- Makefile: `make data` regenera también los 4
  scripts de la ola 53; `make test` incluye
  test/validate de la ola 53. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_nursing_price_volume.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_education_manufacturing.py
.venv/bin/python strategies/singapore_ews_asea.py --refresh   # yfinance
.venv/bin/python strategies/dividend_smdv_vym.py
.venv/bin/python tests/test_wave53.py   # 18 OK, incl. notebooks y landings
node tests/validate_wave53.js           # stub DOM olas 1-53 + polish50,
                                        # escenarios ola 53 JS == Python (32 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3865 ids, 210 canvas
make test                               # olas 1-53 completas, exit 0, 2271 OK
python3 -m http.server -d docs 8773     # HTTP 200 /, /macro/, /estrategias/,
                                        # wave53/polish50/data/style
```

Sin navegador en la VM (igual que olas 1–52): pendiente ojo
humano en render real desktop + móvil, en especial tira de
196 entradas, barra con limpiar y saltos p/n, landings
/macro/ y /estrategias/, ticker, tema oscuro y nav sticky.
Sin push (aprobación expirada; el coordinador
agrupa pushes tras aprobación de Eduardo): todo queda en
local, en cola. Sin dinero ni publicación social.

### Límites conocidos (ola 53)

- Residencias PCE: anual porque el trimestral no
  existe en FRED; hospitales precio/volumen en CCXIX
  y médicos en CCXXIII; descomposición log de
  índices encadenados 2017=100 con residuo, volumen
  mezcla cantidad e intensidad.
- Educación/manufactura: anual desde 1929;
  educación dentro de otras estructuras; cuotas
  nominales con precio de construcción dentro; la
  caída manufacturera de 2025 es nominal tras un
  boom, no capacidad.
- Singapur: pivote verificado, FLSG no existe en
  Yahoo (404, sin historia) y no hay Franklin FTSE
  Singapore en EE. UU.; par EWS/ASEA no comparte
  país, ASEA es contraste regional declarado con
  Singapur como mayor peso, corr. 0,876, común sin
  GFC desde 2011; EWS propio DD −74,5% con GFC;
  yield TTM no SEC.
- SMDV/VYM: común sin GFC desde 2015, corr. 0,845 y
  betas 0,765/0,818; SMDV nuevo y VYM ya titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
  CCXXVI, SCHD contraste desde 2011; SMDV rindió
  menos con más vol, cobra 0,40% contra 0,04%;
  yield TTM 2,50% con distribución creciendo
  2016–2025; mezcla sin costes ni impuestos.
- Polish 50: barra con limpiar, saltos p/n y
  landings /macro/ y /estrategias/ actualizadas,
  verificados en stub DOM, helpers puros y HTTP
  local; render real, contraste oscuro en canvas y
  barra en móvil pendientes de ojo humano. Copy
  humanizada en lo nuevo y lote histórico (24
  takeaways); el resto del archivo histórico no se
  reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 54 (2026-12-13): dental PCE, educación/comercial, Tailandia, SDOG/VYM

Secciones CCXXXI–CCXXXIV (riesgos renumerados a
CCXXXV), datos reales FRED/yfinance, corte macro
anual 2025 y ETF mensual 2026-11 (ajustado al
2026-12-11). Sin dinero, sin publicación social, sin
push: todo en local, en cola pendiente de aprobación
explícita (el remoto sigue en la ola 2).

- **CCXXXI Dental PCE precio/volumen** (FRED anual
  serie a serie, `common/fred_wave54.py`): DDEN
  nominal 198,2 miles M en 2025, 0,95% del PCE,
  nominal +6,74% i.a. = precio +2,83% + volumen
  +3,80%; desde 2019 ×1,395 con precio 64,9% del
  crecimiento y volumen 35,1% (residencias precio
  69,2% en CCXXVII, médicos 27,0% en CCXXIII);
  corr. inflación dental con SPY +1 año −0,187.
  Hospitales en CCXIX, médicos en CCXXIII y
  residencias en CCXXVII, declarado; trimestral
  inexistente en FRED.
- **CCXXXII Estructuras educación/comercial** (FRED
  anual): comercial y salud 91,57% de
  educación+comercial (ratio 10,861×, p63,9),
  educación 8,43%, par 33,88% de estructuras;
  comercial +3,46% i.a., educación −0,99%; corr.
  SPY +1 año +0,002. Educación en
  CLXXXVIII/CLXXXIV/CCXXVIII y comercial en
  CLXIV/CCVIII/CCIV: par nuevo declarado; W001
  incluye salud, no solo tiendas.
- **CCXXXIII Tailandia THD/ASEA** (yfinance
  ajustado, común 2011-02→2026-11, 189 meses, sin
  GFC): THD 1,652× CAGR 3,24% vol 20,89% DD mensual
  −40,0% contra ASEA 2,030× 4,60% vol 16,61% DD
  −35,0%, SPY 13,40%; corr. 0,819, betas
  0,789/0,750; comisiones THD 0,59% y ASEA 0,65%;
  yield TTM 3,89%/4,24%. THD nuevo desde 2008-04
  (propio DD −58,4% con cola GFC); ASEA ya titular
  en CCXXIX contra EWS, contraste regional
  declarado, el par no comparte país único.
- **CCXXXIV SDOG/VYM** (común 2012-07→2026-11, 172
  meses, sin GFC): SDOG 4,776× CAGR 11,53% vol
  15,73% DD mensual −32,1% contra VYM 5,033× 11,94%
  vol 13,04% DD −24,0%, SPY 14,31%, SCHD contraste
  13,44% desde 2011; corr. 0,944, betas 0,904/0,827;
  comisiones SDOG 0,36% y VYM 0,04%; yield TTM
  3,53%/2,35%, crecimiento dist. 2016–2025
  5,31%/5,27%. SDOG nuevo; VYM titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
  CCXXVI/CCXXX, declarado.
- **Notebooks:** `dental_pce_y_estructuras_educacion_comercial.ipynb`
  y `tailandia_thd_asea_y_sdog_vym.ipynb` sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave54.py`. `notebooks/README.md`
  actualizado (ola 54).
- Polish 51 (steers visual/interactivo + humanizer +
  rutas limpias): tira de edición ampliada a 200
  entradas (CCXXXI–CCXXXIV), nav principal sticky de
  una línea deslizable con progreso de lectura y
  sección activa (también marcada en la tira),
  índice actualizado, riesgos renumerados a CCXXXV
  con 4 límites nuevos. Hero con animación de
  entrada, count-up de cifras grandes y contadores
  derivados del DOM (secciones/gráficas/titulares
  reales), ticker pausable con los últimos titulares
  reales de la tira (pausa en hover/foco y botón de
  pausa de movimiento), tema claro/oscuro persistente
  con canvas adaptado, draw-in de gráficas al entrar,
  descarga PNG/CSV por gráfica desde su propio cfg,
  crosshair/tooltip/toggles/sliders existentes,
  smooth anchors con scroll-padding,
  content-visibility lazy por sección, OG/Twitter,
  favicon existente, footer con fuentes/licencias y
  disclaimer, reduced-motion y print sin
  ticker/tira. Barra de la tira con buscador sin
  acentos con conteo en vivo y tecla «/», filtro
  «solo nuevas» ya con las 4 de la ola 54, botón para
  limpiar la búsqueda y botones/teclas «p»/«n» para
  saltar a la nueva anterior/siguiente, y distintivo
  «nuevo» movido a las 4 secciones de la ola. Rutas
  limpias: `docs/macro/index.html` y
  `docs/estrategias/index.html` actualizadas a la ola
  54, enlazadas desde nav y footer, que apuntan a las
  anclas existentes (`../#seccion`); ninguna sección
  se mueve ni se renombra, las URLs con ancla de
  siempre siguen vivas (declarado en
  DATA_DICTIONARY/README). Sin gradientes ni
  dependencias nuevas. Secciones nuevas con takeaway
  en llano primero (dato concreto), números grandes y
  metodología plegada en `<details>`; copy nueva
  humanizada sin cambiar cifras. Lote histórico
  humanizado: 24 takeaways (CCVII–CCXXX) reescritos
  (skill humanizer leída), números y fuentes
  intactos. Gráficas de una sola unidad por eje
  (% i.a. en CCXXXI, % en CCXXXII, índice 1 log en
  CCXXXIII/CCXXXIV). Prefijos de id nuevos
  den/sec/tha/sdo sin colisión.
  `validate_wave53.js` tira pasa a >=196 (la ola 54
  amplía a 200).
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-dental-pce-estructuras-educacion-comercial.md`,
  `2026-12-13-tailandia-thd-asea-sdog-vym.md`
  — cifras contra outputs/*.json, con disclaimer.
  Calendario actualizado (89–90).
- Makefile: `make data` regenera también los 4
  scripts de la ola 54; `make test` incluye
  test/validate de la ola 54. DATA_DICTIONARY y
  README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/structures_education_commercial.py --refresh  # FRED serie a serie
.venv/bin/python macro/pce_dental_price_volume.py
.venv/bin/python strategies/thailand_thd_asea.py --refresh   # yfinance
.venv/bin/python strategies/dividend_sdog_vym.py
.venv/bin/python tests/test_wave54.py   # 18 OK, incl. notebooks y landings
node tests/validate_wave54.js           # stub DOM olas 1-54 + polish51,
                                        # escenarios ola 54 JS == Python (33 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 3943 ids, 214 canvas
make test                               # olas 1-54 completas, exit 0, 2322 OK
python3 -m http.server -d docs 8774     # HTTP 200 /, /macro/, /estrategias/,
                                        # wave54/polish51/data/style
```

Sin navegador en la VM (igual que olas 1–53): pendiente ojo
humano en render real desktop + móvil, en especial tira de
200 entradas, barra con limpiar y saltos p/n, landings
/macro/ y /estrategias/, ticker, tema oscuro y nav sticky.
Sin push (en cola pendiente de aprobación explícita de
Eduardo; el remoto sigue en la ola 2): todo queda en
local. Sin dinero ni publicación social.

### Límites conocidos (ola 54)

- Dental PCE: anual porque el trimestral no existe
  en FRED; hospitales precio/volumen en CCXIX,
  médicos en CCXXIII y residencias en CCXXVII;
  descomposición log de índices encadenados 2017=100
  con residuo, volumen mezcla visitas e intensidad.
- Educación/comercial: anual desde 1929; educación
  dentro de otras estructuras y comercial incluye
  salud (W001); cuotas nominales con precio de
  construcción dentro.
- Tailandia: THD nuevo, ASEA ya titular en CCXXIX;
  el par no comparte país único, ASEA es contraste
  regional declarado, corr. 0,819, común sin GFC
  desde 2011; THD propio DD −58,4% con cola GFC;
  yield TTM no SEC.
- SDOG/VYM: común sin GFC desde 2012, corr. 0,944 y
  betas 0,904/0,827; SDOG nuevo y VYM ya titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
  CCXXVI/CCXXX, SCHD contraste desde 2011; SDOG
  rindió casi como VYM con más vol, cobra 0,36%
  contra 0,04%; yield TTM 3,53% con distribución
  creciendo 2016–2025; mezcla sin costes ni
  impuestos.
- Polish 51: barra con limpiar, saltos p/n y
  landings /macro/ y /estrategias/ actualizadas,
  verificados en stub DOM, helpers puros y HTTP
  local; render real, contraste oscuro en canvas y
  barra en móvil pendientes de ojo humano. Copy
  humanizada en lo nuevo y lote histórico (24
  takeaways); el resto del archivo histórico no se
  reescribió en esta ola.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Ola 55 (2026-12-13): electricidad PCE, educación/energía, Indonesia, DHS/VYM

Secciones CCXXXV–CCXXXVIII (riesgos renumerados a
CCXXXIX), datos reales FRED/yfinance, corte macro
anual 2025 y ETF mensual 2026-11 (ajustado al
2026-12-11). Sin dinero, sin publicación social, sin
push: todo en local, en cola pendiente de aprobación
explícita (el remoto sigue en la ola 2).

- **CCXXXV Electricidad PCE precio/volumen** (FRED anual
  serie a serie, `common/fred_wave55.py`): DELC
  nominal 269,9 miles M en 2025, 1,29% del PCE,
  nominal +7,00% i.a. = precio +4,71% + volumen
  +2,19%; desde 2019 ×1,441 con precio 86,1% del
  crecimiento y volumen 13,9% (dental precio 64,9%
  en CCXXXI, médicos 27,0% en CCXXIII); corr.
  inflación eléctrica con SPY +1 año −0,007.
  Hospitales en CCXIX, médicos en CCXXIII,
  residencias en CCXXVII y dental en CCXXXI,
  declarado; anual declarado.
- **CCXXXVI Estructuras educación/energía** (FRED
  anual): energía 84,76% de educación+energía
  (ratio 5,560×, p48,5), educación 15,24%, par
  18,73% de estructuras; energía +3,60% i.a.,
  educación −0,99%; corr. SPY +1 año +0,252.
  Educación en CLXXXVIII/CLXXXIV/CCXXVIII/CCXXXII y
  energía en CLXXXXII/CLXXVI/CCXVI: par nuevo
  declarado (educación/salud ya existía en
  CLXXXVIII, pivote a energía); W028 dentro de W003.
- **CCXXXVII Indonesia EIDO/ASEA** (yfinance
  ajustado, común 2011-02→2026-11, 189 meses, sin
  GFC): EIDO 0,544× CAGR −3,79% vol 23,05% DD mensual
  −62,3% contra ASEA 2,030× 4,60% vol 16,61% DD
  −35,0%, SPY 13,40%; corr. 0,762, betas
  0,779/0,750; comisiones EIDO 0,59% y ASEA 0,65%;
  yield TTM 3,93%/4,24%. EIDO nuevo desde 2010-05
  (propio −2,34%, también sin GFC; EWM Malasia ya
  fue contraste en CCXXV, pivote a Indonesia); ASEA
  ya titular en CCXXIX y CCXXXIII, contraste
  regional declarado, el par no comparte país único.
- **CCXXXVIII DHS/VYM** (común 2006-11→2026-11, 240
  meses, con GFC): DHS 4,384× CAGR 7,67% vol
  16,15% DD mensual −63,1% contra VYM 5,799× 9,19%
  vol 14,52% DD −51,8%, SPY 10,61%, SCHD contraste
  13,44% desde 2011; corr. 0,948, betas
  0,847/0,867; comisiones DHS 0,38% y VYM 0,04%;
  yield TTM 3,48%/2,35%, crecimiento dist. 2016–2025
  4,96%/5,27%. DHS nuevo; VYM titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
  CCXXVI/CCXXX/CCXXXIV, declarado.
- **Notebooks:** `electricidad_pce_y_estructuras_educacion_energia.ipynb`
  y `indonesia_eido_asea_y_dhs_vym.ipynb` sin outputs
  guardados; celdas ejecutadas contra `outputs/*.json`
  en `test_wave55.py`. `notebooks/README.md`
  actualizado (ola 55).
- Polish 52: tira de edición ampliada a 204 entradas
  (CCXXXV–CCXXXVIII), índice actualizado, riesgos
  renumerados a CCXXXIX con 4 límites nuevos, nav
  sticky con progreso y sección activa, hero con
  count-up y contadores del DOM, ticker pausable con
  titulares reales, tema claro/oscuro persistente,
  draw-in de gráficas, descarga PNG/CSV por gráfica,
  crosshair/tooltip/toggles/sliders, smooth anchors,
  content-visibility lazy, OG/Twitter, footer con
  fuentes y disclaimer, reduced-motion y print sin
  ticker/tira. Barra de la tira con buscador sin
  acentos, conteo en vivo, tecla «/», filtro «solo
  nuevas» con las 4 de la ola 55, botón limpiar,
  botones/teclas «p»/«n» y distintivo «nuevo» en las
  4 secciones. Rutas limpias `/macro/` y
  `/estrategias/` actualizadas a la ola 55 sin mover
  ni renombrar secciones. Sin gradientes ni
  dependencias nuevas. Secciones nuevas con takeaway
  en llano, números grandes y metodología plegada.
  Lote histórico humanizado: 24 takeaways
  (CCXI–CCXXXIV) reescritos (skill humanizer leída),
  números intactos. Gráficas de una unidad por eje
  (% i.a. CCXXXV, % CCXXXVI, índice 1 log
  CCXXXVII/CCXXXVIII). Prefijos ele/sep/ido/dhs sin
  colisión. `validate_wave54.js` tira >=200.
- Borradores sociales (NO publicados):
  `content/drafts/2026-12-13-electricidad-pce-estructuras-educacion-energia.md`,
  `2026-12-13-indonesia-eido-asea-dhs-vym.md`, con
  disclaimer. Calendario actualizado (91–92).
- Makefile: `make data` regenera los 4 scripts de la
  ola 55; `make test` incluye test/validate ola 55.
  DATA_DICTIONARY y README actualizados.

### Qué se ejecutó

```bash
.venv/bin/python macro/pce_electricity_price_volume.py --refresh  # FRED serie a serie
.venv/bin/python macro/structures_education_power.py
.venv/bin/python strategies/indonesia_eido_asea.py --refresh   # yfinance
.venv/bin/python strategies/dividend_dhs_vym.py
.venv/bin/python tests/test_wave55.py   # 18 OK, incl. notebooks y landings
node tests/validate_wave55.js           # stub DOM olas 1-55 + polish52 (31 OK)
.venv/bin/python tests/audit_accessibility.py  # OK, 4021 ids, 218 canvas
make test                               # olas 1-55 completas, exit 0, 2370 OK
python3 -m http.server -d docs 8775     # HTTP 200 /, /macro/, /estrategias/,
                                        # wave55/polish52/data/style
```

Sin navegador en la VM (igual que olas 1–54): pendiente ojo
humano en render real desktop + móvil, en especial tira de
204 entradas, landings, ticker, tema oscuro y nav sticky.
Sin push (en cola pendiente de aprobación explícita de
Eduardo; el remoto sigue en la ola 2): todo queda en
local. Sin dinero ni publicación social.

### Límites conocidos (ola 55)

- Electricidad PCE: anual declarado; hospitales en
  CCXIX, médicos en CCXXIII, residencias en CCXXVII
  y dental en CCXXXI; descomposición log de índices
  encadenados 2017=100 con residuo, volumen mezcla
  kWh e intensidad.
- Educación/energía: anual desde 1929; educación
  dentro de otras y energía dentro de W003; cuotas
  nominales con precio de construcción dentro.
- Indonesia: EIDO nuevo, ASEA ya titular en CCXXIX
  y CCXXXIII; EWM Malasia contraste en CCXXV
  (pivote declarado); par sin país único, ASEA
  contraste regional, corr. 0,762, común sin GFC
  desde 2011; EIDO propio también sin GFC; yield
  TTM no SEC.
- DHS/VYM: común CON GFC desde 2006, corr. 0,948,
  betas 0,847/0,867; DHS nuevo y VYM ya titular en
  diez secciones previas, SCHD contraste desde
  2011; DHS rindió menos con más vol, cobra 0,38%
  contra 0,04%; mezcla sin costes ni impuestos.
- Polish 52 verificado en stub DOM, helpers puros y
  HTTP local; render real pendiente de ojo humano.
  Copy humanizada en lo nuevo y lote histórico (24
  takeaways); el resto histórico no se reescribió.
- Un solo proveedor de precios (Yahoo vía yfinance);
  FRED es fuente adicional.

Análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad futura.

## Cierre wave 3 + secciones + polish (2026-12-13)
- Push completado en lotes por el límite del conector (último lote 9,
  head remoto 33ba2048c8 al verificar). Secciones vivas HTTP 200:
  raíz, /macro/ y /estrategias/.
- 3 páginas HTML (raíz + 2 landings de sección) con cientos de análisis
  en secciones interactivas; olas 1–55.
- Verificación de cierre: audit_accessibility OK, test_wave55 OK,
  node --check docs/app.js OK; spot-check humanizer en raíz: cero muletillas.
- Sin captura visual en la VM; pendiente ojo humano desktop + móvil.
  Análisis y educación únicamente, no asesoramiento de inversión.

## Backtests honestos + retiro en México (2026-12-13)

- Serie `/backtests/` (índice + DCA vs lump sum, 60/40, oro, USD/MXN):
  yfinance, corte 2026-12-11, coste 10 pb. Titulares: lump sum ganó el
  79.5% de ventanas 12m en SPY desde 1993 (mediana +5.9%); 60/40
  rebalanceado 7.28× desde 2002-07-30 (CAGR 8.49%, max DD −28.4%; 2022
  −23.3% contra −18.2% de SPY); GLD 7.68× desde 2004-11-18, 60/40+10%
  oro Sharpe 0.87 contra 0.79 sin oro; USD/MXN 11.36 → 20.00 desde
  2003-12-01 (2.49%/año), SPY 17.56× en MXN contra 9.97× en USD.
  `tests/test_backtests.py` OK (17 chequeos).
- Simulador `herramientas/retiro-mexico.html`: reglas 2026 citadas
  (LISR 151 fr. V / 185, UMA 2026, tarifa art. 152). Ejemplo por
  defecto: beneficio ISR año 1 $17,427; neto a los 65 en pesos de hoy
  Afore $3,278,972 / PPR $2,967,352 / cuenta libre $2,634,362.
  `node tests/test_retiro_mexico.js` OK.
- Enlazados desde el índice de la edición completa y desde
  `/estrategias/`. Sin captura visual en la VM; pendiente ojo humano.
  Análisis y educación únicamente, no asesoramiento de inversión ni fiscal.
