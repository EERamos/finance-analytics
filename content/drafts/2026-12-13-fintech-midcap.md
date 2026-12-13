# Borrador — Fintech es beta cara y mid cap empata consigo mismo (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLVII–CLVIII del sitio,
  `strategies/fintech_finx_ipay.py`,
  `strategies/midcap_ijh_vo.py`, yfinance ajustado.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Fintech cotizado desde 2016: FINX rindió 1,58×, CAGR 4,6%
con vol 27,1% y drawdown mensual −61,5%; IPAY 1,98×, 7,0%
con vol 23,7%; SPY 14,5% y XLF tradicional 13,3%. Corr.
FINX-IPAY 0,92, betas a SPY 1,43/1,26 y comisiones
0,68%/0,75%: beta de crecimiento en envoltorio financiero,
sin GFC en la ventana.

¿Y mid cap puro? Desde 2004, IJH (S&P MidCap) CAGR 9,8% y
VO (Morningstar) 10,1%, contra SPY 10,5%, con GFC incluida.
Corr. IJH-VO 0,98 y betas 1,10/1,09: cambiar de índice mid
no diversifica. Comisiones 0,05% contra 0,03%.

Código y datos, reproducibles: [enlace al sitio, secciones CLVII–CLVIII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/fintech_summary.json`
  y `outputs/midcap_summary.json`.
- FINX/IPAY/IJH/VO vivos en Yahoo (2016-09/2015-07/
  2000-05/2004-01); IJH ya fue contraste en CXXVII, VO
  nuevo. Distribuciones fintech irregulares (yield TTM,
  no SEC).
