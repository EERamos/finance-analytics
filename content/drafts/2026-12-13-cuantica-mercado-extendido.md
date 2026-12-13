# Borrador — QTUM pagó con beta y extenderse no descorrelacionó (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXLIX–CL del sitio,
  `strategies/quantum_qtum_qqq.py`,
  `strategies/extended_market_vxf_sptm.py`, yfinance ajustado.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Cuántica desde 2018: QTUM rindió 5,38×, CAGR 22,9% con vol
26,4% y drawdown mensual −34,5%; QQQ 17,5%, SOXX (contraste)
27,4% y SPY 13,6%. Corr. QTUM-QQQ 0,88, beta a SPY 1,28 y
comisión 0,40% declarada: pagó, pero como nicho tecnológico
con beta, sin GFC en la ventana. WQTM vive desde 2025-10
(0,79× en ~13 meses): demasiado corto para comparar.

¿Y completar el S&P 500? Desde 2002, VXF (extendido) CAGR
9,9% con vol 18,7% y DD −52,6% contra SPTM (S&P 1500) 9,8%
y SPY 9,8%, con GFC incluida. Corr. VXF-SPTM 0,93:
quitar las large deja mid/small con más riesgo, no otro
activo. Comisiones 0,05% contra 0,03%.

Código y datos, reproducibles: [enlace al sitio, secciones CXLIX–CL]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/quantum_summary.json`
  y `outputs/extendedmarket_summary.json`.
- QTUM/WQTM vivos en Yahoo (2018-09/2025-10); WQTM sin
  distribuciones, bloque corto propio no comparable.
  Distribuciones QTUM irregulares (yield TTM, no SEC).
