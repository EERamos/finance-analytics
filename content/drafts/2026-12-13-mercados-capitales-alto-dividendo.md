# Borrador — Beta de Wall Street y yield sin escudo (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLXIX–CLXX del sitio,
  `strategies/capital_markets_kce_iai.py`,
  `strategies/high_dividend_sphd_hdv.py`, yfinance
  ajustado. Análisis/educación, no asesoramiento.

## Texto propuesto

Mercados de capitales desde 2006: IAI rindió 5,14×,
CAGR 8,31% con vol 22,53% y drawdown mensual −69,4%;
KCE 4,05×, 7,06%; SPY 10,91% y XLF 5,85%. Corr.
KCE-IAI 0,96, betas a SPY 1,31/1,23 y comisiones
0,35%/0,37%: beta de Wall Street con GFC incluida.

¿Y el alto dividendo? Desde 2012, sin GFC, HDV CAGR
10,66% y SPHD 9,62%, contra SPY 14,33%. SPHD vol
14,46% contra HDV 13,62% pese al nombre baja vol, y
yield 4,92% contra 3,46%: el yield mayor no pagó más
retorno total.

Código y datos, reproducibles: [enlace al sitio, secciones CLXIX–CLXX]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra
  `outputs/capmarkets_summary.json` y
  `outputs/highdiv_summary.json`.
- KCE/IAI/SPHD/HDV vivos en Yahoo (2005-11/2006-05/
  2012-10/2011-03); ninguno era titular en el repo.
  PFF ya en ola 8 y SPLV en CII: pivote a SPHD/HDV.
  Yield TTM, no SEC.
