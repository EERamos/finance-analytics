# Diccionario de datos — Finance Analytics

Qué significa cada campo que publican los scripts. Regla general:
todo porcentaje va en puntos porcentuales (`cagr_pct: 12.68` = 12.68%),
todo múltiplo es capital final / inicial, y el Sharpe usa tasa libre
de riesgo = 0 salvo que el script diga otra cosa.

## Fuentes

| Fuente | Uso | Notas |
|---|---|---|
| yfinance (Yahoo), `auto_adjust=True` | Precios de todos los análisis con datos reales | Retorno total: dividendos reinvertidos, splits ajustados. Un solo proveedor gratuito; Stooq bloqueó la descarga (ver AUDIT.md). |
| Calendario FOMC de la Reserva Federal | Fechas de decisión, sección XXII | URL en `macro/fomc_event_study.py`; solo reuniones programadas 2021–2026. |
| Robert Shiller, `ie_data.xls` (econ.yale.edu) | P/E/CAPE/GS10 mensuales, sección XXVI | Archivo público consultado 2026-12-13: E hasta 2023-06, CAPE hasta 2023-09. Se declara; no se rellena el earnings yield actual. Requiere `xlrd` (requirements). |
| FRED (Federal Reserve Bank of St. Louis), `fredgraph.csv` | Rendimientos nominal/real/breakeven e IPC, sección XXXI | Series DFII10/DGS10/T10YIE/DFII5/DGS5/T5YIE/CPIAUCSL, consultado 2026-12-13. Dos peticiones (diarias + CPI mensual): mezclar frecuencias devuelve ZIP. FRED frena a urllib con UA genérico; el script usa curl si existe. |
| Modelos etiquetados | DCF (X), griegas (XIV), concentración (XV), retiro (XIX), tax-loss harvesting (XXIII), escalera (XXV, repricing), secuencia/glidepaths (XXVII) | Sin datos de mercado; supuestos en el sitio y en el código. |

Cachés locales (gitignored, regenerables): `data/cache_prices.csv`
(ola 1), `cache_risk.csv` (ola 2), `cache_vix_term.csv` (ola 3),
`cache_wave5.csv` (ola 5), `cache_wave6.csv` (ola 6),
`cache_wave7.csv` + `cache_shiller.csv` (ola 7), `cache_wave8.csv` +
`cache_fred_wave8.csv` (ola 8). Sin `--refresh`
se reutiliza la caché si contiene los tickers; sin caché ni red el
script falla en voz alta, nunca inventa datos.

## Campos comunes (`outputs/*_summary.json`, `docs/*-data.js`)

| Campo | Significado |
|---|---|
| `meta.source` / `meta.cutoff` | Fuente y última sesión usada. |
| `final_multiple` | Capital final por unidad inicial (1 = empate). |
| `cagr_pct` | Tasa anual compuesta por años calendario. |
| `vol_pct` | Desviación de retornos diarios × √252, en %. |
| `sharpe` | Media/desviación diaria × √252, tasa libre = 0. |
| `max_dd_pct` / `max_dd_date` | Peor caída máximo→valle y fecha del valle. |
| `turnover_per_year` | Capital rotado al año (1.0 = 100% del capital). |
| `series.dates` + series | Equity semanal (última sesión de la semana) para la web; las tablas usan datos diarios. |
| `*_pct` en ventanas | Retorno total de la ventana, en %. |

## Por análisis (ola 6)

- **XX Dividendos vs recompra** (`dividend_summary.json`): `rows` por
  ETF en periodo común; `rolling_3y.win_pct` = % de ventanas rodantes
  de 756 sesiones en que el ETF bate a SPY; `corr_vs_spy` = correlación
  Pearson de retornos diarios. PKW es proxy cotizado de recompra, no
  buyback yield contable.
- **XXI Oro/bitcoin** (`goldbtc_summary.json`): `rows` carteras con
  rebalanceo anual y coste 10 pb sobre turnover; `btc_grid` rejilla
  0–10% BTC; `gold_long` bloque desde GLD (2004); `solo` activos en
  solitario en el periodo común. BTC muestreado en sesiones SPY.
- **XXII FOMC** (`fomc_summary.json`): `by_offset` media/mediana/desv./
  t/% positivas del retorno SPY por sesión relativa a la decisión;
  `non_fomc` días normales del periodo; `events_list` cada evento.
- **XXIII TLH** (`tlh_summary.json`, modelo): `offset_gain` pérdida que
  compensa ganancia, `offset_ordinary` contra ingreso ordinario hasta
  el límite, `carried_forward` arrastre, `saving_now` ahorro hoy,
  `future_cost_if_recovers` coste si el sustituto recupera y se vende
  al mismo tipo, `net_if_same_rate` diferencia.

## Convenciones

- Coste por defecto: 10 pb (0.10%) sobre turnover, declarado por script.
- Efectivo gana 0% salvo nota contraria. Sin impuestos salvo la
  sección XXIII, que es aritmética genérica etiquetada.
- Fechas ISO `YYYY-MM-DD`; sesiones = días de mercado de SPY.

## Por análisis (ola 7)

- **XXIV Factores** (`factor_summary.json`): `rows` por proxy Russell en
  periodo común desde 2000-05-26; `beta_vs_spy`/`alpha_ann_pct` OLS
  diaria vs SPY (rf=0); `rolling.{3y,5y,10y}.win_pct` ventanas
  solapadas que baten a SPY; `ratios` IWD/IWF e IWM/SPY normalizados.
  Proxies cotizados, no SMB/HML.
- **XXV Escalera/prima realizada** (`ladder_summary.json`):
  `yields_pct` rendimientos reales al corte; `ladder_base`/`shift_grid`
  repricing del modelo (cupón anual, tramos a la par, capital 100,000);
  `realized_term_premium` exceso anualizado rodante 3a de IEF/TLT
  sobre SHY (ex post, no prima esperada ACM/KW).
- **XXVI Fed model** (`fedmodel_summary.json`): `gap_pp` = E/P − GS10
  en pp (Shiller mensual 1871-01→2023-06); `quintiles_*` mediana del
  retorno real total posterior por quintil del gap (solapado);
  `current_bond.implied_pe_to_match` = 100/^TNX, aritmética actual
  sin earnings yield actual verificado.
- **XXVII Secuencia/glidepaths** (`glidepath_summary.json`, modelo):
  `base`/`grid` éxito y percentiles por glidepath y retiro (mismos
  shocks, semilla 20261214); `sequence_demo` mismo conjunto de
  retornos en tres órdenes, con/sin retiro.

## Por análisis (ola 8)

- **XXVIII Estacionalidad** (`seasonality_summary.json`): `by_month`
  media/mediana/desv./t del retorno mensual SPY por mes natural
  (406 meses, mes parcial final excluido); `halves` nov–abr vs may–oct
  con `welch_t`; `by_dow`/`turn_of_month` en pb diarios; `strategies`
  equity estacional con coste 10 pb por cambio. Bonferroni 12 meses:
  |t| ≳ 2.9.
- **XXIX REITs/commodities** (`reitcommodity_summary.json`): `rows`
  carteras 60/40 con VNQ/DBC (rebalanceo anual, 10 pb); `grid_dbc`/
  `grid_vnq` sustitución de SPY 0–20% con AGG 40%; `rolling_corr_3y`
  correlación rodante 756 sesiones vs SPY. VNQ = REIT cotizados;
  DBC = futuros (spot + roll + colateral).
- **XXX Convertibles/preferentes** (`convertible_summary.json`):
  `solo` con beta/corr. vs SPY y AGG, captura mensual ↑/↓ y
  `rolling_3y_vs_agg`; `grid_cwb` CWB 0–40% dentro del 40% de bonos;
  `long_*` bloque desde 2007 sin CWB (en Yahoo CWB empieza
  2009-04-16; el periodo común no incluye el valle GFC).
- **XXXI TIPS/breakeven** (`tips_summary.json`): `current` nominal/
  real/breakeven 5a y 10a en la última fecha común FRED;
  `stats` percentiles desde 2003 (DGS10 desde 1962); `eras` breakeven
  por era; `realized_vs_breakeven` inflación IPC realizada a 10a vs
  breakeven de hace 10 años (mensual, solapado); `scenario_grid`
  exceso aprox. TIPS−nominal = inflación − breakeven (aritmética).
  Breakeven mezcla expectativa, prima de riesgo y liquidez.

## Por análisis (ola 9)

- **XXXII Internacional** (`international_summary.json`): `rows`
  carteras con rebalanceo anual en el común desde 2003-09-29 (lo
  limita AGG); `grid_intl` peso internacional 0–50% (75% EFA /
  25% EEM); `long_block` ratio EFA/SPY desde 2001; `calendar`
  retornos por año natural. USD sin cobertura de divisa.
- **XXXIII Efectivo real** (`cash_summary.json`): `current`
  nominal TB3MS/inflación IPC/real ex post al último mes y DTB3
  diaria; `eras` medias por era; `purchasing_power` índice real
  de letras (devengo TB3MS/12 con tipo del mes anterior,
  deflactado por CPIAUCSL); `rolling10y_real` CAGR real rodante;
  `scenario_grid` real Fisher según inflación (aritmética). Real
  ex post aproximado; sin impuestos.
- **XXXIV Covered call** (`coveredcall_summary.json`): bloques
  JEPI/SPY (2020), QYLD/QQQ (2013) y JEPQ/QQQ (2022) con captura
  mensual ↑/↓; `decomposition` precio sin ajustar inicial/final,
  distribuciones acumuladas por acción y yield 12m (yfinance);
  `grids` mezcla índice/covered-call 0–100%. Distribución ≠
  retorno; JEPI/JEPQ sin GFC.
- **XXXV Crédito** (`credit_summary.json`): `current`/`stats`
  Moody's BAA10Y/AAA10Y (FRED, desde 1986/1983); `oas` ICE BofA
  HY/IG/BBB/CCC — solo ~3 años en FRED por licencia, percentiles
  sobre esa ventana; `forward_*_by_baa_quintile` retorno forward
  mediano/media por quintil del spread Baa en meses con datos
  ETF (solapado); `grid_hyg` HYG 0–40% en la pata de bonos;
  `scenario_grid_hy` impago de equilibrio = spread/LGD.

## Por análisis (ola 10)

- **XXXVI Inflación** (`inflation_summary.json`): `regimes` retorno
  mensual nominal/real anualizado (media ×12, deflactado por IPC del
  mes) por régimen de inflación interanual FRED CPIAUCSL rezagada un
  mes (<2 / 2–4 / 4–6 / >6%), bloque común ETF desde 2007-06 (232
  meses; >6% = 16 meses 2021–2023, sin los setenta);
  `forward_12m_median` solapado; `corr_vs_inflation`;
  `scenario_grid` real Fisher según inflación (aritmética).
- **XXXVII Dólar** (`dollar_summary.json`): DXY ICE (DX-Y.NYB,
  desde 1971) y dólar amplio FRED DTWEXBGS; `regimes` por DXY
  interanual rezagado (<−5 / −5..+5 / >+5%), bloque común desde
  2007-04 sin mes parcial; `betas` mensuales activo~ΔDXY;
  `scenario_grid` impacto = beta × shock (aritmética);
  `uup_vs_dxy` correlación y múltiplos.
- **XXXVIII Prima de volatilidad** (`vrp_summary.json`): `horizons`
  prima ex post VIX − RV futura SPY (5/10/21/42/63 sesiones) en
  volatilidad y varianza (VIX²−RV²); `by_vix_quintile` prima y SPY
  forward 21 sesiones; `worst_premium_days`; `products`
  SVXY/UVXY/SPY (SVXY −1x hasta feb-2018, −0.5x después);
  `scenario_grid` prima según RV supuesta (aritmética).
- **XXXIX Convexidad/inmunización** (`convexity_summary.json`):
  MODELO etiquetado — `curve` rendimientos reales FRED
  DGS2/5/10/30 y DFII5/10/30 al corte; `bonds` par hipotéticos
  (duración Macaulay/modificada, convexidad, DV01);
  `shock_grid` precio exacto vs duración vs duración+convexidad
  (−200..+200 pb); `immunization` pasivo cero 10a PV 100, bullet
  vs barbell ceros 2a+30a, shocks paralelos y giros (twists).

## Por análisis (ola 11)

- **XLI Recesión** (`recession_summary.json`): FRED UNRATE/PAYEMS/
  SAHMREALTIME/USREC mensuales e ICSA semanal; `episodes` Sahm
  ≥0.50 pp contiguos con solape NBER ±6 meses (USREC ex post);
  `forward_12m_by_sahm` SPY +12m por régimen rezagado 1 mes
  (solapado); `scenario_grid` Sahm aprox. según paro sostenido
  (aritmética; base = mínimo previo de la media 3m).
- **XLII Vivienda** (`housing_summary.json`): FRED HOUST/PERMIT
  (miles SAAR) y MORTGAGE30US semanal; correlaciones permisos→
  inicios con rezagos; `forward_12m_by_starts_yoy` rezagado;
  `scenario_grid` cuota modelo por 100k a 30 años (sin impuestos
  ni seguros).
- **XLIII Sentimiento** (`sentiment_summary.json`): FRED UMCSENT
  mensual desde 1978 (antes trimestral con huecos) y UNRATE;
  `forward_12m_by_regime` <60/60–80/80–100/>100 rezagado
  (solapado, pocos meses extremos); `scenario_grid` consulta de
  la mediana del régimen (no predicción).
- **XLIV Margen** (`margin_summary.json`): FINRA margin statistics
  XLSX público ($ millones → $ mil millones), mensual desde
  1997-01; saldos libres con huecos hasta 2010-01 en la columna
  de margen (serie con nulls); nominal sin deflactar ni escalar;
  `forward_12m_by_yoy` rezagado; `scenario_grid` nivel implícito
  según variación supuesta (aritmética).

## Por análisis (ola 12)

- **XLV Prima por plazo** (`termpremium_summary.json`): FRED
  T10Y2Y/T10Y3M/THREEFYTP10 (prima ACM, modelo NY Fed)/DGS10/DGS2/
  USREC, serie a serie, caché `data/cache_fred_wave12.csv`;
  `episodes_10y2y`/`episodes_10y3m` inversión media mensual <0
  fusionando huecos ≤3 meses, adelanto al inicio NBER si ≤24 meses
  (si no, falsa alarma en esa ventana); `current` descomposición
  expectativas = DGS10 − prima en última fecha común;
  `scenario_grid` 10a implícito según prima supuesta.
- **XLVI Prima de riesgo** (`erp_summary.json`): Shiller caché ola 7
  (CAPE hasta 2023-09, E/D hasta 2023-06; sin CAPE actual);
  `forward_10y_by_cape_yield_quintile` retorno real total Shiller
  +10a por quintil de 1/CAPE (solapado); actual = distribuciones
  SPY TTM yfinance / cierre sin ajustar (caché
  `data/cache_spy_payout.csv`) + g supuesto (Gordon) − DGS10 FRED,
  con DFII10/breakeven; sin buyback yield.
- **XLVII Small/value** (`smallvalue_summary.json`): SPY/IWM/IWD/IWF
  yfinance mensual fin de mes común 2000-05→2026-11 (caché
  `data/cache_wave12.csv`); ratios relativos indexados 100, drawdown
  del ratio, exceso rodante 36m anualizado, exceso CAGR por era;
  `blend_grid` mezcla IWM/SPY rebalanceo mensual sin costes.
- **XLVIII Petróleo** (`oil_summary.json`): FRED DCOILWTICO spot
  (mensual = último dato del mes) y SPY/XLE mensual común desde
  1999; `buckets` por retorno mensual WTI, `spikes` >15%/>25% con
  forward SPY/XLE solapado, cartera 90/10; spot sin roll de
  futuros, XLE es renta variable.

## Por análisis (ola 13)

- **XLIX Amplitud laboral** (`labor_summary.json`): FRED
  LNS12300060/CIVPART mensuales desde 1948, JTSQUR/JTSJOR JOLTS
  desde 2000-12, CES0500000003 salario medio (interanual) y
  ECIALLCIV trimestral, serie a serie, caché
  `data/cache_fred_wave13.csv`; `lead_lag_monthly` corr(quits,
  salario i.a. en t+rezago) y `lead_lag_quarterly_eci` análogo;
  `buckets`/`scenario_grid` por nivel de quits (salario y EPOP
  forward 12m, solapado); suavizado interanual infla el rezago.
- **L SLOOS** (`sloos_summary.json`): FRED DRTSCILM/DRTSCIS
  trimestral desde 1990 (% neto endurecimiento C&I), BUSLOANS
  mensual (crédito i.a.) y USREC; `episodes` neto ≥20% fusionando
  hueco de 1 trimestre, recesión NBER en 8T siguientes (ex post);
  `buckets` crédito forward 4T y % recesión 8T (solapado);
  `lead_corr` corr(endurecimiento, crédito en t+rezago).
- **LI Equiponderado** (`equalweight_summary.json`): RSP/SPY
  yfinance mensual común 2003-05→2026-11 (caché
  `data/cache_wave13.csv`); ratio relativo indexado 100, drawdown
  del ratio, exceso rodante 36m, CAGR por era;
  `reversion_buckets` exceso 12m pasado (cuartiles) vs forward;
  `blend_grid` mezcla RSP/SPY rebalanceo mensual sin costes.
- **LII Cobre/oro** (`coppergold_summary.json`): futuros continuos
  HG=F/GC=F yfinance mensual 2000-09→2026-11 y DGS10 FRED media
  mensual; ratio ×1000 (escala), corr. niveles y cambios 12m por
  era, rodante 36m, `lead_lag` de cambios, `buckets` por cambio
  12m del ratio con forward del 10a (solapado) y falsas señales
  (subida >20% con 10a cayendo a 12m). Oro LBMA en FRED
  (GOLDAMGBD228NLBM) no responde: futuro continuo etiquetado.

## Por análisis (ola 14)

- **LIV Hogares** (`household_summary.json`): FRED TDSP/MDSP
  trimestral desde 2005 (% ingreso disponible), DRSFRMACBS/
  DRCLACBS morosidad (% saldos en bancos), HHMSDODNS (hipotecas
  1-4 familias, millones USD Z.1) / DSPI (ingreso disponible
  mensual SAAR, media trimestral) = hipoteca/ingreso,
  HDTGPDUSQ163N deuda/PIB, USREC; `episodes` morosidad −4T/al
  inicio/pico +8T por recesión desde 1991 (primer mes de
  contracción NBER); `buckets` tarjetas -> recesión en 8T
  (solapado, no monótono en el extremo).
- **LV Manufactura** (`manufacturing_summary.json`): FRED IPMAN/
  TCU/CUMFNS/DGORDER mensual + SPY yfinance mensual; NAPM/ISM
  retirado de FRED (verificado 2026-12-13), proxies declarados;
  interanual IPMAN y DGORDER media 3m; `buckets`/`tcu_buckets`
  forward SPY con macro rezagada 1 mes (solapado); `lead_lag`
  corr(IPMAN i.a., SPY 12m en t+rezago). Sin EPS.
- **LVI Carry MXN** (`mxncarry_summary.json`): FRED
  IR3TIB01MXM156N/IR3TIB01USM156N (interbancario 3m OCDE,
  diferencial rezagado 1 mes), DEXMXUS fin de mes; retorno
  mensual log aprox. = diferencial/12 − Δln(USDMXN), sin
  apalancar/costes/impuestos; `eras`, `worst_months`,
  correlación con SPY y SPY en MXN (MXN=X yfinance, sección
  XVIII); diferencial largo IRLTLT01* solo contexto.
- **LVII VVIX/SKEW** (`tailhedge_summary.json`): yfinance
  ^VVIX (desde 2007-01-03), ^SKEW/^VIX (desde 1990), SPY
  ajustado; mensual fin de mes hasta 2026-11; `vvix_buckets`/
  `skew_buckets` forward SPY 1/3/6m y peor caída intraperiodo
  6m diaria (solapado); índices CBOE, no precios de puts.

## Por análisis (ola 15)

- **LIX Fiscal** (`fiscal_summary.json`): FRED FYFSGDA188S
  (superávit/déficit % PIB anual, negativo = déficit),
  GFDEGDQ188S (deuda federal total % PIB trimestral),
  FYFRGDA188S (ingresos % PIB), A091RC1Q027SBEA/FGRECPT
  (intereses/ingresos corrientes SAAR) -> intereses/ingresos e
  intereses/PIB contra GDP; primario proxy = déficit −
  intereses/PIB media anual; `decades`, `scenario_grid`
  sensibilidad Δtipo con repricing completo (cota superior).
- **LX Comercio** (`trade_summary.json`): FRED BOPGSTB/BOPTEXP/
  BOPTIMP mensual (millones USD), IR precios de importación y
  CPIAUCSL interanuales (calendario mensual reindexado; huecos
  tempranos y oct-2025 sin dato), GDP para balanza % PIB;
  `lag_corrs` −12..+12, `lag_corrs_3m`, `regressions` OLS
  descriptiva rezagos 0/3/6, `buckets` importación -> IPC +6m.
- **LXI Energía limpia** (`cleanenergy_summary.json`): yfinance
  XLE/ICLN/TAN/SPY mensual común 2008-06→2026-11 (caché
  `data/cache_wave15.csv`); `assets`, `relative` ratios vs XLE,
  `eras`, `scenario_grid` mezcla XLE + cesta 50/50 ICLN/TAN
  rebalanceo mensual sin costes.
- **LXII Bono-acción** (`bondequity_summary.json`): yfinance
  SPY/IEF/TLT/AGG mensual + CPIAUCSL interanual rezagado 1 mes
  (umbrales sección XXXVI); correlación rodante 36m, `regimes`
  corr. agrupada y 60/40 condicional (meses no contiguos),
  `eras`, `corr_buckets` forward 12m solapado.

## Por análisis (ola 16)

- **LXIV Productividad** (`productivity_summary.json`): FRED
  OPHNFB/ULCNFB/COMPNFB/COMPRNFB trimestral desde 1947 (sector
  empresarial no agrícola) y CPIAUCSL media trimestral (sin
  trimestre parcial), serie a serie, caché
  `data/cache_fred_wave16.csv`; brecha = compensación real /
  productividad indexadas 1947=100 (deflactores distintos: IPC vs
  producción); `buckets` ULC interanual -> IPC +4T solapado;
  `scenario_grid` identidad ULC = compensación nominal media 5a −
  productividad supuesta.
- **LXV Liquidez** (`liquidity_summary.json`): FRED M2SL mensual
  (miles M USD; redefinida 2020), WALCL/WRESBAL semanal (millones
  USD -> billones, último dato del mes), RRPONTSYD diario (miles M
  USD) y SPY yfinance mensual (caché `data/cache_wave16.csv`, sin
  mes parcial); QE/QT = signo del crecimiento interanual del
  balance; `buckets`/`m2_buckets` -> SPY +12m con macro rezagada
  1 mes, solapado.
- **LXVI Asequibilidad** (`affordability_summary.json`): FRED
  MSPUS precio mediano vivienda nueva trimestral (media anual) /
  MEHOINUSA672N ingreso mediano del hogar anual = años de ingreso;
  CSUSHPISA/DSPI interanuales, Case-Shiller real deflactado con
  CPIAUCSL; CUSR0000SEHA (alquiler) y CUSR0000SEHC (OER) IPC
  suavizados, calendario mensual reindexado; `lag_corrs`
  alquiler->OER, `buckets` brecha -> cambio OER +12m solapado;
  `scenario_grid` ratio según variación de precio (aritmética).
- **LXVII Rendimientos internacionales** (`intlyields_summary.json`):
  FRED/OCDE IRLTLT01DEM156N/JPM/USM 10a mensual e
  IR3TIB01DEM156N/JPM/USM interbancario 3m; diferenciales US−DE y
  US−JP, `buckets_de`/`buckets_jp` cambio del diferencial +12m
  solapado; rendimiento cubierto = y_ext + (corto US − corto ext),
  aproximación de paridad cubierta sin base cross-currency,
  duración/roll ni costes; `scenario_grid` según pickup supuesto.

## Por análisis (ola 17)

- **LXIX Crédito al consumo** (`consumercredit_summary.json`): FRED
  REVOLSL/NONREVSL/TOTALSL mensual (millones USD -> billones;
  total = suma verificada, residuo 0), DSPI para crédito/ingreso
  disponible, SLOAS/MVLOAS trimestrales como proxies de
  composición (terminan 2024Q4 en FRED: se publican con fecha),
  DRCLACBS/DRALACBS morosidad trimestral (% saldos bancos
  comerciales), serie a serie, caché `data/cache_fred_wave17.csv`;
  REVOLSL salta ×2,1 en 1977-01 (redefinición) -> crecimiento y
  percentiles desde 1990; `lag_corrs` crecimiento revolving ->
  morosidad tarjetas a −4/+16 trimestres, `buckets` -> cambio
  +4T solapado.
- **LXX Beneficios corporativos** (`corpprofits_summary.json`):
  FRED CP/CPATAX/GDP/GDI trimestral SAAR desde 1947; cuota =
  CPATAX/GDI y CP/GDP (ajustes IVA/CCAdj solo en CP: su resta no
  es el impuesto y no se publica); SPY yfinance trimestral
  (caché `data/cache_wave17.csv`), forward 4/12T con cuota
  rezagada 1T (publicación BEA), solapado; `buckets` cuota ->
  cambio +4/+12T y SPY forward.
- **LXXI Deuda emergente** (`emdebt_summary.json`): yfinance
  EMB/EMLC/UUP/AGG/HYG ajustado, bloque común desde EMLC
  2010-07-23, mensual sin mes parcial (196 meses); beta/corr.
  mensual contra UUP, `buckets` contemporáneos por movimiento
  mensual del dólar, `scenario_grid` beta × movimiento del dólar
  (aritmética sin cupón/alfa); sin yield (no fiable en descarga).
- **LXXII Bitcoin vol/correlación** (`cryptovol_summary.json`):
  yfinance BTC-USD muestreado en sesiones QQQ desde 2014-09-17;
  vol realizada y correlación rodantes 90 sesiones (×√252),
  `buckets` de vol -> BTC +90 sesiones solapado a diario,
  `episodes` pico-valle-recuperación (recuperar = máximo previo;
  episodio abierto marcado), serie semanal para la web con
  toggle corr./vol (una unidad por eje).

## Por análisis (ola 18)

- **LXXIV Ahorro personal** (`savings_summary.json`): FRED
  PSAVERT/DSPIC96/DSPI/PMSAVE mensual desde 1959, serie a serie,
  caché `data/cache_fred_wave18.csv`; excedente = (tasa − media
  2019) × DSPI/12 acumulado desde 2020-03 (aritmética etiquetada,
  no serie oficial); `buckets` tasa -> ingreso real +12m solapado;
  `scenario_grid` ahorro/excedente mensual al ingreso actual.
- **LXXV Inventarios** (`inventories_summary.json`): FRED ISRATIO/
  RETAILIRSA/MNFCTRIRSA/WHLSLRIRSA/BUSINV/IPMAN/USREC mensual
  desde 1992; `lag_corrs` cambio i.a. del ratio -> IPMAN i.a.
  −12/+12 meses, `buckets` -> IPMAN +6m y cuota recesiva,
  `episodes` recesiones NBER en muestra (3).
- **LXXVI Municipales** (`muni_summary.json`): yfinance MUB/AGG/SPY
  ajustado bloque común desde 2007-09-10 mensual sin mes parcial
  (caché `data/cache_wave18.csv`) + distribuciones/precio sin
  ajustar (`common/dist_wave18.py`, cachés
  `data/cache_wave18_dist*.csv`); yield de distribución TTM =
  suma 365 días / último precio (no SEC/YTM); `scenario_grid`
  TEY = yield/(1−tramo supuesto) y AGG tras impuesto.
- **LXXVII High yield vs IG** (`highyield_summary.json`): yfinance
  HYG/LQD/IEF/SPY desde 2007-04-11 mensual; descomposición proxy
  carry = distribución del mes / cierre previo sin ajustar y
  precio = retorno sin ajustar (medias anualizadas); ajuste por
  duración = beta mensual a IEF (proxy empírico); OAS FRED
  BAMLH0A0HYM2/BAMLC0A0CM solo nivel al corte (descargable desde
  2023-12-12 sin clave).

## Por análisis (ola 19)

- **LXXIX Condiciones NFCI** (`nfci_summary.json`): FRED semanal
  NFCI/ANFCI/NFCICREDIT/NFCILEVERAGE/NFCIRISK desde 1971-01-08 y
  USREC mensual, serie a serie, caché `data/cache_fred_wave19.csv`;
  mensual = última semana del mes, buckets con rezago 1 mes ->
  SPY yfinance +12 meses solapado (era SPY: solo 30 meses con
  NFCI >0) y recesión en t+1..t+12 sobre muestra completa;
  `episodes` meses contiguos NFCI >1; `scenario_grid` consulta
  de bucket.
- **LXXX Phillips salarial** (`phillips_summary.json`): FRED
  ECIALLCIV trimestral (índice desde 2001, interanual desde 2002,
  99 trimestres), CES0500000003 mensual desde 2006-03, UNRATE y
  CPIAUCSL interanuales; paro trimestral medio para ECI;
  `regimes` por nivel de paro, `regressions` OLS descriptiva
  salario i.a. ~ paro por era, `scenario_grid` bucket +
  predicción regresión ECI completa; ECI en escalón mensual en
  la serie web, sin rezago de publicación.
- **LXXXI Mineras de oro** (`goldminers_summary.json`): yfinance
  GDX/GLD/SPY ajustado bloque común desde 2006-05-22 mensual sin
  mes parcial (caché `data/cache_wave19.csv`), GC=F continuo
  para beta de robustez y distribución GDX
  (`common/dist_wave19.py`); beta/captura mensual contra GLD,
  beta rodante 36m, ratio GDX/GLD indexado y drawdown relativo;
  `scenario_grid` beta × movimiento supuesto del oro.
- **LXXXII SCHD vs SPY** (`divgrowth_summary.json`): yfinance
  SCHD/SPY/VIG ajustado bloque común desde 2011-10-20 mensual
  (181 meses) + distribuciones/precio sin ajustar
  (`common/dist_wave19.py`, cachés `data/cache_wave19_dist*.csv`);
  yield de distribución TTM (no SEC), crecimiento de
  distribución anual por acción 2015→2025 años completos, beta
  rodante 36m y exceso relativo 36m; `scenario_grid` mezcla
  SCHD/SPY rebalanceada mensual sin costes ni impuestos.

## Por análisis (ola 20)

- **LXXXIV PIB/GDPNow** (`gdpnow_summary.json`): FRED GDPC1
  (nivel trimestral), A191RL1Q225SBEA (crecimiento anualizado,
  vintage revisada), GDPNOW (nowcast Atlanta Fed desde 2011, mismo
  trimestre que el realizado), INDPRO/PAYEMS mensuales como proxies,
  serie a serie, caché `data/cache_fred_wave20.csv`; precisión =
  realizado revisado − nowcast (no avance BEA); `regimes` por PIB
  interanual con rezago 1T -> SPY yfinance +4T solapado (era SPY,
  caché `data/cache_wave20.csv`); `scenario_grid` consulta de bucket.
- **LXXXV Michigan** (`michigan_summary.json`): FRED MICH mensual
  desde 1978 (inflación esperada a 1 año), CPIAUCSL/CPILFESL;
  realizado = IPC t+12/t − 1, error = realizado − esperado;
  `buckets` por expectativa y `eras` por década, solapados; en la
  serie web el realizado se dibuja en la fecha de la encuesta
  (futuro en ese punto, declarado).
- **LXXXVI XLF/XLK y tipos** (`sectorrates_summary.json`): yfinance
  XLF/XLK/SPY ajustado bloque común desde 1998-12-22 mensual sin mes
  parcial (caché `data/cache_wave20.csv`) + distribuciones
  (`common/dist_wave20.py`); FRED DGS10/DGS2 diarios promediados al
  mes, beta = cov(retorno mensual %, Δ rendimiento pp)/var(Δ) en
  %/pp, rodante 36m; `buckets` por Δ10a, `eras` con beta propia;
  `scenario_grid` beta × cambio supuesto sin alfa. Sin beneficios
  sectoriales (sin fuente gratuita verificada).
- **LXXXVII Cuota de letras** (`billshare_summary.json`): FRED Z.1
  BOGZ1FL313161110Q (letras negociables) y BOGZ1FL313161275Q (resto
  negociable) millones USD trimestrales desde 1945, cuota =
  letras/(letras+resto); FEDFUNDS trimestral medio; `buckets` cuota
  rezagada 1T -> TLT−SHY +4T solapado desde 2002 y cambio de cuota
  +4T; escalera SHY/IEF/TLT yfinance mensual con carry proxy =
  distribución/cierre previo sin ajustar y precio = retorno sin
  ajustar (medias anualizadas, `common/dist_wave20.py`). Sin serie
  de buyback verificada en FRED: no se publica ninguna.

## Por análisis (ola 21)

- **LXXXIX Ventas/PCE** (`retailpce_summary.json`): FRED RSXFS y
  MRTSSM441/447/444/722USS mensual desde 1992 (millones USD),
  PCE/PCEDG/PCEND/PCES/PCEPI desde 1959 y USREC, serie a serie,
  caché `data/cache_fred_wave21.csv`; control = RSXFS − vehículos
  − gasolina − materiales; PCE real aprox. = PCE/PCEPI×100 (no
  serie encadenada BEA); `buckets` control 3m anualizado rezagado
  1 mes -> PCE real +3m y recesión en 6m, solapado;
  `scenario_grid` consulta de bucket.
- **XC Confianza empresarial** (`bizconf_summary.json`): FRED
  GACDFSA066MSFRBPHI (Filadelfia, difusión desde 1968),
  GACDISA066MSFRBNY (Empire State desde 2001),
  BSCICP03USM665S OCDE (termina 2024-01, solo contexto),
  INDPRO/PAYEMS/USREC/UMCSENT y SPY yfinance mensual (caché
  `data/cache_wave21.csv`); NFIB no está en FRED (OPTIMISM/NFIB/
  SBOI verificados sin serie): proxy manufacturero declarado;
  `buckets` Filadelfia rezagado 1 mes -> INDPRO/PAYEMS +6m
  anualizados, SPY +6m y recesión en 6m, solapado.
- **XCI Utilities** (`utilities_summary.json`): yfinance
  XLU/SPY/XLP/TLT ajustado bloque común desde 2002-07-30 mensual
  sin mes parcial (292 meses, caché `data/cache_wave21.csv`) +
  distribuciones (`common/dist_wave21.py`, cachés
  `data/cache_wave21_dist*.csv`); FRED DGS10 diario promediado al
  mes sin mes parcial, beta = cov(retorno mensual %, Δ pp)/var(Δ)
  en %/pp, rodante 36m; `buckets` por Δ10a, `eras` con beta
  propia; `scenario_grid` beta × cambio supuesto sin alfa.
- **XCII VYMI vs VXUS** (`intlyield_summary.json`): yfinance
  VYMI/VXUS/VEA/SPY ajustado bloque común desde 2016-03-02 mensual
  (128 meses) + distribuciones/precio sin ajustar
  (`common/dist_wave21.py`); yield de distribución TTM (no SEC),
  múltiplo solo precio en el bloque, crecimiento de distribución
  anual 2017→2025 años completos, beta rodante 36m y exceso
  relativo 36m; `scenario_grid` mezcla VYMI/VXUS rebalanceada
  mensual sin costes ni retenciones por país.

## Por análisis (ola 22)

- **XCIV Rotación JOLTS** (`jolts_summary.json`): FRED JTSHIL/
  JTSLDL (miles), JTSHIR/JTSLDR/JTSJOL/JTSQUR, UNRATE/PAYEMS/
  USREC mensual desde 2000-12, serie a serie, caché
  `data/cache_fred_wave22.csv`; `buckets` tasa de contratación
  rezagada 2 meses (publicación JOLTS) -> Δ paro +6m, PAYEMS +6m
  anualizado y recesión en 12m, solapado con 3 recesiones;
  `scenario_grid` consulta de bucket.
- **XCV Amplitud inflación** (`breadth_summary.json`): FRED
  CPIAUCSL/CPILFESL y 8 componentes CPIFABSL/CPIENGSL/CPIHOSSL/
  CPIMEDSL/CPITRNSL/CPIAPPSL/CPIRECSL/CPIEDUSL (recreación y
  educación desde 1993; CPICOMSL no existe en FRED, verificado),
  PCETRIM12M159SFRBDAL/MEDCPIM158SFRBCLE/CORESTICKM159SFRBATL/
  PCEPILFE; amplitud = cuota sin ponderar de componentes
  solapados con i.a. >3% (proxy declarado, no partición);
  `buckets` amplitud rezagada 1 mes -> IPC +12m y su cambio,
  solapado.
- **XCVI Infraestructura** (`infra_summary.json`): yfinance
  PAVE/IGF/SPY/TLT ajustado bloque común desde 2017-03-08 mensual
  sin mes parcial (116 meses, caché `data/cache_wave22.csv`) +
  distribuciones (`common/dist_wave22.py`, cachés
  `data/cache_wave22_dist*.csv`); FRED DGS10 diario promediado al
  mes, beta = cov(retorno mensual %, Δ pp)/var(Δ) en %/pp,
  rodante 36m; IGF largo desde 2007-12 aparte; `scenario_grid`
  beta × cambio supuesto sin alfa.
- **XCVII Momentum/calidad** (`momqual_summary.json`): yfinance
  MTUM/QUAL/SPY/USMV/VLUE ajustado bloque común desde 2013-07-18
  mensual (160 meses) + distribuciones (`common/dist_wave22.py`);
  captura = media del activo / media de SPY en meses SPY >0 y
  <0; exceso relativo 36m; `scenario_grid` mezcla MTUM/QUAL
  rebalanceada mensual sin costes ni impuestos.

## Por análisis (ola 23)

- **XCIX Pedidos core de capex** (`capex_summary.json`): FRED
  NEWORDER/ANDEVS/DGORDER (millones USD SA desde 1992-02),
  INDPRO/USREC mensual serie a serie, caché
  `data/cache_fred_wave23.csv`, + SPY yfinance mensual sin mes
  parcial (caché `data/cache_wave23.csv`); interanual de la
  media de 3 meses nominal sin deflactar; `buckets` pedidos
  rezagados 1 mes (publicación) -> SPY +12m, INDPRO +6m
  anualizado y recesión en 12m, solapado; lead-lag =
  corr(pedidos hoy, SPY i.a. en t+rezago), positivo = pedidos
  adelantan; DGORDER ya fue proxy manufacturero en la LV.
- **C Pipeline PPI** (`ppi_summary.json`): FRED PPIACO (desde
  1913), PPIFIS (demanda final desde 2009-11), PPIFES (sin
  alimentos ni energía desde 2010-04), CPIAUCSL/CPILFESL;
  WPUFD49104/WPUFD4 devuelven HTML de error y PPIFGS termina
  en 2015-12 (verificado, no usados); alquiler/OER ya en la
  LXVI; `buckets` PPIACO i.a. rezagado 1 mes -> IPC/subya-
  cente +12m y cambio IPC, solapado (826 meses con subyacente);
  lead-lag = corr(PPI hoy, IPC en t+rezago).
- **CI Defensa ITA/XAR** (`defense_summary.json`): yfinance
  ITA/XAR/SPY/TLT ajustado bloque común desde 2011-09-29
  mensual sin mes parcial (182 meses, caché
  `data/cache_wave23.csv`) + distribuciones
  (`common/dist_wave23.py`, cachés `data/cache_wave23_dist*.csv`);
  FRED DGS10 diario promediado al mes, beta = cov(retorno
  mensual %, Δ pp)/var(Δ) en %/pp, rodante 36m; captura =
  media del activo / media de SPY en meses SPY >0 y <0; ITA
  largo desde 2006-05 en Yahoo aparte; `scenario_grid` beta ×
  cambio supuesto sin alfa.
- **CII Baja volatilidad** (`lowvol_summary.json`): yfinance
  USMV/SPLV/SPY ajustado bloque común desde 2011-10-20 mensual
  (181 meses) + distribuciones (`common/dist_wave23.py`);
  captura como en CI, peor decil de meses de SPY, exceso
  relativo USMV/SPY 36m, beta y ratio de vol rodantes 36m;
  `scenario_grid` mezcla USMV/SPLV rebalanceada mensual sin
  costes ni impuestos; USMV solo fue contraste en la XCVII.

## Por análisis (ola 24)

- **CIV Términos de intercambio** (`termstrade_summary.json`):
  FRED IQ (precios de exportación desde 1983-09) e IR
  (importación desde 1982-09; IR ya fue pass-through en la LX),
  BOPGSTB/DTWEXBGS (dólar amplio diario, media mensual, hasta
  2026-12-04)/CPIAUCSL/USREC serie a serie, caché
  `data/cache_fred_wave24.csv`; términos = IQ/IR×100, interanual
  en calendario mensual (oct-2025 sin dato en IQ/IR: interanual
  válido a 2026-09, nivel a 2026-10); EIUIQ/IRFUEL devuelven
  HTML de error en FRED (verificado, no usados); `buckets`
  cambio interanual rezagado 1 mes -> IPC +12m y su cambio,
  dólar +12m y recesión en 12m, solapado; `scenario_grid`
  consulta de bucket.
- **CV Ventas de autos** (`autosales_summary.json`): FRED
  TOTALSA/ALTSALES (millones SAAR desde 1976), IPG3361T3S
  (producción vehículos y partes), UMCSENT (hasta 2026-10),
  MRTSSM441USS (concesionarios nominal, hasta 2026-09),
  CUSR0000SETA01/02 (IPC nuevos/usados), USREC + SPY yfinance
  mensual sin mes parcial (caché `data/cache_wave24.csv`);
  MVPT devuelve HTML de error (verificado, no usado);
  interanuales en calendario mensual completo; `buckets` nivel
  media 3m rezagado 1 mes -> producción +6m anualizada, SPY
  +12m y recesión en 12m, solapado (395 meses, era SPY);
  lead-lag = corr(ventas hoy, sentimiento en t+rezago).
- **CVI Semiconductores** (`semiconductors_summary.json`):
  yfinance SMH/SOXX/SPY ajustado bloque común desde 2001-07-13
  mensual sin mes parcial (304 meses, caché
  `data/cache_wave24.csv`) + distribuciones
  (`common/dist_wave24.py`, cachés `data/cache_wave24_dist*.csv`);
  SOXL diario desde 2010-03-11, regresión descriptiva
  SOXL ~ SOXX y SOXL ~ SMH (beta, alfa pb/día, R², residuo),
  beta rodante 252 sesiones; captura = media del activo / media
  de SPY en meses SPY >0 y <0; `scenario_grid` alfa + beta ×
  movimiento supuesto de SOXX contra 3x ingenuo; SMH ya fue
  proxy en I–V.
- **CVII DGRO vs VIG** (`dgro_summary.json`): yfinance
  DGRO/VIG/SCHD/NOBL/SPY ajustado bloque común desde 2014-06-12
  mensual (149 meses) + distribuciones (`common/dist_wave24.py`);
  yield de distribución TTM (no SEC), crecimiento de
  distribución anual por acción 2015→2025 años completos, beta
  rodante 36m y exceso relativo DGRO/VIG 36m; `scenario_grid`
  mezcla DGRO/VIG rebalanceada mensual sin costes ni impuestos;
  SCHD ya en LXXXII y NOBL en XX, aquí contraste.

## Por análisis (ola 25)

- **CIX Construcción** (`construction_summary.json`): FRED
  TTLCONS/PRRESCONS/PNRESCONS (SAAR $m nominal desde 1993),
  PRFI/GDPC1 trimestral (cuota residencial del PIB = cociente
  de series encadenadas, aproximada, no nominal), USCONS,
  MORTGAGE30US semanal (media mensual), HOUST (ya en XLII),
  INDPRO/USREC serie a serie, caché
  `data/cache_fred_wave25.csv`; SPY yfinance mensual sin mes
  parcial (caché `data/cache_wave25.csv`); interanuales media
  3m en calendario mensual completo; `buckets` interanual
  residencial rezagado 1 mes -> INDPRO +6m anualizada, SPY
  +12m y recesión en 12m, solapado (380 meses);
  `scenario_grid` consulta de bucket.
- **CX E-commerce** (`ecommerce_summary.json`): FRED
  ECOMPCTSA (cuota % trimestral SA desde 1999-10; ECOMPCT
  devuelve HTML de error, verificado, no usado), ECOMSA,
  RSAFS y MRTSSM454USS (sin tienda mensual, incluye
  catálogo/TV) y USREC serie a serie + SPY trimestral sin
  trimestre parcial; cambio de cuota en pp interanual;
  `buckets` pp rezagado 1 trimestre -> minorista total +4t,
  SPY +4t y recesión en 4t, solapado (99 trimestres);
  `scenario_grid` consulta de bucket.
- **CXI Ciberseguridad** (`cybersecurity_summary.json`):
  yfinance CIBR/HACK/IGV/QQQ/SPY ajustado bloque común desde
  2015-07-07 mensual sin mes parcial (136 meses, caché
  `data/cache_wave25.csv`) + distribuciones
  (`common/dist_wave25.py`, cachés `data/cache_wave25_dist*.csv`);
  BUG bloque propio desde 2019-11-01 sin truncar el común;
  captura = media del activo / media de SPY en meses SPY >0 y
  <0; `scenario_grid` mezcla CIBR/HACK rebalanceada mensual
  sin costes ni impuestos.
- **CXII Calidad/dividendo intl** (`intlquality_summary.json`):
  yfinance IQLT/VIGI/VEA/VXUS/SPY ajustado bloque común desde
  2016-03-02 mensual (128 meses) + distribuciones
  (`common/dist_wave25.py`); distinto del VYMI de la XCII
  (alto dividendo); beta/captura contra VEA, yield de
  distribución TTM (no SEC), crecimiento de distribución
  anual por acción 2017→2025 años completos; `scenario_grid`
  mezcla IQLT/VIGI sin costes, impuestos ni retenciones.

## Por análisis (ola 26)

- **CXIV Inventarios/PIB** (`inventorygdp_summary.json`): FRED
  CBI/CBIC1/A014RE1Q156NBEA/GDPC1 trimestral desde 1947,
  INDPRO/USREC e ISRATIO/BUSINV contraste (ratio ya en LXXV),
  serie a serie, caché `data/cache_fred_wave26.csv`; SPY
  yfinance trimestral sin trimestre parcial (caché
  `data/cache_wave26.csv`); `buckets` contribución pp rezagada
  1 trimestre -> PIB real +4t, SPY +4t (submuestra desde 1993,
  `spy_quarters`) y recesión en 4t, solapado, historia completa
  (314 trimestres); cuota CBIC1/GDPC1 encadenada, aproximada;
  `scenario_grid` consulta de bucket.
- **CXV Duraderos PCE** (`durables_summary.json`): FRED
  PCEDG/PCE/PCEND/PCES/PCEPI/DGDSRA3M086SBEA mensual desde 1959,
  PCEC96/PCEDGC96 real encadenado desde 2007 y USREC serie a
  serie (DPCERO3M086SBEA devuelve HTML de error, verificado, no
  usado) + SPY mensual sin mes parcial; cuota nominal
  duraderos/PCE; real largo aproximado deflactando por el
  índice de precios propio; `buckets` interanual real (media
  3m) rezagado 1 mes -> PCE real aprox. +12m, SPY +12m
  (submuestra desde 1993, `spy_months`) y recesión en 12m,
  solapado (787 meses); `scenario_grid` consulta de bucket.
- **CXVI Nube** (`cloud_summary.json`): yfinance
  SKYY/WCLD/IGV/QQQ/CIBR/SPY ajustado bloque común desde
  2019-09-06 mensual sin mes parcial (86 meses, caché
  `data/cache_wave26.csv`) + distribuciones
  (`common/dist_wave26.py`, cachés `data/cache_wave26_dist*.csv`;
  WCLD sin distribuciones en Yahoo, yield 0 declarado);
  SKYY propio desde 2011-07-06 y CLOU desde 2019-04-16 sin
  truncar el común; ciberseguridad ya en CXI, CIBR contraste;
  captura = media del activo / media de SPY en meses SPY >0 y
  <0; `scenario_grid` mezcla SKYY/WCLD rebalanceada mensual sin
  costes ni impuestos.
- **CXVII Calidad/dividendo emergente** (`emquality_summary.json`):
  yfinance QEMM/DGRE/EEM/VWO/SPY ajustado bloque común desde
  2014-06-05 mensual (149 meses) + distribuciones
  (`common/dist_wave26.py`); distinto del EMLC de la LXXI y del
  VYMI de la XCII; beta/captura contra EEM, yield de
  distribución TTM (no SEC), crecimiento de distribución anual
  por acción 2016→2025 años completos; `scenario_grid` mezcla
  QEMM/DGRE sin costes, impuestos ni retenciones.

## Por análisis (ola 27)

- **CXIX Ingreso personal** (`personalincome_summary.json`): FRED
  PI/DSPI/DSPIC96/W209RC1/A576RC1/PCTR/W055RC1/PCEPI/POPTHM/USREC
  mensual desde 1959, serie a serie, caché
  `data/cache_fred_wave27.csv`; SPY yfinance mensual sin mes
  parcial (caché `data/cache_wave27.csv`); cuotas sobre PI,
  residuo = 100 − compensación − transferencias (etiquetado, no
  serie), real per cápita derivado DSPIC96/POPTHM
  (A067RP1M027SBEA devuelve HTML de error, verificado, no
  usado; ahorro ya en LXXIV); `buckets` cuota de
  transferencias rezagada 1 mes -> ingreso real +12m, SPY +12m
  (submuestra desde 1993, `spy_months`; bucket <10% sin SPY,
  `null`) y recesión en 12m, solapado (801 meses);
  `scenario_grid` consulta de bucket.
- **CXX Patrimonio neto Z.1** (`networth_summary.json`): FRED
  TNWBSHNO/TFAABSHNO/TABSHNO/OEHRENWBSHNO/HOEREPHRE trimestral
  NSA millones USD desde 1945 + DSPI (media trimestral)/GDP/
  PCEC96 (desde 2007)/USREC serie a serie (BOGZ1FL154090005 y
  afines con sufijo Q devuelven HTML de error, verificado; se
  usan los id vigentes) + SPY trimestral sin trimestre parcial;
  stock sobre flujos SAAR, pasivos derivados activos −
  patrimonio (deuda/morosidad ya en LIV); `buckets` cambio
  interanual del patrimonio rezagado 1 trimestre -> PCE real
  +4t (submuestra desde 2007, `pce_quarters`), SPY +4t
  (submuestra desde 1993) y recesión en 4t, solapado (298
  trimestres); `scenario_grid` consulta de bucket.
- **CXXI Robótica** (`robotics_summary.json`): yfinance
  ROBO/BOTZ/IGV/QQQ/SPY ajustado bloque común desde 2016-09-13
  mensual sin mes parcial (122 meses, caché
  `data/cache_wave27.csv`) + distribuciones
  (`common/dist_wave27.py`, cachés `data/cache_wave27_dist*.csv`);
  ROBO propio desde 2013-10-22 y ROBT desde 2018-03-05 sin
  truncar el común; IRBO no existe en Yahoo (404 verificado);
  nube ya en CXVI, IGV/QQQ contraste; captura = media del
  activo / media de SPY en meses SPY >0 y <0; `scenario_grid`
  mezcla ROBO/BOTZ rebalanceada mensual sin costes ni impuestos.
- **CXXII Small cap calidad/dividendo**
  (`smallquality_summary.json`): yfinance DGRS/XSHD/IWM/SPY
  ajustado bloque común desde 2016-12-08 mensual (119 meses) +
  distribuciones (`common/dist_wave27.py`); distinto del
  small/value de la XLVII y del SCHD large de la LXXXII;
  beta/captura contra IWM, yield de distribución TTM (no SEC),
  crecimiento de distribución anual por acción 2018→2025 años
  completos; `scenario_grid` mezcla DGRS/XSHD sin costes ni
  impuestos.

## Por análisis (ola 28)

- **CXXIV Margen corporativo** (`corpmargin_summary.json`): FRED
  A455RC1Q027SBEA/A463RC1Q027SBEA/W328RC1Q027SBEA/
  A460RC1Q027SBEA/B465RC1Q027SBEA/B467RC1Q027SBEA/
  A466RD3Q052SBEA/A454RC1Q027SBEA/CPATAX/GDI/GDPC1/USREC
  trimestral SAAR desde 1947, serie a serie, caché
  `data/cache_fred_wave28.csv`; SPY yfinance trimestral sin
  trimestre parcial (caché `data/cache_wave28.csv`); margen =
  beneficio no financiero / valor añadido bruto no financiero
  (distinto de la cuota CPATAX/GDI de la LXX, ola 17, y del
  margen sobre ventas); `buckets` margen tras impuestos
  rezagado 1 trimestre -> PIB real +4t, SPY +4t (submuestra
  desde 1993, `spy_quarters`) y recesión en 4t, solapado (314
  trimestres); `scenario_grid` consulta de bucket.
- **CXXV Inversión empresarial** (`bizinvest_summary.json`):
  FRED PNFI/Y033RC1Q027SBEA/B009RC1Q027SBEA/Y001RC1Q027SBEA/
  Y033RE1Q156NBEA/Y033RX1Q020SBEA/GDP/GDPC1/USREC trimestral
  desde 1947 (equipo real desde 2007), serie a serie + SPY
  trimestral; cuotas sobre PIB nominal, equipo+estructuras+IP
  = PNFI (pedidos core ya en XCIX; Y032RC1Q027SBEA devuelve
  HTML de error y PNFIC96 está discontinuada en 2017,
  verificados, no usados); `buckets` cuota de equipo rezagada
  1 trimestre -> PIB real +4t, SPY +4t (submuestra desde 1993)
  y recesión en 4t, solapado (314 trimestres);
  `scenario_grid` consulta de bucket.
- **CXXVI Genómica** (`genomics_summary.json`): yfinance
  ARKG/IDNA/XBI/IBB/QQQ/SPY ajustado bloque común desde
  2019-06-14 mensual sin mes parcial (89 meses, caché
  `data/cache_wave28.csv`) + distribuciones
  (`common/dist_wave28.py`, cachés `data/cache_wave28_dist*.csv`;
  ARKG sin distribuciones desde 2022, crecimiento 2020→2025
  −100% declarado); ARKG propio desde 2014-10-31 sin truncar
  el común; sin sección previa de biotech, XBI/IBB contraste;
  captura = media del activo / media de XBI en meses XBI >0 y
  <0; `scenario_grid` mezcla ARKG/IDNA rebalanceada mensual
  sin costes ni impuestos.
- **CXXVII Mid cap calidad/dividendo**
  (`midcapquality_summary.json`): yfinance XMHQ/DON/IJH/SPY
  ajustado bloque común desde 2006-12-01 mensual (239 meses,
  con GFC) + distribuciones (`common/dist_wave28.py`);
  distinto del small calidad/dividendo CXXII y del SCHD large
  de la LXXXII; beta/captura contra IJH, yield de distribución
  TTM (no SEC), crecimiento de distribución anual por acción
  2010→2025 años completos; `scenario_grid` mezcla XMHQ/DON
  sin costes ni impuestos.

## Por análisis (ola 29)

- **CXXIX Ingresos/gasto público** (`govflows_summary.json`):
  FRED FGRECPT/FGEXPND/W006RC1Q027SBEA/W023RC1Q027SBEA/
  SLEXPND/GCE/FGCE/SLCE/FYFRGDA188S/FYONGDA188S/GDP/GDPC1/
  USREC trimestral SAAR desde 1947, serie a serie, caché
  `data/cache_fred_wave29.csv`; SPY yfinance trimestral sin
  trimestre parcial (caché `data/cache_wave29.csv`); flujos
  corrientes NIPA como cuota del PIB (distinto de
  deuda/déficit de la LIX, ola 15; suma federal+estatal/
  local bruta, duplica grants-in-aid, no consolidada;
  SLRECPT y otros id devuelven HTML de error, verificados,
  no usados); `buckets` gasto federal rezagado 1 trimestre
  -> PIB real +4t, SPY +4t (submuestra desde 1993,
  `spy_quarters`) y recesión en 4t, solapado (314
  trimestres); `scenario_grid` consulta de bucket.
- **CXXX Apertura comercial** (`tradeopenness_summary.json`):
  FRED EXPGS/IMPGS/NETEXP/A253RC1Q027SBEA/A255RC1Q027SBEA/
  EXPGSC1/IMPGSC1/GDP/GDPC1/USREC trimestral desde 1947,
  serie a serie + SPY trimestral; apertura bruta (X+M)/PIB
  y composición bienes/servicios (servicios residuo
  etiquetado total menos bienes; balanza ya en LX y
  términos en CIV); `buckets` apertura rezagada 1 trimestre
  -> PIB real +4t, SPY +4t (bucket <18% sin SPY, `null`
  declarado) y recesión en 4t, solapado (314 trimestres);
  `scenario_grid` consulta de bucket.
- **CXXXI Espacio** (`space_summary.json`): yfinance
  UFO/ARKX/ROKT/QQQ/SPY ajustado bloque común desde
  2021-03-30 mensual sin mes parcial (68 meses, caché
  `data/cache_wave29.csv`) + distribuciones
  (`common/dist_wave29.py`, cachés
  `data/cache_wave29_dist*.csv`; ARKX sin distribuciones,
  crecimiento `null` declarado); UFO propio desde
  2019-04-11 sin truncar el común; sin sección previa de
  espacio (defensa CI), ROKT contraste; captura = media del
  activo / media de ROKT en meses ROKT >0 y <0;
  `scenario_grid` mezcla UFO/ARKX rebalanceada mensual sin
  costes ni impuestos.
- **CXXXII Calidad large** (`largecapquality_summary.json`):
  yfinance QUAL/SPHQ/MTUM/SPY/QQQ ajustado bloque común
  desde 2013-07-18 mensual (160 meses) + distribuciones
  (`common/dist_wave29.py`); MTUM solo contraste (MTUM vs
  QUAL ya en XCVII), distinto de small CXXII, mid CXXVII y
  SCHD LXXXII; SPHQ propio desde 2005-12-06 con GFC y JQUA
  propio desde 2017-11-09 sin truncar el común; beta/
  captura contra SPY, yield de distribución TTM (no SEC),
  crecimiento de distribución anual por acción 2016→2025
  años completos; `scenario_grid` mezcla QUAL/SPHQ sin
  costes ni impuestos.

## Por análisis (ola 30)

- **CXXXIV Impuestos estatales/locales**
  (`statelocaltax_summary.json`): FRED W070RC1Q027SBEA/
  W071RC1Q027SBEA/W072RC1Q027SBEA/B248RC1Q027SBEA/
  B249RC1Q027SBEA/W023RC1Q027SBEA/SLEXPND/GDP/GDPC1/USREC
  trimestral SAAR desde 1947 (ventas/propiedad desde 1958),
  serie a serie, caché `data/cache_fred_wave30.csv`; SPY
  yfinance trimestral sin trimestre parcial (caché
  `data/cache_wave30.csv`); composición fiscal estatal/local
  (flujos de gobierno ya en CXXIX; corporativo y otros de
  producción residuos etiquetados, B250RC1Q027SBEA HTML de
  error verificado, no usado); `buckets` impuestos/PIB
  rezagado 1 trimestre -> PIB real +4t, SPY +4t (submuestra
  desde 1993, `spy_quarters`; buckets <7,5% sin SPY, `null`
  declarado) y recesión en 4t, solapado (314 trimestres);
  `scenario_grid` consulta de bucket.
- **CXXXV Precios de comercio** (`tradeprices_summary.json`):
  FRED B020RG3Q086SBEA/B253RG3Q086SBEA/B646RG3Q086SBEA/
  B021RG3Q086SBEA/B255RG3Q086SBEA/B656RG3Q086SBEA/GDPC1/
  USREC trimestral índice encadenado 2017=100 desde 1947,
  serie a serie + SPY trimestral; precios BEA bienes contra
  servicios y términos por bloque (apertura ya en CXXX,
  términos BLS IQ/IR en CIV; A253RG/A255RG/D253RG/A020RG no
  existen y B647RG no es M servicios, verificados, no
  usados); `buckets` inflación M bienes rezagada 1 trimestre
  -> PIB real +4t, SPY +4t y recesión en 4t, solapado (310
  trimestres); `scenario_grid` consulta de bucket.
- **CXXXVI Cannabis** (`cannabis_summary.json`): yfinance
  MSOS/YOLO/MJ/SPY/QQQ ajustado bloque común desde 2020-09-02
  mensual sin mes parcial (74 meses, caché
  `data/cache_wave30.csv`) + distribuciones
  (`common/dist_wave30.py`, cachés `data/cache_wave30_dist*.csv`;
  MSOS 1 distribución, crecimiento `null` declarado); YOLO
  propio desde 2019-04-18 y CNBS propio desde 2019-07-23 sin
  truncar el común; sin sección previa de cannabis, MJ
  contraste; captura = media del activo / media de SPY en
  meses SPY >0 y <0; `scenario_grid` mezcla MSOS/YOLO
  rebalanceada mensual sin costes ni impuestos.
- **CXXXVII Valor large** (`valuelarge_summary.json`):
  yfinance VTV/IVE/IWD/SPY/VUG ajustado bloque común desde
  2004-01-30 mensual (274 meses, con GFC) + distribuciones
  (`common/dist_wave30.py`); IWD solo contraste (valor
  Russell ya en XXIV/XLVII), distinto de calidad CXXXII;
  IVE/IWD propios desde 2000-05-26 sin truncar el común;
  beta/captura contra SPY, yield de distribución TTM (no
  SEC), crecimiento de distribución anual por acción
  2010→2025 años completos; `scenario_grid` mezcla VTV/IVE
  sin costes ni impuestos.

## Por análisis (ola 31)

- **CXXXIX Impuestos federales**
  (`fedtax_summary.json`): FRED W006RC1Q027SBEA/
  A074RC1Q027SBEA/W007RC1Q027SBEA/B234RC1Q027SBEA/
  B235RC1Q027SBEA/B075RC1Q027SBEA/W008RC1Q027SBEA/
  W780RC1Q027SBEA/FGRECPT/GDP/GDPC1/USREC trimestral SAAR
  desde 1947 (excise/aduanas/resto del mundo desde 1959),
  serie a serie, caché `data/cache_fred_wave31.csv`; SPY
  yfinance trimestral sin trimestre parcial (caché
  `data/cache_wave31.csv`); composición fiscal federal
  (flujos de gobierno ya en CXXIX, impuestos E/L en CXXXIV;
  otros de producción residuo etiquetado, identidad
  personales+producción+corporativo+resto = total verificada;
  contribuciones a la seguridad social no son impuesto
  corriente); `buckets` impuestos/PIB rezagado 1 trimestre
  -> PIB real +4t, SPY +4t (submuestra desde 1993,
  `spy_quarters`; bucket >12,5% con solo 6 trimestres de SPY)
  y recesión en 4t, solapado (314 trimestres);
  `scenario_grid` consulta de bucket.
- **CXL Volúmenes de comercio** (`tradevolumes_summary.json`):
  FRED B020RA3Q086SBEA/B253RA3Q086SBEA/B646RA3Q086SBEA/
  B021RA3Q086SBEA/B255RA3Q086SBEA/B656RA3Q086SBEA/GDPC1/
  USREC trimestral índice de cantidad encadenado 2017=100
  desde 1947 (media 2017=100 verificada serie a serie) +
  SPY trimestral; volúmenes reales BEA bienes contra
  servicios y ratio de volumen X/M por bloque (apertura ya
  en CXXX, precios en CXXXV; índices encadenados no se suman
  entre bloques); `buckets` crecimiento M bienes rezagado
  1 trimestre -> PIB real +4t, SPY +4t y recesión en 4t,
  solapado (310 trimestres); `scenario_grid` consulta de
  bucket.
- **CXLI Apuestas** (`betting_summary.json`): yfinance
  BETZ/PEJ/XLY/SPY/QQQ ajustado bloque común desde
  2020-06-04 mensual sin mes parcial (77 meses, caché
  `data/cache_wave31.csv`) + distribuciones
  (`common/dist_wave31.py`, cachés `data/cache_wave31_dist*.csv`;
  BETZ 4 distribuciones irregulares, yield TTM no es renta
  estable); PEJ propio desde 2005-06-23 sin truncar el común;
  sin sección previa de apuestas, LCA (SPAC Landcadia que
  pasó a GNOG) y BJK devuelven vacío en Yahoo (verificado,
  no se fingen), pivote a PEJ con XLY contraste; captura =
  media del activo / media de SPY en meses SPY >0 y <0;
  `scenario_grid` mezcla BETZ/PEJ rebalanceada mensual sin
  costes ni impuestos.
- **CXLII Crecimiento large** (`growthlarge_summary.json`):
  yfinance VUG/IVW/IWF/SPY/VTV ajustado bloque común desde
  2004-01-30 mensual (274 meses, con GFC) + distribuciones
  (`common/dist_wave31.py`); IWF solo contraste (crecimiento
  Russell ya en XXIV), distinto de valor CXXXVII; IVW/IWF
  propios desde 2000-05-26 sin truncar el común; beta/
  captura contra SPY, yield de distribución TTM (no SEC),
  crecimiento de distribución anual por acción 2010→2025
  años completos; `scenario_grid` mezcla VUG/IVW sin costes
  ni impuestos.

## Por análisis (ola 32)

- **CXLIII Gasto federal por función**
  (`fedexp_summary.json`): FRED FGEXPND/FDEFX/
  W823RC1Q027SBEA/W824RC1Q027SBEA/W729RC1Q027SBEA/
  A091RC1Q027SBEA/B087RC1Q027SBEA/W014RC1Q027SBEA/GDP/
  GDPC1/USREC trimestral SAAR desde 1947, serie a serie,
  caché `data/cache_fred_wave32.csv`; SPY yfinance
  trimestral sin trimestre parcial (caché
  `data/cache_wave32.csv`); composición por función
  (flujos ya en CXXIX, impuestos en CXXXIX; defensa
  consumo+inversión porque A824RC1Q027SBEA no existe en
  FRED, salud Medicare+Medicaid con parte estatal dentro:
  proxies declarados, no suman 100); `buckets`
  intereses/gasto rezagado 1 trimestre -> PIB real +4t,
  SPY +4t (submuestra desde 1993, `spy_quarters`; bucket
  <8% con solo 4 trimestres) y recesión en 4t, solapado
  (314 trimestres); `scenario_grid` consulta de bucket.
- **CXLIV Exportaciones netas** (`netexports_summary.json`):
  FRED A019RY2Q224SBEA/A020RY2Q224SBEA/A021RY2Q224SBEA/
  A191RL1Q225SBEA/DPCERY2Q224SBEA/A006RY2Q224SBEA/
  A822RY2Q224SBEA/GDPC1/USREC trimestral pp SAAR desde
  1947, serie a serie + SPY trimestral; contribución BEA
  al crecimiento real (apertura ya en CXXX, precios en
  CXXXV, volúmenes en CXL; B253RY/B646RY/B255RY/B656RY
  bienes/servicios no existen con ese código, verificados,
  no usados, solo total); `buckets` contribución neta
  rezagada 1 trimestre -> PIB real +4t, SPY +4t y recesión
  en 4t, solapado (313 trimestres); `scenario_grid`
  consulta de bucket.
- **CXLV Esports** (`gaming_summary.json`): yfinance
  NERD/HERO/ESPO/QQQ/SPY ajustado bloque común desde
  2019-10-31 mensual sin mes parcial (85 meses, caché
  `data/cache_wave32.csv`) + distribuciones
  (`common/dist_wave32.py`, cachés `data/cache_wave32_dist*.csv`;
  NERD 7 y HERO 14 distribuciones irregulares, crecimiento
  HERO 110,21% desde base pequeña declarado); ESPO propio
  desde 2018-10-17 sin truncar el común; sin sección previa
  de esports, ESPO contraste del nicho y QQQ/SPY amplio;
  comisiones declaradas NERD/HERO 0,50% y ESPO 0,55%
  (netExpenseRatio Yahoo 2026-12-13, `fees_pct`/`fee_pct`);
  captura = media del activo / media de SPY en meses SPY
  >0 y <0; `scenario_grid` mezcla NERD/HERO rebalanceada
  mensual sin costes ni impuestos.
- **CXLVI Mercado total** (`totalmarket_summary.json`):
  yfinance VTI/ITOT/SPY/QQQ ajustado bloque común desde
  2004-01-23 mensual (274 meses, con GFC) + distribuciones
  (`common/dist_wave32.py`); distinto de piezas SPY/large,
  SPY contraste y SCHB propio desde 2009-11-03 sin truncar
  el común; comisiones declaradas VTI/ITOT 0,03%
  (netExpenseRatio Yahoo 2026-12-13); tracking error
  mensual anualizado inflado por diferencias 2012-08/09 en
  Yahoo, declarado; beta/captura contra SPY, yield de
  distribución TTM (no SEC), crecimiento de distribución
  anual por acción 2010→2025 años completos;
  `scenario_grid` mezcla VTI/ITOT sin costes ni impuestos.

## Por análisis (ola 33)

- **CXLVII Gasto estatal/local por función**
  (`stateexp_summary.json`): FRED SLEXPND/A991RC1Q027SBEA/
  B109RC1Q027SBEA/W729RC1Q027SBEA/B111RC1Q027SBEA/
  B251RC1Q027SBEA/GDP/GDPC1/USREC trimestral SAAR desde
  1947 (Medicaid desde 1966), serie a serie, caché
  `data/cache_fred_wave33.csv`; SPY yfinance trimestral sin
  trimestre parcial (caché `data/cache_wave33.csv`);
  composición por función (flujos ya en CXXIX, impuestos E/L
  en CXXXIV, federal en CXLIII; consumo NIPA sin separar
  educación, Medicaid dentro de beneficios con financiación
  federal parcial, residuo subsidios calculado 0,03%;
  B110RC1Q027SBEA no existe en FRED, verificado, no usado);
  `buckets` beneficios/gasto rezagado 1 trimestre -> PIB
  real +4t, SPY +4t (submuestra desde 1993, `spy_quarters`;
  bucket >28% con solo 9 trimestres y <20% con 6 de SPY) y
  recesión en 4t, solapado (314 trimestres); `scenario_grid`
  consulta de bucket.
- **CXLVIII Contribuciones domésticas C/I/G**
  (`domestic_summary.json`): FRED DPCERY2Q224SBEA/
  A006RY2Q224SBEA/A822RY2Q224SBEA/A019RY2Q224SBEA/
  A191RL1Q225SBEA/GDPC1/USREC trimestral pp SAAR desde 1947,
  serie a serie + SPY trimestral; contribución BEA al
  crecimiento real (netas ya en CXLIV, apertura en CXXX;
  identidad C+I+G+netas=PIB, error máximo 0,07 pp);
  `buckets` contribución doméstica rezagada 1 trimestre ->
  PIB real +4t, SPY +4t y recesión en 4t, solapado (313
  trimestres); `scenario_grid` consulta de bucket.
- **CXLIX Cuántica QTUM/QQQ** (`quantum_summary.json`):
  yfinance QTUM/QQQ/SPY/SOXX ajustado bloque común desde
  2018-09-05 mensual sin mes parcial (98 meses, sin GFC,
  caché `data/cache_wave33.csv`) + distribuciones
  (`common/dist_wave33.py`, cachés `data/cache_wave33_dist*.csv`;
  QTUM 32 distribuciones irregulares, crecimiento 24,66%
  desde base pequeña declarado); WQTM vivo desde 2025-10-09
  (0 distribuciones) en bloque corto propio sin truncar el
  común, CAGR no comparable; sin sección previa de cuántica,
  QQQ contraste tecnológico y SOXX solo contraste (CVI);
  comisiones declaradas QTUM 0,40% y WQTM 0,45%
  (netExpenseRatio Yahoo 2026-12-13, `fees_pct`/`fee_pct`);
  captura = media del activo / media de SPY en meses SPY
  >0 y <0; `scenario_grid` mezcla QTUM/QQQ rebalanceada
  mensual sin costes ni impuestos.
- **CL Mercado extendido VXF/SPTM**
  (`extendedmarket_summary.json`): yfinance VXF/SPTM/SPY/QQQ
  ajustado bloque común desde 2002-01-04 mensual (298
  meses, con GFC) + distribuciones (`common/dist_wave33.py`);
  distinto del mercado total VTI/ITOT de CXLVI, SPY contraste
  large y SPTM/VTI propios sin truncar el común; comisiones
  declaradas VXF 0,05% y SPTM 0,03% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia mensual VXF−SPTM
  anualizada (no tracking error de un mismo índice), beta/
  captura contra SPY, yield de distribución TTM (no SEC),
  crecimiento de distribución anual por acción 2010→2025
  años completos; `scenario_grid` mezcla VXF/SPTM sin costes
  ni impuestos.

## Por análisis (ola 34)

- **CLI Composición del PCE** (`pcecomp_summary.json`): FRED
  PCE/PCEDG/PCEND/PCES/USREC mensual SAAR nominal desde 1959,
  serie a serie, caché `data/cache_fred_wave34.csv`; SPY
  yfinance mensual sin mes parcial (caché
  `data/cache_wave34.csv`); cuotas nominales duraderos/no
  duraderos/servicios (precio incluido, no volumen; duraderos
  ya en CXV, ventas/control en LXXXIX; identidad error máximo
  0,032%); `buckets` cuota de servicios rezagada 1 mes ->
  SPY +12m (submuestra desde 1993, `spy_months`; bucket <60%
  sin SPY) y recesión en 12m, solapado (802 meses);
  `scenario_grid` consulta de bucket.
- **CLII Inventarios contra inversión fija**
  (`invfixed_summary.json`): FRED A007/A008/A009/A011/A014/
  A015/A006/A191RY2Q224SBEA/GDPC1/USREC trimestral pp SAAR
  desde 1947, serie a serie + SPY trimestral; detalle dentro
  de I (inventarios/PIB ya en CXIV, C/I/G en CXLVIII;
  identidades fija+inventarios=I y no residencial+
  residencial=fija, error máximo 0,01 pp; equipo+IP residuo
  calculado porque A010RY2Q224SBEA muere en 2013-01 y
  A012/A013RY2Q224SBEA no existen en FRED, verificados
  2026-12-13, no usados); `buckets` contribución de
  inventarios rezagada 1 trimestre -> PIB real +4t, SPY +4t
  y recesión en 4t, solapado (313 trimestres);
  `scenario_grid` consulta de bucket.
- **CLIII Blockchain BLOK/BKCH** (`blockchain_summary.json`):
  yfinance BLOK/BKCH/QQQ/SPY ajustado bloque común desde
  2021-07-14 mensual sin mes parcial (64 meses, sin GFC,
  caché `data/cache_wave34.csv`) + distribuciones
  (`common/dist_wave34.py`, cachés `data/cache_wave34_dist*.csv`;
  BLOK 8 distribuciones irregulares, crecimiento no
  calculable declarado); BLOK propio desde 2018-01-25 y BITQ
  vivo desde 2021-05-12 (3 distribuciones) en bloques propios
  sin truncar el común; bitcoin ya en LXXII, QQQ contraste;
  comisiones declaradas BLOK 0,70% y BKCH 0,50%
  (netExpenseRatio Yahoo 2026-12-13, `fees_pct`/`fee_pct`);
  captura = media del activo / media de SPY en meses SPY
  >0 y <0; `scenario_grid` mezcla BLOK/BKCH rebalanceada
  mensual sin costes ni impuestos.
- **CLIV Small cap IJR/VB** (`smallcap_summary.json`):
  yfinance IJR/VB/SPY/IWM ajustado bloque común desde
  2004-01-30 mensual (274 meses, con GFC) + distribuciones
  (`common/dist_wave34.py`); small/value ya en XLVII, SPY
  contraste large e IJR/IWM propios sin truncar el común;
  comisiones declaradas IJR 0,06% y VB 0,03%
  (netExpenseRatio Yahoo 2026-12-13); volatilidad de la
  diferencia mensual IJR−VB anualizada (no tracking error de
  un mismo índice), beta/captura contra SPY, yield de
  distribución TTM (no SEC), crecimiento de distribución
  anual por acción 2010→2025 años completos;
  `scenario_grid` mezcla IJR/VB sin costes ni impuestos.

## Por análisis (ola 35)

- **CLV Detalle de servicios PCE** (`pceserv_summary.json`):
  FRED DHLCRC1Q027SBEA/DHUTRC1Q027SBEA/DIFSRC1Q027SBEA
  trimestral SAAR nominal desde 1959, serie a serie, caché
  `data/cache_fred_wave35.csv`; denominadores PCE/PCES
  mensuales promediados al trimestre (declarado); SPY
  yfinance trimestral sin trimestre parcial (caché
  `data/cache_wave35.csv`); cuotas nominales salud/vivienda/
  finanzas del PCE y de servicios (precio incluido;
  composición ya en CLI; códigos mensuales
  DHLCRC1M027SBEA/DHUTRC1M027SBEA y vivienda sola
  DHSGRC1Q027SBEA no existen en FRED, verificados
  2026-12-13, no usados; resto de servicios residuo
  calculado); `buckets` cuota salud+vivienda rezagada 1
  trimestre -> SPY +4t (submuestra desde 1993,
  `spy_quarters`; buckets <30% sin SPY) y recesión en 4t,
  solapado (267 trimestres); `scenario_grid` consulta.
- **CLVI Residencial contra no residencial**
  (`residnonres_summary.json`): FRED PRFI/PNFI/GDP/GDPC1/
  USREC trimestral SAAR nominal desde 1947, serie a serie
  + SPY trimestral; cuotas nominales del PIB y residencial
  sobre la fija (fija = residencial + no residencial,
  identidad declarada; PNFI/PIB ya en CXXV, PRFI en CIX;
  A011RC1Q027SBEA/A007RC1Q027SBEA no existen en FRED,
  verificados 2026-12-13, no usados); `buckets` cuota
  residencial rezagada 1 trimestre -> PIB real +4t, SPY
  +4t y recesión en 4t, solapado (315 trimestres);
  `scenario_grid` consulta de bucket.
- **CLVII Fintech FINX/IPAY** (`fintech_summary.json`):
  yfinance FINX/IPAY/SPY/XLF ajustado bloque común desde
  2016-09-13 mensual sin mes parcial (122 meses, sin GFC,
  caché `data/cache_wave35.csv`) + distribuciones
  (`common/dist_wave35.py`, cachés `data/cache_wave35_dist*.csv`;
  FINX 11 distribuciones, IPAY 10, irregulares; crecimiento
  FINX 48,71% desde base mínima e IPAY no calculable
  declarado); IPAY propio desde 2015-07-16 y XLF propio
  desde 1998-12-22 sin truncar el común; blockchain ya en
  CLIII, XLF contraste tradicional; comisiones declaradas
  FINX 0,68% e IPAY 0,75% (netExpenseRatio Yahoo
  2026-12-13, `fees_pct`/`fee_pct`); captura = media del
  activo / media de SPY en meses SPY >0 y <0;
  `scenario_grid` mezcla FINX/IPAY rebalanceada mensual
  sin costes ni impuestos.
- **CLVIII Mid cap IJH/VO** (`midcap_summary.json`):
  yfinance IJH/VO/SPY/MDY ajustado bloque común desde
  2004-01-30 mensual (274 meses, con GFC) + distribuciones
  (`common/dist_wave35.py`); IJH solo contraste en CXXVII
  y VO nuevo (duplicado comprobado), SPY contraste large e
  IJH/MDY propios sin truncar el común; comisiones
  declaradas IJH 0,05% y VO 0,03% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia mensual IJH−VO
  anualizada (no tracking error de un mismo índice),
  beta/captura contra SPY, yield de distribución TTM (no
  SEC), crecimiento de distribución anual por acción
  2010→2025 años completos; `scenario_grid` mezcla IJH/VO
  sin costes ni impuestos.

## Por análisis (ola 36)

- **CLIX Detalle de bienes PCE** (`pcegoods_summary.json`):
  FRED DMOTRC1Q027SBEA/DFXARC1Q027SBEA trimestral SAAR
  nominal desde 1947, serie a serie, caché
  `data/cache_fred_wave36.csv`; denominadores PCE/PCEDG/
  PCEND mensuales promediados al trimestre (declarado,
  desde 1959); SPY yfinance trimestral sin trimestre
  parcial (caché `data/cache_wave36.csv`); cuotas
  nominales vehículos/alimentos del PCE, de bienes, de
  duraderos y de no duraderos (precio incluido;
  composición ya en CLI, servicios en CLV; mensual de
  vehículos DMOTRC1M027SBEA devuelve 404 en FRED y el de
  alimentos DFXARC1M027SBEA vive pero no se usa, ambos
  trimestrales por comparabilidad, verificados
  2026-12-13; resto de bienes residuo calculado);
  `buckets` cuota vehículos rezagada 1 trimestre -> SPY
  +4t (submuestra desde 1993, `spy_quarters`; bucket <3%
  con 1 trimestre) y recesión en 4t, solapado (267
  trimestres); `scenario_grid` consulta.
- **CLX Equipo contra IP** (`equipip_summary.json`):
  FRED Y033RC1Q027SBEA/Y001RC1Q027SBEA/B009RC1Q027SBEA/
  PNFI/GDP/GDPC1/USREC trimestral SAAR nominal desde
  1947, serie a serie + SPY trimestral; composición
  interna nominal de PNFI y de equipo+IP, ratio IP/equipo
  y cruce histórico (cuotas del PIB ya en CXXV, aquí solo
  contexto `equip_gdp_pct`/`ip_gdp_pct`); `buckets` cuota
  IP en equipo+IP rezagada 1 trimestre -> PIB real +4t,
  SPY +4t y recesión en 4t, solapado (315 trimestres;
  bucket <25% sin SPY); `scenario_grid` consulta.
- **CLXI Seguros KIE/IAK** (`insurance_summary.json`):
  yfinance KIE/IAK/SPY/XLF ajustado bloque común desde
  2006-05-05 mensual sin mes parcial (246 meses, con GFC,
  caché `data/cache_wave36.csv`) + distribuciones
  (`common/dist_wave36.py`, cachés
  `data/cache_wave36_dist*.csv`; KIE 84 distribuciones,
  IAK 82); KIE propio desde 2005-11-15 y XLF propio desde
  1998-12-22 sin truncar el común; duplicado comprobado:
  ninguno aparecía en el repo, fintech ya en CLVII, XLF
  contraste financiero; comisiones declaradas KIE 0,35% e
  IAK 0,37% (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); captura = media del activo /
  media de SPY en meses SPY >0 y <0; `scenario_grid`
  mezcla KIE/IAK rebalanceada mensual sin costes ni
  impuestos.
- **CLXII Large cap IVV/VOO** (`largecap_summary.json`):
  yfinance IVV/VOO/SPY ajustado bloque común desde
  2010-09-09 mensual (194 meses, sin GFC en el común) +
  distribuciones (`common/dist_wave36.py`); duplicado
  comprobado: ninguno era titular en el repo, mercado
  total ya en CXLVI, SPY contraste e IVV/SPY propios sin
  truncar el común (con GFC en el propio); comisiones
  declaradas IVV 0,03% y VOO 0,03% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia mensual
  IVV−VOO anualizada (no tracking error de un mismo
  índice, aunque aquí el índice sí es el mismo), beta/
  captura contra SPY, yield de distribución TTM (no
  SEC), crecimiento de distribución anual por acción
  2012→2025 años completos (2010 parcial de VOO
  excluido); `scenario_grid` mezcla IVV/VOO sin costes
  ni impuestos.

## Por análisis (ola 37)

- **CLXIII Recreación/transporte PCE** (`pcerec_summary.json`):
  FRED DRCARC1Q027SBEA/DTRSRC1Q027SBEA trimestral SAAR
  nominal desde 1959, serie a serie, caché
  `data/cache_fred_wave37.csv`; denominadores PCE/PCES
  mensuales promediados al trimestre (declarado); SPY
  yfinance trimestral sin trimestre parcial (caché
  `data/cache_wave37.csv`); cuotas nominales
  recreación/transporte del PCE y de servicios (precio
  incluido; salud/vivienda ya en CLV, bienes en CLIX,
  composición en CLI; resto de servicios residuo
  calculado; verificados 2026-12-13); `buckets` cuota
  recreación rezagada 1 trimestre -> SPY +4t (submuestra
  desde 1993, `spy_quarters`; bucket <3% con 1 trimestre
  SPY) y recesión en 4t, solapado (267 trimestres);
  `scenario_grid` consulta.
- **CLXIV Estructuras manufactura/comercial**
  (`manufcomm_summary.json`): FRED
  C307RC1Q027SBEA/W001RC1Q027SBEA/B009RC1Q027SBEA/PNFI/
  GDP/GDPC1/USREC trimestral SAAR nominal desde 1958
  (estructuras/PNFI desde 1947), serie a serie + SPY
  trimestral; composición interna nominal de estructuras
  y de manufactura+comercial, ratio comercial/manufactura
  (equipo/IP ya en CLX, cuotas del PIB en CXXV, aquí
  contexto `manuf_gdp_pct`/`comm_gdp_pct` y
  `manuf_pnfi_pct`/`comm_pnfi_pct`; resto = B009 −
  manufactura − comercial, residuo calculado); `buckets`
  cuota comercial en manufactura+comercial rezagada 1
  trimestre -> PIB real +4t, SPY +4t y recesión en 4t,
  solapado (271 trimestres; bucket <55% con 5
  trimestres); `scenario_grid` consulta.
- **CLXV Bancos regionales KRE/IAT**
  (`regionalbanks_summary.json`): yfinance KRE/IAT/SPY/XLF
  ajustado bloque común desde 2006-06-22 mensual sin mes
  parcial (245 meses, con GFC y 2023, caché
  `data/cache_wave37.csv`) + distribuciones
  (`common/dist_wave37.py`, cachés
  `data/cache_wave37_dist*.csv`; KRE 80 distribuciones,
  IAT 83); IAT propio desde 2006-05-05 y XLF propio desde
  1998-12-22 sin truncar el común; duplicado comprobado:
  ninguno aparecía en el repo, seguros ya en CLXI, XLF
  contraste financiero; comisiones declaradas KRE 0,35% e
  IAT 0,37% (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); captura = media del activo /
  media de SPY en meses SPY >0 y <0; `scenario_grid`
  mezcla KRE/IAT rebalanceada mensual sin costes ni
  impuestos.
- **CLXVI Aristócratas SDY/DVY**
  (`divaristocrats_summary.json`): yfinance SDY/DVY/SPY
  ajustado bloque común desde 2005-11-15 mensual (252
  meses, con GFC) + distribuciones
  (`common/dist_wave37.py`; SDY 83 distribuciones, DVY
  92); duplicado comprobado: VIG/DGRO ya en CVII y SCHD
  ya usado en el repo, pivote declarado a SDY/DVY,
  ninguno era titular antes; SPY contraste y DVY/SPY
  propios sin truncar el común (con GFC en el propio);
  comisiones declaradas SDY 0,35% y DVY 0,38%
  (netExpenseRatio Yahoo 2026-12-13); volatilidad de la
  diferencia mensual SDY−DVY anualizada, beta/captura
  contra SPY, yield de distribución TTM (no SEC),
  crecimiento de distribución anual por acción
  2010→2025 años completos; `scenario_grid` mezcla
  SDY/DVY sin costes ni impuestos.

## Por análisis (ola 38)

- **CLXVII Comida fuera/en casa PCE**
  (`pcefood_summary.json`): FRED
  DFSARC1Q027SBEA/DFXARC1Q027SBEA trimestral SAAR
  nominal desde 1959/1947, serie a serie, caché
  `data/cache_fred_wave38.csv`; servicios incluye
  alojamiento (declarado; subserie pura inexistente
  en FRED, DFSER/DFSMR/DMEAR muertos verificados
  2026-12-13); denominadores PCE/PCES/PCEND
  mensuales promediados al trimestre (declarado);
  SPY yfinance trimestral sin trimestre parcial
  (caché `data/cache_wave38.csv`); cuotas nominales
  del PCE, de servicios/no duraderos y del total
  comida (precio incluido; en casa ya en CLIX,
  recreación en CLXIII, composición en CLI);
  `buckets` cuota servicios en comida rezagada 1
  trimestre -> SPY +4t (submuestra desde 1993,
  `spy_quarters`; bucket <35% con 1 trimestre SPY,
  >55% sin trimestres y campos null) y recesión en
  4t, solapado (267 trimestres); `scenario_grid`
  consulta.
- **CLXVIII IP software/I+D** (`ipdetail_summary.json`):
  FRED B985RC1Q027SBEA/Y006RC1Q027SBEA/
  Y001RC1Q027SBEA/GDP/GDPC1/USREC trimestral SAAR
  nominal desde 1959 (I+D/IP desde 1947), serie a
  serie + SPY trimestral; composición interna
  nominal de IP y de software+I+D, ratio I+D/
  software (equipo/IP ya en CLX, cuotas del PIB en
  CXXV, aquí contexto `soft_gdp_pct`/`rd_gdp_pct`/
  `iptot_gdp_pct`; originals = Y001 − software −
  I+D, residuo calculado); `buckets` cuota I+D en
  software+I+D rezagada 1 trimestre -> PIB real
  +4t, SPY +4t y recesión en 4t, solapado (267
  trimestres; buckets <50% sin trimestres, null);
  `scenario_grid` consulta.
- **CLXIX Mercados de capitales KCE/IAI**
  (`capmarkets_summary.json`): yfinance
  KCE/IAI/SPY/XLF ajustado bloque común desde
  2006-05-05 mensual sin mes parcial (246 meses, con
  GFC, caché `data/cache_wave38.csv`) +
  distribuciones (`common/dist_wave38.py`, cachés
  `data/cache_wave38_dist*.csv`; KCE 83
  distribuciones, IAI 83); KCE propio desde
  2005-11-15 y XLF propio desde 1998-12-22 sin
  truncar el común; duplicado comprobado: ninguno
  aparecía en el repo, bancos regionales ya en
  CLXV, XLF contraste financiero; comisiones
  declaradas KCE 0,35% e IAI 0,37% (netExpenseRatio
  Yahoo 2026-12-13, `fees_pct`/`fee_pct`); captura =
  media del activo / media de SPY en meses SPY >0 y
  <0; `scenario_grid` mezcla KCE/IAI rebalanceada
  mensual sin costes ni impuestos.
- **CLXX Alto dividendo SPHD/HDV**
  (`highdiv_summary.json`): yfinance SPHD/HDV/SPY
  ajustado bloque común desde 2012-10-26 mensual
  (169 meses, sin GFC) + distribuciones
  (`common/dist_wave38.py`; SPHD 166 distribuciones,
  HDV 67); duplicado comprobado: PFF ya titular en
  ola 8 y SPLV en CII, pivote declarado a SPHD/HDV,
  ninguno era titular antes; SPY contraste y HDV/SPY
  propios sin truncar el común; comisiones
  declaradas SPHD 0,30% y HDV 0,08% (netExpenseRatio
  Yahoo 2026-12-13); volatilidad de la diferencia
  mensual SPHD−HDV anualizada, beta/captura contra
  SPY, yield de distribución TTM (no SEC),
  crecimiento de distribución anual por acción
  2013→2025 años completos; `scenario_grid` mezcla
  SPHD/HDV sin costes ni impuestos.

## Por análisis (ola 39)

- **CLXXI Salud PCE hospitales/médicos**
  (`pcehealth_summary.json`): FRED
  DHSPRC1A027NBEA/DPHYRC1A027NBEA/DHPNRC1A027NBEA/
  DDENRC1A027NBEA/DHLCRC1A027NBEA nominal ANUAL NSA
  desde 1929 hasta 2025, serie a serie, caché
  `data/cache_fred_wave39.csv`; pivote declarado: el
  detalle trimestral nominal/real/precio no existe en
  FRED (DHSP/DPHY/DHPN/DDEN con sufijos RC1Q027SBEA,
  RX1Q020SBEA, RG3Q086SBEA, RA3Q086SBEA muertos
  verificados 2026-12-13); denominadores PCE/PCES
  mensuales promediados al año (declarado, 12 meses);
  SPY yfinance anual sin año parcial (caché
  `data/cache_wave39.csv`); cuotas nominales de la
  salud y del PCE (precio incluido; total salud
  trimestral ya en CLV, composición en CLI; resto =
  salud − hospitales − médicos, residuo calculado con
  residencias/dental dentro); `buckets` cuota
  hospitalaria en hospitales+médicos rezagada 1 año
  -> SPY +1 año (submuestra desde 1993, `spy_years`;
  buckets <60% sin años SPY, >70% sin años y campos
  null) y recesión al año siguiente (96 años);
  `scenario_grid` consulta.
- **CLXXII Equipo transporte/industrial**
  (`equipdetail_summary.json`): FRED
  A681RC1Q027SBEA/A680RC1Q027SBEA/Y034RC1Q027SBEA/
  A862RC1Q027SBEA/Y033RC1Q027SBEA/GDP/GDPC1/USREC
  trimestral SAAR nominal desde 1947, serie a serie +
  SPY trimestral; composición interna nominal del
  equipo (los cuatro componentes suman Y033,
  `parts_sum_bn`; equipo/IP ya en CLX, IP por dentro
  en CLXVIII, cuotas del PIB en CXXV aquí contexto
  `*_gdp_pct`); `buckets` cuota transporte en
  transporte+industrial rezagada 1 trimestre -> PIB
  real +4t, SPY +4t y recesión en 4t, solapado (315
  trimestres); `scenario_grid` consulta.
- **CLXXIII REIT hipotecarios REM/MORT**
  (`mortreit_summary.json`): yfinance REM/MORT/SPY/VNQ
  ajustado bloque común desde 2011-08-17 mensual sin
  mes parcial (183 meses, sin GFC, caché
  `data/cache_wave39.csv`) + distribuciones
  (`common/dist_wave39.py`, cachés
  `data/cache_wave39_dist*.csv`; REM 79
  distribuciones, MORT 60); REM propio desde
  2007-05-04 con GFC y SPY propio sin truncar el
  común; duplicado comprobado: ninguno aparecía en el
  repo, KCE ya titular en CLXIX (pivote desde gestores
  de activos), VNQ contraste ya titular en XXIX;
  comisiones declaradas REM 0,48% y MORT 0,43%
  (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); captura = media del activo /
  media de SPY en meses SPY >0 y <0; `scenario_grid`
  mezcla REM/MORT rebalanceada mensual sin costes ni
  impuestos.
- **CLXXIV Cash cows COWZ/CALF**
  (`cashcows_summary.json`): yfinance COWZ/CALF/SPY/IJR
  ajustado bloque común desde 2017-06-19 mensual
  (113 meses, sin GFC) + distribuciones
  (`common/dist_wave39.py`; COWZ 39 distribuciones,
  CALF 35); duplicado comprobado: ninguno era titular
  antes, SPLV/USMV ya en CII y SPHQ en CXXXII, pivote
  declarado a cash cows; IJR contraste ya en CLIV y
  COWZ/SPY propios sin truncar el común; comisiones
  declaradas COWZ 0,49% y CALF 0,59% (netExpenseRatio
  Yahoo 2026-12-13); volatilidad de la diferencia
  mensual COWZ−CALF anualizada, beta/captura contra
  SPY, yield de distribución TTM (no SEC),
  crecimiento de distribución anual por acción
  2018→2025 años completos; `scenario_grid` mezcla
  COWZ/CALF sin costes ni impuestos.
- **CLXXV Vivienda PCE detalle**
  (`pcehousing_summary.json`): FRED
  DHSGRC1A027NBEA/DUTLRC1A027NBEA/DTENRC1A027NBEA/
  DOWNRC1A027NBEA/DELCRC1A027NBEA/DHUTRC1A027NBEA
  nominal ANUAL NSA desde 1929, serie a serie
  (trimestral DHSG/DUTL/DTEN/DOWN/DELC muerto,
  pivote anual declarado; total trimestral ya en CLV,
  composición en CLI; verificados 2026-12-13);
  denominadores PCE/PCES mensuales promediados al año
  (declarado, 12 meses); SPY yfinance anual sin año
  parcial (caché `data/cache_wave40.csv`); cuotas
  nominales de vivienda+suministros y del PCE (precio
  incluido; alquiler imputado no es caja;
  vivienda+suministros suman DHUT, `parts_sum_bn`;
  resto vivienda = vivienda − inquilino − propietario
  y resto suministros = suministros − electricidad,
  residuos calculados); `buckets` cuota propietario
  en propietario+inquilino rezagada 1 año -> SPY +1
  año (submuestra desde 1993, `spy_years`; buckets
  <70% sin años SPY y campos null) y recesión al año
  siguiente (96 años); `scenario_grid` consulta.
- **CLXXVI Estructuras energía/minería**
  (`structpower_summary.json`): FRED
  W003RC1Q027SBEA/E318RC1Q027SBEA/W004RC1Q027SBEA/
  W001RC1Q027SBEA/C307RC1Q027SBEA/B009RC1Q027SBEA/
  GDP/GDPC1/USREC trimestral SAAR nominal desde 1958,
  serie a serie + SPY trimestral; composición interna
  nominal de estructuras (los cinco componentes suman
  B009, `parts_sum_bn`; energía incluye
  comunicaciones; manufactura/comercial ya en CLXIV,
  cuotas del PIB en CXXV aquí contexto `*_gdp_pct`);
  `buckets` cuota energía en energía+minería rezagada
  1 trimestre -> PIB real +4t, SPY +4t y recesión en
  4t, solapado (271 trimestres); `scenario_grid`
  consulta.
- **CLXXVII Madera WOOD/CUT**
  (`timber_summary.json`): yfinance WOOD/CUT/SPY/XLB
  ajustado bloque común desde 2008-06-25 mensual sin
  mes parcial (221 meses, cola GFC dentro, caché
  `data/cache_wave40.csv`) + distribuciones
  (`common/dist_wave40.py`, cachés
  `data/cache_wave40_dist*.csv`; WOOD 34
  distribuciones, CUT 19); CUT propio desde
  2007-11-09 con GFC entera y SPY propio sin truncar
  el común; duplicado comprobado: ninguno aparecía en
  el repo, XLB contraste ya en XVI; comisiones
  declaradas WOOD 0,39% y CUT 0,76% (netExpenseRatio
  Yahoo 2026-12-13, `fees_pct`/`fee_pct`); captura =
  media del activo / media de SPY en meses SPY >0 y
  <0; `scenario_grid` mezcla WOOD/CUT rebalanceada
  mensual sin costes ni impuestos.
- **CLXXVIII Shareholder yield SYLD/FYLD**
  (`shareholderyield_summary.json`): yfinance
  SYLD/FYLD/SPY/EFA ajustado bloque común desde
  2013-12-03 mensual (155 meses, sin GFC) +
  distribuciones (`common/dist_wave40.py`; SYLD 32
  distribuciones, FYLD 45; SYLD sin distribuciones en
  Yahoo hasta 2018, crecimiento 2019→2025);
  duplicado/pivote declarado: PKW recompra ya titular
  en XX y TTAC muerto en Yahoo (404, sin historia,
  verificado 2026-12-13), par SYLD contra FYLD
  ninguno titular antes; EFA contraste y SYLD/SPY
  propios sin truncar el común; comisiones declaradas
  SYLD 0,59% y FYLD 0,59% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia mensual
  SYLD−FYLD anualizada, beta/captura contra SPY,
  yield de distribución TTM (no SEC), crecimiento de
  distribución anual por acción 2019→2025 años
  completos; `scenario_grid` mezcla SYLD/FYLD sin
  costes ni impuestos.

- **CLXXIX Transporte PCE detalle**
  (`pcetransport_summary.json`): FRED
  DMVSRC1A027NBEA/DVMRRC1A027NBEA/DOVSRC1A027NBEA/
  DPUBRC1A027NBEA/DAITRC1A027NBEA/DGRDRC1A027NBEA/
  DTRSRC1A027NBEA nominal ANUAL NSA desde 1929, serie
  a serie (trimestral DMVS/DVMR/DOVS/DPUB muerto,
  pivote anual declarado; total trimestral ya en
  CLXIII, composición en CLI; verificados
  2026-12-13); denominadores PCE/PCES mensuales
  promediados al año (declarado, 12 meses); SPY
  yfinance anual sin año parcial (caché
  `data/cache_wave41.csv`); cuotas nominales del
  transporte y del PCE (precio incluido;
  vehículo+público suman DTRS, `parts_sum_bn`;
  mantenimiento+otros suman vehículo,
  `vehicle_parts_sum_bn`; agua = público − aéreo −
  terrestre, residuo calculado); `buckets` cuota
  vehículo rezagada 1 año -> SPY +1 año (submuestra
  desde 1993, `spy_years`; buckets <50% sin años SPY
  y campos null; >70% un solo año) y recesión al año
  siguiente (96 años); `scenario_grid` consulta.
- **CLXXX IP originals**
  (`iporiginals_summary.json`): FRED
  Y020RC1Q027SBEA/B985RC1Q027SBEA/Y006RC1Q027SBEA/
  Y001RC1Q027SBEA/GDP/GDPC1/USREC trimestral SAAR
  nominal desde 1959 (software limita), serie a serie
  + SPY trimestral; originals directo Y020 (en
  CLXVIII era residuo calculado); composición interna
  nominal de IP (los tres componentes suman Y001,
  `parts_sum_bn`, residuo de redondeo
  `residual_bn`; software/I+D ya en CLXVIII,
  equipo/IP en CLX); `buckets` cuota originals
  rezagada 1 trimestre -> PIB real +4t, SPY +4t y
  recesión en 4t, solapado (267 trimestres; buckets
  >20% sin trimestres SPY); `scenario_grid` consulta.
- **CLXXXI Agua PHO/FIW**
  (`water_summary.json`): yfinance PHO/FIW/SPY/XLU
  ajustado bloque común desde 2007-05-11 mensual sin
  mes parcial (234 meses, GFC dentro, caché
  `data/cache_wave41.csv`) + distribuciones
  (`common/dist_wave41.py`, cachés
  `data/cache_wave41_dist*.csv`; PHO 73
  distribuciones, FIW 68); PHO propio desde
  2005-12-06 con GFC entera y SPY propio sin truncar
  el común; duplicado comprobado: ninguno aparecía en
  el repo, XLU contraste ya en XVI; comisiones
  declaradas PHO 0,59% y FIW 0,50% (netExpenseRatio
  Yahoo 2026-12-13, `fees_pct`/`fee_pct`); captura =
  media del activo / media de SPY en meses SPY >0 y
  <0; `scenario_grid` mezcla PHO/FIW rebalanceada
  mensual sin costes ni impuestos.
- **CLXXXII Momentum QMOM/SPMO**
  (`momentumq_summary.json`): yfinance
  QMOM/SPMO/SPY/MTUM ajustado bloque común desde
  2015-12-02 mensual (131 meses, sin GFC) +
  distribuciones (`common/dist_wave41.py`; QMOM 13
  distribuciones, SPMO 40; QMOM irregular, casi cero
  en 2019, crecimiento 2022→2025);
  duplicado/pivote declarado: MTUM ya titular en
  XCVII y VMOT muerto en Yahoo (404, sin historia,
  verificado 2026-12-13), par QMOM contra SPMO
  ninguno titular antes; MTUM contraste y SPMO/SPY
  propios sin truncar el común; comisiones declaradas
  QMOM 0,28% y SPMO 0,13% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia mensual
  QMOM−SPMO anualizada, beta/captura contra SPY,
  yield de distribución TTM (no SEC), crecimiento de
  distribución anual por acción 2022→2025 años
  completos; `scenario_grid` mezcla QMOM/SPMO sin
  costes ni impuestos.
- **CLXXXIII Recreación PCE bienes/servicios**
  (`pcerecgoods_summary.json`): FRED
  DREQRC1Q027SBEA/DRCARC1Q027SBEA trimestral SAAR
  nominal desde 1959, serie a serie + PCE/PCEDG/PCES
  mensuales promediados al trimestre como
  denominadores (PCED muerto en FRED, verificado
  2026-12-13: duraderos es PCEDG), GDP/GDPC1/USREC
  + SPY trimestral; total recreación = bienes+
  servicios calculado declarado (no serie FRED
  única; servicios/PCE ya en CLXIII, composición en
  CLI); `buckets` cuota bienes rezagada 1 trimestre
  -> PIB real +4t, SPY +4t y recesión en 4t,
  solapado (267 trimestres; >52% solo 4 trimestres
  SPY); `scenario_grid` consulta.
- **CLXXXIV Estructuras oficina/alojamiento**
  (`structoffice_summary.json`): FRED
  W031RC1A027NBEA/W045RC1A027NBEA/
  W001RC1A027NBEA/W004RC1A027NBEA/
  B009RC1A027NBEA nominal ANUAL NSA desde 1929,
  serie a serie + USREC + SPY anual; pivote
  declarado: detalle trimestral W031/W045
  inexistente en FRED (muerto, verificado
  2026-12-13); oficina dentro de comercial/salud y
  alojamiento dentro de otras (manufactura/
  comercial en CLXIV, energía/minería en CLXXVI);
  `buckets` cuota oficina en oficina+alojamiento
  rezagada 1 año -> SPY +1 año y recesión al año
  siguiente (96 años; >82% un solo año SPY);
  `scenario_grid` consulta.
- **CLXXXV Energía limpia PBW/QCLN**
  (`cleanpbw_summary.json`): yfinance PBW/QCLN/SPY
  ajustado bloque común desde 2007-02-14 mensual sin
  mes parcial (237 meses, GFC dentro, caché
  `data/cache_wave42.csv`) + distribuciones
  (`common/dist_wave42.py`, cachés
  `data/cache_wave42_dist*.csv`; PBW 57
  distribuciones, QCLN 51); PBW propio desde
  2005-03-03 e ICLN contraste en bloque propio
  desde 2008-06-25 sin truncar el común;
  duplicado/pivote declarado: TAN/ICLN ya titulares
  en LXI, par PBW contra QCLN ninguno titular
  antes; comisiones declaradas PBW 0,63% y QCLN
  0,59% (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); captura = media del activo
  / media de SPY en meses SPY >0 y <0;
  `scenario_grid` mezcla PBW/QCLN rebalanceada
  mensual sin costes ni impuestos.
- **CLXXXVI Multifactor GSLC/LRGF**
  (`multifactor_summary.json`): yfinance
  GSLC/LRGF/SPY/QUAL ajustado bloque común desde
  2015-09-21 mensual (134 meses, sin GFC) +
  distribuciones (`common/dist_wave42.py`; GSLC 42
  distribuciones, LRGF 47; crecimiento 2016→2025,
  2015 parcial declarado); duplicado/pivote
  declarado: QUAL calidad ya titular en XCVII y
  CXXXII, par multifactor GSLC contra LRGF ninguno
  titular antes; QUAL contraste y LRGF/SPY propios
  sin truncar el común; comisiones declaradas GSLC
  0,09% y LRGF 0,08% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia mensual
  GSLC−LRGF anualizada, beta/captura contra SPY,
  yield de distribución TTM (no SEC);
  `scenario_grid` mezcla GSLC/LRGF sin costes ni
  impuestos.
- **CLXXXVII Finanzas PCE seguros/imputados/cargos**
  (`pcefin_summary.json`): FRED
  DIFSRC1A027NBEA/DINSRC1A027NBEA/
  DIMPRC1A027NBEA/DOFIRC1A027NBEA nominal ANUAL NSA
  desde 1929, serie a serie + PCE/PCES mensuales
  promediados al año como denominadores + USREC +
  SPY anual; identidad total = seguros + imputados
  + cargos (residuo máximo 0,001 miles M); pivote
  declarado: detalle trimestral DINS/DIMP/DOFI
  inexistente en FRED (muerto, verificado
  2026-12-13), total trimestral ya en CLV; DIMP es
  imputado/depositario y otros sin pago (depósito,
  sociedades de inversión y pensiones), no depósito
  puro; `buckets` cuota seguros rezagada 1 año ->
  SPY +1 año y recesión al año siguiente (96 años;
  >55% sin años SPY); `scenario_grid` consulta.
- **CLXXXVIII Estructuras salud/educación**
  (`structhealthed_summary.json`): FRED
  W032RC1A027NBEA/W044RC1A027NBEA/
  W001RC1A027NBEA/W004RC1A027NBEA/
  B009RC1A027NBEA nominal ANUAL NSA desde 1929,
  serie a serie + USREC + SPY anual; detalle
  trimestral W032/W044 inexistente en FRED
  (muerto, verificado 2026-12-13), anual declarado;
  salud dentro de comercial/salud y educación
  dentro de otras (oficina/alojamiento en
  CLXXXIV); `buckets` cuota salud en
  salud+educación rezagada 1 año -> SPY +1 año y
  recesión al año siguiente (96 años; extremos sin
  años SPY); `scenario_grid` consulta.
- **CLXXXIX China internet KWEB/CQQQ**
  (`chinainternet_summary.json`): yfinance
  KWEB/CQQQ/SPY/FXI ajustado bloque común desde
  2013-08-01 mensual sin mes parcial (159 meses,
  sin GFC, caché `data/cache_wave43.csv`) +
  distribuciones (`common/dist_wave43.py`, cachés
  `data/cache_wave43_dist*.csv`; KWEB 14
  distribuciones, CQQQ 15); CQQQ propio desde
  2010-01-22 y FXI contraste en el común sin
  truncar; duplicado verificado: ninguno titular
  antes en el repo; comisiones declaradas KWEB
  0,69% y CQQQ 0,65% (netExpenseRatio Yahoo
  2026-12-13, `fees_pct`/`fee_pct`); captura =
  media del activo / media de SPY en meses SPY >0
  y <0; yield TTM irregular (KWEB 9,36%), no SEC;
  `scenario_grid` mezcla KWEB/CQQQ rebalanceada
  mensual sin costes ni impuestos.
- **CLXXXX Foso ancho MOAT/MOTI**
  (`widemoat_summary.json`): yfinance
  MOAT/MOTI/SPY/QUAL ajustado bloque común desde
  2015-07-14 mensual (136 meses, sin GFC) +
  distribuciones (`common/dist_wave43.py`; MOAT 14
  distribuciones, MOTI 11; crecimiento 2016→2025,
  2015 parcial declarado); duplicado verificado:
  MOAT/MOTI ninguno titular antes, alternativa
  wide-moat MOTI internacional; QUAL contraste en
  el común (ya titular en XCVII/CXXXII) y COWZ
  contraste en bloque propio desde 2016-12-22 sin
  truncar el común (ya titular en CLXXIV), MOAT
  propio desde 2012-04-25; comisiones declaradas
  MOAT 0,46% y MOTI 0,58% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia
  mensual MOAT−MOTI anualizada, beta/captura
  contra SPY, yield de distribución TTM (no SEC);
  `scenario_grid` mezcla MOAT/MOTI sin costes ni
  impuestos.

- **CLXXXXI Otros servicios PCE educación/comunicación/
  profesionales/resto** (`pceother_summary.json`): FRED
  DOTSRC1A027NBEA/DCOMRC1A027NBEA/DTEDRC1A027NBEA/
  DPRSRC1A027NBEA nominal ANUAL NSA desde 1929, serie a
  serie + PCE/PCES mensuales promediados al año como
  denominadores + USREC + SPY anual; resto residuo
  calculado total − comunicación − educación −
  profesionales, declarado, no serie FRED única; pivote
  declarado: detalle trimestral DCOM/DTED/DPRS
  inexistente en FRED (muerto, verificado 2026-12-13),
  solo el total DOTS trimestral vive; `buckets` cuota
  educación rezagada 1 año -> SPY +1 año y recesión al
  año siguiente (96 años; solo >21% con años SPY);
  `scenario_grid` consulta.
- **CLXXXXII Estructuras energía/comunicación**
  (`structpowcomm_summary.json`): FRED
  W028RC1A027NBEA/C314RC1A027NBEA/W003RC1A027NBEA/
  B009RC1A027NBEA nominal ANUAL NSA desde 1929, serie a
  serie + USREC + SPY anual; identidad energía +
  comunicación = padre W003 (residuo máximo 0,0 miles M);
  detalle trimestral W028/C314 inexistente en FRED
  (muerto, verificado 2026-12-13), anual declarado;
  padre trimestral contra minería en CLXXVI; `buckets`
  cuota energía en el par rezagada 1 año -> SPY +1 año
  y recesión al año siguiente (96 años);
  `scenario_grid` consulta.
- **CLXXXXIII China amplia FXI/MCHI**
  (`chinabroad_summary.json`): yfinance FXI/MCHI/SPY/EEM
  ajustado bloque común desde 2011-03-31 mensual sin mes
  parcial, corte 2026-12-11 (188 meses, sin GFC en el
  común, caché `data/cache_wave44.csv`) + distribuciones
  (`common/dist_wave44.py`, cachés
  `data/cache_wave44_dist*.csv`; FXI 40 distribuciones,
  MCHI 31); FXI propio desde 2004-10-08 con GFC y EEM
  contraste en el común sin truncar; duplicado
  verificado: FXI solo contraste antes en CLXXXIX, MCHI
  nuevo, EEM ya contraste en CXVII; comisiones
  declaradas FXI 0,74% y MCHI 0,59% (netExpenseRatio
  Yahoo 2026-12-13, `fees_pct`/`fee_pct`); captura =
  media del activo / media de SPY en meses SPY >0 y <0;
  yield TTM, no SEC; `scenario_grid` mezcla FXI/MCHI
  rebalanceada mensual sin costes ni impuestos.
- **CLXXXXIV Dividendo calidad DGRW/DGRO**
  (`divquality_summary.json`): yfinance
  DGRW/DGRO/SPY/VIG/SCHD ajustado bloque común desde
  2014-06-12 mensual sin mes parcial, corte 2026-12-11
  (149 meses, sin GFC) + distribuciones
  (`common/dist_wave44.py`; DGRW 162 distribuciones,
  DGRO 49; crecimiento 2016→2025); duplicado
  verificado: DGRO ya titular en CVII contra VIG con
  SCHD contraste, DGRW nuevo, SPY/VIG/SCHD contraste en
  el común declarado, DGRW propio desde 2013-05-22;
  comisiones declaradas DGRW 0,28% y DGRO 0,08%
  (netExpenseRatio Yahoo 2026-12-13); volatilidad de la
  diferencia mensual DGRW−DGRO anualizada, beta/captura
  contra SPY, yield de distribución TTM (no SEC);
  `scenario_grid` mezcla DGRW/DGRO sin costes ni
  impuestos.
- **CLXXXXV PCE sin fines de lucro (NPISH) bruta/ingresos**
  (`pcenonprofit_summary.json`): FRED
  DNPIRC1A027NBEA nominal ANUAL NSA desde 1929 y detalle
  DNPERC1A027NBEA/DNPSRC1A027NBEA desde 1959, serie a
  serie + DNPIRC1Q027SBEA trimestral de referencia +
  PCE/PCES mensuales promediados al año como
  denominadores + USREC + SPY anual; identidad bruta −
  ingresos = final (residuo máximo 0,001 miles M);
  verificado 2026-12-13: el detalle trimestral SÍ existe
  en FRED (1959→2026T3), el anual se usa por la
  identidad y la cuota larga, declarado; `buckets`
  cuota final/PCE rezagada 1 año -> SPY +1 año y
  recesión al año siguiente (66 años); `scenario_grid`
  consulta.
- **CLXXXXVI Estructuras alojamiento/salud**
  (`structlodghealth_summary.json`): FRED
  W045RC1A027NBEA/W032RC1A027NBEA/W004RC1A027NBEA/
  W001RC1A027NBEA/B009RC1A027NBEA nominal ANUAL NSA
  desde 1929, serie a serie + USREC + SPY anual;
  detalle trimestral W045/W032 inexistente en FRED
  (muerto, verificado 2026-12-13), anual declarado;
  duplicado verificado: alojamiento ya contra oficina
  en CLXXXIV y salud contra educación en CLXXXVIII, el
  par es nuevo y cruza padres distintos; `buckets`
  cuota salud en el par rezagada 1 año -> SPY +1 año y
  recesión al año siguiente (96 años);
  `scenario_grid` consulta.
- **CLXXXXVII India INDA/INDY** (`india_summary.json`):
  yfinance INDA/INDY/SPY/EEM ajustado bloque común
  desde 2012-02-03 mensual sin mes parcial, corte
  2026-12-11 (177 meses, sin GFC en el común, caché
  `data/cache_wave45.csv`) + distribuciones
  (`common/dist_wave45.py`, cachés
  `data/cache_wave45_dist*.csv`; INDA 22 distribuciones,
  INDY 30); INDY propio desde 2009-11-20 y EEM contraste
  en el común sin truncar; duplicado verificado: INDA e
  INDY nuevos en el repo, EEM ya contraste en CXVII;
  comisiones declaradas INDA 0,61% e INDY 0,65%
  (netExpenseRatio Yahoo 2026-12-13, `fees_pct`/`fee_pct`);
  distribuciones irregulares: yield TTM INDA 0,0% e
  INDY 8,54% no es yield estable ni SEC, crecimiento
  INDA nulo declarado si el año final es cero;
  `scenario_grid` mezcla INDA/INDY rebalanceada mensual
  sin costes ni impuestos.
- **CLXXXXVIII VIG/VYM** (`vigvym_summary.json`):
  yfinance VIG/VYM/SPY ajustado bloque común desde
  2006-11-16 mensual sin mes parcial, corte 2026-12-11
  (240 meses, con GFC) + SCHD contraste desde
  2011-10-20 sin truncar el común + distribuciones
  (`common/dist_wave45.py`; VIG 82 distribuciones, VYM
  80; crecimiento 2016→2025); duplicado verificado:
  VIG ya titular en CVII contra DGRO y contraste en
  CLXXXXIV, VYM nuevo, SCHD ya en LXXXII y contraste en
  CVII/CLXXXXIV declarado, VIG propio desde 2006-05-02;
  comisiones declaradas VIG 0,04% y VYM 0,04%
  (netExpenseRatio Yahoo 2026-12-13); volatilidad de la
  diferencia mensual VIG−VYM anualizada, beta/captura
  contra SPY, yield de distribución TTM (no SEC);
  `scenario_grid` mezcla VIG/VYM sin costes ni
  impuestos.
- **CLXXXXIX PCE social/religioso + detalle NPISH**
  (`pcesocrel_summary.json`): FRED DSOCRC1A027NBEA /
  DOTSRC1A027NBEA nominal ANUAL NSA desde 1929, serie a
  serie + detalle NPISH DREORC1A027NBEA/DRELRC1A027NBEA
  (religiosas) y DSSGRC1A027NBEA/DSSRRC1A027NBEA
  (servicios sociales) desde 1959, final = bruta −
  ingresos calculado + PCE/PCES mensuales promediados
  al año + USREC + SPY anual; verificado 2026-12-13:
  detalle trimestral DSOC inexistente en FRED y reparto
  religioso/bienestar no es serie PCE en FRED, pivote
  declarado (NPISH es otra clasificación, no sumable
  con DSOC); otros servicios en CLXXXXI y NPISH total
  en CLXXXXV; `buckets` cuota DSOC/otros servicios
  rezagada 1 año -> SPY +1 año y recesión al año
  siguiente (96 años); `scenario_grid` consulta.
- **CC Estructuras oficina/salud**
  (`structofficehealth_summary.json`): FRED
  W031RC1A027NBEA/W032RC1A027NBEA/W001RC1A027NBEA/
  B009RC1A027NBEA nominal ANUAL NSA desde 1929, serie a
  serie + USREC + SPY anual; detalle trimestral
  W031/W032 inexistente en FRED (verificado olas
  42/45), anual declarado; duplicado verificado:
  oficina ya contra alojamiento en CLXXXIV y salud
  contra educación en CLXXXVIII y contra alojamiento
  en CLXXXXVI, el par es nuevo y comparte padre;
  `buckets` cuota salud en el par rezagada 1 año ->
  SPY +1 año y recesión al año siguiente (96 años);
  `scenario_grid` consulta.
- **CCI Japón EWJ/DXJ** (`japan_summary.json`):
  yfinance EWJ/DXJ/SPY/EFA ajustado bloque común desde
  2006-06-16 mensual sin mes parcial, corte 2026-12-11
  (245 meses, con GFC, caché `data/cache_wave46.csv`) +
  distribuciones (`common/dist_wave46.py`, cachés
  `data/cache_wave46_dist*.csv`; EWJ 50 distribuciones,
  DXJ 53); EWJ propio desde 1996-03-18 y EFA contraste
  en el común sin truncar; duplicado verificado: EWJ y
  DXJ nuevos en el repo, EFA ya en XXXII; comisiones
  declaradas EWJ 0,49% y DXJ 0,48% (netExpenseRatio
  Yahoo 2026-12-13, `fees_pct`/`fee_pct`); yield de
  distribución TTM (no SEC), crecimiento 2016→2025;
  `scenario_grid` mezcla EWJ/DXJ rebalanceada mensual
  sin costes ni impuestos.
- **CCII HDV/VYM** (`hdvvym_summary.json`): yfinance
  HDV/VYM/SPY ajustado bloque común desde 2011-03-31
  mensual sin mes parcial, corte 2026-12-11 (188 meses,
  sin GFC) + SCHD contraste desde 2011-10-20 sin
  truncar el común + distribuciones
  (`common/dist_wave46.py`; HDV 67 distribuciones, VYM
  80; crecimiento 2016→2025); duplicado verificado:
  HDV ya titular en CLXX contra SPHD y VYM titular en
  CLXXXXVIII contra VIG, el par es nuevo, SCHD ya en
  LXXXII y contraste en CVII/CLXXXXIV/CLXXXXVIII
  declarado, VYM propio desde 2006-11-16 con GFC;
  comisiones declaradas HDV 0,08% y VYM 0,04%
  (netExpenseRatio Yahoo 2026-12-13); volatilidad de la
  diferencia mensual HDV−VYM anualizada, beta/captura
  contra SPY, yield de distribución TTM (no SEC);
  `scenario_grid` mezcla HDV/VYM sin costes ni
  impuestos.
- **CCIII PCE profesional y otros por dentro**
  (`pceprof_summary.json`): FRED DPRSRC1A027NBEA /
  DOTSRC1A027NBEA nominal ANUAL NSA desde 1929, serie a
  serie + detalle DGALRC1A027NBEA (legal) y
  DPRORC1A027NBEA (contabilidad y otros empresariales)
  desde 1959, resto = total − legal − contabilidad
  calculado + PCE/PCES mensuales promediados al año +
  USREC + SPY anual; verificado 2026-12-13: detalle
  trimestral DGAL/DPRO/DPRS inexistente en FRED (HTML
  de error), anual declarado; otros servicios en
  CLXXXXI; `buckets` cuota legal/profesional rezagada
  1 año -> SPY +1 año y recesión al año siguiente
  (66 años); `scenario_grid` consulta.
- **CCIV Estructuras comercial/otras**
  (`structcommother_summary.json`): FRED
  W001RC1A027NBEA/W004RC1A027NBEA/B009RC1A027NBEA
  nominal ANUAL NSA desde 1929, serie a serie + USREC
  + SPY anual; el par trimestral de los padres sí vive
  en FRED desde 1958 (contexto en CLXXVI), anual desde
  1929 declarado; duplicado verificado: comercial ya
  contexto en CLXIV/CLXXVI y otras padre en
  CLXXXIV/CLXXXVIII, el par directo es nuevo;
  `buckets` cuota comercial en el par rezagada 1 año
  -> SPY +1 año y recesión al año siguiente (96 años);
  `scenario_grid` consulta.
- **CCV Alemania EWG/HEZU** (`germany_summary.json`):
  yfinance EWG/HEZU/SPY/EZU ajustado bloque común
  desde 2014-09-23 mensual sin mes parcial, corte
  2026-12-11 (146 meses, sin GFC, caché
  `data/cache_wave47.csv`) + distribuciones
  (`common/dist_wave47.py`, cachés
  `data/cache_wave47_dist*.csv`; EWG 42
  distribuciones, HEZU 27); EWG propio desde
  1996-03-18 y EZU contraste en el común sin truncar;
  pivote verificado: HEWG muerto en Yahoo y liquidado
  en 2024-08 (dejó de cotizar 2024-08-12), DBGR/DXGE
  también muertos, HEZU es eurozona cubierta no solo
  Alemania, declarado; comisiones declaradas EWG
  0,49% y HEZU 0,53% (netExpenseRatio Yahoo
  2026-12-13, `fees_pct`/`fee_pct`); yield de
  distribución TTM (no SEC), crecimiento 2016→2025;
  `scenario_grid` mezcla EWG/HEZU rebalanceada mensual
  sin costes ni impuestos.
- **CCVI SPYD/VYM** (`spydvym_summary.json`): yfinance
  SPYD/VYM/SPY ajustado bloque común desde 2015-10-22
  mensual sin mes parcial, corte 2026-12-11 (133
  meses, sin GFC) + SCHD contraste desde 2011-10-20
  sin truncar el común + distribuciones
  (`common/dist_wave47.py`; SPYD 43 distribuciones,
  VYM 80; crecimiento 2016→2025); duplicado
  verificado: SPYD nuevo en el repo y VYM titular en
  CLXXXXVIII contra VIG y en CCII contra HDV, el par
  es nuevo, SCHD ya en LXXXII y contraste en
  CVII/CLXXXXIV/CLXXXXVIII/CCII declarado, VYM propio
  desde 2006-11-16 con GFC; comisiones declaradas
  SPYD 0,07% y VYM 0,04% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia mensual
  SPYD−VYM anualizada, beta/captura contra SPY, yield
  de distribución TTM (no SEC); `scenario_grid`
  mezcla SPYD/VYM sin costes ni impuestos.
- **CCVII Comunicación PCE detalle** (`pcecomm_summary.json`):
  FRED anual nominal 1929→2025, DCOM comunicación
  (319,939 miles M) dentro de DOTS otros servicios;
  DTCS telecomunicación 187,533, DPSS postal/entrega
  15,798 y DINT internet 116,608 desde 1987 (0 antes,
  declarado), identidad sin residuo verificada 2025;
  PCE/PCES mensuales promediados al año; pivote
  verificado: detalle trimestral DTCS/DPSS/DINT/DCOM
  inexistente en FRED, anual declarado; comunicación
  ya cuota en CLXXXXI; `buckets` cuota de internet
  rezagada 1 año -> SPY +1 año y recesión al año
  siguiente (96 años, régimen >35% con 1 año);
  `scenario_grid` consulta.
- **CCVIII Estructuras manufactura/comercial**
  (`structmanufcomm_summary.json`): FRED anual nominal
  1929→2025, C307 manufactura 213,786 y W001 comercial
  y salud 296,993, total B009 957,385; duplicado
  declarado: par trimestral ya en CLXIV desde 1958 y
  vivo en FRED, anual desde 1929 para vista larga;
  comercial contexto en CLXXVI/CCIV; `buckets` cuota
  comercial en el par rezagada 1 año -> SPY +1 año y
  recesión al año siguiente (96 años);
  `scenario_grid` consulta.
- **CCIX Reino Unido EWU/FLGB** (`uk_summary.json`):
  yfinance EWU/FLGB/SPY/EWUS ajustado bloque común
  desde 2017-11-06 mensual sin mes parcial, corte
  2026-12-11 (108 meses, sin GFC, caché
  `data/cache_wave48.csv`) + distribuciones
  (`common/dist_wave48.py`, cachés
  `data/cache_wave48_dist*.csv`; EWU 56
  distribuciones, FLGB 18); EWU propio desde
  1996-03-18 y EWUS contraste en el común sin truncar;
  pivote verificado: HEWU muerto en Yahoo y liquidado
  en 2023 (último día 2023-10-30), DBGB también muerto
  y liquidado en 2019, sin fondo cubierto vivo el par
  es mismo país sin cubrir MSCI contra FTSE,
  declarado; comisiones declaradas EWU 0,50% y FLGB
  0,09% (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); yield de distribución TTM
  (no SEC), crecimiento 2019→2025; `scenario_grid`
  mezcla EWU/FLGB rebalanceada mensual sin costes ni
  impuestos.
- **CCX DIV/VYM** (`divvym_summary.json`): yfinance
  DIV/VYM/SPY ajustado bloque común desde 2013-03-12
  mensual sin mes parcial, corte 2026-12-11 (164
  meses, sin GFC) + SCHD contraste desde 2011-10-20
  sin truncar el común + distribuciones
  (`common/dist_wave48.py`; DIV 163 distribuciones
  mensuales, VYM 80; crecimiento 2016→2025);
  duplicado verificado: DIV nuevo en el repo y VYM
  titular en CLXXXXVIII/CCII/CCVI, el par es nuevo,
  SCHD ya en LXXXII y contraste en
  CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI declarado, VYM
  propio desde 2006-11-16 con GFC; comisiones
  declaradas DIV 0,45% y VYM 0,04% (netExpenseRatio
  Yahoo 2026-12-13); volatilidad de la diferencia
  mensual DIV−VYM anualizada, beta/captura contra SPY,
  yield de distribución TTM (no SEC); `scenario_grid`
  mezcla DIV/VYM sin costes ni impuestos.
- **Rutas limpias (polish 45):** `docs/macro/index.html`
  y `docs/estrategias/index.html` son puertas de
  entrada estáticas que enlazan a las anclas existentes
  de `docs/index.html` (`../#seccion`); no mueven ni
  renombran ninguna sección, así que las URLs con ancla
  de siempre siguen vivas.
- **CCXI Educación PCE detalle** (`pceedu_summary.json`):
  FRED anual nominal 1929→2025, DTED educación
  (363,845 miles M) dentro de DOTS otros servicios;
  DHED superior 209,494, DNEH guardería/primaria/
  secundaria 66,455 y DVED comercial/vocacional
  87,895, identidad verificada 2025 (residuo 0,001);
  PCE/PCES mensuales promediados al año; pivote
  verificado: detalle trimestral DTED/DHED
  inexistente en FRED, anual declarado; educación
  ya cuota en CLXXXXI; `buckets` cuota superior
  rezagada 1 año -> SPY +1 año y recesión al año
  siguiente (96 años, regímenes bajos sin SPY);
  `scenario_grid` consulta.
- **CCXII Estructuras minería/manufactura**
  (`structminingmanuf_summary.json`): FRED anual
  nominal 1929→2025, E318 minería 94,774 y C307
  manufactura 213,786, total B009 957,385; duplicado
  declarado: minería contra energía trimestral en
  CLXXVI y manufactura contra comercial en
  CLXIV/CCVIII, par directo anual nuevo; `buckets`
  cuota minera en el par rezagada 1 año -> SPY +1 año
  y recesión al año siguiente (96 años);
  `scenario_grid` consulta.
- **CCXIII Australia EWA/FLAU** (`australia_summary.json`):
  yfinance EWA/FLAU/SPY ajustado bloque común desde
  2017-11-06 mensual sin mes parcial, corte
  2026-12-11 (108 meses, sin GFC, caché
  `data/cache_wave49.csv`) + FLAX contraste desde
  2018-02-08 sin truncar + distribuciones
  (`common/dist_wave49.py`, cachés
  `data/cache_wave49_dist*.csv`; EWA 57
  distribuciones, FLAU 19, FLAX 17); EWA propio desde
  1996-03-18 con GFC; pivote verificado: FLAX no es
  Australia, es Franklin FTSE Asia ex Japan (0,19%),
  el Franklin de Australia es FLAU, el par es mismo
  país sin cubrir MSCI contra FTSE con FLAX contraste
  regional, declarado; comisiones declaradas EWA
  0,50% y FLAU 0,09% (netExpenseRatio Yahoo
  2026-12-13, `fees_pct`/`fee_pct`); yield de
  distribución TTM (no SEC), crecimiento 2019→2025;
  `scenario_grid` mezcla EWA/FLAU rebalanceada
  mensual sin costes ni impuestos.
- **CCXIV PEY/VYM** (`peyvym_summary.json`): yfinance
  PEY/VYM/SPY ajustado bloque común desde 2006-11-16
  mensual sin mes parcial, corte 2026-12-11 (240
  meses, con GFC) + SCHD contraste desde 2011-10-20
  sin truncar el común + distribuciones
  (`common/dist_wave49.py`; PEY 256 distribuciones
  mensuales, VYM 80; crecimiento 2016→2025);
  duplicado verificado: PEY nuevo en el repo y VYM
  titular en CLXXXXVIII/CCII/CCVI/CCX, el par es
  nuevo, SCHD ya en LXXXII y contraste en
  CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI/CCX declarado,
  PEY propio desde 2004-12-09; comisiones declaradas
  PEY 0,68% y VYM 0,04% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia mensual
  PEY−VYM anualizada, beta/captura contra SPY, yield
  de distribución TTM (no SEC); `scenario_grid`
  mezcla PEY/VYM sin costes ni impuestos.
- **Rutas limpias (polish 46):** `docs/macro/index.html`
  y `docs/estrategias/index.html` actualizadas a la
  ola 49; siguen enlazando a las anclas existentes de
  `docs/index.html` (`../#seccion`) sin mover ni
  renombrar ninguna sección.
- **CCXV Seguro neto de salud PCE detalle**
  (`pcehins_summary.json`): FRED nominal ANUAL NSA
  serie a serie (`common/fred_wave50.py`, caché
  `data/cache_fred_wave50.csv`): DHIN total 1929→2025
  y detalle DMIN/DPWC/DIIN desde 1959, identidad
  médica+compensación+pérdida = total (residuo 0,000
  en 2025), DHLC salud PCE y PCE/PCES mensuales
  promediados al año como denominadores; pivote
  verificado: detalle trimestral DHIN inexistente en
  FRED (HTML de error), anual declarado; salud por
  dentro en CLXXI y seguros en CLXXXVII, declarado.
  Prima menos prestaciones, no gasto médico bruto.
  Buckets de cuota médica (rezago 1 año) → SPY y
  recesión al año siguiente; `scenario_grid` consulta
  de tabla, no predicción.
- **CCXVI Estructuras energía/manufactura**
  (`structpowermanuf_summary.json`): FRED trimestral
  SAAR nominal serie a serie: W003 energía y
  comunicaciones y C307 manufactura desde 1958, con
  W001/E318/W004 contexto y B009 total (los cinco
  suman el total), GDP/GDPC1/USREC y SPY trimestral
  al 2026-Q3; energía contra minería en CLXXVI,
  manufactura/comercial en CLXIV/CCVIII y minería/
  manufactura anual en CCXII: par directo energía/
  manufactura trimestral nuevo declarado. Buckets de
  cuota de energía (rezago 1 trimestre) → PIB real,
  SPY y recesión a 4 trimestres solapados.
- **CCXVII Canadá EWC/FLCA** (`canada_summary.json`):
  yfinance EWC/FLCA/SPY ajustado bloque común desde
  2017-11-06 mensual sin mes parcial, corte
  2026-12-11 (108 meses, sin GFC, caché
  `data/cache_wave50.csv`) + BBCA contraste desde
  2018-08-09 sin truncar + distribuciones
  (`common/dist_wave50.py`, cachés
  `data/cache_wave50_dist*.csv`; EWC 56
  distribuciones, FLCA 19, BBCA 33); EWC propio desde
  1996-03-18 con GFC; pivote verificado: FLCN no es
  el ETF de Canadá de Franklin (muerto en Yahoo), el
  Franklin FTSE Canada es FLCA, el par es mismo país
  sin cubrir MSCI contra FTSE con BBCA contraste,
  declarado; HEWC cubierto muerto en Yahoo;
  comisiones declaradas EWC 0,50% y FLCA 0,09%
  (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); yield de distribución TTM
  (no SEC), crecimiento 2019→2025; `scenario_grid`
  mezcla EWC/FLCA rebalanceada mensual sin costes ni
  impuestos.
- **CCXVIII FVD/VYM** (`fvdvym_summary.json`):
  yfinance FVD/VYM/SPY ajustado bloque común desde
  2006-11-16 mensual sin mes parcial, corte
  2026-12-11 (240 meses, con GFC) + SCHD contraste
  desde 2011-10-20 sin truncar el común +
  distribuciones (`common/dist_wave50.py`; FVD 97
  distribuciones, VYM 80; crecimiento 2016→2025);
  duplicado verificado: FVD nuevo en el repo y VYM
  titular en CLXXXXVIII/CCII/CCVI/CCX/CCXIV, el par
  es nuevo, SCHD ya en LXXXII y contraste en
  CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI/CCX/CCXIV
  declarado, FVD propio desde 2003-08-27; comisiones
  declaradas FVD 0,62% y VYM 0,04% (netExpenseRatio
  Yahoo 2026-12-13); volatilidad de la diferencia
  mensual FVD−VYM anualizada, beta/captura contra
  SPY, yield de distribución TTM (no SEC);
  `scenario_grid` mezcla FVD/VYM sin costes ni
  impuestos.
- **Rutas limpias (polish 47):** `docs/macro/index.html`
  y `docs/estrategias/index.html` actualizadas a la
  ola 50; siguen enlazando a las anclas existentes de
  `docs/index.html` (`../#seccion`) sin mover ni
  renombrar ninguna sección.
- **CCXIX Hospitales PCE precio/volumen**
  (`pcehospitals_summary.json`): FRED ANUAL NSA serie
  a serie (`common/fred_wave51.py`, caché
  `data/cache_fred_wave51.csv`): DHSP hospitales
  nominal, DHSPRA índice de cantidad y DHSPRG índice
  de precios (2017=100), DHPN hospitales+residencias
  con cantidad/precio, DPHY médicos con
  cantidad/precio, DHLC salud PCE y PCE mensual
  promediado al año, 1929→2025; descomposición log
  del crecimiento nominal en precio y volumen desde
  1929/1959/2000/2019 con residuo de encadenamiento,
  residencias = DHPN − DHSP (residuo nominal);
  hospitales contra médicos nominal en CLXXI y
  seguro neto en CCXV, declarado; detalle trimestral
  inexistente en FRED, anual declarado. Buckets de
  inflación hospitalaria (rezago 1 año) → SPY y
  recesión al año siguiente; `scenario_grid` consulta
  de tabla, no predicción.
- **CCXX Estructuras alojamiento/manufactura**
  (`structlodgmanuf_summary.json`): FRED nominal
  ANUAL NSA serie a serie: W045 alojamiento (dentro
  de W004 otras) y C307 manufactura desde 1929, con
  W001 comercial y salud contexto y B009 total,
  USREC y SPY anual al 2025; pivote verificado:
  comercial/manufactura ya en CLXIV (trimestral) y
  CCVIII (anual), par alojamiento/manufactura nuevo
  declarado; alojamiento en CLXXXIV/CLXXXXVI y
  manufactura en CCXII/CCXVI; detalle trimestral de
  alojamiento inexistente en FRED. Buckets de cuota
  de manufactura (rezago 1 año) → SPY y recesión.
- **CCXXI Taiwán EWT/FLTW** (`taiwan_summary.json`):
  yfinance EWT/FLTW/SPY ajustado bloque común desde
  2017-12-18 mensual sin mes parcial, corte
  2026-12-11 (107 meses, sin GFC, caché
  `data/cache_wave51.csv`) + EWJ contraste regional
  desde 1996-03-18 sin truncar (EWJ titular en CCI,
  declarado) + distribuciones
  (`common/dist_wave51.py`, cachés
  `data/cache_wave51_dist*.csv`; EWT 24
  distribuciones, FLTW 16, EWJ 50); EWT propio desde
  2000-06-23 con GFC; mismo país sin cubrir MSCI
  contra FTSE, EWT/FLTW nuevos en el repo;
  comisiones declaradas EWT 0,59% y FLTW 0,19%
  (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); yield de distribución TTM
  (no SEC), crecimiento 2019→2025; `scenario_grid`
  mezcla EWT/FLTW rebalanceada mensual sin costes ni
  impuestos.
- **CCXXII RDVY/VYM** (`rdvyvym_summary.json`):
  yfinance RDVY/VYM/SPY ajustado bloque común desde
  2014-01-07 mensual sin mes parcial, corte
  2026-12-11 (154 meses, sin GFC) + SCHD contraste
  desde 2011-10-20 sin truncar el común +
  distribuciones (`common/dist_wave51.py`; RDVY 51
  distribuciones, VYM 80; crecimiento 2016→2025);
  duplicado verificado: RDVY nuevo en el repo y VYM
  titular en CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII,
  el par es nuevo, SCHD ya en LXXXII y contraste en
  CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII
  declarado, VYM propio desde 2006-11-16 con GFC;
  comisiones declaradas RDVY 0,47% y VYM 0,04%
  (netExpenseRatio Yahoo 2026-12-13); volatilidad de
  la diferencia mensual RDVY−VYM anualizada,
  beta/captura contra SPY, yield de distribución TTM
  (no SEC); `scenario_grid` mezcla RDVY/VYM sin
  costes ni impuestos.
- **Rutas limpias (polish 48):** `docs/macro/index.html`
  y `docs/estrategias/index.html` actualizadas a la
  ola 51; siguen enlazando a las anclas existentes de
  `docs/index.html` (`../#seccion`) sin mover ni
  renombrar ninguna sección.
- **CCXXIII Médicos PCE precio/volumen**
  (`pcephysicians_summary.json`): FRED ANUAL NSA
  serie a serie (`common/fred_wave52.py`, caché
  `data/cache_fred_wave52.csv`): DPHY médicos
  nominal, DPHYRA índice de cantidad y DPHYRG índice
  de precios (2017=100), DHSP hospitales con
  cantidad/precio, DHPN hospitales+residencias con
  cantidad/precio, DHLC salud PCE y PCE mensual
  promediado al año, 1929→2025; descomposición log
  del crecimiento nominal en precio y volumen desde
  1929/1959/2000/2019 con residuo de encadenamiento,
  residencias = DHPN − DHSP (residuo nominal);
  hospitales precio/volumen en CCXIX y nominal
  hospitales/médicos en CLXXI, declarado; detalle
  trimestral inexistente en FRED, anual declarado.
  Buckets de inflación de médicos (rezago 1 año) →
  SPY y recesión al año siguiente; `scenario_grid`
  consulta de tabla, no predicción.
- **CCXXIV Estructuras salud/manufactura**
  (`structhealthmanuf_summary.json`): FRED nominal
  ANUAL NSA serie a serie: W032 salud (dentro de
  W001 comercial y salud) y C307 manufactura desde
  1929, con W004 otras contexto y B009 total, USREC
  y SPY anual al 2025; salud en CLXXXVIII/CLXXXXVI/CC
  y manufactura en CLXIV/CCVIII/CCXII/CCXVI/CCXX,
  par salud/manufactura nuevo declarado. Buckets de
  cuota de manufactura (rezago 1 año) → SPY y
  recesión.
- **CCXXV México EWW/FLMX** (`mexico_summary.json`):
  yfinance EWW/FLMX/SPY ajustado bloque común desde
  2017-11-06 mensual sin mes parcial, corte
  2026-12-11 (108 meses, sin GFC, caché
  `data/cache_wave52.csv`) + EWM contraste declarado
  desde 1996-03-18 sin truncar + distribuciones
  (`common/dist_wave52.py`, cachés
  `data/cache_wave52_dist*.csv`); pivote verificado
  2026-12-13: EWM es iShares MSCI Malaysia (Malasia),
  no México, así que el par es EWW/FLMX mismo país
  sin cubrir MSCI contra FTSE, nuevos en el repo;
  EWW propio desde 1996-03-18 con GFC; comisiones
  declaradas EWW 0,50% y FLMX 0,19%
  (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); yield de distribución TTM
  (no SEC), crecimiento 2019→2025; `scenario_grid`
  mezcla EWW/FLMX rebalanceada mensual sin costes ni
  impuestos.
- **CCXXVI REGL/VYM** (`reglvym_summary.json`):
  yfinance REGL/VYM/SPY ajustado bloque común desde
  2015-02-05 mensual sin mes parcial, corte
  2026-12-11 (141 meses, sin GFC) + SCHD contraste
  desde 2011-10-20 sin truncar el común +
  distribuciones (`common/dist_wave52.py`;
  crecimiento 2016→2025); duplicado verificado: REGL
  nuevo en el repo y VYM titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII, el
  par es nuevo, SCHD ya en LXXXII y contraste en
  CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI/CCX/CCXIV/
  CCXVIII/CCXXII declarado, VYM propio desde
  2006-11-16 con GFC; comisiones declaradas REGL
  0,40% y VYM 0,04% (netExpenseRatio Yahoo
  2026-12-13); volatilidad de la diferencia mensual
  REGL−VYM anualizada, beta/captura contra SPY,
  yield de distribución TTM (no SEC);
  `scenario_grid` mezcla REGL/VYM sin costes ni
  impuestos.
- **Rutas limpias (polish 49):** `docs/macro/index.html`
  y `docs/estrategias/index.html` actualizadas a la
  ola 52; siguen enlazando a las anclas existentes de
  `docs/index.html` (`../#seccion`) sin mover ni
  renombrar ninguna sección.
- **CCXXVII Residencias PCE precio/volumen**
  (`pcenursing_summary.json`): FRED ANUAL NSA serie a
  serie (`common/fred_wave53.py`, caché
  `data/cache_fred_wave53.csv`): DNRS residencias
  nominal, DNRSRA índice de cantidad y DNRSRG índice
  de precios (2017=100), DHSP hospitales con
  cantidad/precio, DHPN hospitales+residencias con
  cantidad/precio, DHLC salud PCE y PCE mensual
  promediado al año, 1929→2025; descomposición log
  del crecimiento nominal en precio y volumen desde
  1929/1959/2000/2019 con residuo de encadenamiento;
  hospitales precio/volumen en CCXIX y médicos en
  CCXXIII, declarado; detalle trimestral inexistente
  en FRED, anual declarado. Buckets de inflación de
  residencias (rezago 1 año) → SPY y recesión al año
  siguiente; `scenario_grid` consulta de tabla, no
  predicción.
- **CCXXVIII Estructuras educación/manufactura**
  (`structeducmanuf_summary.json`): FRED nominal
  ANUAL NSA serie a serie: W044 educativa y
  vocacional (dentro de W004 otras) y C307
  manufactura desde 1929, con W001 comercial y salud
  contexto y B009 total, USREC y SPY anual al 2025;
  educación en CLXXXVIII/CLXXXIV y manufactura en
  CLXIV/CCVIII/CCXII/CCXVI/CCXX/CCXXIV, par
  educación/manufactura nuevo declarado. Buckets de
  cuota de manufactura (rezago 1 año) → SPY y
  recesión.
- **CCXXIX Singapur EWS/ASEA**
  (`singapore_summary.json`): yfinance EWS/ASEA/SPY
  ajustado bloque común desde 2011-02-17 mensual sin
  mes parcial, corte 2026-12-11 (189 meses, sin GFC,
  caché `data/cache_wave53.csv`) + distribuciones
  (`common/dist_wave53.py`, cachés
  `data/cache_wave53_dist*.csv`); pivote verificado
  2026-12-13: FLSG no existe en Yahoo (404, sin
  historia; no hay Franklin FTSE Singapore cotizado
  en EE. UU.), así que EWS es el único ETF USA puro
  de Singapur y ASEA es contraste regional declarado
  (Singapur mayor peso, no único país), nuevos en el
  repo; EWS propio desde 1996-03-18 con GFC;
  comisiones declaradas EWS 0,50% y ASEA 0,65%
  (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); yield de distribución TTM
  (no SEC), crecimiento 2019→2025; `scenario_grid`
  mezcla EWS/ASEA rebalanceada mensual sin costes ni
  impuestos.
- **CCXXX SMDV/VYM** (`smdvvym_summary.json`):
  yfinance SMDV/VYM/SPY ajustado bloque común desde
  2015-02-05 mensual sin mes parcial, corte
  2026-12-11 (141 meses, sin GFC) + SCHD contraste
  desde 2011-10-20 sin truncar el común +
  distribuciones (`common/dist_wave53.py`;
  crecimiento 2016→2025); duplicado verificado: SMDV
  nuevo en el repo y VYM titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
  CCXXVI, el par es nuevo, SCHD ya en LXXXII y
  contraste en CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI/
  CCX/CCXIV/CCXVIII/CCXXII/CCXXVI declarado, VYM
  propio desde 2006-11-16 con GFC; comisiones
  declaradas SMDV 0,40% y VYM 0,04%
  (netExpenseRatio Yahoo 2026-12-13); volatilidad de
  la diferencia mensual SMDV−VYM anualizada,
  beta/captura contra SPY, yield de distribución TTM
  (no SEC); `scenario_grid` mezcla SMDV/VYM sin
  costes ni impuestos.
- **Rutas limpias (polish 50):** `docs/macro/index.html`
  y `docs/estrategias/index.html` actualizadas a la
  ola 53; siguen enlazando a las anclas existentes de
  `docs/index.html` (`../#seccion`) sin mover ni
  renombrar ninguna sección.

- **CCXXXI Dental PCE precio/volumen**
  (`pcedental_summary.json`): FRED nominal/índices
  ANUAL NSA serie a serie (`common/fred_wave54.py`,
  caché `data/cache_fred_wave54.csv`): DDEN dental
  nominal, DDENRA cantidad y DDENRG precios
  (2017=100) desde 1929, con DHSP hospitales, DPHY
  médicos y DHLC salud PCE de contexto, PCE/PCES
  mensuales promediados al año, USREC y SPY anual al
  2025; hospitales precio/volumen en CCXIX, médicos
  en CCXXIII y residencias en CCXXVII, declarado;
  detalle trimestral inexistente en FRED, anual
  declarado. Buckets de inflación dental (rezago 1
  año) → SPY y recesión al año siguiente;
  `scenario_grid` consulta de tabla, no predicción.
- **CCXXXII Estructuras educación/comercial**
  (`structeduccomm_summary.json`): FRED nominal
  ANUAL NSA serie a serie: W044 educativa y
  vocacional (dentro de W004 otras) y W001 comercial
  y salud desde 1929, con C307 manufactura contexto
  y B009 total, USREC y SPY anual al 2025; educación
  en CLXXXVIII/CLXXXIV/CCXXVIII y comercial en
  CLXIV/CCVIII/CCIV, par educación/comercial nuevo
  declarado; W001 incluye salud. Buckets de cuota
  comercial (rezago 1 año) → SPY y recesión.
- **CCXXXIII Tailandia THD/ASEA**
  (`thailand_summary.json`): yfinance THD/ASEA/SPY
  ajustado bloque común desde 2011-02-17 mensual sin
  mes parcial, corte 2026-12-11 (189 meses, sin GFC,
  caché `data/cache_wave54.csv`) + distribuciones
  (`common/dist_wave54.py`, cachés
  `data/cache_wave54_dist*.csv`); THD nuevo en el
  repo desde 2008-04-01 (propio con cola GFC) y ASEA
  ya titular en CCXXIX contra EWS, contraste
  regional declarado (Tailandia un país de varios,
  el par no comparte país único); comisiones
  declaradas THD 0,59% y ASEA 0,65%
  (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); yield de distribución TTM
  (no SEC), crecimiento 2019→2025; `scenario_grid`
  mezcla THD/ASEA rebalanceada mensual sin costes ni
  impuestos.
- **CCXXXIV SDOG/VYM** (`sdogvym_summary.json`):
  yfinance SDOG/VYM/SPY ajustado bloque común desde
  2012-07-16 mensual sin mes parcial, corte
  2026-12-11 (172 meses, sin GFC) + SCHD contraste
  desde 2011-10-20 sin truncar el común +
  distribuciones (`common/dist_wave54.py`;
  crecimiento 2016→2025); duplicado verificado: SDOG
  nuevo en el repo y VYM titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
  CCXXVI/CCXXX, el par es nuevo, SCHD contraste
  declarado, VYM propio desde 2006-11-16 con GFC;
  comisiones declaradas SDOG 0,36% y VYM 0,04%
  (netExpenseRatio Yahoo 2026-12-13); volatilidad de
  la diferencia mensual SDOG−VYM anualizada,
  beta/captura contra SPY, yield de distribución TTM
  (no SEC); `scenario_grid` mezcla SDOG/VYM sin
  costes ni impuestos.
- **Rutas limpias (polish 51):** `docs/macro/index.html`
  y `docs/estrategias/index.html` actualizadas a la
  ola 54; siguen enlazando a las anclas existentes de
  `docs/index.html` (`../#seccion`) sin mover ni
  renombrar ninguna sección.

- **CCXXXV Electricidad PCE precio/volumen**
  (`pceelec_summary.json`): FRED nominal/índices
  ANUAL NSA serie a serie (`common/fred_wave55.py`,
  caché `data/cache_fred_wave55.csv`): DELC
  electricidad nominal, DELCRA cantidad y DELCRG
  precios (2017=100) desde 1929, con DDEN dental,
  DPHY médicos y DUTL suministros del hogar de
  contexto, PCE/PCES mensuales promediados al año,
  USREC y SPY anual al 2025; hospitales
  precio/volumen en CCXIX, médicos en CCXXIII,
  residencias en CCXXVII y dental en CCXXXI,
  declarado; anual declarado. Buckets de inflación
  eléctrica (rezago 1 año) → SPY y recesión al año
  siguiente; `scenario_grid` consulta de tabla, no
  predicción.
- **CCXXXVI Estructuras educación/energía**
  (`structeducpower_summary.json`): FRED nominal
  ANUAL NSA serie a serie: W044 educativa y
  vocacional (dentro de W004 otras) y W028 energía
  (dentro de W003 energía y comunicación) desde
  1929, con B009 total, USREC y SPY anual al 2025;
  educación en CLXXXVIII/CLXXXIV/CCXXVIII/CCXXXII y
  energía en CLXXXXII/CLXXVI/CCXVI, par
  educación/energía nuevo declarado. Buckets de
  cuota de energía (rezago 1 año) → SPY y recesión.
- **CCXXXVII Indonesia EIDO/ASEA**
  (`indonesia_summary.json`): yfinance EIDO/ASEA/SPY
  ajustado bloque común desde 2011-02-17 mensual sin
  mes parcial, corte 2026-12-11 (189 meses, sin GFC,
  caché `data/cache_wave55.csv`) + distribuciones
  (`common/dist_wave55.py`, cachés
  `data/cache_wave55_dist*.csv`); EIDO nuevo en el
  repo desde 2010-05-07 (propio también sin GFC; EWM
  Malasia contraste en CCXXV) y ASEA ya titular en
  CCXXIX contra EWS y CCXXXIII contra THD, contraste
  regional declarado (Indonesia un país de varios,
  el par no comparte país único); comisiones
  declaradas EIDO 0,59% y ASEA 0,65%
  (netExpenseRatio Yahoo 2026-12-13,
  `fees_pct`/`fee_pct`); yield de distribución TTM
  (no SEC), crecimiento 2019→2025; `scenario_grid`
  mezcla EIDO/ASEA rebalanceada mensual sin costes
  ni impuestos.
- **CCXXXVIII DHS/VYM** (`dhsvym_summary.json`):
  yfinance DHS/VYM/SPY ajustado bloque común desde
  2006-11-16 mensual sin mes parcial, corte
  2026-12-11 (240 meses, con GFC) + SCHD contraste
  desde 2011-10-20 sin truncar el común +
  distribuciones (`common/dist_wave55.py`;
  crecimiento 2016→2025); duplicado verificado: DHS
  nuevo en el repo desde 2006-06-16 y VYM titular en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
  CCXXVI/CCXXX/CCXXXIV, el par es nuevo, SCHD
  contraste declarado, ambos propios con GFC;
  comisiones declaradas DHS 0,38% y VYM 0,04%
  (netExpenseRatio Yahoo 2026-12-13); volatilidad de
  la diferencia mensual DHS−VYM anualizada,
  beta/captura contra SPY, yield de distribución TTM
  (no SEC); `scenario_grid` mezcla DHS/VYM sin
  costes ni impuestos.
- **Rutas limpias (polish 52):** `docs/macro/index.html`
  y `docs/estrategias/index.html` actualizadas a la
  ola 55; siguen enlazando a las anclas existentes de
  `docs/index.html` (`../#seccion`) sin mover ni
  renombrar ninguna sección.
