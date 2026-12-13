# Borrador — Mineras de oro y SCHD vs SPY (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXXXI–LXXXII del sitio, `risk/gold_miners.py`,
  `strategies/dividend_growth.py`, yfinance al 2026-11-30 mensual.
  Análisis/educación, no asesoramiento.

## Texto propuesto

La minera amplifica el mes y decae en la década: GDX tiene beta
1,8 al oro, pero desde 2006 rindió CAGR 4,3% contra 8,3% de GLD,
con el doble de volatilidad y drawdown mensual de −78%. El ratio
GDX/GLD cayó 79% desde su pico. Apalancamiento operativo con
costes, deuda y dilución no es apalancamiento limpio.

SCHD vs SPY desde 2011: CAGR 13,4% contra 14,4%, yield de
distribución 3,1% contra 1,1% y distribución creciendo 10,6%
anual 2015–2025. Lo nuevo: su beta rodante a SPY está en 0,45,
mínimo histórico, tras ganar en 2020–2022 y quedarse atrás desde
2023. Calidad que se desacopló, no defensa garantizada.

Código y datos, reproducibles: [enlace al sitio, secciones LXXXI–LXXXII]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/goldminers_summary.json` y
  `outputs/divgrowth_summary.json`.
- GLD no es spot; beta mensual OLS; yield de distribución, no SEC;
  mezcla histórica sin costes ni impuestos.
