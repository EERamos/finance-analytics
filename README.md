# Finance Analytics

Quant finance analytics by **Eduardo Ramos, CFA** — backtests, risk,
volatility, sector rotation and macro, with reproducible code.

Every analysis shows its data source, assumptions, costs and cut-off date.
Backtests include transaction costs and drawdown, not just returns.

**Sitio interactivo:** https://eeramos.github.io/finance-analytics/
(GitHub Pages desde `main/docs`; sin build, HTML/CSS/JS vanilla.)

## Análisis insignia: SOXL con 3 señales

Backtest honesto de timing semanal sobre SOXL (ETF 3x diario de
semiconductores), 2010-04-16 → 2026-12-11, coste 10 pb/operación,
datos yfinance (precios ajustados), SMH como proxy de semiconductores:

| | Múltiplo | CAGR | Vol | Sharpe | Max DD |
|---|---|---|---|---|---|
| Estrategia 3 señales | 63.12× | 28.26% | 69.9% | 0.71 | −80.5% |
| Buy & hold SOXL | 42.64× | 25.27% | 94.5% | 0.72 | −90.5% |
| Buy & hold SPY | 7.90× | 13.21% | 17.2% | 0.81 | −33.7% |

18 entradas, 38.9% de aciertos, 72.3% del tiempo en mercado. El timing
mejoró el múltiplo pero no el Sharpe, y el drawdown siguió siendo brutal.
El sitio permite variar coste (0–50 pb) y umbral de calma (3–8%) sobre una
rejilla de 25 backtests precalculados, ver todas las operaciones, el decay
del 3x y la rotación sectorial XLP vs XLK (1998–2026).

## Ola 2: riesgo (drawdowns, correlaciones, prima de volatilidad)

Secciones VII–IX del sitio, datos yfinance, corte 2026-12-11
(`risk/drawdowns.py`, `risk/correlations.py`, `risk/vol_premium.py`):

- **Drawdown y recuperación:** SPY −55.2% (valle 2009-03-09), 4.9 años
  bajo el agua; su episodio más largo fue el dot-com (2000-03-24 →
  2006-10-26, 6.6 años, −47.5%). XLP «defensivo»: −35.9% peor episodio.
  SOXL: −90.5% (2021-12-27 → 2022-10-14), recuperado 2026-02-25 tras
  4.2 años; desde el valle hacía falta +948% para empatar. Al corte,
  SOXL está −88.8% bajo su máximo de 2026-06-22 (episodio abierto).
  SOXL no cubre 2008 (desde 2010) y XLP no cubre los noventa (desde 1998).
- **Correlaciones en crisis:** TLT cubrió en la GFC (+14.2% con SPY
  −36.6%, corr −0.44) y en el COVID (+14.2% vs SPY −33.7%), pero en
  2022 cayó −29.4% junto a SPY (−18.6%): la cobertura de bonos depende
  del tipo de crisis. XLP no cubre, amortigua (corr 0.92 en el COVID,
  −24.2%). Correlación rodante 63/252 sesiones con crisis sombreadas.
- **Prima de volatilidad:** desde 1993, VIX mediano 17.7 y prima ex
  post (VIX − RV de SPY en las 21 sesiones siguientes) mediana
  +4.4 puntos, positiva 83% de los días; peor lectura −66.5 puntos el
  2020-02-19. El VIX es del S&P 500, no de SOXL: no hay historia
  gratuita de IV de SOXL (yfinance solo da la cadena vigente), así que
  SOXL entra solo con su RV realizada (mediana 73.8% vs 12.5% de SPY).

## Ola 3: valoración, opciones y tamaño (DCF, IV, Kelly)

Secciones X–XII del sitio (`valuation/dcf_sensitivity.py`,
`risk/options_iv.py`, `risk/kelly_soxl.py`):

- **DCF de sensibilidad (modelo ilustrativo):** empresa ficticia
  (FCF₀=100, g=8% 10 años, WACC=10%, gT=2.5%) → 20.43/acción, con el
  55.7% del valor en el valor terminal. WACC −1 pp → +17.0%; WACC +1 pp
  → −12.9%. Sin empresa real: no hay fuente gratuita verificada de
  estados financieros en el repo y no se finge una. Sliders + mapa de
  calor WACC×gT recalculados en el navegador (misma fórmula que Python).
- **Estructura temporal del VIX + payoffs:** ^VIX9D/^VIX/^VIX3M/^VIX6M
  (yfinance), periodo común 2011-01-04 → 2026-12-11 (4,009 días).
  Al corte: 23.29 / 23.25 / 24.22 / 24.89 — frente plano, pendiente
  VIX3M−VIX +0.97 (percentil 19; mediana +2.07). Contango el 92.2% de
  los días; inversión el 7.7%. El 2020-03-16: VIX9D 106.66 vs VIX6M
  55.40. Payoffs interactivos call/put/straddle largos (matemática pura).
- **Kelly sobre la estrategia SOXL:** f* in-sample ≈ 0.99 sobre 4,190
  retornos diarios (ola 1, coste 10 pb) — pero a f=1 el drawdown
  histórico fue −80.5% y en Monte Carlo (bootstrap por bloques de 21
  sesiones, 4,000 trayectorias a 5 años, semilla 42) el 30.9% sufre
  drawdown >80% y el 3.8% cae bajo el 10% del capital inicial.
  Media Kelly (f=0.49): CAGR histórico 20.4% vs 28.3%, DD −50.4%.

## Cómo ejecutar

```bash
python3 -m venv .venv
.venv/bin/pip install pandas numpy matplotlib yfinance
.venv/bin/python strategies/soxl_timing.py --refresh   # regenera docs/soxl-data.js
.venv/bin/python strategies/sector_rotation.py          # regenera docs/sector-data.js
.venv/bin/python risk/drawdowns.py --refresh            # ola 2: docs/drawdown-data.js
.venv/bin/python risk/correlations.py                   # ola 2: docs/correlation-data.js
.venv/bin/python risk/vol_premium.py                    # ola 2: docs/vol-data.js
.venv/bin/python tests/test_soxl_timing.py              # tests ola 1
.venv/bin/python valuation/dcf_sensitivity.py           # ola 3: docs/dcf-data.js
.venv/bin/python risk/options_iv.py --refresh           # ola 3: docs/vix-term-data.js
.venv/bin/python risk/kelly_soxl.py                     # ola 3: docs/kelly-data.js
.venv/bin/python tests/test_risk_wave2.py               # tests ola 2
.venv/bin/python tests/test_wave3.py                    # tests ola 3
node tests/validate_wave2.js                            # validación web sin navegador
node tests/validate_wave3.js                            # validación web ola 3
# sitio: abrir docs/index.html o servir docs/ con cualquier servidor estático
```

Ver `AUDIT.md` para comandos exactos, fuente, corte y límites conocidos.

| Folder | Focus |
|---|---|
| `strategies/` | Systematic strategies and honest backtests |
| `risk/` | Volatility, drawdown, VaR, options |
| `valuation/` | DCF sensitivity (illustrative model) |
| `macro/` | Inflation, rates, Banxico / Fed |
| `docs/` | Interactive site (GitHub Pages) |
| `tests/` | Signal-logic + sanity tests |

Specialist analyst definitions live in `agents/`, including an editor/QA
agent that verifies every figure before publication. Nothing is published
without human approval.


## Ola 11: desempleo/recesión, vivienda, sentimiento, deuda de margen

Secciones XLI–XLIV del sitio (riesgos XLV), datos reales FRED +
FINRA consultados 2026-12-13. Solo local, sin push:

- **Desempleo y regla de Sahm (XLI, FRED):** paro 4.0% al 2026-11
  (percentil 18 desde 1948), Sahm −0.03 pp (umbral 0.50),
  solicitudes semanales media 4s 191.8k (percentil 1), nóminas
  +47k/mes (media 3m) contra +63k (12m): enfriamiento sin
  recesión laboral. 14 episodios Sahm ≥0.50 desde 1959, 12 con
  recesión NBER en ±6 meses; falsas alarmas 1976 y 2024. Con
  Sahm en alerta, SPY +12m mediano +15.5% (58 meses solapados).
  Escenario: paro sostenido → Sahm aproximado (JS == Python).
- **Vivienda (XLII, FRED):** inicios 1,309k SAAR al 2026-10
  (+2.8% i.a.), permisos 1,297k (−8.5% i.a.); máximo histórico
  de inicios en 1972-01 (2,494k, no 2006), valle 478k en
  2009-04; hoy −47.5% bajo el pico. Hipoteca 30a 7.23% al
  2026-12-10 → cuota modelo $681/mes por 100k (sin impuestos ni
  seguros). Corr. inicios i.a. vs Δ12m hipoteca −0.40.
- **Sentimiento Michigan (XLIII, FRED UMCSENT):** 48.0 al 2026-10,
  percentil 0.3 desde 1978 (mediana 87.5, mínimo 44.8 en
  2026-05), 15 meses seguidos <60 con paro en 4.0%. Forward
  contrarian descriptivo: sentimiento <60 → SPY +12m mediano
  +20.0% (24 meses solapados); >100 → +11.7%. Corr. con paro
  −0.26: el pesimismo no viene del empleo.
- **Deuda de margen FINRA (XLIV, XLSX público gratuito):** saldo
  deudor $1,360.7 mil M al 2026-11 (+12.1% i.a., −6.4% en 3m,
  −9.4% bajo el máximo de $1,502.1 mil M de 2026-06), efectivo
  libre $427.1 mil M. Nominal sin deflactar ni escalar (límite
  declarado). Corr. i.a. con SPY 0.80; margen creciendo ≥20%
  i.a. → SPY +12m mediano +10.5%, margen cayendo → +16.1%.
- **Notebooks:** `notebooks/recesion_y_vivienda.ipynb` y
  `notebooks/sentimiento_y_margen.ipynb` (sin outputs; celdas en
  tests). **Polish 8:** tira de edición a 28 entradas, foco en
  sliders, readout con altura mínima, print sin tira.
- **Borradores sociales** en `content/drafts/` (recesión/vivienda,
  sentimiento/margen) listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/recession_indicators.py --refresh         # docs/recession-data.js (FRED)
.venv/bin/python macro/housing_starts.py                         # docs/housing-data.js
.venv/bin/python macro/consumer_sentiment.py                     # docs/sentiment-data.js
.venv/bin/python macro/margin_debt.py --refresh                  # docs/margin-data.js (FINRA)
.venv/bin/python tests/test_wave11.py                            # tests ola 11 + notebooks
node tests/validate_wave11.js                                    # validación web ola 11
make test                                                        # todo lo anterior + olas 1-10
```

## Ola 12: prima por plazo, prima de riesgo, small/value, petróleo

Secciones XLV–XLVIII del sitio (riesgos XLIX), datos reales FRED +
Shiller + yfinance consultados 2026-12-13. Solo local, sin push:

- **Prima por plazo y curva (XLV, FRED):** 10a−2a +0.14 pp y
  10a−3m +0.51 pp al 2026-12-11, ya desinvertida. Descomposición
  ACM al 2026-12-04: 10a 5.01% = expectativas 4.11% + prima por
  plazo 0.90% (percentil 58; negativa el 12.8% de los días, mín.
  −0.66% en 2020-08). Episodios de inversión (media mensual <0):
  10a−3m 6 episodios desde 1982, 5 con recesión NBER en 24 meses,
  adelanto mediano 10 meses (rango 1–17); la inversión 2022–2025
  (30 meses invertido, la más larga) es falsa alarma en esa
  ventana, como 1998 en el 10a−2a. Escenario: prima supuesta →
  10a implícito (JS == Python).
- **Prima de riesgo CAPE/Gordon (XLVI, Shiller + FRED + SPY):**
  D/P de SPY 1.075% TTM al 2026-12-11 contra 10a nominal 4.93%
  (real TIPS 2.80%, breakeven 2.13 pp al 2026-12-10). Gordon:
  igualar al bono exige g nominal perpetuo de 3.86%; prima de
  3 pp exige 6.86%. Sin buyback yield (sin fuente gratuita
  verificada) y sin CAPE actual fingido: Shiller se detuvo en
  CAPE 30.8 (2023-09, percentil 95). Quintil caro de 1/CAPE →
  retorno real +10a mediano +4.15% anual; quintil barato +10.64%
  (solapado).
- **Small-cap y value en vivo (XLVII, datos reales):** común
  2000-05→2026-11 mensual. IWM 8.09× vs SPY 8.19×, pero el ratio
  IWM/SPY está −44.7% bajo su pico de 2011-03; IWD/IWF −51.9%
  bajo el de 2006-12 (drawdown relativo −65.3%). Exceso por era:
  2000s IWM−SPY +4.92 pp/año e IWD−IWF +6.59; 2020–2026 −4.96 y
  −2.68. Rodante 3a hoy: IWM −1.85 pp/año (positivo el 40.3% de
  ventanas), IWD +3.49 (30.4%). Mezcla IWM/SPY: más peso, más
  volatilidad, CAGR casi plano (sin costes).
- **Shock petrolero (XLVIII, FRED WTI + datos reales):** WTI
  $84.21 al 2026-12-08 (percentil 83.5, −42.0% vs máximo de
  2008-07). En 22 meses con spike >15% mensual, SPY subió una
  mediana de +3.03% el mismo mes y +15.68% a 12 meses; XLE
  +10.44% el mismo mes (+6.67 pp sobre SPY). Pero en el peor
  decil de meses de SPY, XLE cayó −9.56% mediano (corr. SPY–XLE
  0.57): cubre el petróleo, no la bolsa. 90/10 SPY/XLE CAGR
  8.70% vs SPY 8.44% mensual desde 1999.
- **Notebooks:** `notebooks/prima_plazo_y_riesgo.ipynb` y
  `notebooks/small_value_y_petroleo.ipynb` (sin outputs; celdas
  en tests). **Polish 9:** tira de edición a 32 entradas,
  jerarquía/medida de lectura, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (prima plazo/
  riesgo, small/value/petróleo) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/term_premium_curve.py --refresh   # docs/termp-data.js (FRED)
.venv/bin/python valuation/equity_risk_premium.py --refresh # docs/erp-data.js
.venv/bin/python strategies/small_value_live.py --refresh # docs/smallvalue-data.js
.venv/bin/python macro/oil_shock.py                      # docs/oil-data.js (FRED)
.venv/bin/python tests/test_wave12.py                    # tests ola 12 + notebooks
node tests/validate_wave12.js                            # validación web ola 12
make test                                                # todo lo anterior + olas 1-11
```


## Ola 13: amplitud laboral, SLOOS, equiponderado, cobre/oro

Secciones XLIX–LII del sitio (riesgos LIII), datos reales FRED +
yfinance consultados 2026-12-13. Solo local, sin push:

- **Amplitud laboral (XLIX, FRED):** EPOP 25–54 en 80.7% al
  2026-11 (percentil 94 desde 1948, +0.3 pp sobre feb-2020),
  participación 61.8% (−1.5 pp), quits 2.1% al 2026-10 (−0.9 pp
  bajo el pico de 2021), vacantes 4.6%, salario medio +3.0% i.a.
  y ECI +3.4%. Lead-lag honesto: corr(quits, salario i.a.) 0.63
  contemporánea y 0.81 a 12 meses (ECI: 0.66 y 0.77 a 3T), pero
  JOLTS empieza en 2000, domina el ciclo COVID y el suavizado
  interanual infla el rezago aparente.
- **SLOOS y crédito (L, FRED):** neto +1.7% grandes/medianas al
  2026-10 (percentil 53 desde 1990), +5.1% pequeñas; crédito C&I
  +11.6% i.a. De 6 episodios de endurecimiento ≥20% solo 3
  trajeron recesión NBER en 8 trimestres (1998 y 2022–23 sin
  recesión detrás; 2020 endureció tras el inicio). Donde manda
  es en el crédito: corr. ~0 contemporánea y −0.78 a 4T; con
  neto >30% el crédito i.a. mediano un año después fue −4.5%.
- **Equiponderado RSP vs SPY (LI, datos reales):** común
  2003-05→2026-11 mensual. RSP 11.15× vs SPY 11.59×, ratio
  −24.0% bajo su pico de 2014-06 (drawdown relativo −30.2%);
  exceso por era +2.57 pp/año (2003–09), −0.37 (2010s), −2.50
  (2020–26); rodante 3a hoy −2.55 pp/año (positivo el 44.9% de
  ventanas), último año +6.5%. Sin reversión explotable:
  corr(exceso 12m pasado, forward) 0.06. Mezcla RSP: más peso,
  más vol/DD, CAGR casi plano (sin costes).
- **Cobre/oro vs 10 años (LII, futuros + FRED):** ratio en
  percentil 6.0 desde 2000-09, +22.3% en 12 meses, 10a 4.97%
  (media mensual). Corr. de cambios 12m 0.50 contemporánea,
  pero forward los buckets apenas separan (mediana +0.10 pp tras
  subida >20%) y el 42.1% de las subidas fuertes fueron falsas
  señales; en 2020–26 la corr. de niveles es −0.38. Coincide
  con el ciclo, no lo predice. Oro LBMA en FRED no responde
  (verificado): GC=F continuo etiquetado.
- **Notebooks:** `notebooks/amplitud_laboral_y_sloos.ipynb` y
  `notebooks/equiponderado_y_cobre_oro.ipynb` (sin outputs;
  celdas en tests). **Polish 10:** tira de edición a 36 entradas,
  tablas con primera columna sin partir, reduced-motion, print
  sin tira.
- **Borradores sociales** en `content/drafts/` (amplitud/SLOOS,
  equiponderado/cobre-oro) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/labor_breadth.py --refresh        # docs/labor-data.js (FRED)
.venv/bin/python macro/sloos_credit.py                   # docs/sloos-data.js
.venv/bin/python strategies/equal_weight_concentration.py --refresh # docs/equalweight-data.js
.venv/bin/python macro/copper_gold_ratio.py              # docs/coppergold-data.js
.venv/bin/python tests/test_wave13.py                    # tests ola 13 + notebooks
node tests/validate_wave13.js                            # validación web ola 13
make test                                                # todo lo anterior + olas 1-12
```

## Ola 14: hogares, manufactura sin ISM, carry del peso, VVIX/SKEW

Secciones LIV–LVII del sitio (riesgos LVIII), datos reales FRED +
yfinance consultados 2026-12-13. Solo local, sin push:

- **Balance de hogares (LIV, FRED):** TDSP 11.11% del ingreso
  disponible al 2026-04 (percentil 22 desde 2005; máx. 15.85% en
  2007-10), MDSP 5.83%, deuda/PIB 67.6% (percentil 2), hipoteca/
  ingreso 58.4% contra 99.9% en 2007-07. Morosidad hipotecaria
  1.81% y tarjetas 2.62% al 2026-07 (percentiles 19/28). Timing
  honesto: el pico de morosidad hipotecaria llegó tras el inicio
  de la recesión en 2 de 3 casos desde 1991 (GFC: 3.68% al inicio
  → 11.48% ocho trimestres después); buckets de tarjetas no
  monótonos (el extremo son 5 trimestres de la GFC).
- **Manufactura sin ISM (LV, FRED):** NAPM retirado de FRED
  (verificado), proxies IPMAN +1.97% i.a. al 2026-10 (percentil
  48), TCU 76.8% (percentil 22), pedidos duraderos +10.5% i.a.
  (media 3m). Corr. IPMAN–SPY 0.54 contemporánea a 12m y −0.05
  forward; máxima a rezago −3 meses (SPY adelanta). Bucket de
  contracción (<−5%): SPY +12m mediano +20.6% (25 meses
  solapados) contra +13.4% en expansión. Sin EPS fingido.
- **Carry del peso (LVI, FRED + yfinance):** diferencial 3m
  2.69 pp al 2026-10 (MX 6.81%, US 4.12%; percentil 5 desde
  1997, mediana 5.57 pp), USDMXN 19.73. Desde 1997-03: 3.12×,
  CAGR 3.92%, vol 10.7%, DD −33.4%, peor mes −16.79% (2020-03),
  asimetría −1.18; diferencial +199.5 puntos log, FX −85.8.
  Corr. con SPY 0.57 y carry mediano −3.37% en el peor decil de
  SPY: no diversifica (enlace sección XVIII). Interbancario
  OCDE, no TIIE/Cetes; sin costes.
- **VVIX/SKEW (LVII, yfinance):** VVIX 106.25 (percentil 80
  desde 2007) y SKEW 140.92 (percentil 90 desde 1990), VIX
  23.25 al 2026-12-11: cola cara. Forward casi nulo:
  corr(VVIX, SPY +6m) 0.16, corr(SKEW) 0.05; buckets apenas
  separan el retorno, aunque la peor caída mediana en 6m es más
  profunda en el extremo VVIX >120 (−6.5%, 13 meses).
- **Notebooks:** `notebooks/balance_hogar_y_manufactura.ipynb`
  y `notebooks/carry_mxn_y_colas.ipynb` (sin outputs; celdas en
  tests). **Polish 11:** tira de edición a 40 entradas, primeras
  columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (hogares/
  manufactura, carry/colas) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/household_balance_sheet.py --refresh # docs/household-data.js (FRED)
.venv/bin/python macro/manufacturing_cycle.py --refresh     # docs/manufacturing-data.js
.venv/bin/python macro/mxn_carry.py                         # docs/mxncarry-data.js
.venv/bin/python risk/vol_of_vol_skew.py                    # docs/tailhedge-data.js
.venv/bin/python tests/test_wave14.py                       # tests ola 14 + notebooks
node tests/validate_wave14.js                               # validación web ola 14
make test                                                   # todo lo anterior + olas 1-13
```

**Aviso:** análisis y educación únicamente — no es asesoramiento de
inversión ni recomendación de compra o venta. Rentabilidad pasada no
garantiza rentabilidad futura. SOXL es un ETF apalancado 3x diario;
aplica el decay de los ETF apalancados.

## Ola 15: fiscal, comercio/pass-through, energía limpia, bono-acción

Secciones LIX–LXII del sitio (riesgos LXIII), datos reales FRED +
yfinance consultados 2026-12-13. Solo local, sin push:

- **Sostenibilidad fiscal (LIX, FRED):** deuda federal total
  121.19% del PIB al 2026-04 (percentil 97 desde 1966; máx. 132.66%
  en 2020-04), déficit 5.75% del PIB en 2025 (media 7.01% desde
  2021 contra 3.45% en 2015–2019), intereses 21.79% de los ingresos
  y 4.02% del PIB (+8.8 pp de ingresos en 5 años); déficit primario
  proxy 1.81% del PIB: más de la mitad del déficit ya es interés.
  Sensibilidad aritmética etiquetada: +1 pp en el tipo medio con
  repricing completo = +1.21% del PIB/año e intereses/ingresos
  28.94% (cota superior; ignora vencimientos/Fed/crecimiento).
- **Comercio y pass-through (LX, FRED):** balanza bienes+servicios
  −120.3 mil M USD al 2026-10, −921.7 mil M en 12 meses, −3.61% del
  PIB (mediana −2.74%); importaciones +25.7% i.a. (media 3m) contra
  exportaciones +10.5%. Precios de importación +8.1% i.a. al 2026-09
  (percentil 87) vs IPC 3.73%. Corr. interanual máxima a 1 mes de
  rezago (0.666; contemporánea 0.655, ~0 a 12m) y pendiente de
  regresión 0.174 contemporánea / 0.126 a 6m: traslado parcial y
  rápido, coincide más que adelanta (dólar en XXXVII). Oct-2025 sin
  dato IR/IPC en FRED, declarado.
- **Energía limpia vs XLE (LXI, yfinance):** bloque común
  2008-06→2026-11 mensual. XLE 2.497× (CAGR 5.09%, DD −64.0%) contra
  ICLN 0.426× (−4.53%, DD −86.2%) y TAN 0.195× (−8.48%, DD −94.1%);
  SPY 7.981×. ICLN/XLE −86.2% bajo su pico de 2021-01, TAN/XLE
  −93.5%. Eras: 2020–2021 TAN +58.2% anualizado; 2022–2026 XLE
  +21.8% contra ICLN −5.8%. Mezcla XLE/cesta limpia: más limpia,
  menos CAGR en todo el rango (50% → 0.97% CAGR, DD −66.5%), sin
  costes. Proxies cotizados, no transición física.
- **Correlación bono-acción (LXII, yfinance + FRED IPC):** SPY-IEF
  mensual 2002-08→2026-11 (291 meses), régimen de la sección XXXVI.
  Corr. −0.303 con inflación 2–4% (141 meses) contra +0.636 con
  >6% (16 meses, casi solo 2021–2023), donde el 60/40 rindió −8.9%
  anualizado con vol 15.6% (en 2–4%: +8.6%, vol 7.7%). Rodante 36m
  hoy +0.34 (percentil 83, mediana −0.25) con inflación 3.73%: la
  ventana arrastra 2022. Forward paradójico: tras corr. >+0.3 el
  60/40 +12m mediano fue +13.6% (rebote post-2022, solapado).
- **Notebooks:** `notebooks/fiscal_y_comercio.ipynb` y
  `notebooks/energia_limpia_y_correlacion.ipynb` (sin outputs;
  celdas en tests). **Polish 12:** tira de edición a 44 entradas,
  primeras columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (fiscal/comercio,
  energía limpia/correlación) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/fiscal_sustainability.py --refresh    # docs/fiscal-data.js (FRED)
.venv/bin/python macro/trade_import_prices.py                # docs/trade-data.js
.venv/bin/python strategies/clean_energy_relative.py --refresh # docs/cleanenergy-data.js
.venv/bin/python risk/bond_equity_correlation.py             # docs/bondequity-data.js
.venv/bin/python tests/test_wave15.py                        # tests ola 15 + notebooks
node tests/validate_wave15.js                                # validación web ola 15
make test                                                    # todo lo anterior + olas 1-14
```

## Ola 16: productividad, liquidez, asequibilidad, rendimientos DE/JP

Secciones LXIV–LXVII del sitio (riesgos LXVIII), datos reales FRED +
yfinance consultados 2026-12-13. Solo local, sin push:

- **Productividad y coste laboral (LXIV, FRED):** productividad
  +2.39% i.a. al 2026Q3 (CAGR 5a 1.92%), compensación real +0.73%
  y coste laboral unitario +1.77% (percentil 40) frente a IPC
  trimestral 4.25%. Desde 1947 productividad 5.5× contra
  compensación real 3.21×: ratio 58.5 (1973: 94.4), con deflactores
  distintos declarados. Corr. ULC–IPC 0.811 contemporánea, máxima
  en rezago 0: coincide, no adelanta. ULC >4% → IPC +4T mediano
  5.6%. Escenario identidad compensación − productividad.
- **Dinero y liquidez (LXV, FRED + SPY):** M2 +5.89% i.a. al
  2026-10 (máx. +26.8% en 2021-02 con redefinición 2020, mín.
  −4.7% en 2023-04), balance Fed 6.74 billones USD (−24.6% bajo el
  pico de 2022-04; 0.89 en 2007), reservas 2.99 billones y repo
  inverso casi vacío (0.38 mil M vs pico 2.55 billones). Corr.
  M2–SPY −0.02 contemporánea y −0.08 forward; balance–SPY −0.43
  contemporánea y +0.23 forward: la liquidez llega con la crisis,
  no la anticipa. Bucket QT (balance <−5% i.a.) SPY +12m mediano
  +16.8% (45 meses solapados); M2 >10% solo +6.6%.
- **Asequibilidad vivienda (LXVI, FRED):** precio mediano vivienda
  nueva / ingreso mediano = 4.75 años en 2025 (percentil 60 desde
  1984, mediana 4.67, máx. 5.85 en 2022, 5.29 en 2006; ingreso en
  dólares constantes pasado a nominal con IPC). Case-Shiller
  +2.1% i.a. contra ingreso disponible +5.51%; en real +7.8% sobre
  el pico de 2006. Alquiler IPC +3.03% vs OER +3.54% (brecha
  −0.51 pp); corr. interanual 0.89 con máximo contemporáneo: el
  suavizado BLS borra el rezago en interanual y el bucket de
  brecha >1 pp no es monótono.
- **Rendimientos internacionales (LXVII, FRED/OCDE):** 10a US
  5.13%, DE 3.42%, JP 2.75% al 2026-10; diferenciales US−DE
  1.71 pp (percentil 76) y US−JP 2.38 pp. Cubierto a USD
  (paridad cubierta aprox.): Bund ≈4.90% (−0.23 pp vs Treasury,
  pickup 1.49 pp) y JGB ≈5.31% (+0.32 pp, base 2026-09 por rezago
  del corto JP). Diferencial >2 pp (DE) se cerró una mediana de
  −0.43 pp a 12m; corr. cambios 12m DE–US 0.601, JP–US 0.526.
- **Notebooks:** `notebooks/productividad_y_liquidez.ipynb` y
  `notebooks/asequibilidad_y_rendimientos.ipynb` (sin outputs;
  celdas en tests). **Polish 13:** tira de edición a 48 entradas,
  primeras columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (productividad/
  liquidez, asequibilidad/rendimientos) listos para aprobación;
  nada publicado.

```bash
.venv/bin/python macro/productivity_unit_labor.py --refresh # docs/productivity-data.js (FRED)
.venv/bin/python macro/money_liquidity.py --refresh         # docs/liquidity-data.js
.venv/bin/python macro/housing_affordability.py             # docs/affordability-data.js
.venv/bin/python macro/international_yields.py              # docs/intlyields-data.js
.venv/bin/python tests/test_wave16.py                       # tests ola 16 + notebooks
node tests/validate_wave16.js                               # validación web ola 16
make test                                                   # todo lo anterior + olas 1-15
```

## Ola 17: crédito al consumo, beneficios, deuda emergente, bitcoin

Secciones LXIX–LXXII del sitio (riesgos LXXIII), datos reales FRED +
yfinance consultados 2026-12-13. Solo local, sin push:

- **Crédito al consumo (LXIX, FRED):** total 5.224 billones USD al
  2026-10 (revolving 1.361, +3.36% i.a., percentil 32 desde 1990;
  no revolving 3.863, +2.67%), 21.33% del ingreso disponible
  (máx. 25.72% en 2015, 25.63% en 2019). Proxies trimestrales al
  último dato FRED (2024Q4, declarado): estudiantil 1.777
  billones (48.7% del no revolving) y vehículo 1.569 (43.0%).
  Morosidad tarjetas 2.62% (máx. 4.85% en 2009); corr. crecimiento
  revolving–morosidad 0.078 contemporánea y máxima 0.558 a 10
  trimestres: llega tarde (enlace sección LIV). REVOLSL se
  redefinió en 1977 (×2.1): crecimiento desde 1990.
- **Beneficios corporativos (LXX, FRED + SPY):** cuota tras
  impuestos CPATAX/GDI 12.12% al 2026Q3, máximo desde 1947
  (mediana 6.61%; 1970: 5.12%, 2019: 10.08%); CP 4.419 billones
  SAAR +23.08% i.a. vs PIB +6.02%; CP/PIB 13.37%, también máximo.
  Forward honesto: corr. cuota–SPY +4T 0.143 y bucket >10% SPY
  +4T mediano +15.99% (solapado, era SPY): cuota alta no adelanta
  bolsa mala; reversión débil (corr. con cambio +12T −0.208).
  No es margen S&P 500; CP−CPATAX no es el impuesto (ajustes).
- **Deuda emergente (LXXI, datos reales):** común desde 2010-07,
  196 meses. EMB CAGR 3.76%/vol 9.14%/DD mensual −26.7% contra
  EMLC 0.84%/11.08%/−31.1%: −2.92 pp/año por asumir divisa. Beta
  mensual al dólar (UUP) EMLC −1.105 (corr. −0.701) vs EMB −0.665;
  dólar >+2% en el mes: EMLC mediano −2.45%, positivo 10% de
  meses. 2020–2022 cayeron ambos (tipos US). Sin yield publicado.
- **Bitcoin vol/correlación (LXXII, datos reales):** BTC en
  sesiones QQQ desde 2014-09-17; al 2026-12-11 −62.4% vs ATH
  2025-10-06 y sin recuperar, vol90 51.6% (mediana 58.7%, máx.
  120.6% en 2018), corr90 QQQ 0.466 vs mediana 0.187 (antes de
  2020 ≈0). Vol >90% → BTC +90s mediano −10.9%; vol <40% →
  +28.4% (solapado). Episodios: −83.0% tardó 1,078 días en
  recuperar; −76.6%, 847 días; actual abierto (−63.6% valle).
- **Notebooks:** `notebooks/credito_consumo_y_beneficios.ipynb` y
  `notebooks/deuda_emergente_y_bitcoin.ipynb` (sin outputs;
  celdas en tests). **Polish 14:** tira de edición a 52 entradas,
  primeras columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (crédito/
  beneficios, emergente/bitcoin) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/consumer_credit.py --refresh    # docs/consumercredit-data.js (FRED)
.venv/bin/python macro/corporate_profits.py            # docs/corpprofits-data.js
.venv/bin/python macro/em_debt_currency.py             # docs/emdebt-data.js
.venv/bin/python risk/crypto_vol_regimes.py            # docs/cryptovol-data.js
.venv/bin/python tests/test_wave17.py                  # tests ola 17 + notebooks
node tests/validate_wave17.js                          # validación web ola 17
make test                                              # todo lo anterior + olas 1-16
```

## Ola 18: ahorro, inventarios, municipales, high yield vs IG

Secciones LXXIV–LXXVII del sitio (riesgos LXXVIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push:

- **Ahorro personal (LXXIV, FRED):** tasa 4,1% al 2026-10
  (percentil 9 desde 1959; mediana 8,2%; máximo 31,8% en
  2020-04), ingreso disponible real +1,6% i.a. (mediana 3,2%).
  «Excedente» como aritmética etiquetada contra la tasa media de
  2019 (7,3%): pico 2,22 billones USD en 2021-09, hoy ~0,01 —
  con esa base el colchón se agotó. Corr. tasa con ingreso real
  +12m −0,06: ahorrar poco no anuncia ingreso débil.
- **Inventarios (LXXV, FRED):** ISRATIO 1,33 meses de ventas al
  2026-09 (percentil 34 desde 1992; −6,3% i.a.), manufactura
  1,46, minorista 1,35, inventarios 2,87 billones USD; IPMAN
  +1,0% i.a. Ratio medio en recesión 1,39 vs expansión 1,37: el
  nivel no avisa. Cambio del ratio vs IPMAN corr. −0,58
  contemporánea (mínima −0,61 a 1 mes): coincide, no adelanta.
  Bucket ratio subiendo >3% i.a.: IPMAN +6m mediano −0,3% y
  16% de meses en recesión (solo 3 recesiones en muestra).
- **Municipales (LXXVI, datos reales):** desde 2007-09 MUB CAGR
  3,0% (vol 5,3%, DD mensual −11,6%) vs AGG 2,9% (vol 4,7%, DD
  −17,1%) antes de impuestos. Yield de distribución TTM (no
  SEC/YTM) MUB 3,4% vs AGG 4,2%: tramo federal de equilibrio
  19% (aritmética con tramo supuesto; al 22% el equivalente de
  MUB es 4,3% y AGG deja 3,2% tras impuesto). Sin impuesto
  estatal/AMT/NIIT; duración y crédito difieren.
- **High yield vs IG (LXXVII, datos reales + FRED OAS):** desde
  2007-04 HYG CAGR 4,7% vs LQD 3,8%. Descomposición proxy:
  HYG carry realizado +6,2% anual y precio −1,1%; LQD carry
  +3,9% y precio +0,2%. Beta a IEF: LQD 0,79 vs HYG 0,13 (el IG
  es duración con spread; HY corr. SPY 0,73). Exceso HYG−LQD
  +1,0% anual, +3,1% tras retirar el factor IEF (proxy
  empírico, no duración publicada). OAS al 2026-12-10: HY
  3,8%, IG 1,0% (historia FRED descargable solo desde 2023-12).
- **Notebooks:** `notebooks/ahorro_e_inventarios.ipynb` y
  `notebooks/municipales_y_high_yield.ipynb` (sin outputs;
  celdas en tests). **Polish 15:** tira de edición a 56
  entradas, primeras columnas sin partir, reduced-motion,
  print sin tira.
- **Borradores sociales** en `content/drafts/` (ahorro/
  inventarios, municipales/high yield) listos para aprobación;
  nada publicado.

```bash
.venv/bin/python macro/personal_savings.py --refresh   # docs/savings-data.js (FRED)
.venv/bin/python macro/inventories_cycle.py            # docs/inventories-data.js
.venv/bin/python strategies/municipal_bonds.py --refresh  # docs/muni-data.js
.venv/bin/python risk/high_yield_vs_ig.py              # docs/highyield-data.js
.venv/bin/python tests/test_wave18.py                  # tests ola 18 + notebooks
node tests/validate_wave18.js                          # validación web ola 18
make test                                              # todo lo anterior + olas 1-17
```

## Ola 19: condiciones NFCI, Phillips salarial, mineras de oro, SCHD vs SPY

Secciones LXXIX–LXXXII del sitio (riesgos LXXXIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push:

- **Condiciones financieras NFCI (LXXIX, FRED):** NFCI −0,422 al
  2026-12-04 (percentil 47 desde 1971; ANFCI −0,455, crédito
  +0,007 percentil 61). Como señal de bolsa es débil: corr. con
  SPY +12 meses −0,041 y buckets no monótonos (muy flojo +13,3%
  mediano, restrictivo 0–0,5 −5,0% con solo 12 meses en era SPY,
  muy restrictivo +11,7% por rebote). Donde ordena es recesión:
  NFCI >0,5 → recesión en +12 meses el 67,5% de los meses desde
  1971, contra 7,2% con NFCI <−0,5. El tipo real TIPS ya era la
  sección XXXI; el NFCI es más ancho.
- **Phillips salarial (LXXX, FRED):** paro 4,0% al 2026-11, ECI
  +3,37% i.a. (2026-07, mediana 2,84%, máximo 5,11% en 2022),
  salario medio +2,97% contra IPC +3,73% (real −0,76%).
  Pendiente ECI estable: −0,222 (2002–2019) y −0,249 (2020–corte)
  con intercepto 3,99 → 4,95; la del salario medio se rompió
  (−0,161 → +0,188, composición). Con paro <4% ECI mediano
  +4,10%; con paro >6%, +1,98%. Enlace con amplitud laboral
  (XLIX): quits adelantaba; aquí el nivel de paro ordena.
- **Mineras de oro GDX vs GLD (LXXXI, datos reales):** bloque
  común 2006-05→2026-11 mensual. GDX 2,37× CAGR 4,29% vol 38,0%
  DD mensual −77,5%; GLD 5,17× CAGR 8,34% vol 17,5%. Beta mensual
  a GLD 1,809 (rodante 36m 1,753, mediana 1,967; contra GC=F
  1,822), captura bajista mediana −6,84% contra −2,43% del oro,
  ratio GDX/GLD 0,457 con drawdown relativo −79,1%. Amplifica el
  mes, decae en la década; 2023–corte sí apalancó (+152% vs +85%).
- **SCHD vs SPY (LXXXII, datos reales):** bloque común
  2011-10→2026-11 mensual. SCHD 6,70× CAGR 13,44% vol 13,8% DD
  −21,5%; SPY 7,58× 14,38%; VIG 6,18× 12,83%. Yield de
  distribución 3,11% contra 1,08% (VIG 1,53%) y distribución por
  acción +10,6% anual 2015–2025 contra +5,6%. Beta rodante 36m
  0,450, mínimo histórico (mediana 0,892): ganó en 2020–2022
  (+47,1% vs +24,7%) y se quedó atrás desde 2023 (+58,0% vs
  +89,0%). Mezcla 50/50: CAGR 14,00%, vol 13,17%, DD −20,5%
  (sin costes).
- **Notebooks:** `notebooks/condiciones_y_phillips.ipynb` y
  `notebooks/mineras_y_schd.ipynb` (sin outputs; celdas en
  tests). **Polish 16:** tira de edición a 60 entradas,
  nav/índice, riesgos renumerados a LXXXIII, primeras columnas
  sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/`
  (condiciones/Phillips, mineras/SCHD) listos para aprobación;
  nada publicado.

```bash
.venv/bin/python macro/financial_conditions.py --refresh  # docs/nfci-data.js (FRED)
.venv/bin/python macro/wage_phillips.py                   # docs/phillips-data.js
.venv/bin/python risk/gold_miners.py --refresh            # docs/goldminers-data.js
.venv/bin/python strategies/dividend_growth.py            # docs/divgrowth-data.js
.venv/bin/python tests/test_wave19.py                     # tests ola 19 + notebooks
node tests/validate_wave19.js                             # validación web ola 19
make test                                                 # todo lo anterior + olas 1-18
```

## Ola 20: PIB/GDPNow, Michigan, XLF/XLK ante tipos, cuota de letras

Secciones LXXXIV–LXXXVII del sitio (riesgos LXXXVIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push:

- **PIB real y GDPNow (LXXXIV, FRED):** PIB +4,3% anualizado en el
  trimestre de 2026-07 (+2,29% i.a., percentil 32) y GDPNow +1,51%
  para el trimestre en curso (2026-10); proxies INDPRO +1,66% i.a.
  y empleo +0,48% i.a. Precisión del nowcast contra el realizado
  revisado: MAE 1,38 pp en 61 trimestres (1,27 sin 2020T1–T3,
  sesgo +0,25 pp). Regímenes con rezago 1T: SPY +4T mediano
  +15,5% tras contracción (7 trimestres era SPY), +16,0% débil,
  +14,9% normal y +11,4% fuerte — corr. −0,14: el dato llega
  tarde a la bolsa.
- **Expectativas Michigan (LXXXV, FRED MICH):** espera 4,7% a un
  año al 2026-10 (percentil 86,9 desde 1978, mediana 3,1%) contra
  IPC 3,73% y núcleo 2,93%. Sesgo histórico −0,11 pp y MAE
  1,29 pp en 574 meses; corr. con el realizado +12m 0,77 contra
  0,90 con el IPC del momento: extrapola. Bucket 4–5%: realizado
  mediano 3,59% (error mediano −0,96 pp); bucket >5%: realizado
  9,7% (era de inflación alta). Breakevens TIPS ya eran la XXXI.
- **XLF vs XLK ante tipos (LXXXVI, datos reales + FRED):** bloque
  común 1998-12→2026-11 mensual. XLF 5,10× CAGR 6,01% contra XLK
  13,37× 9,73%; ratio relativo 0,382 tras pico 2,573 en 2006.
  Beta relativo a Δ10a +1,257%/pp completa pero −1,912 rodante
  36m y corr. 0,042: se rompe por era (−3,77 en 1999–2007,
  +11,79 en 2020–2022, −0,90 desde 2023). Solo en meses de subida
  >0,25 pp el relativo mediano fue +1,54%. Sin beneficios
  sectoriales fingidos.
- **Cuota de letras y escalera (LXXXVII, FRED Z.1 + datos
  reales):** letras 7,12 billones USD, 22,51% de la deuda
  negociable (31,62 billones) al 2026-07, percentil 33 desde
  1945 (máx. 45,81% en 1975, mín. 10,58% en 2015; mediana de era
  2008–2019: 14,73%). Buckets cuota -> TLT−SHY +4T no monótonos
  (+3,89% con cuota <15%, −7,86% con 15–20%). Escalera desde
  2002: SHY CAGR 1,97%, IEF 3,44%, TLT 3,45% con vol 13,5% y DD
  mensual −47,6%; carry proxy TLT +3,45% anual y precio +0,62%.
  Sin serie de buyback verificada: se mide la cuota, no la recompra.
- **Notebooks:** `notebooks/pib_y_michigan.ipynb` y
  `notebooks/bancos_tecnologia_y_letras.ipynb` (sin outputs;
  celdas en tests). **Polish 17:** tira de edición a 64 entradas,
  nav/índice, riesgos renumerados a LXXXVIII, primeras columnas
  sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (PIB/Michigan,
  bancos/letras) listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/gdp_nowcast_regimes.py --refresh  # docs/gdpnow-data.js (FRED)
.venv/bin/python macro/michigan_expectations.py          # docs/michigan-data.js
.venv/bin/python strategies/xlf_xlk_rates.py --refresh   # docs/sectorrates-data.js
.venv/bin/python macro/treasury_bill_share.py            # docs/billshare-data.js
.venv/bin/python tests/test_wave20.py                    # tests ola 20 + notebooks
node tests/validate_wave20.js                            # validación web ola 20
make test                                                # todo lo anterior + olas 1-19
```

## Ola 21: grupo de control/PCE, confianza sin NFIB, XLU ante tipos, VYMI vs VXUS

Secciones LXXXIX–XCII del sitio (riesgos XCIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push:

- **Ventas grupo de control vs PCE (LXXXIX, FRED):** control
  403,2 mil M USD al 2026-09, +0,53% m/m, +7,62% anualizado a
  3 meses, +5,52% i.a. (percentil 71); PCE +6,44% nominal y
  +2,50% real aprox. i.a. al 2026-10, servicios 68,8% del gasto.
  Coincide (corr. i.a. 0,69) pero no adelanta (corr. 0,03 con el
  PCE real +3m); el régimen ordena recesión (36,1% de cuota tras
  contracción contra 5,1% tras crecimiento fuerte). Gasolina
  +27,2% i.a. mueve el titular minorista, no el control.
- **Confianza empresarial sin NFIB (XC, FRED, pivote declarado):**
  OPTIMISM/NFIB/SBOI no existen en FRED y la OCDE terminó en
  2024-01; proxy manufacturero Filadelfia +6,3 (percentil 39,7) y
  Empire State +7,8 al 2026-11, media +7,0, corr. 0,70. Buckets
  monótonos: producción +6m +0,22% anualizada y recesión 58,7%
  en contracción contra +3,54% y 3,3% en fuerte; SPY +6m rinde
  más tras el pesimismo (+10,06%). No es pequeña empresa ni CEO.
- **XLU proxy de bono (XCI, datos reales + FRED):** bloque común
  2002-07→2026-11. XLU 9,766× CAGR 9,82% contra SPY 12,488×
  10,93% y TLT 2,283× 3,45%. Beta a Δ10a −2,755%/pp (rodante
  −5,207; TLT −12,691, SPY +1,587): signo de bono, tamaño de
  defensiva; por era −7,297 en 2023–corte. Yield de distribución
  2,90% contra SPY 1,08%, 10a media mensual 4,97%.
- **VYMI vs VXUS (XCII, datos reales):** desde 2016-03, sin GFC.
  VYMI 2,812× CAGR 10,18% contra VXUS 2,429× 8,67% (SPY 4,219×
  14,45%); yield de distribución 3,87% contra 2,54% sin trampa en
  esta década: solo precio 1,827× contra 1,783× y distribución
  +5,57% anual 2017→2025. Peaje: DD mensual −30,1%, peor mes
  −19,14%, beta a VXUS 0,95, exceso 36m +12,14%. Sin retenciones.
- **Notebooks:** `notebooks/ventas_pce_y_confianza.ipynb` y
  `notebooks/utilities_y_dividendo_internacional.ipynb` (sin
  outputs; celdas en tests). **Polish 18:** tira de edición a 68
  entradas, nav/índice, riesgos renumerados a XCIII, primeras
  columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (ventas/confianza,
  utilities/VYMI) listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/retail_control_pce.py --refresh       # docs/retailpce-data.js (FRED)
.venv/bin/python macro/business_confidence_proxy.py          # docs/bizconf-data.js
.venv/bin/python strategies/utilities_bond_proxy.py --refresh # docs/utilities-data.js
.venv/bin/python strategies/intl_dividend_yield_trap.py      # docs/intlyield-data.js
.venv/bin/python tests/test_wave21.py                        # tests ola 21 + notebooks
node tests/validate_wave21.js                                # validación web ola 21
make test                                                    # todo lo anterior + olas 1-20
```


## Ola 22: JOLTS, amplitud de inflación, PAVE/IGF, MTUM vs QUAL

Secciones XCIV–XCVII del sitio (riesgos XCVIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push:

- **Rotación laboral JOLTS (XCIV, FRED):** contratación 5.365k
  (3,4%, percentil 31,5) y despidos 1.567k (1,0%, percentil
  12,2) al 2026-10, 3,42 contrataciones por despido, paro 4,0%
  al 2026-11: congelación, no ruptura. La contratación fría no
  ordena el paro (Δ +6m mediano −0,3 pp, corr. −0,06); el bucket
  caliente concentra más recesión posterior (31,6% contra 11,8%
  en frío). El despido es el termómetro (corr. con paro 0,31).
- **Amplitud de la inflación (XCV, FRED):** 6/8 componentes del
  IPC >3% i.a. al 2026-11 (75%, percentil 97,5 desde 1994),
  mediana 3,71%, IPC 3,73% contra subyacente 2,93%, mediano
  3,49%, sticky 3,22% y trimmed PCE 2,37%. Energía +14,07%
  lidera, medicina +1,62% frena. Amplitud generalizada precedió
  bajadas del IPC (−3,47 pp mediano a 12m): reversión tras
  shock. Proxy sin ponderar de componentes solapados; CPICOMSL
  no existe en FRED (verificado).
- **Infraestructura PAVE/IGF (XCVI, datos reales + FRED):**
  bloque común 2017-03→2026-11. PAVE 3,776× CAGR 14,73% contra
  IGF 2,07× 7,82% y SPY 3,604× 14,18%, con vol 22,67%, beta a
  SPY 1,25 y DD mensual −30,9%. Beta a Δ10a inestable: PAVE
  +0,31%/pp completa, −1,918 rodante, −4,028 en 2023–corte; IGF
  −2,335. Yield dist. PAVE 0,84%, IGF 2,99%. IGF largo desde
  2007: CAGR 4,70%, DD −53,2% con GFC.
- **Momentum vs calidad en vivo (XCVII, datos reales):** desde
  2013-07, sin GFC. MTUM 5,573× CAGR 13,75% contra QUAL 5,262×
  13,26% y SPY 5,431× 13,53%; corr. MTUM-QUAL 0,818 y betas a
  SPY 0,998/0,990: misma beta, distinto nombre. Captura MTUM
  0,961/0,873 (subida/bajada), QUAL 0,979/0,973; exceso 36m
  +11,32%; en 2023–corte ambos +86,0% contra SPY +89,0%.
- **Notebooks:** `notebooks/jolts_y_amplitud_inflacion.ipynb` y
  `notebooks/infraestructura_y_momentum_calidad.ipynb` (sin
  outputs; celdas en tests). **Polish 19:** tira de edición a 72
  entradas, nav/índice, riesgos renumerados a XCVIII, primeras
  columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (JOLTS/amplitud,
  infraestructura/momentum-calidad) listos para aprobación;
  nada publicado.

```bash
.venv/bin/python macro/labor_turnover_jolts.py --refresh   # docs/jolts-data.js (FRED)
.venv/bin/python macro/inflation_breadth.py                # docs/breadth-data.js
.venv/bin/python strategies/infrastructure_rates.py --refresh # docs/infra-data.js
.venv/bin/python strategies/momentum_quality_live.py       # docs/momqual-data.js
.venv/bin/python tests/test_wave22.py                      # tests ola 22 + notebooks
node tests/validate_wave22.js                              # validación web ola 22
make test                                                  # todo lo anterior + olas 1-21
```



## Ola 23: pedidos core de capex, pipeline PPI, defensa ITA/XAR, baja volatilidad USMV/SPLV

Secciones XCIX–CII del sitio (riesgos CIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push.
Pivotes declarados: DGORDER ya fue proxy en la LV (manda el
core capex NEWORDER/ANDEVS) y alquiler/OER ya se cubrió en la
LXVI (C es pipeline PPI); WPUFD49104 no existe con ese id en
FRED y PPIFGS terminó en 2015:

- **Pedidos core de capex (XCIX, FRED):** NEWORDER 89.477 M USD
  al 2026-10, +14,27% i.a. media 3m (percentil 96,8 desde
  1993, máximo nominal), envíos ANDEVS +8,34%, duraderos
  DGORDER +10,52%, brecha pedidos-envíos +5,92 pp. La bolsa
  adelanta: corr. contemporánea 0,496, máxima con SPY 4 meses
  antes (0,602), forward 12m −0,009; bucket plano SPY +12m
  mediano +18,39% contra boom +13,51% (recesión en 12m 5,2%
  en boom). Nominal sin deflactar.
- **Pipeline PPI (C, FRED):** PPI commodities +12,79% i.a. al
  2026-10 (percentil 90,0), demanda final +6,52%, sin
  alimentos ni energía +5,04%, IPC +4,08% ese mes (+3,73% al
  2026-11, subyacente +2,93%): brecha PPI-IPC +8,71 pp. Corr.
  contemporánea 0,756, mejor rezago +1 mes (0,77); bucket
  shock (>6%, 180 meses) IPC +12m mediano 5,90% con cambio
  −0,91 pp: nivel alto, reversión. Demanda final-subyacente
  corr. 0,695 desde 2010.
- **Defensa ITA/XAR (CI, datos reales + FRED):** bloque común
  2011-09→2026-11, 182 meses, sin GFC. ITA 9,262× CAGR 15,81%
  (vol 18,98%, DD mensual −37,0%) contra XAR 10,59× 16,83% y
  SPY 8,411× 15,07%; betas a SPY 0,977/1,092, captura ITA
  0,958/0,787. Beta a Δ10a ITA +3,015%/pp completa, −4,64
  rodante, −5,43 en 2023–corte; XAR +1,763. Yield dist. ITA
  0,26%, XAR 0,18%. ITA largo desde 2006-05 en Yahoo: CAGR
  12,42%, DD −53,8% con GFC.
- **Baja volatilidad USMV/SPLV (CII, datos reales):** desde
  2011-10, 181 meses, sin GFC. USMV 5,208× CAGR 11,56% vol
  11,16% DD −19,1% contra SPLV 4,37× 10,27% vol 11,86% y SPY
  7,583× 14,38% vol 13,84% DD −23,9%: menos vol (ratio 0,806)
  pagando 2,82 pp de CAGR. Betas 0,683/0,611, captura USMV
  0,727/0,638 y SPLV 0,638/0,534; peor decil SPY mediano
  −6,01% contra USMV −4,13%; exceso 36m −15,63%.
- **Notebooks:** `notebooks/capex_y_pipeline_ppi.ipynb` y
  `notebooks/defensa_y_baja_volatilidad.ipynb` (sin outputs;
  celdas en tests). **Polish 20:** tira de edición a 76
  entradas, nav/índice, riesgos renumerados a CIII, primeras
  columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (capex/PPI,
  defensa/baja volatilidad) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/capex_orders.py --refresh        # docs/capex-data.js (FRED)
.venv/bin/python macro/ppi_pipeline.py                  # docs/ppi-data.js
.venv/bin/python strategies/defense_rates.py --refresh  # docs/defense-data.js
.venv/bin/python strategies/low_vol_live.py             # docs/lowvol-data.js
.venv/bin/python tests/test_wave23.py                   # tests ola 23 + notebooks
node tests/validate_wave23.js                           # validación web ola 23
make test                                               # todo lo anterior + olas 1-22
```

## Ola 24: términos de intercambio, autos, SMH/SOXX y SOXL, DGRO vs VIG

Secciones CIV–CVII del sitio (riesgos CVIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push.
Pivotes declarados: precios de importación ya fueron pass-through
en la LX (CIV manda el cociente exportación/importación), SMH ya
fue proxy en I–V y SCHD/NOBL en LXXXII/XX (contraste);
EIUIQ/IRFUEL/MVPT no existen con ese id en FRED y oct-2025 falta
en IQ/IR (interanual a 2026-09):

- **Términos de intercambio (CIV, FRED):** índice 112,42 al
  2026-10 (percentil 99,8, máximo 112,6 en 2026-04), +3,39% i.a.
  al 2026-09 con exportación +11,76% contra importación +8,10%
  y balanza 12m −921,7 mil M USD. Corr. con IPC −0,281, con
  dólar amplio +0,542 y con balanza −0,049; deterioro (<−3%,
  76 meses) precedió recesión en 12m el 34,2% y bajada del IPC
  de −0,99 pp mediano, mejora fuerte (>3%) subida de +0,89 pp.
- **Ventas de autos (CV, FRED):** 16,21 M SAAR al 2026-11
  (media 3m 16,27, percentil 64,4, −0,7% i.a.), ligeros 96,9%,
  producción de vehículos +6,97% i.a. y sentimiento Michigan
  48,0 (percentil 0,3). Corr. ventas-sentimiento 0,461 y con
  producción 0,613, forward SPY −0,231; bucket caliente
  (>17 M) SPY +12m mediano +9,43% contra flojo +18,27% y
  producción forward −0,94% anualizada. Precios: nuevos +0,77%
  i.a., usados −4,92%.
- **Semiconductores (CVI, datos reales):** bloque común
  2001-07→2026-11, 304 meses. SMH 22,70× CAGR 13,12% vol
  29,64% DD mensual −64,7% contra SOXX 20,467× 12,66% y SPY
  9,509× 9,30%; corr. SMH-SOXX 0,983, betas a SPY 1,514/1,584,
  captura SMH 1,556/1,493. SOXL diario desde 2010: beta 2,966
  contra SOXX (alfa −2,3 pb/día, R² 0,995, residuo 0,44%)
  contra 3,064 contra SMH (R² 0,966); SOXL mensual 61,5×,
  DD −86,9%.
- **DGRO vs VIG (CVII, datos reales):** bloque común
  2014-06→2026-11, 149 meses, sin GFC. DGRO 4,219× CAGR
  12,29% vol 13,60% DD −21,9% contra VIG 3,989× 11,78% y SPY
  4,591× 13,06%; betas 0,853/0,833, captura DGRO 0,888/0,841,
  corr. DGRO-VIG 0,976. Yield de distribución 1,92% contra
  1,53% y crecimiento de distribución 2015–2025 8,41% contra
  6,94% (SCHD contraste 10,60%, yield 3,11%).
- **Notebooks:** `notebooks/terminos_y_autos.ipynb` y
  `notebooks/semiconductores_y_dgro.ipynb` (sin outputs;
  celdas en tests). **Polish 21:** tira de edición a 80
  entradas, nav/índice, riesgos renumerados a CVIII, primeras
  columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (términos/autos,
  semiconductores/DGRO) listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/terms_of_trade.py --refresh        # docs/termstrade-data.js (FRED)
.venv/bin/python macro/auto_sales.py                      # docs/autosales-data.js
.venv/bin/python strategies/semiconductors_beta.py --refresh  # docs/semiconductors-data.js
.venv/bin/python strategies/dividend_growth_dgro.py       # docs/dgro-data.js
.venv/bin/python tests/test_wave24.py                     # tests ola 24 + notebooks
node tests/validate_wave24.js                             # validación web ola 24
make test                                                 # todo lo anterior + olas 1-23 (ola 25 añade 1-24)
```

## Ola 25: construcción residencial, e-commerce, CIBR/HACK, IQLT/VIGI

Secciones CIX–CXII del sitio (riesgos CXIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push.
Pivotes declarados: inicios/asequibilidad ya en XLII/LXVI (CIX
manda el dólar residencial y su cuota), grupo de control en
LXXXIX (CX manda la cuota e-commerce en pp), VYMI alto dividendo
en XCII (CXII es calidad IQLT contra dividendo creciente VIGI);
ECOMPCT no existe con ese id en FRED (la cuota SA es ECOMPCTSA):

- **Construcción (CIX, FRED):** total 2.216 miles M SAAR
  (−1,9% i.a. al 2026-10), residencial 865 (−7,2%, cuota 39,0%
  contra máximo 56,8% en 2005-11), inversión residencial real
  4,76% del PIB real (encadenado, percentil 89,7), hipoteca 30a
  7,2%. Corr. con inicios 0,683, con empleo 0,627, forward SPY
  +0,140; desplome (<−10%, 43 meses) recesión en 12m el 67,4%
  y SPY +12m mediano +4,75% contra caída +16,47%.
- **E-commerce (CX, FRED):** cuota 17,9% al 2026-09 (máximo,
  +0,8 pp i.a., +3,8 pp en 5 años), ventas 347 miles M/trimestre
  (+10,4% i.a.); salto COVID 10,9% → 16,0% sin devolución. Corr.
  cambio pp-minorista −0,353 (denominador), forward SPY +0,234;
  salto (>1 pp, 13 trimestres) SPY +4t mediano +18,33% contra
  retroceso +5,80%. Sin tienda 17,0% del minorista mensual.
- **Ciberseguridad (CXI, datos reales):** bloque común
  2015-07→2026-11, 136 meses. CIBR 5,357× CAGR 15,96% vol
  21,45% DD mensual −28,3% contra HACK 4,397× 13,96%, IGV
  15,07%, QQQ 17,76% y SPY 13,47%; corr. CIBR-HACK 0,962, con
  IGV 0,823, betas 0,995/0,933, captura CIBR 1,051/0,872. BUG
  bloque propio desde 2019: 17,33% CAGR, no comparable.
- **Calidad/dividendo intl (CXII, datos reales):** bloque común
  2016-03→2026-11, 128 meses, sin GFC. IQLT 2,517× CAGR 9,04%
  vol 14,67% contra VIGI 2,320× 8,21% y VEA 2,553× 9,18%
  (SPY 14,45%): ninguna etiqueta bate a VEA. Betas a VEA
  0,937/0,820, captura VIGI 0,830/0,798, corr. IQLT-VIGI 0,959.
  Yield de distribución 2,50% contra 2,19% y crecimiento de
  distribución 2017–2025 5,31% contra 6,74%.
- **Notebooks:** `notebooks/construccion_y_ecommerce.ipynb` y
  `notebooks/ciberseguridad_y_calidad_internacional.ipynb` (sin
  outputs; celdas en tests). **Polish 22:** tira de edición a 84
  entradas, nav/índice, riesgos renumerados a CXIII, primeras
  columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (construcción/
  e-commerce, ciberseguridad/calidad internacional) listos para
  aprobación; nada publicado.

```bash
.venv/bin/python macro/construction_spending.py --refresh  # docs/construction-data.js (FRED)
.venv/bin/python macro/ecommerce_retail.py                 # docs/ecommerce-data.js
.venv/bin/python strategies/cybersecurity_cibr_hack.py --refresh  # docs/cybersecurity-data.js
.venv/bin/python strategies/intl_quality_dividend.py       # docs/intlquality-data.js
.venv/bin/python tests/test_wave25.py                      # tests ola 25 + notebooks
node tests/validate_wave25.js                              # validación web ola 25
make test                                                  # todo lo anterior + olas 1-24
```

## Ola 26: inventarios/PIB, duraderos PCE, SKYY/WCLD, QEMM/DGRE

Secciones CXIV–CXVII del sitio (riesgos CXVIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push.
Pivotes declarados: ratio inventarios/ventas ya en LXXV (CXIV
manda el flujo y su contribución al PIB), bienes PCE ya en
LXXXIX (CXV manda la cuota de duraderos), ciberseguridad en CXI
y software IGV contraste (CXVI es nube SKYY/WCLD), EMLC en LXXI
y VYMI en XCII (CXVII es calidad QEMM contra dividendo DGRE
emergente); DPCERO3M086SBEA no existe con ese id en FRED:

- **Inventarios/PIB (CXIV, FRED):** contribución +0,1 pp al
  crecimiento real del PIB al 2026-09 (antes −0,3 pp; flujo
  nominal 26,2 miles M SAAR, real 22,2; ISRATIO contraste 1,33).
  Aritmética, no señal: corr. con crecimiento del PIB 0,415
  contemporánea, forward SPY +4t 0,079; liquidación (<−0,5 pp,
  20 trimestres) PIB +4t mediano +5,72% y recesión 25,0%.
  Buckets historia completa (314 trimestres), SPY submuestra
  desde 1993.
- **Duraderos PCE (CXV, FRED):** cuota 10,82% del PCE al
  2026-10 (percentil 17,9; máximo 16,38% en 1986-09, mínimo
  9,68% en 2020-04), 2.440,9 miles M SAAR (+7,23% nominal,
  +4,01% real aproximado i.a.; precio +2,95% contra PCEPI
  +3,84%); servicios 68,8%. Corr. cuota-PCE 0,599, forward SPY
  −0,106; desplome real (<−5%, 17 meses) SPY +12m mediano
  +29,5% y recesión 41,2%, boom (>5%) SPY +0,27%.
- **Nube (CXVI, datos reales):** bloque común 2019-09→2026-11,
  86 meses. SKYY 2,658× CAGR 14,61% vol 26,02% DD mensual
  −48,9% contra WCLD 1,768× 8,27% vol 31,14% DD −59,9%, IGV
  12,63%, QQQ 19,72% y SPY 15,04%; corr. SKYY-WCLD 0,903, con
  IGV 0,936 y con CIBR 0,851, betas 1,187/1,124. SKYY propio
  desde 2011: 14,68% CAGR; CLOU desde 2019: 7,20% (no
  comparables). WCLD reparte 0 en Yahoo.
- **Calidad/dividendo emergente (CXVII, datos reales):** bloque
  común 2014-06→2026-11, 149 meses, sin GFC. QEMM 1,805× CAGR
  4,87% vol 14,56% contra DGRE 1,827× 4,97% vol 17,32% y EEM
  1,800× 4,85% (SPY 13,06%): ninguna etiqueta bate a EEM por
  mucho. Betas a EEM 0,815/0,952, corr. QEMM-DGRE 0,952.
  Yield de distribución 3,07% contra 1,61% y crecimiento de
  distribución 2016–2025 13,74% contra −2,06%.
- **Notebooks:** `notebooks/inventarios_pib_y_duraderos.ipynb` y
  `notebooks/nube_y_calidad_emergente.ipynb` (sin outputs;
  celdas en tests). **Polish 23:** tira de edición a 88
  entradas, nav/índice (con CIX–CXII que faltaba), riesgos
  renumerados a CXVIII, primeras columnas sin partir,
  reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (inventarios/
  duraderos, nube/calidad emergente) listos para aprobación;
  nada publicado.

```bash
.venv/bin/python macro/inventory_gdp_contribution.py --refresh  # docs/inventorygdp-data.js (FRED)
.venv/bin/python macro/pce_durables_share.py                    # docs/durables-data.js
.venv/bin/python strategies/cloud_skyy_wcld.py --refresh        # docs/cloud-data.js
.venv/bin/python strategies/em_quality_dividend.py              # docs/emquality-data.js
.venv/bin/python tests/test_wave26.py                           # tests ola 26 + notebooks
node tests/validate_wave26.js                                   # validación web ola 26
make test                                                       # todo lo anterior + olas 1-25
```

## Ola 27: ingreso personal, patrimonio Z.1, ROBO/BOTZ, DGRS/XSHD

Secciones CXIX–CXXII del sitio (riesgos CXXIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push.
Pivotes declarados: DSPI/DSPIC96 ya escalaron deuda (LIV),
asequibilidad (LXVI), crédito (LXIX) y ahorro (LXXIV; CXIX
manda la composición y la cuña fiscal), deuda/morosidad de
hogares en LIV (CXX manda el stock Z.1 y el efecto riqueza),
nube en CXVI y ciberseguridad en CXI (CXXI es robótica
ROBO/BOTZ), small/value en XLVII y SCHD large en LXXXII
(CXXII es filtro calidad/dividendo dentro del small);
A067RP1M027SBEA y los BOGZ1FL154090005(Q) no existen con ese
id en FRED e IRBO no existe en Yahoo (404): no se fingen:

- **Ingreso personal (CXIX, FRED):** salarios 48,94% del PI al
  2026-10, transferencias 18,90% (percentil 97,8; máximo
  33,48% en 2021-03), compensación 59,42%, residuo 21,68% y
  cuña fiscal 12,23% (disponible 87,77% del personal). Real
  +1,27% i.a., per cápita derivado 53.790 USD (+1,03%). Corr.
  cuota transferencias-salarios −0,965 contemporánea, forward
  SPY +12m 0,178; bucket >20% (11 meses COVID) ingreso real
  +12m mediano −1,37% y recesión 0,0%. Buckets historia
  completa (801 meses), SPY submuestra desde 1993 (bucket
  <10% sin SPY, declarado).
- **Patrimonio neto Z.1 (CXX, FRED):** 196,26 billones USD al
  2026-09 (−0,67% trimestral, +8,65% i.a.; pico 197,59 en
  2026-06), 810,5% del ingreso disponible (percentil 98,9,
  mediana 541,2%) y 593,7% del PIB; financieros 70,5% de
  activos, equity inmobiliario 71,7% del inmobiliario. Corr.
  riqueza-PCE 0,581 contemporánea contra 0,122 forward y SPY
  −0,163: el efecto riqueza se desvanece. Destrucción (<0%,
  16 trimestres) PCE +4t mediano +2,05% y recesión 43,8%.
- **Robótica (CXXI, datos reales):** bloque común
  2016-09→2026-11, 122 meses. ROBO 2,482× CAGR 9,36% vol
  23,22% DD mensual −41,0% contra BOTZ 2,124× 7,69% vol
  24,29% DD −51,9%, IGV 15,66%, QQQ 19,14% y SPY 14,52%;
  corr. ROBO-BOTZ 0,944, con QQQ 0,872 y con IGV 0,669, betas
  1,335/1,329. ROBO propio desde 2013: 8,23% CAGR; ROBT desde
  2018: 7,03% (no comparables). IRBO 404 en Yahoo.
- **Small cap calidad/dividendo (CXXII, datos reales):**
  bloque común 2016-12→2026-11, 119 meses, sin GFC. DGRS
  2,143× CAGR 7,99% vol 20,67% contra XSHD 0,864× −1,46% vol
  21,56% e IWM 2,290× 8,72% (SPY 14,47%): el filtro calidad
  casi empata al small amplio y el alto dividendo se paga en
  precio. Betas a IWM 0,942/0,912, corr. 0,933. Yield de
  distribución 2,25% contra 5,35% y crecimiento de
  distribución 2018–2025 7,14% contra −5,35%.
- **Notebooks:** `notebooks/ingreso_personal_y_patrimonio.ipynb`
  y `notebooks/robotica_y_small_calidad.ipynb` (sin outputs;
  celdas en tests). **Polish 24:** tira de edición a 92
  entradas, nav/índice, riesgos renumerados a CXXIII,
  primeras columnas sin partir, reduced-motion, print sin
  tira.
- **Borradores sociales** en `content/drafts/` (ingreso/
  patrimonio, robótica/small calidad) listos para aprobación;
  nada publicado.

```bash
.venv/bin/python macro/personal_income_composition.py --refresh  # docs/personalincome-data.js (FRED)
.venv/bin/python macro/household_net_worth.py                    # docs/networth-data.js
.venv/bin/python strategies/robotics_robo_botz.py --refresh      # docs/robotics-data.js
.venv/bin/python strategies/smallcap_quality_dividend.py         # docs/smallquality-data.js
.venv/bin/python tests/test_wave27.py                            # tests ola 27 + notebooks
node tests/validate_wave27.js                                    # validación web ola 27
make test                                                        # todo lo anterior + olas 1-26
```

## Ola 28: margen corporativo, inversión empresarial, ARKG/IDNA, XMHQ/DON

Secciones CXXIV–CXXVII del sitio (riesgos CXXVIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push.
Pivotes declarados: cuota de beneficio CPATAX/GDI ya en LXX
(ola 17; CXXIV manda el margen sobre valor añadido no
financiero), pedidos core de capex ya en XCIX (CXXV manda el
gasto realizado equipo/estructuras/IP sobre PIB), sin sección
previa de biotecnología (CXXVI es genómica ARKG/IDNA con
XBI/IBB contraste) y small calidad/dividendo ya en CXXII
(CXXVII es mid cap XMHQ/DON con GFC); Y032RC1Q027SBEA no
existe con ese id en FRED y PNFIC96 está discontinuada en
2017: no se fingen:

- **Margen corporativo (CXXIV, FRED):** beneficio no financiero
  tras impuestos 15,20% del valor añadido bruto al 2026-09
  (percentil 99,7 desde 1947; máximo 15,49% en 2021-06, mediana
  8,83%), antes de impuestos 19,60%, compensación 53,96% del
  VA, tipo efectivo 22,43% y payout 56,65%; cuota CPATAX/GDI
  contraste 12,12%. Corr. margen-compensación −0,832,
  forward SPY +4t 0,244 y PIB real 0,034; bucket >13% (19
  trimestres) SPY +4t mediano +17,72% y recesión 0,0% contra
  <8% (110) +1,27% y 34,5% (314 trimestres).
- **Inversión empresarial (CXXV, FRED):** PNFI 15,01% del PIB
  (percentil 99,4), equipo 6,22% (percentil 57,1; máximo 8,05%
  en 1979-03), estructuras 2,95% y propiedad intelectual
  5,85% (récord); mezcla 41,4/19,7/38,9. Equipo real +14,29%
  interanual, nominal +20,16%. Forward SPY −0,138; bucket
  equipo >7% (48 trimestres) recesión en 4t 41,7% contra
  5–6% (118) 22,0%.
- **Genómica (CXXVI, datos reales):** bloque común
  2019-06→2026-11, 89 meses. ARKG 1,318× CAGR 3,80% vol
  40,75% DD mensual −79,5% contra IDNA 1,597× 6,51% vol
  25,89% DD −65,9%, XBI 8,59%, IBB 10,22%, QQQ 19,20% y SPY
  14,76%; corr. ARKG-IDNA 0,848, con XBI 0,821/0,871, betas
  1,256/0,846. ARKG propio desde 2014: 7,28% CAGR (no
  comparable); sin distribuciones desde 2022.
- **Mid cap calidad/dividendo (CXXVII, datos reales):** bloque
  común 2006-12→2026-11, 239 meses, con GFC. XMHQ 5,870× CAGR
  9,29% vol 17,61% contra DON 5,226× 8,66% vol 18,30% e IJH
  6,013× 9,43% (SPY 10,59%): el filtro casi empata al mid
  amplio con menos beta. Betas a IJH 0,924/0,955, corr. 0,907.
  Yield de distribución 0,57% contra 2,51% y crecimiento de
  distribución 2010–2025 7,90% contra 6,93%.
- **Notebooks:** `notebooks/margen_e_inversion_empresarial.ipynb`
  y `notebooks/genomica_y_midcap_calidad.ipynb` (sin outputs;
  celdas en tests). **Polish 25:** tira de edición a 96
  entradas, nav/índice, riesgos renumerados a CXXVIII,
  primeras columnas sin partir, reduced-motion, print sin
  tira.
- **Borradores sociales** en `content/drafts/` (margen/
  inversión, genómica/midcap) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/corporate_margin_valueadded.py --refresh  # docs/corpmargin-data.js (FRED)
.venv/bin/python macro/business_investment_equipment.py          # docs/bizinvest-data.js
.venv/bin/python strategies/genomics_arkg_idna.py --refresh      # docs/genomics-data.js
.venv/bin/python strategies/midcap_quality_dividend.py           # docs/midcapquality-data.js
.venv/bin/python tests/test_wave28.py                            # tests ola 28 + notebooks
node tests/validate_wave28.js                                    # validación web ola 28
make test                                                        # todo lo anterior + olas 1-27
```

## Ola 29: ingresos/gasto público, apertura comercial, UFO/ARKX, QUAL/SPHQ

Secciones CXXIX–CXXXII del sitio (riesgos CXXXIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin push.
Pivotes declarados: deuda/déficit ya en LIX (ola 15; CXXIX
manda los flujos brutos federal y estatal/local sobre PIB),
balanza/pass-through ya en LX y términos en CIV (CXXX manda
la apertura bruta (X+M)/PIB con bienes/servicios), sin
sección previa de espacio (CXXXI es UFO/ARKX con ROKT
contraste; defensa ya en CI) y MTUM vs QUAL ya en XCVII
(CXXXII es QUAL contra SPHQ con MTUM solo contraste);
SLRECPT/W068RC1Q027SBEA/A823RC1Q027SBEA/W021RC1Q027SBEA/
W019RC1Q027SBEA no existen con ese id en FRED: no se fingen:

- **Ingresos/gasto público (CXXIX, FRED):** ingresos federales
  18,44% del PIB al 2026-09 (percentil 74,6 desde 1947) y
  gasto federal 23,91% (percentil 91,8; máximo 44,55% en
  2020-06, mediana 20,91%); estatal/local 12,93%/14,00%,
  suma bruta de gasto 37,91% (duplica grants-in-aid, no
  consolidada) y consumo público 17,45%. Forward SPY 0,124;
  bucket gasto >26% solo 6 trimestres, SPY +4t mediano
  +2,42% contra 23–26% (37) +17,56% (314 trimestres).
- **Apertura comercial (CXXX, FRED):** exportaciones 11,36%
  del PIB e importaciones 15,02%, apertura 26,38%
  (percentil 83,7; máximo 31,19% en 2011-09, mediana
  19,05%); neto −3,66% (bienes −4,78%, servicios +1,12%
  residuo etiquetado). Corr. apertura-neto −0,837, forward
  SPY −0,115; bucket <18% (151 trimestres) sin SPY (antes
  de 1993), >28% (24) SPY +4t +10,49%.
- **Espacio (CXXXI, datos reales):** bloque común
  2021-03→2026-11, 68 meses. UFO 1,511× CAGR 7,56% vol
  32,67% DD mensual −48,1% contra ARKX 1,343× 5,34% vol
  27,65% DD −41,2%, ROKT 17,69%, QQQ 14,27% y SPY 12,91%;
  corr. UFO-ARKX 0,844, con ROKT 0,920/0,882, betas
  1,259/1,022. UFO propio desde 2019: 7,08% CAGR (no
  comparable); ARKX sin distribuciones (crecimiento null).
- **Calidad large (CXXXII, datos reales):** bloque común
  2013-07→2026-11, 160 meses. QUAL 5,262× CAGR 13,26% vol
  14,48% contra SPHQ 5,380× 13,45% vol 13,76%, MTUM solo
  contraste 13,75% y SPY 13,53%: dos definiciones de calidad,
  mismo beta large. Betas a SPY 0,990/0,904, corr. 0,958.
  Yield de distribución 0,90% contra 1,07% y crecimiento
  2016–2025 6,69% contra 7,20%; SPHQ propio desde 2005 con
  GFC (DD mensual −53,8%).
- **Notebooks:** `notebooks/gobierno_y_apertura_comercial.ipynb`
  y `notebooks/espacio_y_calidad_large.ipynb` (sin outputs;
  celdas en tests). **Polish 26:** tira de edición a 100
  entradas, nav/índice, riesgos renumerados a CXXXIII,
  primeras columnas sin partir, reduced-motion, print sin
  tira.
- **Borradores sociales** en `content/drafts/` (gobierno/
  apertura, espacio/calidad large) listos para aprobación;
  nada publicado.

```bash
.venv/bin/python macro/government_receipts_outlays.py --refresh  # docs/govflows-data.js (FRED)
.venv/bin/python macro/trade_openness_gdp.py                      # docs/tradeopenness-data.js
.venv/bin/python strategies/space_ufo_arkx.py --refresh           # docs/space-data.js
.venv/bin/python strategies/largecap_quality_qual_sphq.py         # docs/largecapquality-data.js
.venv/bin/python tests/test_wave29.py                             # tests ola 29 + notebooks
node tests/validate_wave29.js                                     # validación web ola 29
make test                                                         # todo lo anterior + olas 1-28
```

## Ola 30: impuestos E/L, precios comercio, cannabis, valor large

Secciones CXXXIV–CXXXVII del sitio (riesgos CXXXVIII), datos
reales FRED + yfinance consultados 2026-12-13. Solo local, sin
push. Pivotes declarados: flujos de gobierno ya en CXXIX
(CXXXIV manda la composición fiscal estatal/local), apertura
ya en CXXX y términos BLS en CIV (CXXXV manda precios BEA
bienes contra servicios), sin sección previa de cannabis
(CXXXVI es MSOS/YOLO con MJ contraste) y valor Russell ya en
XXIV/XLVII (CXXXVII es VTV contra IVE con IWD solo contraste);
B250RC1Q027SBEA/A253RG3Q086SBEA/A255RG3Q086SBEA/
D253RG3Q086SBEA/A020RG3Q086SBEA no existen con ese id en FRED
y B647RG3Q086SBEA no es importaciones de servicios: no se
fingen:

- **Impuestos estatales/locales (CXXXIV, FRED):** 8,51% del
  PIB al 2026-09 (percentil 42,3 desde 1947; máximo 9,69% en
  2022-03, mediana 8,64%), 65,83% de los ingresos corrientes.
  Composición: propiedad 29,34% del total (45,33% en 1958),
  personales 23,87%, ventas 23,34%, corporativo residuo
  7,03%. Corr. cuota propiedad-personales −0,955, forward SPY
  −0,125; buckets <7,5% sin SPY (antes de 1993), >8,5% (184
  trimestres) SPY +4t mediano +15,03% (314 trimestres).
- **Precios de comercio (CXXXV, FRED BEA):** X bienes +9,95%
  i.a. y M bienes +8,94% (percentil 86,3) al 2026-09, contra
  X servicios +5,96% y M servicios +4,37% (brecha 4,57 pp).
  Términos bienes 111,13 (percentil 58,3), servicios 106,91.
  Corr. M bienes-servicios 0,752, forward SPY −0,210; bucket
  M bienes >5% (83 trimestres) SPY +4t +10,97% contra
  −5–0% (93) +18,23% (310 trimestres).
- **Cannabis (CXXXVI, datos reales):** bloque común
  2020-09→2026-11, 74 meses. MSOS 0,157× CAGR −25,93% vol
  71,25% DD mensual −95,0% contra YOLO 0,236× −20,89% vol
  55,47% DD −92,4%, MJ −23,74%, SPY 15,04%. Corr. MSOS-YOLO
  0,931, betas a SPY 1,433/1,448, captura bajista 1,754/
  1,802. YOLO propio desde 2019: −25,73% CAGR (no
  comparable); MSOS sin base de distribución (null).
- **Valor large (CXXXVII, datos reales):** bloque común
  2004-01→2026-11, 274 meses, con GFC. VTV 8,173× CAGR
  9,64% vol 14,46% DD −54,8% contra IVE 7,023× 8,91% vol
  15,07% DD −56,7%, IWD solo contraste 9,04% y SPY 10,50%
  (VUG 11,70%): dos definiciones de valor, mismo beta large.
  Betas a SPY 0,928/0,978, corr. VTV-IVE 0,987 y con IWD
  0,992, exceso 36m +9,83%. Yield de distribución 1,91%
  contra 1,57% y crecimiento 2010–2025 7,85% contra 6,98%.
  IVE propio desde 2000-05 (7,61%, DD −56,7%).
- **Notebooks:** `notebooks/impuestos_y_precios_comercio.ipynb`
  y `notebooks/cannabis_y_valor_large.ipynb` (sin outputs;
  celdas en tests). **Polish 27:** tira de edición a 104
  entradas, nav/índice, riesgos renumerados a CXXXVIII,
  primeras columnas sin partir, reduced-motion, print sin
  tira.
- **Borradores sociales** en `content/drafts/` (impuestos/
  precios comercio, cannabis/valor large) listos para
  aprobación; nada publicado.

```bash
.venv/bin/python macro/state_local_taxes.py --refresh            # docs/statelocaltax-data.js (FRED)
.venv/bin/python macro/trade_prices_goods_services.py            # docs/tradeprices-data.js
.venv/bin/python strategies/cannabis_msos_yolo.py --refresh      # docs/cannabis-data.js
.venv/bin/python strategies/value_large_vtv_ive.py               # docs/value-data.js
.venv/bin/python tests/test_wave30.py                            # tests ola 30 + notebooks
node tests/validate_wave30.js                                    # validación web ola 30
make test                                                        # todo lo anterior + olas 1-29
```


## Ola 31: impuestos federales, volúmenes comercio, apuestas, crecimiento large

Secciones CXXXIX–CXLII del sitio (riesgos CXLIII), datos
reales FRED + yfinance consultados 2026-12-13. Solo local, sin
push. Pivotes declarados: flujos de gobierno ya en CXXIX e
impuestos E/L en CXXXIV (CXXXIX manda la composición fiscal
federal), apertura ya en CXXX y precios en CXXXV (CXL manda
volúmenes reales BEA bienes contra servicios), sin sección
previa de apuestas pero LCA/BJK muertos en Yahoo (CXLI es
BETZ contra PEJ con XLY contraste) y crecimiento Russell ya
en XXIV (CXLII es VUG contra IVW con IWF solo contraste);
LCA no existe en Yahoo (SPAC Landcadia que pasó a GNOG) y BJK
devuelve vacío: no se fingen:

- **Impuestos federales (CXXXIX, FRED):** 11,62% del PIB al
  2026-09 (percentil 52,4 desde 1947; máximo 17,15% en
  1951-03, mediana 11,47%), 62,98% de los ingresos corrientes
  (seguridad social 34,01%, no impuesto corriente).
  Composición: personales 71,32% del total, corporativo
  17,55%, producción/importaciones 9,95% (aduanas 7,17%,
  máximo 9,75% a fin de 2025). Corr. cuota personal-
  corporativa −0,970, forward SPY −0,198; bucket >12,5% (91
  trimestres, solo 6 con SPY) SPY +4t mediano −6,17%
  (314 trimestres).
- **Volúmenes de comercio (CXL, FRED BEA):** X bienes
  +4,40% i.a. y M bienes +13,71% (percentil 82,2) al 2026-09,
  contra X servicios −1,82% y M servicios −2,30% (brecha
  16,02 pp). Ratio de volumen bienes 83,52 (percentil 2,2),
  servicios 86,72. Corr. M bienes-servicios 0,321, forward
  SPY −0,077; bucket M bienes >5% (173 trimestres) SPY +4t
  +13,62% contra −5–0% (26) +24,89% (310 trimestres).
- **Apuestas (CXLI, datos reales):** bloque común
  2020-06→2026-11, 77 meses. BETZ 1,106× CAGR 1,58% vol
  28,99% DD mensual −59,0% contra PEJ 2,413× 14,72% vol
  23,05% DD −33,4%, XLY 11,24%, SPY 15,97%. Corr. BETZ-PEJ
  0,793, betas a SPY 1,270/1,107, captura bajista BETZ
  1,534. PEJ propio desde 2005: 8,22% CAGR (no comparable);
  BETZ distribuye irregular (yield TTM 6,10%).
- **Crecimiento large (CXLII, datos reales):** bloque común
  2004-01→2026-11, 274 meses, con GFC. VUG 12,512× CAGR
  11,70% vol 16,50% DD −47,2% contra IVW 11,939× 11,47% vol
  15,49% DD −45,4%, IWF solo contraste 11,46% y SPY 10,50%
  (VTV 9,64%): dos definiciones de crecimiento, mismo beta
  large. Betas a SPY 1,080/1,022, corr. VUG-IVW 0,987 y con
  IWF 0,994, exceso 36m −6,28%. Yield de distribución 0,44%
  contra 0,40% y crecimiento 2010–2025 7,29% contra 5,34%.
  IVW propio desde 2000-05 (8,32%, DD −53,4%).
- **Notebooks:** `notebooks/impuestos_federales_y_volumenes_comercio.ipynb`
  y `notebooks/apuestas_y_crecimiento_large.ipynb` (sin outputs;
  celdas en tests). **Polish 28:** tira de edición a 108
  entradas, nav/índice, riesgos renumerados a CXLIII,
  primeras columnas sin partir, reduced-motion, print sin
  tira.
- **Borradores sociales** en `content/drafts/` (impuestos
  federales/volúmenes comercio, apuestas/crecimiento large)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/federal_tax_composition.py --refresh      # docs/fedtax-data.js (FRED)
.venv/bin/python macro/trade_volumes_goods_services.py           # docs/tradevolumes-data.js
.venv/bin/python strategies/sports_betting_betz_pej.py --refresh # docs/betting-data.js
.venv/bin/python strategies/growth_large_vug_ivw.py              # docs/growth-data.js
.venv/bin/python tests/test_wave31.py                            # tests ola 31 + notebooks
node tests/validate_wave31.js                                    # validación web ola 31
make test                                                        # todo lo anterior + olas 1-30
```


## Ola 32: gasto federal por función, exportaciones netas, esports, mercado total

Secciones CXLIII–CXLVI del sitio (riesgos CXLVII), datos
reales FRED + yfinance consultados 2026-12-13. Solo local, sin
push. Pivotes declarados: flujos de gobierno ya en CXXIX e
impuestos federales en CXXXIX (CXLIII manda la composición
por función con proxies declarados), apertura ya en CXXX,
precios en CXXXV y volúmenes en CXL (CXLIV manda la
contribución pp al PIB real, solo total porque bienes/
servicios no existen con código RY en FRED), sin sección
previa de esports con NERD/HERO vivos (CXLV, ESPO contraste)
y mercado total VTI/ITOT distinto de las piezas SPY/large
(CXLVI, SPY contraste):

- **Gasto federal por función (CXLIII, FRED):** 23,91% del
  PIB al 2026-09 (percentil 91,8 desde 1947). Sobre el gasto
  corriente: salud (Medicare+Medicaid, cota alta federal)
  30,96%, Seguridad Social 20,98%, intereses 16,81%
  (percentil 72,1; máximo 23,48% en 1991-03) y defensa
  (consumo+inversión) 15,59% (máximo 85,63% en 1953-03):
  intereses-defensa +1,22 pp. Sobre PIB: salud 7,40%, SS
  5,02%, intereses 4,02%, defensa 3,73%. Corr. defensa-salud
  −0,865, forward SPY 0,068; bucket intereses <8% con solo
  4 trimestres, >16% (96) SPY +4t mediano +18,32%
  (314 trimestres). Proxies no suman 100 (84,34% asignado).
- **Exportaciones netas (CXLIV, FRED BEA):** contribución
  −3,21 pp al 2026-09 (percentil 1,3; X −0,63 pp, M −2,58 pp
  signo BEA) a un PIB real +4,3% SAAR: doméstico +7,51 pp
  (consumo +2,78, inversión +3,74, gobierno +0,97). Mediana
  histórica −0,11 pp, media −0,13, positivas 43,1% de
  trimestres, |netas| mediana 0,63 pp; máximo +4,49 pp en
  2025-06, mínimo −4,23 en 1947-12. Forward SPY −0,007;
  bucket <-0,5 pp (105 trimestres) SPY +4t +12,3% contra
  >0,5 pp (73) +15,71% y recesión 42,5% (313 trimestres).
- **Esports (CXLV, datos reales):** bloque común
  2019-10→2026-11, 85 meses, sin GFC. NERD 1,684× CAGR
  7,64% vol 22,99% DD mensual −59,8% contra HERO 2,033×
  10,54% vol 20,80% DD −45,9%, ESPO contraste 17,97%, QQQ
  19,25%, SPY 14,88%. Corr. NERD-HERO 0,905, betas a SPY
  0,880/0,763, captura bajista NERD 0,85. Comisiones
  declaradas NERD/HERO 0,50%, ESPO 0,55%. ESPO propio desde
  2018: 18,60% CAGR (no comparable); yield TTM NERD 0,62%,
  HERO 1,56% irregular.
- **Mercado total (CXLVI, datos reales):** bloque común
  2004-01→2026-11, 274 meses, con GFC. VTI 9,911× CAGR
  10,57% vol 15,02% DD mensual −50,8% contra ITOT 9,624×
  10,43% vol 14,92% DD −50,8%, SPY 10,50% y QQQ 14,28%:
  mismo mercado, dos envoltorios. Betas a SPY 1,029/1,021,
  corr. VTI-ITOT 0,998, exceso 36m +0,15%, VTI ganó el
  54,7% de meses. Comisiones declaradas 0,03% ambos; yield
  de distribución 1,13% contra 1,09% y crecimiento
  2010–2025 8,22% contra 8,74%. Tracking error 1,028%
  inflado por diferencias 2012-08/09 en Yahoo. VTI propio
  desde 2001 (9,45%, DD −50,8%), SCHB propio desde 2009.
- **Notebooks:** `notebooks/gasto_federal_y_exportaciones_netas.ipynb`
  y `notebooks/esports_y_mercado_total.ipynb` (sin outputs;
  celdas en tests). **Polish 29:** tira de edición a 112
  entradas, nav/índice, riesgos renumerados a CXLVII,
  primeras columnas sin partir, reduced-motion, print sin
  tira.
- **Borradores sociales** en `content/drafts/` (gasto
  federal/exportaciones netas, esports/mercado total)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/federal_expenditure_composition.py --refresh # docs/fedexp-data.js (FRED)
.venv/bin/python macro/net_exports_contribution.py                  # docs/netexports-data.js
.venv/bin/python strategies/esports_gaming_nerd_hero.py --refresh   # docs/gaming-data.js
.venv/bin/python strategies/total_market_vti_itot.py --refresh      # docs/totalmarket-data.js
.venv/bin/python tests/test_wave32.py                               # tests ola 32 + notebooks
node tests/validate_wave32.js                                       # validación web ola 32
make test                                                           # todo lo anterior + olas 1-31
```


## Ola 33: gasto estatal/local por función, contribuciones domésticas, cuántica, mercado extendido

Secciones CXLVII–CL del sitio (riesgos CLI), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin
push. Pivotes declarados: flujos ya en CXXIX, impuestos E/L
en CXXXIV y gasto federal en CXLIII (CXLVII manda la
composición E/L consumo/beneficios con Medicaid dentro/
intereses), netas ya en CXLIV (CXLVIII manda C/I/G
doméstico), sin sección previa de cuántica con QTUM vivo y
WQTM vivo desde 2025-10 en bloque corto propio (CXLIX,
QQQ contraste, SOXX solo contraste) y mercado extendido
VXF/SPTM distinto del mercado total de CXLVI (CL, SPY
contraste):

- **Gasto estatal/local por función (CXLVII, FRED):**
  14,00% del PIB al 2026-09 (percentil 80,9 desde 1947).
  Sobre el gasto corriente: consumo/servicios 65,29%,
  beneficios sociales 28,74% (percentil 98,4; máximo 29,45%
  en 2025-12; Medicaid 83,16% de los beneficios, 23,90% del
  gasto) e intereses 5,95% (máximo 14,03% en 1986-06).
  Sobre PIB: consumo 9,14%, beneficios 4,02%, intereses
  0,83%. Compensación = 63,09% del consumo. Corr.
  consumo-beneficios −0,923, forward SPY 0,135; bucket
  beneficios >28% con solo 9 trimestres (SPY +4t mediano
  +21,57%, no comparable) y <20% con 6 trimestres de SPY
  (314 trimestres). Tres funciones suman 99,97%.
- **Contribuciones domésticas C/I/G (CXLVIII, FRED BEA):**
  +7,49 pp al 2026-09 (percentil 86,8; C +2,78, I +3,74,
  G +0,97) con netas −3,21 pp y PIB real +4,3% SAAR.
  Medianas históricas C/I/G 2,04/0,69/0,40 pp, doméstico
  3,05 pp; consumo positivo el 91,5% de trimestres y el
  mayor el 59,4%, inversión el 26,7%. Forward SPY −0,051;
  bucket doméstico <0 pp (48 trimestres) SPY +4t +15,06%
  contra >3,5 pp (145) +14,38% y recesión 54,2% contra
  15,9% (313 trimestres).
- **Cuántica (CXLIX, datos reales):** bloque común
  2018-09→2026-11, 98 meses, sin GFC. QTUM 5,380× CAGR
  22,88% vol 26,44% DD mensual −34,5% contra QQQ 3,725×
  17,47% vol 20,76% DD −32,6%, SOXX contraste 27,36%, SPY
  13,64%. Corr. QTUM-QQQ 0,876, con SOXX 0,913, betas a
  SPY 1,279/1,143, beta rodante QTUM 1,784. Comisiones
  declaradas QTUM 0,40%, WQTM 0,45%. WQTM propio desde
  2025-10: 0,790×, vol 48,75%, DD −39,2%, sin
  distribuciones (no comparable); yield TTM QTUM 1,14%,
  crecimiento de distribución 24,66% irregular.
- **Mercado extendido (CL, datos reales):** bloque común
  2002-01→2026-11, 298 meses, con GFC. VXF 10,369× CAGR
  9,88% vol 18,67% DD mensual −52,6% contra SPTM 10,081×
  9,75% vol 15,08% DD −50,2%, SPY 9,77% y QQQ 12,89%:
  completar no descorrelaciona. Betas a SPY 1,154/1,012,
  corr. VXF-SPTM 0,927, exceso 36m −4,76%, VXF ganó el
  51,7% de meses. Comisiones declaradas VXF 0,05%, SPTM
  0,03%; yield de distribución 1,10% contra 1,14% y
  crecimiento 2010–2025 10,38% contra 9,40%. Volatilidad
  de la diferencia mensual 7,359% anualizada (no tracking
  error de un mismo índice). SPTM propio desde 2000
  (8,57%), VTI propio desde 2001 (ya en CXLVI).
- **Notebooks:** `notebooks/gasto_estatal_y_contribuciones_domesticas.ipynb`
  y `notebooks/cuantica_y_mercado_extendido.ipynb` (sin
  outputs; celdas en tests). **Polish 30:** tira de edición
  a 116 entradas, nav/índice, riesgos renumerados a CLI,
  primeras columnas sin partir, reduced-motion, print sin
  tira.
- **Borradores sociales** en `content/drafts/` (gasto
  estatal/contribuciones domésticas, cuántica/mercado
  extendido) listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/state_local_expenditure_composition.py --refresh # docs/stateexp-data.js (FRED)
.venv/bin/python macro/domestic_contributions_gdp.py                  # docs/domestic-data.js
.venv/bin/python strategies/quantum_qtum_qqq.py --refresh             # docs/quantum-data.js
.venv/bin/python strategies/extended_market_vxf_sptm.py --refresh     # docs/extendedmarket-data.js
.venv/bin/python tests/test_wave33.py                                 # tests ola 33 + notebooks
node tests/validate_wave33.js                                         # validación web ola 33
make test                                                             # todo lo anterior + olas 1-32
```


## Ola 34: composición del PCE, inventarios/fija, blockchain, small cap

Secciones CLI–CLIV del sitio (riesgos CLV), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin
push. Pivotes declarados: duraderos ya en CXV y
ventas/control en LXXXIX (CLI manda las tres cuotas
nominales), inventarios/PIB ya en CXIV y C/I/G en CXLVIII
(CLII manda el detalle dentro de I; equipo A010 muere en
2013 en FRED y A012/A013 no existen, equipo+IP residuo
calculado), bitcoin ya en LXXII con BLOK/BKCH/BITQ vivos
(CLIII, QQQ contraste) y small/value ya en XLVII (CLIV
manda IJR/VB, IWM contraste):

- **Composición del PCE (CLI, FRED):** servicios 68,78% del
  PCE nominal al 2026-10 (percentil 97,8 desde 1959; máximo
  69,33% en 2026-01), no duraderos 20,40% (percentil 2,5;
  máximo 40,87% en 1959-01) y duraderos 10,82% (percentil
  17,9); bienes 31,22%. Mediana servicios 1959–1969 48,09%
  contra 67,52% en 2020–corte: desplazamiento de décadas con
  precio relativo incluido. Nominal i.a. total +6,44%,
  servicios +5,96%. Forward SPY 0,122; bucket >68% (79
  meses) SPY +12m mediano +16,81% y <60% sin SPY (802
  meses).
- **Inventarios contra inversión fija (CLII, FRED BEA):**
  fija +2,10 pp al 2026-09 (no residencial +2,22:
  estructuras +0,27 + equipo/IP +1,95 residuo; residencial
  −0,13) + inventarios +1,64 pp (percentil 80,5; no agrícola
  +1,60) = I +3,74 pp, PIB real +4,3% SAAR. Medianas
  fija/inventarios +0,75/−0,02 pp, |inventarios| mediana
  1,17 pp y positivos el 49,4% de trimestres: oscilan
  alrededor de cero. Forward SPY 0,002; bucket >0,5 pp (118
  trimestres) SPY +4t +13,76% contra 0–0,5 pp +17,83% (313
  trimestres).
- **Blockchain (CLIII, datos reales):** bloque común
  2021-07→2026-11, 64 meses, sin GFC. BLOK 1,254× CAGR
  4,33% vol 44,57% DD mensual −69,0% contra BKCH 0,457×
  −13,65% vol 80,62% DD −89,6%, QQQ contraste 12,36%, SPY
  11,57%. Corr. BLOK-BKCH 0,958, betas a SPY 2,195/3,656,
  beta rodante BLOK 2,919. Comisiones declaradas BLOK
  0,70%, BKCH 0,50%. BLOK propio desde 2018: 2,830×, CAGR
  12,50%; BITQ propio desde 2021-05: 0,721×, vol 70,83%
  (no comparable); yield TTM BLOK 1,15%, BKCH 3,59%
  irregular.
- **Small cap (CLIV, datos reales):** bloque común
  2004-01→2026-11, 274 meses, con GFC. IJR 8,050× CAGR
  9,57% vol 19,21% DD mensual −51,8% contra VB 8,105×
  9,60% vol 18,82% DD −53,7%, SPY 10,50% e IWM contraste
  8,45%: mismo tamaño, otro índice, casi mismo retorno y
  tras large. Betas a SPY 1,138/1,177, corr. 0,978, exceso
  36m −2,61%, IJR ganó el 49,3% de meses. Comisiones
  declaradas IJR 0,06%, VB 0,03%; yield de distribución
  1,29% contra 1,31% y crecimiento 2010–2025 10,85% contra
  9,80%. Volatilidad de la diferencia mensual 4,027%
  anualizada (no tracking error de un mismo índice). IJR
  propio desde 2000 (9,66%), IWM propio desde 2000 (8,21%).
- **Notebooks:** `notebooks/composicion_pce_e_inventarios_fija.ipynb`
  y `notebooks/blockchain_y_smallcap.ipynb` (sin outputs;
  celdas en tests). **Polish 31:** tira de edición a 120
  entradas, nav/índice, riesgos renumerados a CLV, primeras
  columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (composición
  PCE/inventarios-fija, blockchain/smallcap) listos para
  aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_composition.py --refresh        # docs/pcecomp-data.js (FRED)
.venv/bin/python macro/inventory_fixed_investment.py       # docs/invfixed-data.js
.venv/bin/python strategies/blockchain_blok_bkch.py --refresh # docs/blockchain-data.js
.venv/bin/python strategies/smallcap_ijr_vb.py --refresh   # docs/smallcap-data.js
.venv/bin/python tests/test_wave34.py                      # tests ola 34 + notebooks
node tests/validate_wave34.js                              # validación web ola 34
make test                                                  # todo lo anterior + olas 1-33
```


## Ola 35: detalle servicios PCE, residencial/no residencial, fintech, mid cap

Secciones CLV–CLVIII del sitio (riesgos CLIX), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin
push. Pivotes declarados: composición PCE ya en CLI (CLV
manda dentro de servicios; códigos mensuales de detalle y
vivienda sola no existen en FRED, trimestral declarado),
PNFI/PIB ya en CXXV y PRFI en CIX (CLVI manda ambas
nominales contra GDP; A011/A007 no existen), blockchain ya
en CLIII (CLVII manda FINX/IPAY, XLF contraste) e IJH solo
contraste en CXXVII con VO nuevo (CLVIII manda IJH/VO, MDY
contraste):

- **Detalle de servicios PCE (CLV, FRED):** salud 17,13% del
  PCE nominal al 2026-09 (percentil 98,2 desde 1959; máximo
  17,24% en 2025-12), vivienda y suministros 17,97%
  (percentil 50,6), juntas 35,10% del PCE y 50,96% de
  servicios; finanzas y seguros 8,04%, resto de servicios
  37,37% (residuo). Mediana salud 1959–1969 5,68% contra
  16,63% en 2020–corte, vivienda casi plana ~17–18%.
  Nominal i.a. salud +5,84%, vivienda +4,76%, finanzas
  +7,62%. Forward SPY 0,249; bucket >33% (86 trimestres)
  SPY +4t mediano +14,68% y buckets <30% sin SPY (267
  trimestres).
- **Residencial contra no residencial (CLVI, FRED):**
  residencial 3,55% del PIB nominal al 2026-09 (percentil
  11,3 desde 1947; máximo 7,32% en 1950-09, suelo 2,39% en
  2010-09) + no residencial 15,01% (percentil 99,4; máximo
  15,35% en 1981-12) = fija 18,56%; residencial 19,13% de
  la fija, ratio no residencial/residencial 4,23×. I.a.
  nominal residencial −0,50%, no residencial +12,48%, PIB
  +6,02%. Forward SPY −0,166, forward PIB 0,097; bucket
  3,5–4,5% (105 trimestres) SPY +4t +18,23% contra
  4,5–5,5% −4,20% (315 trimestres).
- **Fintech (CLVII, datos reales):** bloque común
  2016-09→2026-11, 122 meses, sin GFC. FINX 1,578× CAGR
  4,59% vol 27,06% DD mensual −61,5% contra IPAY 1,984×
  6,97% vol 23,72% DD −50,3%, SPY contraste 14,52%, XLF
  contraste 13,25%. Corr. FINX-IPAY 0,920, betas a SPY
  1,429/1,262, beta rodante FINX 1,619. Comisiones
  declaradas FINX 0,68%, IPAY 0,75%. IPAY propio desde
  2015: 1,964×, CAGR 6,14% (no comparable); yield TTM FINX
  1,00%, IPAY 0,89% irregular (crecimiento FINX 48,71%
  desde base mínima, IPAY no calculable).
- **Mid cap (CLVIII, datos reales):** bloque común
  2004-01→2026-11, 274 meses, con GFC. IJH 8,467× CAGR
  9,81% vol 17,43% DD mensual −49,5% contra VO 9,049×
  10,13% vol 16,84% DD −54,0%, SPY 10,50% e MDY contraste
  9,59%: mismo tamaño, otro índice, casi mismo retorno y
  tras large. Betas a SPY 1,101/1,088, corr. 0,979, exceso
  36m −4,66%, IJH ganó el 48,2% de meses. Comisiones
  declaradas IJH 0,05%, VO 0,03%; yield de distribución
  1,27% contra 1,41% y crecimiento 2010–2025 10,84% contra
  11,31%. Volatilidad de la diferencia mensual 3,52%
  anualizada. IJH propio desde 2000 (9,42%), MDY propio
  desde 1995 (10,93%).
- **Notebooks:** `notebooks/servicios_pce_e_inversion_residencial.ipynb`
  y `notebooks/fintech_y_midcap.ipynb` (sin outputs;
  celdas en tests). **Polish 32:** tira de edición a 124
  entradas, nav/índice, riesgos renumerados a CLIX, primeras
  columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/` (servicios
  PCE/inversión residencial, fintech/midcap) listos para
  aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_services_detail.py --refresh   # docs/pceserv-data.js (FRED)
.venv/bin/python macro/residential_nonresidential_investment.py # docs/residnonres-data.js
.venv/bin/python strategies/fintech_finx_ipay.py --refresh # docs/fintech-data.js
.venv/bin/python strategies/midcap_ijh_vo.py --refresh    # docs/midcap-data.js
.venv/bin/python tests/test_wave35.py                      # tests ola 35 + notebooks
node tests/validate_wave35.js                              # validación web ola 35
make test                                                  # todo lo anterior + olas 1-34
```



## Ola 36: detalle bienes PCE, equipo/IP, seguros, large cap

Secciones CLIX–CLXII del sitio (riesgos CLXIII), datos reales
FRED + yfinance consultados 2026-12-13. Solo local, sin
push. Pivotes declarados: composición PCE ya en CLI y
servicios en CLV (CLIX manda dentro de bienes; mensual de
vehículos no existe en FRED, alimentos mensual vive pero
no se usa), equipo/IP/estructuras como cuota del PIB ya
en CXXV (CLX manda composición interna de PNFI), KIE/IAK
no aparecían en el repo (CLXI manda seguros, fintech en
CLVII) e IVV/VOO no eran titulares (CLXII manda large
puro, mercado total en CXLVI):

- **Detalle de bienes PCE (CLIX, FRED):** alimentos fuera
  del hogar 7,03% del PCE nominal al 2026-09 (mínimo
  histórico, percentil 0,4 desde 1959; máximo 19,79% en
  1959-03), vehículos y piezas 3,58% (percentil 8,1),
  juntos 10,61% del PCE y 34,10% de bienes contra mediana
  23,48% del PCE en 1959–1969. Vehículos 32,94% de
  duraderos, alimentos 34,73% de no duraderos. Nominal
  i.a. vehículos +4,17%, alimentos +2,50%. Forward SPY
  −0,107; bucket 3–4% (55 trimestres) SPY +4t mediano
  +15,64% y bucket <3% con 1 trimestre (267 trimestres).
- **Equipo contra IP (CLX, FRED):** equipo 41,40% de PNFI
  nominal al 2026-09, propiedad intelectual 38,94%,
  estructuras 19,65%; IP 48,47% de equipo+IP (percentil
  91,8 desde 1947, ratio 0,941×, máximo 52,38% en
  2022-06), tras superar al equipo en 2020-06. I.a.
  nominal equipo +20,16%, IP +10,41%, estructuras
  +2,48%. Forward SPY 0,052, forward PIB −0,204; bucket
  >50% (22 trimestres) recesión 0,0% y bucket <25% sin
  SPY (315 trimestres).
- **Seguros (CLXI, datos reales):** bloque común
  2006-05→2026-11, 246 meses, con GFC. KIE 5,458× CAGR
  8,63% vol 21,20% DD mensual −70,5% contra IAK 4,578×
  7,70% vol 20,35% DD −72,9%, SPY contraste 10,91%, XLF
  contraste 5,85%. Corr. KIE-IAK 0,981, betas a SPY
  1,095/1,039, beta rodante KIE 0,407. Comisiones
  declaradas KIE 0,35%, IAK 0,37%. KIE propio desde 2005:
  5,305×, CAGR 8,27% (no comparable); yield TTM KIE
  1,64%, IAK 2,53% (crecimiento 2010–2025 9,92%/8,79%).
- **Large cap (CLXII, datos reales):** bloque común
  2010-09→2026-11, 194 meses, sin GFC en el común. IVV
  8,524× CAGR 14,17% vol 13,99% DD mensual −23,9% contra
  VOO 8,536× 14,18% vol 14,01% DD −23,9%, SPY contraste
  14,16%: mismo índice, mismo retorno. Betas a SPY
  1,000/1,001, corr. 1,000, exceso 36m +0,03%, IVV ganó
  el 45,4% de meses. Comisiones declaradas IVV 0,03%,
  VOO 0,03%; yield de distribución 1,19% contra 1,15% y
  crecimiento 2012–2025 7,88% contra 7,28%.
  Volatilidad de la diferencia mensual 0,33% anualizada.
  IVV propio desde 2000 (8,28%, con GFC), SPY propio
  desde 1993 (10,63%).
- **Notebooks:** `notebooks/bienes_pce_y_equipo_ip.ipynb`
  y `notebooks/seguros_y_largecap.ipynb` (sin outputs;
  celdas en tests). **Polish 33:** tira de edición a 128
  entradas, nav/índice, riesgos renumerados a CLXIII,
  primeras columnas sin partir, reduced-motion, print
  sin tira.
- **Borradores sociales** en `content/drafts/` (bienes
  PCE/equipo-IP, seguros/large cap) listos para
  aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_goods_detail.py --refresh        # docs/pcegoods-data.js (FRED)
.venv/bin/python macro/equipment_ip_investment.py           # docs/equipip-data.js
.venv/bin/python strategies/insurance_kie_iak.py --refresh  # docs/insurance-data.js
.venv/bin/python strategies/largecap_ivv_voo.py             # docs/largecap-data.js
.venv/bin/python tests/test_wave36.py                       # tests ola 36 + notebooks
node tests/validate_wave36.js                               # validación web ola 36
make test                                                   # todo lo anterior + olas 1-35
```

## Ola 37: recreación/transporte PCE, estructuras, bancos regionales, aristócratas

Secciones CLXIII–CLXVI del sitio (riesgos CLXVII), datos reales
FRED/yfinance, corte FRED 2026-09 y ETF mensual 2026-11
(ajustado al 2026-12-11). Salud/vivienda PCE ya en CLV y
bienes en CLIX (CLXIII manda recreación/transporte);
equipo/IP ya en CLX (CLXIV manda dentro de estructuras);
KRE/IAT no aparecían en el repo (CLXV manda banca regional,
seguros en CLXI); VIG/DGRO ya en CVII y SCHD ya usado
(CLXVI pivote declarado a SDY/DVY):

- **Recreación/transporte PCE (CLXIII, FRED):** recreación
  3,86% del PCE nominal al 2026-09 (percentil 80,4 desde
  1959; máximo 4,23% en 2017-03), transporte 3,45%
  (percentil 87,8), juntos 7,31% del PCE y 10,61% de
  servicios contra mediana 4,83% del PCE en 1959–1969.
  Recreación 5,60% de servicios, transporte 5,01%.
  Nominal i.a. recreación +6,57%, transporte +8,85%.
  Forward SPY 0,006; bucket 3,5–4% (99 trimestres) SPY
  +4t mediano +15,00% y bucket <3% con 1 trimestre SPY
  (267 trimestres).
- **Estructuras (CLXIV, FRED):** manufactura 17,16% de
  estructuras nominal al 2026-09, comercial y salud
  33,00%, resto 49,85% residuo calculado; lo comercial
  es 65,80% de manufactura+comercial (percentil 29,8
  desde 1958, ratio 1,924×, mínimo 53,43% en 2024-09).
  I.a. nominal manufactura −19,88%, comercial +8,93%,
  resto +8,66%. Forward SPY −0,312, forward PIB −0,090;
  bucket >75% (65 trimestres) SPY +4t +5,15% y bucket
  <55% con 5 trimestres (271 trimestres).
- **Bancos regionales (CLXV, datos reales):** bloque común
  2006-06→2026-11, 245 meses, con GFC y 2023. KRE
  2,357× CAGR 4,29% vol 26,21% DD mensual −60,3% contra
  IAT 1,986× 3,42% vol 25,35% DD −69,5%, SPY contraste
  10,94%, XLF contraste 5,90%. Corr. KRE-IAT 0,964,
  betas a SPY 1,072/1,092, beta rodante KRE 0,920.
  Comisiones declaradas KRE 0,35%, IAT 0,37%. IAT propio
  desde 2006-05: 1,981×, CAGR 3,39% (no comparable);
  yield TTM KRE 2,58%, IAT 3,18% (crecimiento 2010–2025
  10,31%/12,59%).
- **Aristócratas (CLXVI, datos reales):** bloque común
  2005-11→2026-11, 252 meses, con GFC. SDY 6,242× CAGR
  9,11% vol 14,84% DD mensual −49,3% contra DVY 5,507×
  8,46% vol 15,20% DD −57,4%, SPY contraste 10,78%:
  el yield mayor no pagó más retorno. Betas a SPY
  0,819/0,816, corr. 0,961, exceso 36m −7,89%, SDY ganó
  el 52,8% de meses. Comisiones declaradas SDY 0,35%,
  DVY 0,38%; yield de distribución 2,39% contra 3,52% y
  crecimiento 2010–2025 5,02% contra 7,65%.
  Volatilidad de la diferencia mensual 4,24% anualizada.
  DVY propio desde 2003 (8,89%, con GFC), SPY propio
  desde 1993 (10,63%).
- **Notebooks:** `notebooks/recreacion_transporte_y_estructuras.ipynb`
  y `notebooks/bancos_regionales_y_aristocratas.ipynb`
  (sin outputs; celdas en tests). **Polish 34:** tira de
  edición a 132 entradas, nav/índice, riesgos renumerados
  a CLXVII, primeras columnas sin partir, reduced-motion,
  print sin tira.
- **Borradores sociales** en `content/drafts/`
  (recreación/transporte/estructuras, bancos
  regionales/aristócratas) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/pce_recreation_transport.py --refresh  # docs/pcerec-data.js (FRED)
.venv/bin/python macro/structures_detail.py                   # docs/manufcomm-data.js
.venv/bin/python strategies/regional_banks_kre_iat.py --refresh  # docs/regionalbanks-data.js
.venv/bin/python strategies/dividend_aristocrats_sdy_dvy.py   # docs/divaristocrats-data.js
.venv/bin/python tests/test_wave37.py                         # tests ola 37 + notebooks
node tests/validate_wave37.js                                 # validación web ola 37
make test                                                     # todo lo anterior + olas 1-36
```


## Ola 38: comida PCE, IP software/I+D, mercados de capitales, alto dividendo

Secciones CLXVII–CLXX del sitio (riesgos CLXXI), datos reales
FRED/yfinance, corte FRED 2026-09 y ETF mensual 2026-11
(ajustado al 2026-12-11). Comida en casa ya en CLIX y
recreación en CLXIII (CLXVII manda fuera contra en casa,
servicios incluye alojamiento declarado); equipo/IP ya en
CLX (CLXVIII manda dentro de IP); KCE/IAI no aparecían en
el repo (CLXIX manda mercados de capitales, bancos
regionales en CLXV); PFF ya titular en ola 8 y SPLV en CII
(CLXX pivote declarado a SPHD/HDV, sin GFC):

- **Comida PCE (CLXVII, FRED):** servicios de comida y
  alojamiento 7,11% del PCE nominal al 2026-09,
  50,28% del total comida (máximo desde 1959, ratio
  1,011×), contra comida en casa 7,03% (percentil 0,4,
  mínimo); juntos 14,14% del PCE contra mediana
  23,12% en 1959–1969, cuando servicios era 26,38%
  de la comida. Nominal i.a. servicios +5,33%, en
  casa +2,50%. Forward SPY 0,008; bucket 45–55%
  (53 trimestres) SPY +4t mediano +15,85%, bucket
  >55% sin trimestres (267 trimestres).
- **IP por dentro (CLXVIII, FRED):** software 43,24%
  de IP nominal al 2026-09, I+D 50,54%, originals
  6,22% residuo calculado; I+D es 53,89% de
  software+I+D (percentil 7,0 desde 1959, ratio
  1,169×, mínimo 52,91% en 2018-09). I.a. nominal
  software +9,57%, I+D +11,85%, originals +4,94%.
  Forward SPY 0,168, forward PIB 0,266; bucket
  50–60% (111 trimestres) SPY +4t +13,68% y buckets
  <50% sin trimestres (267 trimestres).
- **Mercados de capitales (CLXIX, datos reales):**
  bloque común 2006-05→2026-11, 246 meses, con GFC.
  IAI 5,140× CAGR 8,31% vol 22,53% DD mensual −69,4%
  contra KCE 4,048× 7,06% vol 23,06% DD −69,1%, SPY
  contraste 10,91%, XLF contraste 5,85%. Corr.
  KCE-IAI 0,958, betas a SPY 1,307/1,229, beta
  rodante KCE 1,187. Comisiones declaradas KCE
  0,35%, IAI 0,37%. KCE propio desde 2005-11:
  4,398×, CAGR 7,31% (no comparable); yield TTM KCE
  1,85%, IAI 1,26% (crecimiento 2010–2025
  9,14%/8,99%).
- **Alto dividendo (CLXX, datos reales):** bloque
  común 2012-10→2026-11, 169 meses, sin GFC. HDV
  4,164× CAGR 10,66% vol 13,62% DD mensual −26,0%
  contra SPHD 3,644× 9,62% vol 14,46% DD −31,0%,
  SPY contraste 14,33%: el yield mayor no pagó más
  retorno y SPHD tuvo más vol pese al nombre. Betas
  a SPY 0,751/0,708, corr. 0,919, exceso 36m
  −14,11%, SPHD ganó el 46,2% de meses. Comisiones
  declaradas SPHD 0,30%, HDV 0,08%; yield de
  distribución 4,92% contra 3,46% y crecimiento
  2013–2025 5,27% contra 4,79%. Volatilidad de la
  diferencia mensual 5,71% anualizada. HDV propio
  desde 2011 (11,08%, sin GFC), SPY propio desde
  1993 (10,63%).
- **Notebooks:** `notebooks/comida_pce_y_ip.ipynb` y
  `notebooks/mercados_capitales_y_alto_dividendo.ipynb`
  (sin outputs; celdas en tests). **Polish 35:** tira
  de edición a 136 entradas, nav/índice, riesgos
  renumerados a CLXXI, titulares CLXV/CLXVI
  corregidos, primeras columnas sin partir,
  reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/`
  (comida PCE/IP, mercados de capitales/alto
  dividendo) listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_food_services_home.py --refresh  # docs/pcefood-data.js (FRED)
.venv/bin/python macro/ip_software_rd.py                     # docs/ipdetail-data.js
.venv/bin/python strategies/capital_markets_kce_iai.py --refresh  # docs/capmarkets-data.js
.venv/bin/python strategies/high_dividend_sphd_hdv.py        # docs/highdiv-data.js
.venv/bin/python tests/test_wave38.py                        # tests ola 38 + notebooks
node tests/validate_wave38.js                                # validación web ola 38
make test                                                    # todo lo anterior + olas 1-37
```

## Ola 39: salud PCE detalle, equipo detalle, REIT hipotecarios, cash cows

Secciones CLXXI–CLXXIV del sitio (riesgos CLXXV), datos
reales FRED/yfinance, corte salud anual 2025, equipo
FRED 2026-09 y ETF mensual 2026-11 (ajustado al
2026-12-11). Detalle trimestral de salud inexistente
en FRED (CLXXI pivote anual declarado, total salud ya
en CLV); equipo/IP ya en CLX e IP por dentro en
CLXVIII (CLXXII manda dentro del equipo); KCE ya
titular en CLXIX (CLXXIII pivote a REIT hipotecarios
REM/MORT, VNQ contraste ya en XXIX); SPLV/USMV ya en
CII y SPHQ en CXXXII (CLXXIV pivote declarado a cash
cows COWZ/CALF, IJR contraste ya en CLIV):

- **Salud PCE por dentro (CLXXI, FRED anual):**
  hospitales 45,17% de la salud nominal en 2025,
  65,76% de hospitales+médicos (ratio 1,921×,
  percentil 89,7 desde 1929, máximo 67,36% en 1982),
  contra médicos 23,51% y resto 31,32% residuo; salud
  17,10% del PCE contra mediana 5,88% en 1929–1969,
  cuando médicos era 40,03%. Nominal i.a. hospitales
  +7,05%, médicos +5,79%. Forward SPY 0,245; bucket
  60–70% (54 años) SPY +1 año mediano +15,92%,
  buckets <60% sin años SPY y >70% sin años (96 años).
- **Equipo por dentro (CLXXII, FRED):** información
  45,75% del equipo nominal al 2026-09 (+41,74% i.a.),
  industrial 19,63% (+14,26%), transporte 17,26%
  (−1,90%), otro 17,35%; los cuatro suman el total
  Y033. Transporte es 46,79% de transporte+industrial
  (percentil 28,2 desde 1947, ratio 0,879×). Forward
  SPY −0,096, forward PIB 0,044; bucket 45–50% (150
  trimestres) SPY +4t +15,99% (315 trimestres).
- **REIT hipotecarios (CLXXIII, datos reales):**
  bloque común 2011-08→2026-11, 183 meses, sin GFC.
  REM 1,400× CAGR 2,23% vol 23,84% DD mensual −57,3%
  contra MORT 1,394× 2,20% vol 24,40% DD −59,7%, SPY
  contraste 14,45%, VNQ contraste 7,51%. Corr.
  REM-MORT 0,997, betas a SPY 1,156/1,176, captura
  bajada 1,364/1,382. Comisiones declaradas REM
  0,48%, MORT 0,43%. REM propio desde 2007-05: 0,606×,
  CAGR −2,53% con GFC (no comparable); yield TTM REM
  12,27%, MORT 19,90% (crecimiento 2012–2025
  −9,34%/−5,40%).
- **Cash cows (CLXXIV, datos reales):** bloque común
  2017-06→2026-11, 113 meses, sin GFC. COWZ 3,183×
  CAGR 13,08% vol 19,18% DD mensual −27,9% contra
  CALF 2,521× 10,32% vol 23,47% DD −40,1%, SPY
  14,21%, IJR contraste 9,03%: flujo libre con beta
  plena. Betas a SPY 0,992/1,146, corr. 0,884,
  exceso 36m +6,54%, COWZ ganó el 54,0% de meses.
  Comisiones declaradas COWZ 0,49%, CALF 0,59%; yield
  de distribución 2,03% contra 1,16% y crecimiento
  2018–2025 17,40% contra 10,14%. COWZ propio desde
  2016 (13,13%, sin GFC).
- **Notebooks:** `notebooks/salud_pce_y_equipo_detalle.ipynb` y
  `notebooks/reit_hipotecarios_y_cash_cows.ipynb`
  (sin outputs; celdas en tests). **Polish 36:** tira
  de edición a 140 entradas, nav con olas 37–39 e
  índice, riesgos renumerados a CLXXV, primeras
  columnas sin partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/`
  (salud PCE/equipo detalle, REIT hipotecarios/cash
  cows) listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_health_detail.py --refresh        # docs/pcehealth-data.js (FRED anual)
.venv/bin/python macro/equipment_transport_industrial.py     # docs/equipdetail-data.js
.venv/bin/python strategies/mortgage_reit_rem_mort.py --refresh  # docs/mortreit-data.js
.venv/bin/python strategies/cash_cows_cowz_calf.py           # docs/cashcows-data.js
.venv/bin/python tests/test_wave39.py                        # tests ola 39 + notebooks
node tests/validate_wave39.js                                # validación web ola 39
make test                                                    # todo lo anterior + olas 1-38
```


## Ola 40: vivienda PCE detalle, estructuras energía/minería, madera, shareholder yield

Secciones CLXXV–CLXXVIII del sitio (riesgos CLXXIX), datos
reales FRED/yfinance, corte vivienda anual 2025,
estructuras FRED 2026-09 y ETF mensual 2026-11 (ajustado al
2026-12-11). Detalle trimestral de vivienda inexistente
en FRED (CLXXV pivote anual declarado, total ya en CLV);
manufactura/comercial ya en CLXIV (CLXXVI manda energía
contra minería); WOOD/CUT ninguno en el repo (CLXXVII,
XLB contraste ya en XVI); PKW recompra ya titular en XX
y TTAC muerto en Yahoo (CLXXVIII pivote declarado a
shareholder yield SYLD/FYLD, EFA contraste):

- **Vivienda PCE por dentro (CLXXV, FRED anual):**
  propietario imputado 66,12% de vivienda+suministros
  nominal en 2025, 76,57% de propietario+inquilino
  (ratio 3,268×, percentil 83,5 desde 1929, máximo
  78,88% en 2006), contra inquilino 20,23% y
  suministros 12,79% (electricidad 55,35% de
  suministros); total 18,27% del PCE. El alquiler
  imputado no es caja. Nominal i.a. propietario
  +5,81%, inquilino +5,07%, suministros +8,25%.
  Forward SPY −0,29; bucket >75% (29 años) SPY +1 año
  mediano +15,45%, buckets <70% sin años SPY (96 años).
- **Estructuras energía/minería (CLXXVI, FRED):**
  energía+comunicaciones 20,01% de estructuras
  nominales al 2026-09 (+8,94% i.a.), minería/pozos
  11,89% (+21,67%), comercial 33,00%, manufactura
  17,16%, otras 17,94%; los cinco suman el total B009.
  Energía es 62,72% de energía+minería (percentil 50,2
  desde 1958, ratio 1,682×; minería tocó 32,56% de
  estructuras en 2012-06). Forward SPY 0,058, forward
  PIB 0,199; bucket 60–70% (109 trimestres) SPY +4t
  +17,52% (271 trimestres).
- **Madera global (CLXXVII, datos reales):** bloque
  común 2008-06→2026-11, 221 meses, cola GFC dentro.
  WOOD 1,881× CAGR 3,49% vol 22,47% DD mensual −56,9%
  contra CUT 2,184× 4,33% vol 22,68% DD −53,8%, SPY
  contraste 11,94%, XLB contraste 7,34%. Corr.
  WOOD-CUT 0,956, betas a SPY 1,155/1,169, captura
  bajada 1,372/1,368. Comisiones declaradas WOOD
  0,39%, CUT 0,76%. CUT propio desde 2007-11: 1,694×,
  CAGR 2,81%, DD −64,2% con GFC entera; yield TTM WOOD
  2,75%, CUT 2,69% (crecimiento 2015–2025
  6,37%/7,18%).
- **Shareholder yield (CLXXVIII, datos reales):**
  bloque común 2013-12→2026-11, 155 meses, sin GFC.
  SYLD 3,454× CAGR 10,07% vol 20,26% DD mensual −37,1%
  contra FYLD 2,583× 7,63% vol 16,10% DD −34,3%, SPY
  13,11%, EFA contraste 6,21%: dividendo+recompra tras
  SPY. Betas a SPY 1,105/0,819, corr. 0,799, exceso
  36m −18,01%. Comisiones declaradas SYLD/FYLD 0,59%;
  yield de distribución 1,84% contra 3,06% y
  crecimiento 2019–2025 10,99% contra 6,44% (SYLD sin
  distribuciones en Yahoo hasta 2018). SYLD propio
  desde 2013 (10,88%, sin GFC).
- **Notebooks:** `notebooks/vivienda_pce_y_estructuras_energia.ipynb` y
  `notebooks/madera_y_shareholder_yield.ipynb`
  (sin outputs; celdas en tests). **Polish 37:** tira
  de edición a 144 entradas, nav con ola 40 e índice,
  riesgos renumerados a CLXXIX, primeras columnas sin
  partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/`
  (vivienda PCE/estructuras energía, madera/shareholder
  yield) listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_housing_detail.py --refresh        # docs/pcehousing-data.js (FRED anual)
.venv/bin/python macro/structures_power_mining.py             # docs/structpower-data.js
.venv/bin/python strategies/timber_wood_cut.py --refresh      # docs/timber-data.js
.venv/bin/python strategies/shareholder_yield_syld_fyld.py    # docs/shareholderyield-data.js
.venv/bin/python tests/test_wave40.py                         # tests ola 40 + notebooks
node tests/validate_wave40.js                                 # validación web ola 40
make test                                                     # todo lo anterior + olas 1-39
```

## Ola 41: transporte PCE detalle, IP originals, agua, momentum cuantitativo

Secciones CLXXIX–CLXXXII del sitio (riesgos CLXXXIII), datos
reales FRED/yfinance, corte transporte anual 2025,
IP FRED 2026-09 y ETF mensual 2026-11 (ajustado al
2026-12-11). Detalle trimestral de transporte inexistente
en FRED (CLXXIX pivote anual declarado, total ya en CLXIII);
originals Y020 directo (CLXXX, en CLXVIII era residuo);
PHO/FIW ninguno en el repo (CLXXXI, XLU contraste ya en
XVI); MTUM ya titular en XCVII y VMOT muerto en Yahoo
(CLXXXII pivote declarado a QMOM/SPMO, MTUM contraste):

- **Transporte PCE por dentro (CLXXIX, FRED anual):**
  servicios de vehículo 56,72% del transporte nominal
  en 2025 (ratio 1,311× sobre público, percentil 28,9
  desde 1929, máximo 75,57% en 2020 COVID), contra
  público 43,28%; mantenimiento 71,14% de vehículo y
  aéreo 63,74% de público; total 3,37% del PCE.
  Nominal i.a. vehículo +6,93%, público +5,12%.
  Forward SPY −0,253; bucket >70% un solo año,
  buckets <50% sin años SPY (96 años).
- **IP originals (CLXXX, FRED):** originals de
  entretenimiento 6,22% de la IP al 2026-09, mínimo
  de la serie (percentil 0,4 desde 1959, ratio 0,144×
  sobre software, máximo 34,24% en 1959-03), software
  43,24%, I+D 50,54%; los tres suman el total Y001.
  I.a. originals +4,94%, software +9,57%, I+D
  +11,85%. Forward SPY 0,027, forward PIB 0,273;
  buckets >20% sin trimestres SPY (267 trimestres).
- **Agua (CLXXXI, datos reales):** bloque común
  2007-05→2026-11, 234 meses, GFC dentro. PHO 4,192×
  CAGR 7,63% vol 19,15% DD mensual −50,3% contra FIW
  6,509× 10,08% vol 18,84% DD −46,1%, SPY contraste
  10,35%, XLU contraste 7,49%. Corr. PHO-FIW 0,974,
  betas a SPY 1,058/1,039. Comisiones declaradas PHO
  0,59%, FIW 0,50%. PHO propio desde 2005-12: 5,706×,
  CAGR 8,68%, DD −50,3% con GFC entera; yield TTM PHO
  0,49%, FIW 0,88% (crecimiento 2015–2025
  8,83%/12,60%).
- **Momentum cuantitativo (CLXXXII, datos reales):**
  bloque común 2015-12→2026-11, 131 meses, sin GFC.
  QMOM 2,960× CAGR 10,45% vol 21,77% DD mensual
  −27,8% contra SPMO 5,539× 16,98% vol 17,92% DD
  −21,6%, SPY 14,23%, MTUM contraste 13,59%: el
  envoltorio manda. Betas a SPY 1,134/1,004, corr.
  0,751, exceso 36m −30,04%. Comisiones declaradas
  QMOM 0,28%, SPMO 0,13%; yield de distribución
  0,55% contra 0,89% y crecimiento 2022–2025
  −21,40% contra −2,61% (QMOM irregular, casi cero
  en 2019). SPMO propio desde 2015-10 (16,58%, sin
  GFC).
- **Notebooks:** `notebooks/transporte_pce_y_ip_originals.ipynb` y
  `notebooks/agua_y_momentum_cuantitativo.ipynb`
  (sin outputs; celdas en tests). **Polish 38:** tira
  de edición a 148 entradas, nav con ola 41 e índice,
  riesgos renumerados a CLXXXIII, primeras columnas sin
  partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/`
  (transporte PCE/IP originals, agua/momentum
  cuantitativo) listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_transport_detail.py --refresh      # docs/pcetransport-data.js (FRED anual)
.venv/bin/python macro/ip_originals_detail.py                 # docs/iporiginals-data.js
.venv/bin/python strategies/water_pho_fiw.py --refresh        # docs/water-data.js
.venv/bin/python strategies/momentum_qmom_spmo.py             # docs/momentumq-data.js
.venv/bin/python tests/test_wave41.py                         # tests ola 41 + notebooks
node tests/validate_wave41.js                                 # validación web ola 41
make test                                                     # todo lo anterior + olas 1-40
```

## Ola 42: recreación PCE detalle, estructuras oficina/alojamiento, energía limpia, multifactor

Secciones CLXXXIII–CLXXXVI del sitio (riesgos CLXXXVII), datos
reales FRED/yfinance, corte recreación FRED 2026-09,
estructuras anual 2025 y ETF mensual 2026-11 (ajustado al
2026-12-11). Servicios/PCE ya en CLXIII (CLXXXIII total
bienes+servicios calculado declarado); detalle trimestral
de oficina/alojamiento inexistente en FRED (CLXXXIV pivote
anual declarado); TAN/ICLN ya en LXI (CLXXXV pivote
declarado a PBW/QCLN, ICLN contraste en bloque propio);
QUAL ya titular en XCVII/CXXXII (CLXXXVI pivote declarado
a multifactor GSLC/LRGF, QUAL contraste):

- **Recreación PCE por dentro (CLXXXIII, FRED):**
  bienes recreativos 47,08% del total calculado al
  2026-09 (ratio 0,890× sobre servicios, percentil
  40,2 desde 1959, máximo 59,15% en 1973-03),
  servicios 52,92%; total 7,29% del PCE, bienes
  31,58% de duraderos, servicios 5,60% de servicios
  PCE. I.a. bienes +9,67%, servicios +6,57%.
  Forward SPY −0,169, forward PIB 0,103; bucket
  >52% solo 4 trimestres SPY (267 trimestres).
- **Estructuras oficina/alojamiento (CLXXXIV, FRED
  anual):** oficina 79,24% de oficina+alojamiento
  en 2025 (ratio 3,816×, percentil 72,2 desde 1929,
  máximo 85,97% en 1977), alojamiento 20,76%;
  oficina 40,38% de comercial y salud, alojamiento
  18,19% de otras, juntos 15,81% de estructuras.
  Nominal i.a. oficina +13,76%, alojamiento
  −0,59%. Forward SPY 0,089; bucket >82% un solo
  año SPY (96 años).
- **Energía limpia (CLXXXV, datos reales):** bloque
  común 2007-02→2026-11, 237 meses, GFC dentro. PBW
  0,341× CAGR −5,30% vol 36,08% DD mensual −85,6%
  contra QCLN 2,295× 4,30% vol 33,31% DD −73,8%,
  SPY contraste 10,70%, ICLN propio −4,53%. Corr.
  PBW-QCLN 0,953, betas a SPY 1,657/1,597.
  Comisiones declaradas PBW 0,63%, QCLN 0,59%. PBW
  propio desde 2005-03: 0,438×, CAGR −3,73%; yield
  TTM PBW 3,15%, QCLN 0,23% (crecimiento 2015–2025
  −4,07%/−0,26%).
- **Multifactor (CLXXXVI, datos reales):** bloque
  común 2015-09→2026-11, 134 meses, sin GFC. GSLC
  4,180× CAGR 13,66% vol 14,74% DD mensual −24,5%
  contra LRGF 3,859× 12,85% vol 15,11% DD −22,8%,
  SPY 14,59%, QUAL contraste 13,80%: beta con tilts.
  Betas a SPY 0,978/0,987, corr. 0,982, exceso 36m
  −3,59%. Comisiones declaradas GSLC 0,09%, LRGF
  0,08%; yield de distribución 1,09% contra 1,15%
  y crecimiento 2016–2025 9,64% contra 10,70%.
  LRGF propio desde 2015-04 (11,76%, sin GFC).
- **Notebooks:** `notebooks/recreacion_pce_y_estructuras_oficina.ipynb` y
  `notebooks/energia_limpia_y_multifactor.ipynb`
  (sin outputs; celdas en tests). **Polish 39:** tira
  de edición a 152 entradas, nav con ola 42 e índice,
  riesgos renumerados a CLXXXVII, primeras columnas sin
  partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/`
  (recreación PCE/estructuras oficina, energía
  limpia/multifactor) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/pce_recreation_detail.py --refresh    # docs/pcerecgoods-data.js (FRED)
.venv/bin/python macro/structures_office_lodging.py          # docs/structoffice-data.js (FRED anual)
.venv/bin/python strategies/clean_energy_pbw_qcln.py --refresh  # docs/cleanpbw-data.js
.venv/bin/python strategies/multifactor_gslc_lrgf.py         # docs/multifactor-data.js
.venv/bin/python tests/test_wave42.py                        # tests ola 42 + notebooks
node tests/validate_wave42.js                                # validación web ola 42
make test                                                    # todo lo anterior + olas 1-41
```

## Ola 43: finanzas PCE detalle, estructuras salud/educación, China internet, foso ancho

Secciones CLXXXVII–CLXXXX del sitio (riesgos CLXXXXI), datos
reales FRED/yfinance, corte finanzas/estructuras anual
2025 y ETF mensual 2026-11 (ajustado al 2026-12-11).
Detalle trimestral de finanzas PCE inexistente en FRED
(CLXXXVII pivote anual declarado; total en CLV, DIMP
imputado/depositario y otros sin pago, no depósito
puro); salud/educación anual (oficina/alojamiento en
CLXXXIV); KWEB/CQQQ ninguno titular antes (FXI
contraste); MOAT/MOTI ninguno titular antes, QUAL
contraste en el común y COWZ en bloque propio (QUAL
ya en XCVII/CXXXII y COWZ en CLXXIV: declarado):

- **Finanzas PCE por dentro (CLXXXVII, FRED anual):**
  seguros 32,88% del total en 2025, mínimo histórico
  (ratio 0,49× sobre el resto, percentil 1,0 desde
  1929, máximo 64,33% en 1942), imputados sin pago
  34,93% y cargos 32,19%; total 7,90% del PCE,
  11,47% de servicios. Identidad exacta (residuo
  máximo 0,001 miles M). I.a. seguros +4,88%,
  imputados +9,74%, cargos +11,94%. Forward SPY
  0,150; bucket >55% sin años SPY (96 años).
- **Estructuras salud/educación (CLXXXVIII, FRED
  anual):** salud 70,94% de salud+educación en 2025
  (ratio 2,441×, percentil 66,0 desde 1929, máximo
  87,16% en 1975), educación 29,06%; salud 22,48%
  de comercial y salud, educación 15,83% de otras,
  juntos 9,83% de estructuras. Nominal i.a. salud
  +6,89%, educación −0,99%. Forward SPY 0,158;
  buckets extremos sin años SPY (96 años).
- **China internet (CLXXXIX, datos reales):** bloque
  común 2013-08→2026-11, 159 meses, sin GFC. KWEB
  1,051× CAGR 0,38% vol 33,37% DD mensual −77,1%
  contra CQQQ 1,434× 2,76% vol 28,88% DD −69,4%,
  SPY contraste 13,89%, FXI 1,57%. Corr. KWEB-CQQQ
  0,870, betas a SPY 0,683/0,803. Comisiones
  declaradas KWEB 0,69%, CQQQ 0,65%. CQQQ propio
  desde 2010-01: 1,855×, CAGR 3,74%; yield TTM
  KWEB 9,36% irregular, CQQQ 2,95% (crecimiento
  2016–2025 19,75%/7,34%).
- **Foso ancho (CLXXXX, datos reales):** bloque
  común 2015-07→2026-11, 136 meses, sin GFC. MOAT
  4,260× CAGR 13,64% vol 16,95% DD mensual −21,2%
  contra MOTI 1,768× 5,16% vol 16,67% DD −30,2%,
  SPY 13,47%, QUAL contraste 12,90%, COWZ propio
  13,13%: geografía con beta. Betas a SPY
  1,002/0,790, corr. 0,805, exceso 36m +13,73%.
  Comisiones declaradas MOAT 0,46%, MOTI 0,58%;
  yield de distribución 1,25% contra 3,19% y
  crecimiento 2016–2025 14,72% contra 13,77%.
  MOAT propio desde 2012-04 (13,82%, sin GFC).
- **Notebooks:** `notebooks/finanzas_pce_y_estructuras_salud_educacion.ipynb` y
  `notebooks/china_internet_y_foso_ancho.ipynb`
  (sin outputs; celdas en tests). **Polish 40:** tira
  de edición a 156 entradas, nav con ola 43 e índice,
  riesgos renumerados a CLXXXXI, primeras columnas sin
  partir, reduced-motion, print sin tira.
- **Borradores sociales** en `content/drafts/`
  (finanzas PCE/estructuras salud-educación, China
  internet/foso ancho) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/pce_financial_detail.py --refresh    # docs/pcefin-data.js (FRED anual)
.venv/bin/python macro/structures_health_education.py       # docs/structhealthed-data.js (FRED anual)
.venv/bin/python strategies/china_internet_kweb_cqqq.py --refresh  # docs/chinainternet-data.js
.venv/bin/python strategies/wide_moat_moat_moti.py          # docs/widemoat-data.js
.venv/bin/python tests/test_wave43.py                       # tests ola 43 + notebooks
node tests/validate_wave43.js                               # validación web ola 43
make test                                                   # todo lo anterior + olas 1-42
```

## Ola 44: otros servicios PCE, energía/comunicación, China amplia, dividendo calidad

Secciones CLXXXXI–CLXXXXIV del sitio (riesgos CLXXXXV), datos
reales FRED/yfinance, corte macro anual 2025 y ETF mensual
2026-11 (ajustado al 2026-12-11). Detalle trimestral de
otros servicios PCE inexistente en FRED (CLXXXXI pivote
anual declarado; solo el total DOTS trimestral vive, resto
residuo calculado); energía/comunicación anual (padre
trimestral en CLXXVI); FXI solo contraste antes en CLXXXIX
y MCHI nuevo, EEM contraste ya en CXVII; DGRO ya titular
en CVII con VIG/SCHD contraste y DGRW nuevo: declarado.
Cada sección nueva abre con una frase en llano y números
grandes; la metodología va plegada en un desplegable.

- **Otros servicios PCE (CLXXXXI, FRED anual):** educación
  20,98% del total en 2025 (ratio 1,137× sobre
  comunicación, percentil 64,9 desde 1929, máximo 26,35%
  en 2013), comunicación 18,45%, profesionales 17,41% y
  resto residuo 43,16%; total 8,31% del PCE, 12,06% de
  servicios. I.a. educación +3,19%, comunicación +2,79%,
  profesionales +8,18%. Correlación con SPY del año
  siguiente 0,03; solo el bucket >21% tiene años SPY
  (96 años).
- **Estructuras energía/comunicación (CLXXXXII, FRED
  anual):** energía 84,9% de energía+comunicación en 2025
  (ratio 5,621×, percentil 99,0 desde 1929, máximo 85,17%
  en 2014), comunicación 15,1%; par 18,7% de estructuras.
  Identidad energía+comunicación = padre exacta. Nominal
  i.a. energía +3,6%, comunicación +1,06%. Correlación
  con SPY del año siguiente 0,215 (96 años).
- **China amplia (CLXXXXIII, datos reales):** bloque
  común 2011-03→2026-11, 188 meses, sin GFC en el común.
  FXI 1,034× CAGR 0,21% vol 23,78% DD mensual −56,8%
  contra MCHI 1,255× 1,46% vol 23,28% DD −58,7%, SPY
  contraste 13,48%, EEM 3,49%. Corr. FXI-MCHI 0,972,
  betas a SPY 0,657/0,681. Comisiones declaradas FXI
  0,74%, MCHI 0,59%. FXI propio desde 2004-10 con GFC:
  2,97×, CAGR 5,05%, DD −65,6%; yield TTM 2,16%/2,31%
  (crecimiento 2016–2025 −0,1%/6,45%).
- **Dividendo calidad (CLXXXXIV, datos reales):** bloque
  común 2014-06→2026-11, 149 meses, sin GFC. DGRW
  4,138× CAGR 12,11% vol 13,64% DD mensual −19,3% contra
  DGRO 4,219× 12,29% vol 13,6% DD −21,9%, SPY 13,06%,
  VIG contraste 11,78%, SCHD 12,14%. Betas a SPY
  0,893/0,853, corr. 0,962. Comisiones declaradas DGRW
  0,28%, DGRO 0,08%; yield de distribución 1,3% contra
  1,92% y crecimiento 2016–2025 6,73% contra 12,62%.
  DGRW propio desde 2013-05 (12,63%, sin GFC).
- **Notebooks:** `notebooks/otros_servicios_pce_y_estructuras_energia_comunicacion.ipynb` y
  `notebooks/china_amplia_y_dividendo_calidad.ipynb`
  (sin outputs; celdas en tests). **Polish 41:** tira de
  edición a 160 entradas, nav sticky con progreso, tema
  claro/oscuro persistente, ticker pausable con titulares
  reales, contadores del DOM, count-up del hero, draw-in
  de gráficas, descarga PNG/CSV por gráfica, pausa de
  movimiento, OG/Twitter, footer con fuentes y aviso,
  reduced-motion y print sin ticker. Sin gradientes.
- **Borradores sociales** en `content/drafts/`
  (otros servicios PCE/energía-comunicación, China
  amplia/dividendo calidad) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/pce_other_detail.py --refresh    # docs/pceother-data.js (FRED anual)
.venv/bin/python macro/structures_power_communication.py  # docs/structpowcomm-data.js (FRED anual)
.venv/bin/python strategies/china_broad_fxi_mchi.py --refresh  # docs/chinabroad-data.js
.venv/bin/python strategies/dividend_quality_dgrw_dgro.py  # docs/divquality-data.js
.venv/bin/python tests/test_wave44.py                   # tests ola 44 + notebooks
node tests/validate_wave44.js                           # validación web ola 44 + polish41
make test                                               # todo lo anterior + olas 1-43
```

## Ola 45: PCE sin fines de lucro, alojamiento/salud, India, VIG/VYM

Secciones CLXXXXV–CLXXXXVIII del sitio (riesgos CLXXXXIX), datos
reales FRED/yfinance, corte macro anual 2025 y ETF mensual
2026-11 (ajustado al 2026-12-11). El detalle trimestral
NPISH sí existe en FRED (CLXXXXV usa el anual por la
identidad, declarado); alojamiento/salud anual con
detalle trimestral inexistente (alojamiento en CLXXXIV y
salud en CLXXXVIII: par nuevo); INDA/INDY nuevos con EEM
contraste ya en CXVII; VIG ya titular en CVII y SCHD
contraste desde 2011 sin truncar el común 2006: declarado.
Cada sección nueva abre con una frase en llano y números
grandes; la metodología va plegada en un desplegable.

- **PCE sin fines de lucro (CLXXXXV, FRED anual):** final
  610,6 miles M en 2025, 2,93% del PCE (percentil 83,6
  desde 1959, máximo 3,39% en 2020) y 4,25% de
  servicios; producción bruta 2.312,5 (11,08% del PCE)
  e ingresos por ventas 1.701,9 (73,59% de la bruta).
  I.a. final −0,6%, bruta +4,99%, ingresos +7,15%.
  Correlación con SPY del año siguiente −0,064 (66
  años); trimestral 2026T3 en 685,5 miles M SAAR.
- **Estructuras alojamiento/salud (CLXXXXVI, FRED
  anual):** salud 67,99% de alojamiento+salud en 2025
  (ratio 2,124×, percentil 77,3 desde 1929, máximo
  83,47% en 1976), alojamiento 32,01%; par 10,26% de
  estructuras. Nominal i.a. salud +6,89%, alojamiento
  −0,59%. Correlación con SPY del año siguiente 0,196
  (96 años).
- **India (CLXXXXVII, datos reales):** bloque común
  2012-02→2026-11, 177 meses, sin GFC en el común.
  INDA 2,367× CAGR 6,01% vol 18,49% DD mensual −34,0%
  contra INDY 2,45× 6,26% vol 18,92% DD −34,0%, SPY
  contraste 13,99%, EEM 4,23%. Corr. INDA-INDY 0,984,
  betas a SPY 0,678/0,688. Comisiones declaradas INDA
  0,61%, INDY 0,65%. Distribuciones irregulares: yield
  TTM INDA 0,0% e INDY 8,54% por un pago grande en
  dic-2025, no yield estable.
- **VIG/VYM (CLXXXXVIII, datos reales):** bloque común
  2006-11→2026-11, 240 meses, con GFC. VIG 6,88× CAGR
  10,12% vol 13,41% DD mensual −41,1% contra VYM
  5,799× 9,19% vol 14,52% DD −51,8%, SPY 10,61%, SCHD
  contraste 13,44% desde 2011. Betas a SPY
  0,833/0,867, corr. 0,946. Comisiones declaradas VIG
  0,04%, VYM 0,04%; yield de distribución 1,53%
  contra 2,35% y crecimiento 2016–2025 7,69% contra
  5,27%.
- **Notebooks:** `notebooks/npish_pce_y_estructuras_alojamiento_salud.ipynb` y
  `notebooks/india_y_vig_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 42:** tira de
  edición a 164 entradas, botón para copiar el enlace
  de cada sección, sección activa marcada en la tira y
  distintivo «nuevo» en las 4 secciones, sobre polish41
  (nav sticky con progreso, tema claro/oscuro
  persistente, ticker pausable con titulares reales,
  contadores del DOM, count-up del hero, draw-in de
  gráficas, descarga PNG/CSV por gráfica, pausa de
  movimiento, OG/Twitter, footer con fuentes y aviso,
  reduced-motion y print sin ticker). Sin gradientes.
  Copy humanizada: 29 titulares históricos y 12 intros
  del índice reescritos con la skill humanizer, cifras
  y fuentes intactas.
- **Borradores sociales** en `content/drafts/`
  (NPISH/alojamiento-salud, India/VIG-VYM) listos para
  aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_nonprofit_detail.py --refresh    # docs/pcenonprofit-data.js (FRED anual)
.venv/bin/python macro/structures_lodging_health.py  # docs/structlodghealth-data.js (FRED anual)
.venv/bin/python strategies/india_inda_indy.py --refresh  # docs/india-data.js
.venv/bin/python strategies/dividend_growth_yield_vig_vym.py  # docs/vigvym-data.js
.venv/bin/python tests/test_wave45.py                   # tests ola 45 + notebooks
node tests/validate_wave45.js                           # validación web ola 45 + polish42
make test                                               # todo lo anterior + olas 1-44
```

## Ola 46: social/religioso PCE, oficina/salud, Japón, HDV/VYM

Secciones CLXXXXIX–CCII del sitio (riesgos CCIII), datos
reales FRED/yfinance, corte macro anual 2025 y ETF mensual
2026-11 (ajustado al 2026-12-11). El detalle trimestral
DSOC no existe en FRED y el reparto religioso/bienestar
tampoco es serie PCE (CLXXXXIX pivote declarado con
detalle NPISH por tipo, otra clasificación);
oficina/salud anual con detalle trimestral inexistente
(oficina en CLXXXIV y salud en CLXXXVIII/CLXXXXVI: par
nuevo); EWJ/DXJ nuevos con EFA contraste ya en XXXII;
HDV ya titular en CLXX y VYM en CLXXXXVIII con SCHD
contraste desde 2011 sin truncar el común: declarado.
Cada sección nueva abre con una frase en llano y números
grandes; la metodología va plegada en un desplegable.

- **PCE social y religioso (CLXXXXIX, FRED anual):**
  352,6 miles M en 2025, 20,33% de otros servicios
  (máximo desde 1929, percentil 100) y 1,69% del PCE.
  Detalle NPISH: final religioso 111,3 (46,24% del par
  con servicios sociales) contra social 129,4
  (53,76%); ingresos/bruta 7,57% contra 48,38%. I.a.
  rubro +6,94%. Correlación con SPY del año siguiente
  0,183 (96 años; bucket >25% sin años).
- **Estructuras oficina/salud (CC, FRED anual):**
  oficina 64,24% de oficina+salud en 2025 (ratio
  salud/oficina 0,557×, percentil 56,7 desde 1929),
  salud 35,76%; par 19,5% de estructuras. Nominal i.a.
  oficina +13,76%, salud +6,89%. Correlación con SPY
  del año siguiente 0,142 (96 años).
- **Japón (CCI, datos reales):** bloque común
  2006-06→2026-11, 245 meses, con GFC. EWJ 2,324× CAGR
  4,22% vol 15,17% DD mensual −48,9% contra DXJ 5,825×
  9,01% vol 16,81% DD −45,6%, SPY contraste 10,94%,
  EFA 5,18%. Corr. EWJ-DXJ 0,83, betas a SPY
  0,731/0,700. Comisiones declaradas EWJ 0,49%, DXJ
  0,48%. EWJ propio desde 1996 (2,67%); yield de
  distribución EWJ 4,08% y DXJ 0,95% (TTM, no SEC).
- **HDV/VYM (CCII, datos reales):** bloque común
  2011-03→2026-11, 188 meses, sin GFC. HDV 5,186× CAGR
  11,08% vol 13,21% DD mensual −26,0% contra VYM
  5,799× 11,87% vol 12,93% DD −24,0%, SPY 13,48%,
  SCHD contraste 13,44% desde 2011. Betas a SPY
  0,671/0,815, corr. 0,919. Comisiones declaradas HDV
  0,08%, VYM 0,04%; yield de distribución 3,46% contra
  2,35% y crecimiento 2016–2025 4,2% contra 5,27%.
- **Notebooks:** `notebooks/social_religioso_pce_y_estructuras_oficina_salud.ipynb` y
  `notebooks/japon_ewj_dxj_y_hdv_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 43:** tira de
  edición a 168 entradas, buscador de la tira con conteo
  y tecla «/», filtro «solo nuevas» y distintivo
  «nuevo» movido a las 4 secciones, sobre polish42
  (copiar enlace, sección activa en la tira, nav sticky
  con progreso, tema claro/oscuro persistente, ticker
  pausable con titulares reales, contadores del DOM,
  count-up del hero, draw-in de gráficas, descarga
  PNG/CSV por gráfica, pausa de movimiento, OG/Twitter,
  footer con fuentes y aviso, reduced-motion y print
  sin ticker). Sin gradientes. Copy humanizada: 24
  titulares históricos y 12 intros del índice
  reescritos con la skill humanizer, cifras y fuentes
  intactas.
- **Borradores sociales** en `content/drafts/`
  (social/religioso-oficina-salud, Japón/HDV-VYM)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_social_religious_detail.py --refresh  # docs/pcesocrel-data.js (FRED anual)
.venv/bin/python macro/structures_office_health.py      # docs/structofficehealth-data.js (FRED anual)
.venv/bin/python strategies/japan_ewj_dxj.py --refresh  # docs/japan-data.js
.venv/bin/python strategies/high_dividend_hdv_vym.py    # docs/hdvvym-data.js
.venv/bin/python tests/test_wave46.py                   # tests ola 46 + notebooks
node tests/validate_wave46.js                           # validación web ola 46 + polish43
make test                                               # todo lo anterior + olas 1-45
```

## Ola 47: profesional PCE, comercial/otras, Alemania, SPYD/VYM

Secciones CCIII–CCVI del sitio (riesgos CCVII), datos
reales FRED/yfinance, corte macro anual 2025 y ETF mensual
2026-11 (ajustado al 2026-12-11). El detalle trimestral
profesional no existe en FRED (CCIII anual desde 1959 con
resto residuo calculado); comercial/otras anual desde
1929 con el par trimestral de los padres vivo desde 1958
(declarado); HEWG está muerto en Yahoo y se liquidó en
agosto de 2024, así que el fondo cubierto es HEZU,
eurozona y no solo Alemania (CCV pivote declarado, EZU
contraste en el común); SPYD nuevo y VYM ya titular en
CLXXXXVIII/CCII con SCHD contraste desde 2011 sin truncar
el común: declarado. Cada sección nueva abre con una frase
en llano y números grandes; la metodología va plegada en
un desplegable.

- **PCE profesional y otros (CCIII, FRED anual):**
  301,9 miles M en 2025, legal 52,75% del rubro
  (percentil 31,3 desde 1959), contabilidad 25,72% y
  resto residuo 21,53%; 17,41% de otros servicios y
  1,45% del PCE. Ratio legal/contabilidad 2,05× (en
  los sesenta cerca de 7×). I.a. legal +10,23%,
  contabilidad +4,74%. Correlación con SPY del año
  siguiente −0,077 (66 años; bucket <40% sin años).
- **Estructuras comercial/otras (CCIV, FRED anual):**
  comercial y salud 63,22% de comercial+otras en 2025
  (ratio 1,719×, percentil 61,9 desde 1929), otras
  36,78%; par 49,07% de estructuras. Nominal i.a.
  comercial +3,46%, otras +3,05%, total −1,15%.
  Correlación con SPY del año siguiente −0,053
  (96 años).
- **Alemania (CCV, datos reales):** bloque común
  2014-09→2026-11, 146 meses, sin GFC. EWG 1,921× CAGR
  5,51% vol 19,23% DD mensual −41,7% contra HEZU
  3,235× 10,13% vol 15,74% DD −25,7%, SPY contraste
  13,24%, EZU sin cubrir 6,96%. Corr. EWG-HEZU 0,883,
  betas a SPY 1,021/0,837. Comisiones declaradas EWG
  0,49%, HEZU 0,53%. EWG propio desde 1996 (6,07%);
  yield de distribución EWG 2,11% y HEZU 2,64% (TTM,
  no SEC).
- **SPYD/VYM (CCVI, datos reales):** bloque común
  2015-10→2026-11, 133 meses, sin GFC. SPYD 2,705× CAGR
  9,39% vol 17,8% DD mensual −36,6% contra VYM
  3,296× 11,36% vol 13,81% DD −24,0%, SPY 13,86%,
  SCHD contraste 13,44% desde 2011. Betas a SPY
  0,89/0,811, corr. 0,924. Comisiones declaradas SPYD
  0,07%, VYM 0,04%; yield de distribución 4,34% contra
  2,35% y crecimiento 2016–2025 2,89% contra 5,27%.
- **Notebooks:** `notebooks/profesional_pce_y_estructuras_comercial_otras.ipynb` y
  `notebooks/alemania_ewg_hezu_y_spyd_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 44:** tira de
  edición a 172 entradas, barra rehecha con buscador,
  filtro «solo nuevas» de la ola 47, conteo y salto
  entre nuevas (botón y tecla «n»), distintivo «nuevo»
  movido a las 4 secciones, sobre polish43 (buscador de
  la tira, copiar enlace, sección activa, nav sticky
  con progreso, tema claro/oscuro persistente, ticker
  pausable con titulares reales, contadores del DOM,
  count-up del hero, draw-in de gráficas, descarga
  PNG/CSV por gráfica, pausa de movimiento, OG/Twitter,
  footer con fuentes y aviso, reduced-motion y print
  sin ticker). Sin gradientes. Copy humanizada: 24
  titulares históricos y 12 intros del índice
  reescritos con la skill humanizer, cifras y fuentes
  intactas (incluida la corrección del titular CLXII,
  que repetía el de aristócratas SDY/DVY sobre la
  sección IVV/VOO).
- **Borradores sociales** en `content/drafts/`
  (profesional/comercial-otras, Alemania/SPYD-VYM)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_professional_detail.py --refresh  # docs/pceprof-data.js (FRED anual)
.venv/bin/python macro/structures_commercial_other.py      # docs/structcommother-data.js (FRED anual)
.venv/bin/python strategies/germany_ewg_hezu.py --refresh  # docs/germany-data.js
.venv/bin/python strategies/high_dividend_spyd_vym.py      # docs/spydvym-data.js
.venv/bin/python tests/test_wave47.py                   # tests ola 47 + notebooks
node tests/validate_wave47.js                           # validación web ola 47 + polish44
make test                                               # todo lo anterior + olas 1-46
```

## Ola 48: comunicación PCE, manufactura/comercial, Reino Unido, DIV/VYM

Secciones CCVII–CCX del sitio (riesgos CCXI), datos
reales FRED/yfinance, corte macro anual 2025 y ETF mensual
2026-11 (ajustado al 2026-12-11). El detalle trimestral
de comunicación no existe en FRED (CCVII anual desde 1929,
internet contabilizado por la BEA desde 1987);
manufactura/comercial anual desde 1929 con el par
trimestral ya en CLXIV desde 1958 (duplicado declarado);
HEWU está muerto en Yahoo y se liquidó en 2023, así que
sin fondo cubierto vivo el par del Reino Unido es EWU
contra FLGB, mismo país sin cubrir (CCIX pivote declarado,
EWUS contraste en el común); DIV nuevo y VYM ya titular en
CLXXXXVIII/CCII/CCVI con SCHD contraste desde 2011 sin
truncar el común: declarado. Rutas limpias nuevas
`/macro/` y `/estrategias/` como puertas de entrada que
enlazan a las anclas de siempre, sin romper URLs. Cada
sección nueva abre con una frase en llano y números
grandes; la metodología va plegada en un desplegable.

- **Comunicación PCE (CCVII, FRED anual):**
  319,9 miles M en 2025, telecomunicación 58,62% del
  rubro, internet 36,45% (percentil 100 desde 1929, en
  máximo) y postal 4,94%; 18,45% de otros servicios y
  1,53% del PCE. Ratio telecom/internet 1,61×. I.a.
  internet +5,46%, telecom +2,24%, postal −8,48%.
  Correlación con SPY del año siguiente 0,069 (96 años;
  régimen internet >35% con 1 año).
- **Estructuras manufactura/comercial (CCVIII, FRED anual):**
  comercial y salud 58,15% de manufactura+comercial en
  2025 (ratio 1,389×, percentil 26,8 desde 1929),
  manufactura 41,85%; par 53,35% de estructuras.
  Nominal i.a. manufactura −12,14%, comercial +3,46%,
  total −1,15%. Correlación con SPY del año siguiente
  −0,279 (96 años).
- **Reino Unido (CCIX, datos reales):** bloque común
  2017-11→2026-11, 108 meses, sin GFC. EWU 1,880× CAGR
  7,27% vol 16,26% DD mensual −30,0% contra FLGB
  1,965× 7,79% vol 16,74% DD −30,1%, SPY contraste
  13,70%, EWUS small-cap 3,03%. Corr. EWU-FLGB 0,993,
  betas a SPY 0,741/0,787. Comisiones declaradas EWU
  0,50%, FLGB 0,09%. EWU propio desde 1996 (5,98%, DD
  −59,9% con GFC); yield de distribución EWU 3,23% y
  FLGB 2,96% (TTM, no SEC).
- **DIV/VYM (CCX, datos reales):** bloque común
  2013-03→2026-11, 164 meses, sin GFC. DIV 1,788× CAGR
  4,34% vol 16,63% DD mensual −44,9% contra VYM
  4,405× 11,46% vol 13,25% DD −24,0%, SPY 13,84%,
  SCHD contraste 13,44% desde 2011. Betas a SPY
  0,828/0,825, corr. 0,838. Comisiones declaradas DIV
  0,45%, VYM 0,04%; yield de distribución 7,01% contra
  2,35% y crecimiento 2016–2025 −0,25% contra 5,27%.
- **Notebooks:** `notebooks/comunicacion_pce_y_estructuras_manufactura_comercial.ipynb` y
  `notebooks/reino_unido_ewu_flgb_y_div_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 45:** tira de
  edición a 176 entradas, barra con buscador, filtro
  «solo nuevas» de la ola 48, conteo, botón para limpiar
  la búsqueda y salto a la nueva anterior/siguiente
  (botones y teclas «p»/«n»), distintivo «nuevo» movido
  a las 4 secciones, rutas limpias `/macro/` y
  `/estrategias/` enlazadas desde nav y footer sin
  romper anclas, sobre polish44 (buscador de la tira,
  copiar enlace, sección activa, nav sticky con
  progreso, tema claro/oscuro persistente, ticker
  pausable con titulares reales, contadores del DOM,
  count-up del hero, draw-in de gráficas, descarga
  PNG/CSV por gráfica, pausa de movimiento, OG/Twitter,
  footer con fuentes y aviso, reduced-motion y print
  sin ticker). Sin gradientes. Copy humanizada: 24
  titulares históricos (XCIV–CXXII) reescritos con la
  skill humanizer, cifras y fuentes intactas.
- **Borradores sociales** en `content/drafts/`
  (comunicación/manufactura-comercial, Reino Unido/DIV-VYM)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_communication_detail.py --refresh  # docs/pcecomm-data.js (FRED anual)
.venv/bin/python macro/structures_manufacturing_commercial.py  # docs/structmanufcomm-data.js (FRED anual)
.venv/bin/python strategies/uk_ewu_flgb.py --refresh  # docs/uk-data.js
.venv/bin/python strategies/high_dividend_div_vym.py  # docs/divvym-data.js
.venv/bin/python tests/test_wave48.py                   # tests ola 48 + notebooks
node tests/validate_wave48.js                           # validación web ola 48 + polish45
make test                                               # todo lo anterior + olas 1-47
```

## Ola 49: educación PCE, minería/manufactura, Australia, PEY/VYM

Secciones CCXI–CCXIV del sitio (riesgos CCXV), datos
reales FRED/yfinance, corte macro anual 2025 y ETF mensual
2026-11 (ajustado al 2026-12-11). El detalle trimestral
de educación no existe en FRED (CCXI anual desde 1929,
educación ya cuota en CLXXXXI); minería/manufactura
anual desde 1929 con minería contra energía en CLXXVI
y manufactura/comercial en CLXIV/CCVIII (par nuevo
declarado); FLAX no es Australia, es Asia ex Japan, así
que el par de Australia es EWA contra FLAU con FLAX
contraste regional (CCXIII pivote declarado); PEY nuevo
y VYM ya titular en CLXXXXVIII/CCII/CCVI/CCX con SCHD
contraste desde 2011 sin truncar el común y GFC dentro:
declarado. Rutas limpias `/macro/` y `/estrategias/`
actualizadas a la ola 49 sin romper anclas. Cada
sección nueva abre con una frase en llano y números
grandes; la metodología va plegada en un desplegable.

- **Educación PCE (CCXI, FRED anual):** 363,8 miles M
  en 2025, educación superior 57,58% del rubro
  (percentil 55,7 desde 1929), vocacional 24,16% y
  guardería/primaria/secundaria 18,26%; 20,98% de
  otros servicios y 1,74% del PCE. Ratio
  superior/guardería-primaria-secundaria 3,15×. I.a.
  guardería/primaria/secundaria +6,53%, vocacional
  +6,14%, superior +1,01%. Correlación con SPY del
  año siguiente −0,109 (96 años).
- **Estructuras minería/manufactura (CCXII, FRED
  anual):** minería 30,71% de minería+manufactura en
  2025 (ratio manufactura/minería 2,256×, percentil
  12,4 desde 1929), manufactura 69,29%; par 32,23%
  de estructuras. Nominal i.a. manufactura −12,14%,
  minería −2,27%, total −1,15%. Correlación con SPY
  del año siguiente −0,046 (96 años).
- **Australia (CCXIII, datos reales):** bloque común
  2017-11→2026-11, 108 meses, sin GFC. EWA 1,766×
  CAGR 6,53% vol 19,82% DD mensual −31,4% contra
  FLAU 1,846× 7,05% vol 20,11% DD −31,7%, SPY
  contraste 13,70%, FLAX Asia ex Japan 5,67% desde
  2018. Corr. EWA-FLAU 0,994, betas a SPY
  0,973/1,013. Comisiones declaradas EWA 0,50%,
  FLAU 0,09%. EWA propio desde 1996 (7,50%, DD
  −63,8% con GFC); yield de distribución EWA 3,10%
  y FLAU 3,27% (TTM, no SEC).
- **PEY/VYM (CCXIV, datos reales):** bloque común
  2006-11→2026-11, 240 meses, con GFC. PEY 3,513×
  CAGR 6,48% vol 18,39% DD mensual −67,5% contra
  VYM 5,799× 9,19% vol 14,52% DD −51,8%, SPY
  10,61%, SCHD contraste 13,44% desde 2011. Betas a
  SPY 0,873/0,867, corr. 0,879. Comisiones
  declaradas PEY 0,68%, VYM 0,04%; yield de
  distribución 4,64% contra 2,35% y crecimiento
  2016–2025 7,19% contra 5,27%.
- **Notebooks:** `notebooks/educacion_pce_y_estructuras_mineria_manufactura.ipynb` y
  `notebooks/australia_ewa_flau_y_pey_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 46:** tira de
  edición a 180 entradas, barra con buscador, filtro
  «solo nuevas» de la ola 49, conteo, botón para limpiar
  la búsqueda y salto a la nueva anterior/siguiente
  (botones y teclas «p»/«n»), distintivo «nuevo» movido
  a las 4 secciones, rutas limpias `/macro/` y
  `/estrategias/` actualizadas sin romper anclas, sobre
  polish45 (buscador de la tira, copiar enlace, sección
  activa, nav sticky con progreso, tema claro/oscuro
  persistente, ticker pausable con titulares reales,
  contadores del DOM, count-up del hero, draw-in de
  gráficas, descarga PNG/CSV por gráfica, pausa de
  movimiento, OG/Twitter, footer con fuentes y aviso,
  reduced-motion y print sin ticker). Sin gradientes.
  Copy humanizada: 24 titulares históricos (CXXIV–CL)
  reescritos con la skill humanizer, cifras y fuentes
  intactas.
- **Borradores sociales** en `content/drafts/`
  (educación/minería-manufactura, Australia/PEY-VYM)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_education_detail.py --refresh  # docs/pceedu-data.js (FRED anual)
.venv/bin/python macro/structures_mining_manufacturing.py  # docs/structminingmanuf-data.js (FRED anual)
.venv/bin/python strategies/australia_ewa_flau.py --refresh  # docs/australia-data.js
.venv/bin/python strategies/high_dividend_pey_vym.py      # docs/peyvym-data.js
.venv/bin/python tests/test_wave49.py                   # tests ola 49 + notebooks
node tests/validate_wave49.js                           # validación web ola 49 + polish46
make test                                               # todo lo anterior + olas 1-48
```

## Ola 50: seguro salud PCE, energía/manufactura, Canadá, FVD/VYM

Secciones CCXV–CCXVIII del sitio (riesgos CCXIX), datos
reales FRED/yfinance, corte macro anual 2025 /
trimestral 2026-Q3 y ETF mensual 2026-11 (ajustado al
2026-12-11). El detalle trimestral del seguro neto de
salud no existe en FRED y el detalle anual solo va
desde 1959 (CCXV, total desde 1929; salud en CLXXI,
seguros en CLXXXVII); energía/manufactura trimestral
desde 1958 con energía contra minería en CLXXVI y
manufactura/comercial en CLXIV/CCVIII (par nuevo
declarado); FLCN no es el ETF de Canadá de Franklin,
es FLCA, así que el par de Canadá es EWC contra FLCA
con BBCA contraste (CCXVII pivote declarado, HEWC
cubierto muerto en Yahoo); FVD nuevo y VYM ya titular
en CLXXXXVIII/CCII/CCVI/CCX/CCXIV con SCHD contraste
desde 2011 sin truncar el común y GFC dentro:
declarado. Rutas limpias `/macro/` y `/estrategias/`
actualizadas a la ola 50 sin romper anclas. Cada
sección nueva abre con una frase en llano y números
grandes; la metodología va plegada en un desplegable.

- **Seguro neto de salud PCE (CCXV, FRED anual):**
  283,8 miles M en 2025, atención médica 85,4% del
  rubro (percentil 98,5 desde 1959), compensación
  laboral 12,89% y pérdida de ingresos 1,71%; 7,95%
  de la salud PCE y 1,36% del PCE. Ratio
  médica/compensación 6,62×. I.a. médica +6,01%,
  pérdida de ingresos +4,99%, compensación laboral
  −1,23%. Prima menos prestaciones, no gasto médico
  bruto. Correlación con SPY del año siguiente
  +0,013 (32 años SPY).
- **Estructuras energía/manufactura (CCXVI, FRED
  trimestral):** energía 53,84% de
  energía+manufactura en 2026-Q3 (ratio 1,166×,
  percentil 29,8 desde 1958), manufactura 46,16%;
  par 37,16% de estructuras. Nominal i.a. energía
  +8,94%, manufactura −19,88%, total +2,48%.
  Correlación con SPY a 4 trimestres −0,265.
- **Canadá (CCXVII, datos reales):** bloque común
  2017-11→2026-11, 108 meses, sin GFC. EWC 2,405×
  CAGR 10,24% vol 18,12% DD mensual −26,9% contra
  FLCA 2,549× 10,96% vol 17,66% DD −25,7%, SPY
  contraste 13,70%, BBCA 11,47% desde 2018. Corr.
  EWC-FLCA 0,993, betas a SPY 0,962/0,935.
  Comisiones declaradas EWC 0,50%, FLCA 0,09%. EWC
  propio desde 1996 (8,75%, DD −56,6% con GFC);
  yield de distribución EWC 1,32% y FLCA 1,81%
  (TTM, no SEC).
- **FVD/VYM (CCXVIII, datos reales):** bloque común
  2006-11→2026-11, 240 meses, con GFC. FVD 5,133×
  CAGR 8,52% vol 13,44% DD mensual −45,4% contra
  VYM 5,799× 9,19% vol 14,52% DD −51,8%, SPY
  10,61%, SCHD contraste 13,44% desde 2011. Betas a
  SPY 0,760/0,867, corr. 0,952. Comisiones
  declaradas FVD 0,62%, VYM 0,04%; yield de
  distribución 2,27% contra 2,35% y crecimiento
  2016–2025 10,44% contra 5,27%.
- **Notebooks:** `notebooks/seguro_salud_pce_y_estructuras_energia_manufactura.ipynb` y
  `notebooks/canada_ewc_flca_y_fvd_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 47:** tira de
  edición a 184 entradas, barra con buscador, filtro
  «solo nuevas» de la ola 50, conteo, botón para limpiar
  la búsqueda y salto a la nueva anterior/siguiente
  (botones y teclas «p»/«n»), distintivo «nuevo» movido
  a las 4 secciones, rutas limpias `/macro/` y
  `/estrategias/` actualizadas sin romper anclas, sobre
  polish46 (buscador de la tira, copiar enlace, sección
  activa, nav sticky con progreso, tema claro/oscuro
  persistente, ticker pausable con titulares reales,
  contadores del DOM, count-up del hero, draw-in de
  gráficas, descarga PNG/CSV por gráfica, pausa de
  movimiento, OG/Twitter, footer con fuentes y aviso,
  reduced-motion y print sin ticker). Sin gradientes.
  Copy humanizada: 24 titulares históricos (CLI–CLXXIV)
  reescritos con la skill humanizer, cifras y fuentes
  intactas.
- **Borradores sociales** en `content/drafts/`
  (seguro-salud/energía-manufactura, Canadá/FVD-VYM)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_health_insurance_detail.py --refresh  # docs/pcehins-data.js (FRED anual)
.venv/bin/python macro/structures_power_manufacturing.py  # docs/structpowermanuf-data.js (FRED trimestral)
.venv/bin/python strategies/canada_ewc_flca.py --refresh  # docs/canada-data.js
.venv/bin/python strategies/dividend_fvd_vym.py      # docs/fvdvym-data.js
.venv/bin/python tests/test_wave50.py                   # tests ola 50 + notebooks
node tests/validate_wave50.js                           # validación web ola 50 + polish47
make test                                               # todo lo anterior + olas 1-49
```

## Ola 51: hospitales PCE, alojamiento/manufactura, Taiwán, RDVY/VYM

Secciones CCXIX–CCXXII del sitio (riesgos CCXXIII), datos
reales FRED/yfinance, corte macro anual 2025 y ETF
mensual 2026-11 (ajustado al 2026-12-11). Hospitales
contra médicos en nominal ya salió en CLXXI y el seguro
neto en CCXV: CCXIX abre el crecimiento hospitalario en
precio y volumen anual desde 1929 (trimestral
inexistente en FRED); comercial contra manufactura ya
salió en CLXIV/CCVIII, así que el par de estructuras es
alojamiento contra manufactura anual (pivote declarado;
alojamiento en CLXXXIV/CLXXXXVI); Taiwán EWT contra
FLTW mismo país sin cubrir con EWJ contraste regional
(EWJ titular en CCI); RDVY nuevo y VYM ya titular en
CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII con SCHD
contraste desde 2011 sin truncar el común y sin GFC:
declarado. Rutas limpias `/macro/` y `/estrategias/`
actualizadas a la ola 51 sin romper anclas. Cada
sección nueva abre con una frase en llano y números
grandes; la metodología va plegada en un desplegable.

- **Hospitales PCE precio/volumen (CCXIX, FRED anual):**
  1.612,0 miles M en 2025, 7,72% del PCE y 45,17% de
  la salud PCE. Nominal +7,05% i.a. = precio +3,26% +
  volumen +3,67%. Desde 2019 el nominal multiplicó por
  1,414: precio 52,3% del crecimiento y volumen
  47,7%; en médicos el precio solo 27,0%. Desde 2000
  precio 50,8% contra médicos 25,0%. Correlación de la
  inflación hospitalaria con SPY del año siguiente
  −0,041 (32 años SPY).
- **Estructuras alojamiento/manufactura (CCXX, FRED
  anual):** manufactura 87,18% de alojamiento+
  manufactura en 2025 (ratio 6,802×, percentil 76,3
  desde 1929), alojamiento 12,82%; par 25,61% de
  estructuras. Nominal i.a. manufactura −12,14%,
  alojamiento −0,59%, total −1,15%. Correlación con
  SPY del año siguiente +0,337.
- **Taiwán (CCXXI, datos reales):** bloque común
  2017-12→2026-11, 107 meses, sin GFC. EWT 3,984×
  CAGR 16,77% vol 23,42% DD mensual −37,5% contra
  FLTW 4,155× 17,32% vol 23,71% DD −36,5%, SPY
  contraste 13,68%, EWJ contraste regional desde 1996
  en su propio bloque. Corr. EWT-FLTW 0,995, betas a
  SPY 0,991/0,996. Comisiones declaradas EWT 0,59%,
  FLTW 0,19%. EWT propio desde 2000 (6,89%, DD
  −60,3% con GFC); yield de distribución EWT 3,42% y
  FLTW 2,07% (TTM, no SEC).
- **RDVY/VYM (CCXXII, datos reales):** bloque común
  2014-01→2026-11, 154 meses, sin GFC. RDVY 4,970×
  CAGR 13,31% vol 17,61% DD mensual −28,3% contra
  VYM 3,941× 11,28% vol 13,43% DD −24,0%, SPY
  13,52%, SCHD contraste 13,44% desde 2011. Betas a
  SPY 1,086/0,821, corr. 0,914. Comisiones declaradas
  RDVY 0,47%, VYM 0,04%; yield de distribución 0,92%
  contra 2,35% y crecimiento 2016–2025 10,90% contra
  5,27%.
- **Notebooks:** `notebooks/hospitales_pce_y_estructuras_alojamiento_manufactura.ipynb` y
  `notebooks/taiwan_ewt_fltw_y_rdvy_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 48:** tira de
  edición a 188 entradas, barra con buscador, filtro
  «solo nuevas» de la ola 51, conteo, botón para limpiar
  la búsqueda y salto a la nueva anterior/siguiente
  (botones y teclas «p»/«n»), distintivo «nuevo» movido
  a las 4 secciones, rutas limpias `/macro/` y
  `/estrategias/` actualizadas sin romper anclas, sobre
  polish47 (buscador de la tira, copiar enlace, sección
  activa, nav sticky con progreso, tema claro/oscuro
  persistente, ticker pausable con titulares reales,
  contadores del DOM, count-up del hero, draw-in de
  gráficas, descarga PNG/CSV por gráfica, pausa de
  movimiento, OG/Twitter, footer con fuentes y aviso,
  reduced-motion y print sin ticker). Sin gradientes.
  Copy humanizada: 24 titulares históricos
  (CLXXV–CLXXXXVIII) reescritos con la skill
  humanizer, cifras y fuentes intactas.
- **Borradores sociales** en `content/drafts/`
  (hospitales/alojamiento-manufactura, Taiwán/RDVY-VYM)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_hospitals_price_volume.py --refresh  # docs/pcehospitals-data.js (FRED anual)
.venv/bin/python macro/structures_lodging_manufacturing.py      # docs/structlodgmanuf-data.js (FRED anual)
.venv/bin/python strategies/taiwan_ewt_fltw.py --refresh        # docs/taiwan-data.js
.venv/bin/python strategies/dividend_rdvy_vym.py                # docs/rdvyvym-data.js
.venv/bin/python tests/test_wave51.py                           # tests ola 51 + notebooks
node tests/validate_wave51.js                                   # validación web ola 51 + polish48
make test                                                       # todo lo anterior + olas 1-50
```

## Ola 52: médicos PCE, salud/manufactura, México, REGL/VYM

Secciones CCXXIII–CCXXVI del sitio (riesgos CCXXVII),
datos reales FRED/yfinance, corte macro anual 2025 y
ETF mensual 2026-11 (ajustado al 2026-12-11).
Hospitales precio/volumen ya salió en CCXIX y el
nominal hospitales/médicos en CLXXI: CCXXIII abre el
crecimiento de médicos en precio y volumen anual
desde 1929 (trimestral inexistente en FRED); salud
ya fue contra educación, alojamiento y oficina y
manufactura contra comercial, minería, energía y
alojamiento, así que el par salud/manufactura es
nuevo; pivote verificado en México: EWM es Malasia,
no México, así que el par es EWW contra FLMX con EWM
contraste declarado; REGL nuevo y VYM ya titular en
CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII con
SCHD contraste desde 2011 sin truncar el común y sin
GFC: declarado. Rutas limpias `/macro/` y
`/estrategias/` actualizadas a la ola 52 sin romper
anclas. Cada sección nueva abre con una frase en
llano y números grandes; la metodología va plegada
en un desplegable.

- **Médicos PCE precio/volumen (CCXXIII, FRED anual):**
  839,2 miles M en 2025, 4,02% del PCE y 23,51% de
  la salud PCE. Nominal +5,79% i.a. = precio +1,50% +
  volumen +4,23%. Desde 2019 el nominal multiplicó
  por 1,406: volumen 73,0% del crecimiento y precio
  27,0%; en hospitales precio 52,3%. Desde 2000
  precio 25,0% contra hospitales 50,8%. Correlación
  de la inflación de médicos con SPY del año
  siguiente +0,178 (32 años SPY).
- **Estructuras salud/manufactura (CCXXIV, FRED
  anual):** manufactura 76,21% de salud+manufactura
  en 2025 (ratio 3,203×, percentil 67,0 desde 1929),
  salud 23,79%; par 29,30% de estructuras. Nominal
  i.a. manufactura −12,14%, salud +6,89%, total
  −1,15%. Correlación con SPY del año siguiente
  +0,204.
- **México (CCXXV, datos reales):** bloque común
  2017-11→2026-11, 108 meses, sin GFC. EWW 1,876×
  CAGR 7,24% vol 24,45% DD mensual −43,8% contra
  FLMX 1,869× 7,20% vol 24,22% DD −43,3%, SPY
  contraste 13,70%, EWM (Malasia) contraste declarado
  desde 1996 en su propio bloque. Corr. EWW-FLMX
  0,993, betas a SPY 0,912/0,917. Comisiones
  declaradas EWW 0,50%, FLMX 0,19%. EWW propio desde
  1996 (8,85%, DD −61,2% con GFC); yield de
  distribución EWW 3,51% y FLMX 4,12% (TTM, no SEC).
- **REGL/VYM (CCXXVI, datos reales):** bloque común
  2015-02→2026-11, 141 meses, sin GFC. REGL 2,941×
  CAGR 9,61% vol 15,10% DD mensual −24,5% contra VYM
  3,271× 10,61% vol 13,81% DD −24,0%, SPY 13,04%,
  SCHD contraste 13,44% desde 2011. Betas a SPY
  0,799/0,818, corr. 0,912. Comisiones declaradas
  REGL 0,40%, VYM 0,04%; yield de distribución 2,25%
  contra 2,35% y crecimiento 2016–2025 16,94% contra
  5,27%.
- **Notebooks:** `notebooks/medicos_pce_y_estructuras_salud_manufactura.ipynb` y
  `notebooks/mexico_eww_flmx_y_regl_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 49:** tira
  de edición a 192 entradas, barra con buscador,
  filtro «solo nuevas» de la ola 52, conteo, botón
  para limpiar la búsqueda y salto a la nueva
  anterior/siguiente (botones y teclas «p»/«n»),
  distintivo «nuevo» movido a las 4 secciones, rutas
  limpias `/macro/` y `/estrategias/` actualizadas
  sin romper anclas, sobre polish48 (buscador de la
  tira, copiar enlace, sección activa, nav sticky con
  progreso, tema claro/oscuro persistente, ticker
  pausable con titulares reales, contadores del DOM,
  count-up del hero, draw-in de gráficas, descarga
  PNG/CSV por gráfica, pausa de movimiento,
  OG/Twitter, footer con fuentes y aviso,
  reduced-motion y print sin ticker). Sin gradientes.
  Copy humanizada: 24 titulares históricos
  (CLXXXXIX–CCXXII) reescritos con la skill
  humanizer, cifras y fuentes intactas.
- **Borradores sociales** en `content/drafts/`
  (médicos/salud-manufactura, México/REGL-VYM) listos
  para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_physicians_price_volume.py --refresh  # docs/pcephysicians-data.js (FRED anual)
.venv/bin/python macro/structures_health_manufacturing.py      # docs/structhealthmanuf-data.js (FRED anual)
.venv/bin/python strategies/mexico_eww_flmx.py --refresh        # docs/mexico-data.js
.venv/bin/python strategies/dividend_regl_vym.py                # docs/reglvym-data.js
.venv/bin/python tests/test_wave52.py                           # tests ola 52 + notebooks
node tests/validate_wave52.js                                   # validación web ola 52 + polish49
make test                                                       # todo lo anterior + olas 1-51
```

## Ola 53: residencias PCE, educación/manufactura, Singapur, SMDV/VYM

Secciones CCXXVII–CCXXX del sitio (riesgos CCXXXI),
datos reales FRED/yfinance, corte macro anual 2025 y
ETF mensual 2026-11 (ajustado al 2026-12-11).
Hospitales precio/volumen ya salió en CCXIX y
médicos en CCXXIII: CCXXVII abre el crecimiento de
residencias en precio y volumen anual desde 1929
(trimestral inexistente en FRED); educación ya fue
contra salud y oficina y manufactura contra
comercial, minería, energía, alojamiento y salud,
así que el par educación/manufactura es nuevo;
pivote verificado en Singapur: FLSG no existe en
Yahoo (404, sin historia), así que EWS es el único
ETF USA puro de Singapur y ASEA queda de contraste
regional declarado; SMDV nuevo y VYM ya titular en
CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
CCXXVI con SCHD contraste desde 2011 sin truncar el
común y sin GFC: declarado. Rutas limpias `/macro/`
y `/estrategias/` actualizadas a la ola 53 sin
romper anclas. Cada sección nueva abre con una frase
en llano y números grandes; la metodología va
plegada en un desplegable.

- **Residencias PCE precio/volumen (CCXXVII, FRED
  anual):** 267,4 miles M en 2025, 1,28% del PCE y
  7,49% de la salud PCE. Nominal +7,52% i.a. =
  precio +3,35% + volumen +4,04%. Desde 2019 el
  nominal multiplicó por 1,357: precio 69,2% del
  crecimiento y volumen 30,8%; en hospitales precio
  52,3% y en médicos 27,0%. Desde 2000 precio 70,5%
  contra hospitales 50,8%. Correlación de la
  inflación de residencias con SPY del año siguiente
  +0,043 (32 años SPY).
- **Estructuras educación/manufactura (CCXXVIII,
  FRED anual):** manufactura 88,66% de
  educación+manufactura en 2025 (ratio 7,818×,
  percentil 71,1 desde 1929), educación 11,34%; par
  25,19% de estructuras. Nominal i.a. manufactura
  −12,14%, educación −0,99%, total −1,15%.
  Correlación con SPY del año siguiente +0,239.
- **Singapur (CCXXIX, datos reales):** bloque común
  2011-02→2026-11, 189 meses, sin GFC. EWS 2,048×
  CAGR 4,65% vol 17,90% DD mensual −32,1% contra
  ASEA 2,030× 4,60% vol 16,61% DD −35,0%, SPY
  contraste 13,40%. Corr. EWS-ASEA 0,876, betas a
  SPY 0,854/0,750. Comisiones declaradas EWS 0,50%,
  ASEA 0,65%. EWS propio desde 1996 (3,82%, DD
  −74,5% con GFC); yield de distribución EWS 4,33%
  y ASEA 4,24% (TTM, no SEC). FLSG no existe en
  Yahoo: pivote verificado, ASEA es contraste
  regional declarado.
- **SMDV/VYM (CCXXX, datos reales):** bloque común
  2015-02→2026-11, 141 meses, sin GFC. SMDV 2,352×
  CAGR 7,55% vol 16,02% DD mensual −24,7% contra VYM
  3,271× 10,61% vol 13,81% DD −24,0%, SPY 13,04%,
  SCHD contraste 13,44% desde 2011. Betas a SPY
  0,765/0,818, corr. 0,845. Comisiones declaradas
  SMDV 0,40%, VYM 0,04%; yield de distribución 2,50%
  contra 2,35% y crecimiento 2016–2025 13,40% contra
  5,27%.
- **Notebooks:** `notebooks/residencias_pce_y_estructuras_educacion_manufactura.ipynb` y
  `notebooks/singapur_ews_asea_y_smdv_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 50:** tira
  de edición a 196 entradas, barra con buscador,
  filtro «solo nuevas» de la ola 53, conteo, botón
  para limpiar la búsqueda y salto a la nueva
  anterior/siguiente (botones y teclas «p»/«n»),
  distintivo «nuevo» movido a las 4 secciones, rutas
  limpias `/macro/` y `/estrategias/` actualizadas
  sin romper anclas, sobre polish49 (buscador de la
  tira, copiar enlace, sección activa, nav sticky con
  progreso, tema claro/oscuro persistente, ticker
  pausable con titulares reales, contadores del DOM,
  count-up del hero, draw-in de gráficas, descarga
  PNG/CSV por gráfica, pausa de movimiento,
  OG/Twitter, footer con fuentes y aviso,
  reduced-motion y print sin ticker). Sin gradientes.
  Copy humanizada: 24 takeaways históricos
  (CCIII–CCXXVI) reescritos con la skill humanizer,
  cifras y fuentes intactas.
- **Borradores sociales** en `content/drafts/`
  (residencias/educación-manufactura,
  Singapur/SMDV-VYM) listos para aprobación; nada
  publicado.

```bash
.venv/bin/python macro/pce_nursing_price_volume.py --refresh  # docs/pcenursing-data.js (FRED anual)
.venv/bin/python macro/structures_education_manufacturing.py  # docs/structeducmanuf-data.js (FRED anual)
.venv/bin/python strategies/singapore_ews_asea.py --refresh    # docs/singapore-data.js
.venv/bin/python strategies/dividend_smdv_vym.py               # docs/smdvvym-data.js
.venv/bin/python tests/test_wave53.py                          # tests ola 53 + notebooks
node tests/validate_wave53.js                                  # validación web ola 53 + polish50
make test                                                      # todo lo anterior + olas 1-52
```

## Ola 54: dental PCE, educación/comercial, Tailandia, SDOG/VYM

Secciones CCXXXI–CCXXXIV del sitio (riesgos CCXXXV),
datos reales FRED/yfinance, corte macro anual 2025 y
ETF mensual 2026-11 (ajustado al 2026-12-11).
Hospitales precio/volumen ya salió en CCXIX, médicos
en CCXXIII y residencias en CCXXVII: CCXXXI abre el
crecimiento dental en precio y volumen anual desde
1929 (trimestral inexistente en FRED); educación ya
fue contra salud, oficina y manufactura y comercial
contra manufactura y otras, así que el par
educación/comercial es nuevo (comercial incluye
salud, W001); THD nuevo y ASEA ya titular en CCXXIX
contra EWS, contraste regional declarado y común
sin GFC; SDOG nuevo y VYM ya titular en
CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
CCXXVI/CCXXX con SCHD contraste desde 2011 sin
truncar el común y sin GFC: declarado. Rutas limpias
`/macro/` y `/estrategias/` actualizadas a la ola 54
sin romper anclas. Cada sección nueva abre con una
frase en llano y números grandes; la metodología va
plegada en un desplegable.

- **Dental PCE precio/volumen (CCXXXI, FRED anual):**
  198,2 miles M en 2025, 0,95% del PCE y 5,55% de la
  salud PCE. Nominal +6,74% i.a. = precio +2,83% +
  volumen +3,80%. Desde 2019 el nominal multiplicó
  por 1,395: precio 64,9% del crecimiento y volumen
  35,1%; en residencias precio 69,2% y en médicos
  27,0%. Desde 2000 precio 76,3%. Correlación de la
  inflación dental con SPY del año siguiente −0,187
  (32 años SPY).
- **Estructuras educación/comercial (CCXXXII, FRED
  anual):** comercial y salud 91,57% de
  educación+comercial en 2025 (ratio 10,861×,
  percentil 63,9 desde 1929), educación 8,43%; par
  33,88% de estructuras. Nominal i.a. comercial
  +3,46%, educación −0,99%, total −1,15%.
  Correlación con SPY del año siguiente +0,002.
- **Tailandia (CCXXXIII, datos reales):** bloque
  común 2011-02→2026-11, 189 meses, sin GFC. THD
  1,652× CAGR 3,24% vol 20,89% DD mensual −40,0%
  contra ASEA 2,030× 4,60% vol 16,61% DD −35,0%,
  SPY contraste 13,40%. Corr. THD-ASEA 0,819, betas
  a SPY 0,789/0,750. Comisiones declaradas THD
  0,59%, ASEA 0,65%. THD propio desde 2008 (4,24%,
  DD −58,4% con cola GFC); yield de distribución THD
  3,89% y ASEA 4,24% (TTM, no SEC). ASEA ya titular
  en CCXXIX: contraste regional declarado.
- **SDOG/VYM (CCXXXIV, datos reales):** bloque común
  2012-07→2026-11, 172 meses, sin GFC. SDOG 4,776×
  CAGR 11,53% vol 15,73% DD mensual −32,1% contra
  VYM 5,033× 11,94% vol 13,04% DD −24,0%, SPY
  14,31%, SCHD contraste 13,44% desde 2011. Betas a
  SPY 0,904/0,827, corr. 0,944. Comisiones
  declaradas SDOG 0,36%, VYM 0,04%; yield de
  distribución 3,53% contra 2,35% y crecimiento
  2016–2025 5,31% contra 5,27%.
- **Notebooks:** `notebooks/dental_pce_y_estructuras_educacion_comercial.ipynb` y
  `notebooks/tailandia_thd_asea_y_sdog_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 51:** tira
  de edición a 200 entradas, barra con buscador,
  filtro «solo nuevas» de la ola 54, conteo, botón
  para limpiar la búsqueda y salto a la nueva
  anterior/siguiente (botones y teclas «p»/«n»),
  distintivo «nuevo» movido a las 4 secciones, rutas
  limpias `/macro/` y `/estrategias/` actualizadas
  sin romper anclas, sobre polish50 (buscador de la
  tira, copiar enlace, sección activa, nav sticky con
  progreso, tema claro/oscuro persistente, ticker
  pausable con titulares reales, contadores del DOM,
  count-up del hero, draw-in de gráficas, descarga
  PNG/CSV por gráfica, pausa de movimiento,
  OG/Twitter, footer con fuentes y aviso,
  reduced-motion y print sin ticker). Sin gradientes.
  Copy humanizada: 24 takeaways históricos
  (CCVII–CCXXX) reescritos con la skill humanizer,
  cifras y fuentes intactas.
- **Borradores sociales** en `content/drafts/`
  (dental/educación-comercial, Tailandia/SDOG-VYM)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_dental_price_volume.py --refresh  # docs/pcedental-data.js (FRED anual)
.venv/bin/python macro/structures_education_commercial.py    # docs/structeduccomm-data.js (FRED anual)
.venv/bin/python strategies/thailand_thd_asea.py --refresh   # docs/thailand-data.js
.venv/bin/python strategies/dividend_sdog_vym.py             # docs/sdogvym-data.js
.venv/bin/python tests/test_wave54.py                        # tests ola 54 + notebooks
node tests/validate_wave54.js                                # validación web ola 54 + polish51
make test                                                    # todo lo anterior + olas 1-53
```

## Ola 55: electricidad PCE, educación/energía, Indonesia, DHS/VYM

Secciones CCXXXV–CCXXXVIII del sitio (riesgos CCXXXIX),
datos reales FRED/yfinance, corte macro anual 2025 y
ETF mensual 2026-11 (ajustado al 2026-12-11).
Hospitales precio/volumen ya salió en CCXIX, médicos
en CCXXIII, residencias en CCXXVII y dental en
CCXXXI: CCXXXV abre el crecimiento eléctrico en
precio y volumen anual desde 1929; educación ya fue
contra salud, oficina, manufactura y comercial y
energía contra comunicación, minería y manufactura,
así que el par educación/energía es nuevo; EIDO
nuevo (EWM Malasia ya fue contraste en CCXXV) y ASEA
ya titular en CCXXIX/CCXXXIII, contraste regional
declarado y común sin GFC; DHS nuevo y VYM ya titular
en CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
CCXXVI/CCXXX/CCXXXIV con SCHD contraste desde 2011
sin truncar el común y CON la crisis de 2008 dentro:
declarado. Rutas limpias `/macro/` y `/estrategias/`
actualizadas a la ola 55 sin romper anclas. Cada
sección nueva abre con una frase en llano y números
grandes; la metodología va plegada en un desplegable.

- **Electricidad PCE precio/volumen (CCXXXV, FRED anual):**
  269,9 miles M en 2025, 1,29% del PCE y 55,35% de
  los suministros del hogar. Nominal +7,00% i.a. =
  precio +4,71% + volumen +2,19%. Desde 2019 el
  nominal multiplicó por 1,441: precio 86,1% del
  crecimiento y volumen 13,9%; en dental precio
  64,9% y en médicos 27,0%. Desde 2000 precio
  81,4%. Correlación de la inflación eléctrica con
  SPY del año siguiente −0,007 (32 años SPY).
- **Estructuras educación/energía (CCXXXVI, FRED
  anual):** energía 84,76% de educación+energía en
  2025 (ratio 5,560×, percentil 48,5 desde 1929),
  educación 15,24%; par 18,73% de estructuras.
  Nominal i.a. energía +3,60%, educación −0,99%,
  total −1,15%. Correlación con SPY del año
  siguiente +0,252.
- **Indonesia (CCXXXVII, datos reales):** bloque
  común 2011-02→2026-11, 189 meses, sin GFC. EIDO
  0,544× CAGR −3,79% vol 23,05% DD mensual −62,3%
  contra ASEA 2,030× 4,60% vol 16,61% DD −35,0%,
  SPY contraste 13,40%. Corr. EIDO-ASEA 0,762, betas
  a SPY 0,779/0,750. Comisiones declaradas EIDO
  0,59%, ASEA 0,65%. EIDO propio desde 2010
  (−2,34%, DD −62,3%, también sin GFC); yield de
  distribución EIDO 3,93% y ASEA 4,24% (TTM, no
  SEC). ASEA ya titular en CCXXIX/CCXXXIII:
  contraste regional declarado.
- **DHS/VYM (CCXXXVIII, datos reales):** bloque común
  2006-11→2026-11, 240 meses, con GFC. DHS 4,384×
  CAGR 7,67% vol 16,15% DD mensual −63,1% contra
  VYM 5,799× 9,19% vol 14,52% DD −51,8%, SPY
  10,61%, SCHD contraste 13,44% desde 2011. Betas a
  SPY 0,847/0,867, corr. 0,948. Comisiones
  declaradas DHS 0,38%, VYM 0,04%; yield de
  distribución 3,48% contra 2,35% y crecimiento
  2016–2025 4,96% contra 5,27%.
- **Notebooks:** `notebooks/electricidad_pce_y_estructuras_educacion_energia.ipynb` y
  `notebooks/indonesia_eido_asea_y_dhs_vym.ipynb`
  (sin outputs; celdas en tests). **Polish 52:** tira
  de edición a 204 entradas, barra con buscador,
  filtro «solo nuevas» de la ola 55, conteo, botón
  para limpiar la búsqueda y salto a la nueva
  anterior/siguiente (botones y teclas «p»/«n»),
  distintivo «nuevo» movido a las 4 secciones, rutas
  limpias `/macro/` y `/estrategias/` actualizadas
  sin romper anclas, sobre polish51 (buscador de la
  tira, copiar enlace, sección activa, nav sticky con
  progreso, tema claro/oscuro persistente, ticker
  pausable con titulares reales, contadores del DOM,
  count-up del hero, draw-in de gráficas, descarga
  PNG/CSV por gráfica, pausa de movimiento,
  OG/Twitter, footer con fuentes y aviso,
  reduced-motion y print sin ticker). Sin gradientes.
  Copy humanizada: 24 takeaways históricos
  (CCXI–CCXXXIV) reescritos con la skill humanizer,
  cifras y fuentes intactas.
- **Borradores sociales** en `content/drafts/`
  (electricidad/educación-energía, Indonesia/DHS-VYM)
  listos para aprobación; nada publicado.

```bash
.venv/bin/python macro/pce_electricity_price_volume.py --refresh  # docs/pceelec-data.js (FRED anual)
.venv/bin/python macro/structures_education_power.py              # docs/structeducpower-data.js (FRED anual)
.venv/bin/python strategies/indonesia_eido_asea.py --refresh      # docs/indonesia-data.js
.venv/bin/python strategies/dividend_dhs_vym.py                   # docs/dhsvym-data.js
.venv/bin/python tests/test_wave55.py                             # tests ola 55 + notebooks
node tests/validate_wave55.js                                     # validación web ola 55 + polish52
make test                                                         # todo lo anterior + olas 1-54
```

## Ola 4: vol targeting, griegas y concentración + polish

Secciones XIII–XV del sitio (`risk/vol_targeting.py`,
`risk/options_greeks.py`, `risk/concentration.py`), corte 2026-12-11:

- **Volatility targeting (datos reales):** peso = mín(1, objetivo/RV21
  rezagada), sin apalancamiento, coste 10 pb sobre cambios de peso.
  SPY 1993→2026 objetivo 15%: drawdown −45.1% vs −55.2% buy & hold,
  pero múltiplo 16.7× vs 28.6× (Sharpe 0.70 vs 0.63). SOXL 2010→2026
  objetivo 50%: 80.2× vs 42.7×, drawdown −61.3% vs −90.5%, peso medio
  0.67. Mismo mecanismo, dos veredictos según activo/régimen.
- **Griegas Black-Scholes (modelo etiquetado, sin datos de mercado):**
  S=K=100, 90 días, σ=30%, r=4% → call 6.41 (delta 0.56, theta
  −0.038/día, vega 0.20/pp), put 5.43; paridad put-call verificada.
  Sliders S/K/días/σ/tasa + curva precio/delta, JS validado contra
  Python en 27 escenarios × call/put.
- **Concentración (pesos del lector, ilustrativos):** preset
  40·25·15·10·6·4 → HHI 0.260, 3.84 posiciones efectivas de 6,
  top-3 80%; si la mayor cae 30%, la cartera pierde 12%. HHI ignora
  correlaciones (límite declarado).
- **Polish:** skip-link, barra de progreso, índice de edición, nav
  deslizable en móvil con sección activa, reveal con
  `prefers-reduced-motion`, objetivos táctiles ≥44px, cabeceras de
  tabla fijas, scripts `defer`, favicon, estilos de impresión.
  Contraste texto/fondo ≥7.1:1 en toda la paleta.

```bash
.venv/bin/python risk/vol_targeting.py     # ola 4: docs/voltarget-data.js
.venv/bin/python risk/options_greeks.py    # ola 4: docs/greeks-data.js
.venv/bin/python risk/concentration.py     # ola 4: docs/concentration-data.js
.venv/bin/python tests/test_wave4.py       # tests ola 4 (21 checks)
node tests/validate_wave4.js               # validación web ola 4 + polish
```

## Ola 5: momentum sectorial, curva, peso/dólar y retiro + polish 2

Secciones XVI–XIX del sitio (`strategies/sector_momentum.py`,
`macro/yield_curve.py`, `macro/mxn_decomposition.py`,
`risk/withdrawal_mc.py`), corte 2026-12-11, datos yfinance salvo el
retiro, que es modelo etiquetado:

- **Momentum sectorial 12-1 top 3 (2000→2026, 324 meses, coste 10 pb
  sobre turnover):** 8.77×, CAGR 8.37%, Sharpe 0.61, DD mensual
  −41.4% — bate a SPY (7.68×, 7.84%) pero pierde contra equiponderar
  los sectores elegibles (8.99×, 8.48%, turnover 0.35×/año vs 5.44×).
  A coste cero el momentum daría CAGR 8.96%; a 25 pb, 7.50%. La señal
  bruta existe; el peaje se la come. Rejilla lookback×top completa.
- **Curva de tipos (^IRX/^FVX/^TNX/^TYX):** al corte
  4.24/4.73/4.88/5.27%, spread 10a−3m +0.64 pp (percentil 30 desde
  1962). Invertida el 12.6% de los días, 17 episodios ≥20 sesiones;
  el más largo, 2022-11-10→2024-11-11 (503 sesiones). SPY a 24 meses
  tras invertir: −37.2% (2000), −2.0% (2006), +55.8% (2022): n=3, sin
  señal explotable. ^IRX es la letra a 13 semanas, no DGS3MO.
- **Peso/dólar (SPY en MXN, 2003→2026):** CAGR 10.50% en USD +
  depreciación del peso 2.49% anual = 13.25% en MXN, con vol menor
  (18.2% vs 18.6%) y DD −36.5% vs −55.2% (corr diaria −0.37). GFC:
  −36.6% USD → −13.3% MXN; 2022 al revés: −18.6% → −22.7%. Genérico
  y educativo, spot Yahoo (no FIX), sin datos personales.
- **Retiro Monte Carlo (modelo):** capital 100 real, lognormal,
  4,000 trayectorias con semilla compartida Python/JS. μ 5%, σ 15%,
  retiro 4%, 30 años → éxito 74.2%; retiro 3% → 90.5%, 5% → 54.5%;
  σ 25% → 47.8%. Sliders en vivo reproducen la tabla de referencia.
- **Polish 2:** hero viz (sparkline momentum vs SPY), tira de
  novedades XVI–XIX, botón volver arriba, micro-transiciones con
  `prefers-reduced-motion`, riesgos renumerados a XX.
- **Borradores sociales** en `content/drafts/` (momentum, peso/dólar,
  curva) listos para aprobación; nada publicado.

```bash
.venv/bin/python strategies/sector_momentum.py --refresh  # docs/momentum-data.js
.venv/bin/python macro/yield_curve.py                      # docs/yield-data.js
.venv/bin/python macro/mxn_decomposition.py               # docs/mxn-data.js
.venv/bin/python risk/withdrawal_mc.py                    # docs/withdrawal-data.js
.venv/bin/python tests/test_wave5.py                      # tests ola 5 (26 checks)
node tests/validate_wave5.js                              # validación web ola 5
```

## Ola 6: dividendos vs recompra, oro/bitcoin, FOMC, TLH + reproducibilidad

Secciones XX–XXIII del sitio, corte 2026-12-11, datos yfinance salvo
el TLH, que es modelo etiquetado:

- **Dividendos vs recompra (XX, datos reales):** periodo común
  2013-10-10→2026-12-11, retorno total. NOBL 3.77× (CAGR 10.60%,
  DD −35.4%), PKW proxy de recompra 4.14× (11.39%, −40.9%), SCHD
  4.63× (12.35%), SPY 5.19× (13.31%, −33.7%). Ventanas 3a: NOBL bate
  a SPY 14.7% de las veces, PKW 14.6%. COVID: cayeron más que SPY;
  2022: amortiguaron. PKW es proxy cotizado, no buyback yield
  contable; sin 2008 (NOBL nace en 2013 en los datos).
- **Oro y bitcoin (XXI, datos reales):** rebalanceo anual, coste
  10 pb, periodo común 2014-09-17→2026-12-11. 95/5 SPY/BTC 8.14×
  (CAGR 18.70%, DD −33.9%) vs SPY 4.31× (12.68%, −33.7%); 90/10 oro
  4.21× (12.47%, vol 15.87%, DD −30.7%). BTC solo 102.6× con DD
  −83.0% y peor día −37.2%: resultado de régimen de arranque, no
  prima esperada (declarado en el sitio). Oro largo desde 2004:
  80/20 SPY/oro CAGR 10.66% y DD −43.6% vs SPY 10.40% y −55.2%.
  Rejilla BTC 0–10% interactiva. Sin custodia/spreads/impuestos.
- **Eventos FOMC (XXII, datos reales + fechas oficiales Fed):**
  47 decisiones programadas 2021–2026 con ventana −5..+5 completa
  (dic-2026 fuera al corte; 2020 fuera por emergencias). Día FOMC
  +0.021% media (t 0.11) vs día normal +0.054%; ningún offset
  |t| ≥ 1.42. Más volatilidad el día de la decisión (desv. 1.29%
  vs 1.06%). Sin deriva explotable en esta muestra.
- **Tax-loss harvesting (XXIII, modelo etiquetado):** pérdida
  20,000, ganancia 15,000, tipo genérico 20% → ahorro hoy 3,600,
  arrastre 2,000, neto al mismo tipo 0 si el sustituto recupera y
  se vende: diferir no es regalar. Sliders en vivo, JS == Python.
  No es asesoramiento fiscal; wash sale no modelado.
- **Reproducibilidad:** `Makefile` (`make setup/data/site/test/audit`),
  `requirements.txt` con versiones fijadas (pandas/numpy/matplotlib/
  yfinance, las únicas que importan los scripts), `DATA_DICTIONARY.md`,
  `notebooks/` (plantilla de exploración; los scripts son canónicos).
- **Polish 3 + accesibilidad:** `tests/audit_accessibility.py` audita
  sin navegador ids/anclas/labels/canvas/aria/contraste WCAG de la
  paleta (≥7.1:1 en texto), foco visible, `forced-colors`,
  `prefers-reduced-motion`; tira de edición ampliada a XX–XXIII,
  riesgos renumerados a XXIV.
- **Borradores sociales** en `content/drafts/` (dividendos/recompra,
  oro/bitcoin, FOMC) listos para aprobación; nada publicado.

```bash
.venv/bin/python strategies/dividend_vs_buyback.py --refresh  # docs/dividend-data.js
.venv/bin/python risk/gold_bitcoin_diversification.py         # docs/goldbtc-data.js
.venv/bin/python macro/fomc_event_study.py                    # docs/fomc-data.js
.venv/bin/python risk/tax_loss_harvesting.py                  # docs/tlh-data.js
.venv/bin/python tests/test_wave6.py                          # tests ola 6 (23 checks)
node tests/validate_wave6.js                                  # validación web ola 6
.venv/bin/python tests/audit_accessibility.py                 # auditoría a11y
make test                                                     # todo lo anterior + olas 1-5
```

### Índice de scripts

| Script | Sección | Salida |
|---|---|---|
| `strategies/soxl_timing.py` | I–V SOXL/decay | `docs/soxl-data.js` |
| `strategies/sector_rotation.py` | VI XLP vs XLK | `docs/sector-data.js` |
| `risk/drawdowns.py` · `risk/correlations.py` · `risk/vol_premium.py` | VII–IX riesgo | `docs/drawdown/correlation/vol-data.js` |
| `valuation/dcf_sensitivity.py` · `risk/options_iv.py` · `risk/kelly_soxl.py` | X–XII | `docs/dcf/vix-term/kelly-data.js` |
| `risk/vol_targeting.py` · `risk/options_greeks.py` · `risk/concentration.py` | XIII–XV | `docs/voltarget/greeks/concentration-data.js` |
| `strategies/sector_momentum.py` · `macro/yield_curve.py` · `macro/mxn_decomposition.py` · `risk/withdrawal_mc.py` | XVI–XIX | `docs/momentum/yield/mxn/withdrawal-data.js` |
| `strategies/dividend_vs_buyback.py` · `risk/gold_bitcoin_diversification.py` · `macro/fomc_event_study.py` · `risk/tax_loss_harvesting.py` | XX–XXIII | `docs/dividend/goldbtc/fomc/tlh-data.js` |
| `strategies/factor_proxies.py` · `macro/bond_ladder.py` · `valuation/fed_model.py` · `risk/sequence_glidepath.py` | XXIV–XXVII | `docs/factor/ladder/fedmodel/glidepath-data.js` |
| `strategies/seasonality.py` · `risk/reit_commodity.py` · `strategies/convertible_preferred.py` · `macro/tips_breakeven.py` | XXVIII–XXXI | `docs/seasonality/reitcommodity/convertible/tips-data.js` |
| `common/market_data.py` · `common/finance_stats.py` | descarga/caché y estadísticas compartidas | — |

**Aviso:** análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad
futura. Verifica cada cifra en el código abierto del repositorio.

## Ola 7: factores, escalera de bonos, Fed model, secuencia/glidepaths

Secciones XXIV–XXVII del sitio, corte 2026-12-11 salvo el Fed model
(Shiller hasta 2023-06, declarado):

- **Factores con proxies cotizados (XXIV, datos reales):** periodo común
  2000-05-26→2026-12-11, retorno total. SPY 8.16× (CAGR 8.23%), IWM
  small cap 8.10× (8.20%, vol 23.8%), IWD valor 8.00× (8.15%), IWF
  crecimiento 7.17× (7.70%): nadie bate al mercado en 26 años que
  empiezan tras la burbuja dot-com. Últimos 10 años: IWF +337% vs IWD
  +170%; ratio IWD/IWF −52% bajo su máximo de 2006-08-08. Ventanas
  rodantes 10a vs SPY: IWM gana 39.4%, IWD 23.8%, IWF 88.8%
  (solapadas, régimen). Proxies Russell, no SMB/HML long-short.
- **Escalera de bonos + prima realizada (XXV, datos reales + simulador):**
  rendimientos al corte 3m 4.25% / 5a 4.73% / 10a 4.88% / 30a 5.27%.
  Escalera equiponderada a la par (modelo, cupón anual): ingreso
  aprox. 4,782/año sobre 100,000, duración Macaulay 7.17 años; +1 pp
  paralelo → −6.32% (bono único 10a −7.40%), +2 pp → −11.76%.
  Prima por plazo realizada desde 2002 (exceso rodante 3a vs SHY):
  mediana IEF +1.97%/año, TLT +2.87%/año, positiva 74%/72% de
  ventanas, pero ventana actual TLT −4.58%/año. TLT 2.33× con DD
  −48.4% vs IEF 2.31× con −23.9%. Ex post, no prima esperada ACM/KW.
- **Fed model (XXVI, datos Shiller + TNX actual):** gap E/P − GS10
  1871-01→2023-06 (1,830 meses): mediana +2.76 pp, positivo 80.6%;
  1982–1999 positivo solo 0.5%. Forward real 10a por quintil del gap:
  Q1 +8.13%/año … Q5 +10.99%, no monótono (Q2 +5.27%); corr. gap→10a
  0.34 (solapado). Último Shiller 2023-06: E/P 4.17%, GS10 3.75%, gap
  +0.42 pp. Hoy ^TNX 4.88% ⇒ P/E de 20.5× igualaría al bono
  (aritmética; no hay earnings yield actual verificado en el repo y
  no se inventa). Crítica: flujo real creciente vs cupón nominal.
- **Secuencia y glidepaths (XXVII, modelo etiquetado):** lognormal real
  2 activos (acc. μ5%/σ17%, bonos μ1.5%/σ6%, ρ0.1), retiro 4%, 30
  años, 4,000 trayectorias pareadas, semilla 20261214. Éxito: 60/40
  75.2%, 40/60 75.6%, decreciente 80→40 73.3%, creciente 40→80
  75.8%, 100% acciones 69.4% (mediana final mayor: 57.4 vs 42.8 del
  60/40). Secuencia determinista (−30%, −20%, +8%×28, retiro 4/año):
  24.32 lo malo primero vs 247.43 lo malo al final; sin retiros
  483.12 en ambos. El retiro domina al glidepath.
- **Notebooks:** `notebooks/factores_y_escalera.ipynb` y
  `notebooks/fed_model_y_secuencia.ipynb` (sin outputs guardados;
  celdas ejecutadas en tests). **Polish 4:** tira de edición a 12
  entradas, foco `focus-within` en controles, readout sin saltos,
  print sin controles y tablas sin partir.
- **Borradores sociales** en `content/drafts/` (factores, Fed model,
  secuencia) listos para aprobación; nada publicado.

```bash
.venv/bin/python strategies/factor_proxies.py --refresh  # docs/factor-data.js
.venv/bin/python macro/bond_ladder.py                    # docs/ladder-data.js
.venv/bin/python valuation/fed_model.py --refresh        # docs/fedmodel-data.js (xlrd)
.venv/bin/python risk/sequence_glidepath.py              # docs/glidepath-data.js
.venv/bin/python tests/test_wave7.py                     # tests ola 7 + notebooks
node tests/validate_wave7.js                             # validación web ola 7
make test                                                # todo lo anterior + olas 1-6
```

**Aviso:** análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad
futura. Verifica cada cifra en el código abierto del repositorio.

## Ola 8: estacionalidad, REITs/commodities, híbridos, TIPS/breakeven

Secciones XXVIII–XXXI del sitio, corte 2026-12-11 (FRED al
2026-12-10, última fecha común nominal/real/breakeven):

- **Estacionalidad (XXVIII, datos reales):** SPY 1993→2026, 406
  meses. Nov–abr +1.17% mensual medio vs may–oct +0.71%: diferencia
  +0.46 pp con t de Welch 1.09, no significativa (y menor desde
  2010). Solo nov–abr: 7.83× (CAGR 6.27%, DD −36.8%) contra 29.32×
  buy & hold (10.49%, −55.2%); batió a B&H en 7 de 32 años. Noviembre
  mejor mes (+2.29%, t 3.15, único sobre Bonferroni), septiembre peor
  (−0.47%); sin efecto enero (ene +0.76% vs resto +0.95%).
  Cambio de mes: +8.05 pb/día vs +3.84 pb el resto (t 1.34).
- **REITs y commodities (XXIX, datos reales):** común desde DBC
  2006-02-06. 60/40 SPY/AGG 4.86× (CAGR 7.88%, Sharpe 0.73,
  DD −34.0%); +10% VNQ 4.86× (7.88%, Sharpe 0.67, DD −38.8%);
  +10% DBC 4.54× (7.53%, 0.71, −35.1%); ambos 4.54× (Sharpe 0.65).
  VNQ solo CAGR 6.25%, vol 28.8%, beta 1.11, DD −73.1%, GFC −69.3%.
  DBC solo CAGR 1.96%, DD −76.4%; su trabajo claro fue 2021–2022
  (+68.7% vs AGG −14.6%). Rejillas 0–20% sustituyendo SPY.
- **Convertibles y preferentes (XXX, datos reales):** común desde
  CWB 2009-04-16 en Yahoo (sin valle GFC, declarado; bloque largo
  PFF/HYG desde 2007). CWB 5.77× (CAGR 10.44%, vol 13.4%, DD −32.1%,
  beta 0.64, captura 73%/73%); PFF 2.98× (6.38%, 11.7%, −34.1%,
  captura 46%/46%); SPY 11.13× (14.62%); AGG 1.58× (2.63%).
  60/20/20 con CWB en bonos: CAGR 11.55% pero DD −27.1% vs 60/40
  9.98%/−20.9% — más beta disfrazada. PFF en la GFC (largo): −63.7%.
- **TIPS y breakeven (XXXI, FRED + datos reales):** al 2026-12-10
  nominal 10a 4.93%, real 2.80% (percentil 99 desde 2003; mediana
  1.08%, negativo 15.9% del tiempo), breakeven 2.13% (5a: 2.14%).
  Realizada vs breakeven a 10 años (166 meses solapados): inflación
  2.24% medio vs breakeven previo 2.11%, error medio +0.13 pp,
  MAE 0.64 pp, corr. −0.30. TIP CAGR 3.37%/DD −14.5% vs IEF
  3.19%/−23.9% desde 2003; 2021–2022 TIP −7.3% vs IEF −18.0%.
  Breakeven mezcla expectativa, prima de riesgo y liquidez.
- **Notebooks:** `notebooks/estacionalidad_y_diversificadores.ipynb`
  y `notebooks/hibridos_y_tips.ipynb` (sin outputs guardados; celdas
  ejecutadas en tests). **Polish 5:** barras mensuales de
  estacionalidad, tira de edición a 16 entradas, primera columna
  fija en tablas móviles, print sin tira, `forced-colors`.
- **Borradores sociales** en `content/drafts/` (estacionalidad,
  REIT/commodities e híbridos, TIPS/breakeven) listos para
  aprobación; nada publicado.

```bash
.venv/bin/python strategies/seasonality.py --refresh        # docs/seasonality-data.js
.venv/bin/python risk/reit_commodity.py                     # docs/reitcommodity-data.js
.venv/bin/python strategies/convertible_preferred.py        # docs/convertible-data.js
.venv/bin/python macro/tips_breakeven.py --refresh          # docs/tips-data.js (FRED)
.venv/bin/python tests/test_wave8.py                        # tests ola 8 + notebooks
node tests/validate_wave8.js                                # validación web ola 8
make test                                                   # todo lo anterior + olas 1-7
```

## Ola 9: internacional/emergentes, efectivo real, covered call, crédito

Secciones XXXII–XXXV del sitio, corte 2026-12-11 (FRED al
2026-12-10; efectivo mensual al 2026-11):

- **Internacional/emergentes (XXXII, datos reales):** común
  2003-09-29 (lo limita AGG; EFA desde 2001, EEM desde 2003-04),
  USD sin cobertura. 100% SPY 10.63× (CAGR 10.73%, DD −55.2%);
  60/30/10 SPY/EFA/EEM 8.24× (9.52%, vol 19.2%, DD −57.3%);
  50% internacional 7.68× (9.19%). EFA solo CAGR 6.98%, corr. 0.88
  con SPY, bate a SPY en 0.8% de ventanas de 10 años; EEM 7.95%
  con vol 27.3% y DD −66.4%. Ratio EFA/SPY −68.9% desde su pico
  de 2007-11-27. GFC: EFA −60.2%, EEM −59.1%, SPY −55.2%.
  Rejilla internacional 0–50% monótona decreciente en CAGR.
- **Efectivo/letras reales (XXXIII, FRED + datos reales):** al
  2026-11 letra 3m 4.12% nominal, inflación IPC 3.73%, real ex
  post +0.39 pp (DTB3 diaria 4.25% al 2026-12-10). Desde 1948 el
  real fue negativo el 38.1% de los meses (mediana +0.74 pp);
  eras: 1970–1982 −0.15 pp medio, 1983–2007 +1.93, 2008–2021
  −1.40 (83.9% de meses negativos). Poder adquisitivo de 1 en
  letras: desde 1954 1.68× real, desde 2000 0.84× (CAGR real
  −0.63%), peor DD real −23.7% (2022-10). Rodante 10a real
  mediano +0.96% anual, negativo 36.2% de meses. BIL CAGR nominal
  1.42% desde 2007. Sin impuestos.
- **Covered call (XXXIV, datos reales):** JEPI desde 2020-05-21
  (sin GFC, declarado) 1.93× (CAGR 10.55%, vol 10.9%, DD −13.7%,
  captura ↑60%/↓54%, yield 12m 8.33%) contra SPY 2.62× (15.79%).
  QYLD desde 2013-12-12: 2.66× (7.81%, captura ↑50%/↓56%, bate a
  QQQ en 0.0% de ventanas 3a) contra QQQ 8.37× (17.76%); yield
  12m 13.82% con precio sin ajustar 25.04 → 16.66 (−33.5%):
  distribución ≠ retorno. JEPQ desde 2022: CAGR 12.70% contra
  QQQ 16.21%. Rejillas de mezcla índice/covered-call.
- **Spreads de crédito (XXXV, FRED + datos reales):** al
  2026-12-10 Baa−Tesoro 10a 1.56 pp (percentil 10 desde 1986,
  mediana 2.13, máx. 6.16 en 2008-12-04), Aaa 1.09 pp; OAS ICE
  BofA HY 3.76 pp, IG 0.97, BBB 1.21, CCC 13.81 — solo ~3 años
  en FRED por licencia (desde 2023-12-12, declarado; la historia
  larga es Moody's grado de inversión). HYG desde 2007 CAGR
  4.71%, DD −34.2%, corr. SPY 0.68; LQD 3.90%/−25.0%; IEF 3.15%.
  60/20/20 con HYG en bonos: CAGR 8.03% vs 7.76% del 60/40 pero
  DD −40.6% vs −34.0%. Forward HYG 1a mediano por quintil Baa:
  Q1 +6.8% → Q5 +11.6% (solapado). Breakeven de impago HY con
  LGD 60%: 6.27% anual (aritmética).
- **Notebooks:** `notebooks/internacional_y_efectivo.ipynb` y
  `notebooks/covered_call_y_credito.ipynb` (sin outputs guardados;
  celdas ejecutadas en tests). **Polish 6:** tira de edición a 20
  entradas, captions con medida de lectura, foco visible en
  canvas, print sin tira.
- **Borradores sociales** en `content/drafts/` (internacional/
  efectivo, covered call, spreads de crédito) listos para
  aprobación; nada publicado.

```bash
.venv/bin/python risk/international_diversification.py --refresh  # docs/international-data.js
.venv/bin/python macro/cash_real_yields.py --refresh              # docs/cash-data.js (FRED)
.venv/bin/python strategies/covered_call.py                       # docs/coveredcall-data.js
.venv/bin/python macro/credit_spreads.py                          # docs/credit-data.js (FRED)
.venv/bin/python tests/test_wave9.py                              # tests ola 9 + notebooks
node tests/validate_wave9.js                                      # validación web ola 9
make test                                                         # todo lo anterior + olas 1-8
```

## Ola 10: regímenes de inflación y dólar, prima de volatilidad, convexidad/inmunización

Secciones XXXVI–XXXIX del sitio, corte 2026-12-11 (FRED al
2026-12-10; IPC mensual al 2026-11). Solo local, sin push:

- **Regímenes de inflación (XXXVI, FRED CPIAUCSL + datos reales):**
  IPC interanual 3.73% al 2026-11 (régimen moderado 2–4%; máximo
  histórico 14.59% en 1980-03). Bloque común ETF 2007-06 →
  2026-11 (232 meses, régimen con IPC rezagado un mes): con
  inflación baja (<2%, 97 meses) SPY rindió +21.7% anualizado en
  real (media mensual ×12); con inflación muy alta (>6%, solo
  16 meses de 2021–2023 — los ETF no existían en los setenta,
  declarado) SPY −13.8% real, TLT −30.4%, TIP −14.3% y solo DBC
  aguantó (+3.9% real). Forward 12m tras >6%: SPY mediano +11.5%
  (el castigo ya había ocurrido), TLT −10.5%.
- **Dólar DXY (XXXVII, datos reales + FRED DTWEXBGS):** DXY
  105.51 al 2026-12-11, percentil 79 desde 1971 (máx. 164.72 en
  1985-02, mín. 71.33 en 2008-04), +5.0% interanual al cierre
  mensual; el dólar amplio de la Fed está en percentil 97: el DXY
  (57.6% euro) no es «el dólar». Régimen por DXY i.a. rezagado,
  bloque común desde 2007-04 sin mes parcial: dólar débil DBC
  +27.5% anualizado contra −6.8% con dólar fuerte. Betas
  mensuales vs ΔDXY: EEM −1.77, EFA −1.54, GLD −1.04, SPY −0.93,
  TLT −0.17, UUP +1.00 (corr. diaria UUP-DXY 0.93).
- **Prima de volatilidad a fondo (XXXVIII, datos reales):** desde
  1993, prima ex post a 21 sesiones (VIX − RV futura SPY) mediana
  +4.38 pp, positiva el 83.0% de los días, en varianza mediana
  +114 pp²; peor lectura −66.5 pp el 2020-02-19. Por horizonte la
  mediana baja de +5.4 pp (5 sesiones) a +4.0 pp (63). Quintil
  VIX alto: prima mediana +7.0 pp y SPY forward mediano +2.9% en
  21 sesiones. Al corte VIX 23.25 (percentil 76) con RV21 pasada
  27.0%. SVXY desde 2011: 4.90×, CAGR 11.0%, DD −95.2%, peor día
  −83.0% (2018-02-06, Yahoo; era −1x hasta feb-2018); UVXY
  convirtió 1 en ≈0 (CAGR −79.2%).
- **Convexidad e inmunización (XXXIX, MODELO etiquetado + rendimientos
  reales FRED):** al 2026-12-10 Tesoro 2a 4.78% / 10a 4.93% /
  30a 5.30% nominal, TIPS 10a 2.80% real, breakeven 2.13 pp.
  Bono par hipotético 30a: duración modificada 14.86, convexidad
  332; a +200 pb exacto −24.1% contra −29.7% de la duración sola.
  Inmunizar pasivo cero 10a (PV 100) con barbell ceros 2a+30a
  (71.4%/28.6% del PV, duración 10, convexidad 244 vs 100 del
  bullet): superávit +0.65 por 100 a +100 pb paralelos y +0.80 a
  −100 pb, pero −5.67 ante empinamiento (2a −100, 30a +100) y
  +8.13 ante aplanamiento. Protege del nivel, no de la forma.
- **Notebooks:** `notebooks/inflacion_y_dolar.ipynb` y
  `notebooks/prima_vol_y_convexidad.ipynb` (sin outputs guardados;
  celdas ejecutadas en tests). **Polish 7:** tira de edición a 24
  entradas, tablas con scroll enfocable, números de la ola 10 sin
  desbordar en móvil, print sin tira.
- **Borradores sociales** en `content/drafts/` (inflación/dólar,
  prima de volatilidad, convexidad/inmunización) listos para
  aprobación; nada publicado.

```bash
.venv/bin/python macro/inflation_regimes.py --refresh            # docs/inflation-data.js (FRED)
.venv/bin/python macro/dollar_regimes.py                         # docs/dollar-data.js
.venv/bin/python risk/vol_premium_deep.py                        # docs/vrp-data.js
.venv/bin/python macro/bond_convexity_immunization.py            # docs/convexity-data.js (FRED, modelo)
.venv/bin/python tests/test_wave10.py                            # tests ola 10 + notebooks
node tests/validate_wave10.js                                    # validación web ola 10
make test                                                        # todo lo anterior + olas 1-9
```



## Backtests honestos y retiro en México (2026-12-13)

- **Serie `/backtests/`** (5 páginas, yfinance, corte 2026-12-11, coste
  10 pb): meterlo todo de golpe en SPY ganó en el 79.5% de las ventanas
  de 12 meses desde 1993 (mediana +5.9% contra repartirlo); la cartera
  60/40 SPY/TLT con rebalanceo anual hizo 7.28× desde 2002 (CAGR 8.49%,
  caída máxima −28.4%, y en 2022 perdió −23.3%, más que SPY solo); GLD
  convirtió 1 dólar en 7.68 desde 2004 y meter 10% de oro en el 60/40
  subió el Sharpe de 0.79 a 0.87; el dólar pasó de 11.36 a 20.00 pesos
  desde 2003 (depreciación 2.49% al año) y SPY en pesos hizo 17.56×
  contra 9.97× en dólares. Código en `backtests/`, tests en
  `tests/test_backtests.py`.
- **Simulador `/herramientas/retiro-mexico.html`**: Afore voluntaria
  deducible contra PPR (art. 151/185 LISR) contra cuenta libre, con
  reglas 2026 citadas (tope menor entre 10% del ingreso y 5 UMA =
  $213,973.20). Ejemplo por defecto (35 años, $5,000/mes): neto a los 65
  en pesos de hoy, Afore $3,278,972, PPR $2,967,352, cuenta libre
  $2,634,362. Matemática en `docs/herramientas/retiro-mexico.js`, tests
  en `tests/test_retiro_mexico.js`, reglas en `mexico-retiro/README.md`.

**Aviso:** análisis y educación únicamente — no es asesoramiento de
inversión ni fiscal. Rentabilidad pasada no garantiza rentabilidad
futura. Verifica cada cifra en el código abierto del repositorio.
