# Borrador — Banca regional con sustos y aristócratas sin escudo (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLXV–CLXVI del sitio,
  `strategies/regional_banks_kre_iat.py`,
  `strategies/dividend_aristocrats_sdy_dvy.py`, yfinance
  ajustado. Análisis/educación, no asesoramiento.

## Texto propuesto

Bancos regionales desde 2006: KRE rindió 2,36×, CAGR
4,29% con vol 26,21% y drawdown mensual −60,3%; IAT
1,99×, 3,42%; SPY 10,94% y XLF 5,90%. Corr. KRE-IAT
0,96, betas a SPY 1,07/1,09 y comisiones 0,35%/0,37%:
beta bancaria con GFC y 2023 incluidos.

¿Y los aristócratas? Desde 2005, SDY CAGR 9,11% y DVY
8,46%, contra SPY 10,78%. Betas ~0,82, corr. 0,96 y
yield de distribución 2,39% contra 3,52%: el yield
mayor no pagó más retorno total.

Código y datos, reproducibles: [enlace al sitio, secciones CLXV–CLXVI]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra
  `outputs/regionalbanks_summary.json` y
  `outputs/divaristocrats_summary.json`.
- KRE/IAT/SDY/DVY vivos en Yahoo (2006-06/2006-05/
  2005-11/2003-11); ninguno era titular en el repo.
  VIG/DGRO ya en CVII y SCHD ya usado: pivote a SDY/DVY.
  Yield TTM, no SEC.
