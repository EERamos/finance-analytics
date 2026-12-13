# Borrador — Regímenes de inflación y dólar (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XXXVI–XXXVII del sitio,
  `macro/inflation_regimes.py`, `macro/dollar_regimes.py`,
  FRED CPIAUCSL/DTWEXBGS + yfinance al 2026-11/12.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Con inflación >6% (16 meses de 2021–2023 en datos de ETF: los
setenta no están, declarado), SPY rindió −13.8% anualizado en
real, TLT −30.4% y ni TIP aguantó (−14.3%). Solo commodities
(DBC, +3.9% real) defendieron en ese episodio.

Con inflación baja (<2%) fue al revés: SPY +21.7% real
anualizado. El activo «defensivo» depende del régimen.

El dólar manda parecido: DXY en 105.51, percentil 79 desde
1971, pero el dólar amplio de la Fed en percentil 97 — no
cuentan lo mismo (el DXY es 57.6% euro).

Beta mensual frente al DXY: emergentes −1.77, desarrollados
ex-EE. UU. −1.54, oro −1.04, SPY −0.93. Un DXY +10% «cuesta»
en media unos 18 puntos a EEM. Media histórica, no promesa.

Código y datos, reproducibles: [enlace al sitio, secciones
XXXVI–XXXVII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/inflation_summary.json` y
  `outputs/dollar_summary.json`.
- Régimen clasificado con la variable rezagada un mes; medias
  mensuales anualizadas (×12), no CAGR.
