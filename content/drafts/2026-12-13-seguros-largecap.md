# Borrador — Seguros con beta y large cap idéntico a sí mismo (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLXI–CLXII del sitio,
  `strategies/insurance_kie_iak.py`,
  `strategies/largecap_ivv_voo.py`, yfinance ajustado.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Aseguradoras cotizadas desde 2006: KIE rindió 5,46×,
CAGR 8,6% con vol 21,2% y drawdown mensual −70,5%; IAK
4,58×, 7,7% con vol 20,4%; SPY 10,9% y XLF 5,9%. Corr.
KIE-IAK 0,98, betas a SPY 1,10/1,04 y comisiones
0,35%/0,37%: beta financiera con GFC incluida, no
insurtech.

¿Y large cap puro? Desde 2010, IVV (S&P 500 iShares)
CAGR 14,2% y VOO (Vanguard) 14,2%, contra SPY 14,2%.
Corr. 1,00 y comisiones 0,03% ambas: el mismo índice con
otro envoltorio no diversifica nada.

Código y datos, reproducibles: [enlace al sitio, secciones CLXI–CLXII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/insurance_summary.json`
  y `outputs/largecap_summary.json`.
- KIE/IAK/IVV/VOO vivos en Yahoo (2005-11/2006-05/
  2000-05/2010-09); ninguno era titular en el repo.
  Yield TTM, no SEC.
