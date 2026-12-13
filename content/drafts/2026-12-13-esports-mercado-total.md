# Borrador — Esports no pagaron el nicho y VTI/ITOT son el mismo mercado (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXLV–CXLVI del sitio,
  `strategies/esports_gaming_nerd_hero.py`,
  `strategies/total_market_vti_itot.py`, yfinance ajustado.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Videojuegos/esports desde 2019: NERD rindió 1,68×, CAGR
7,6% con vol 23,0% y drawdown mensual −59,8%; HERO 2,03×,
10,5%, ESPO (contraste) 18,0% y SPY 14,9%. Corr. NERD-HERO
0,91 y comisiones 0,50% declaradas: nicho sin prima clara
en esta ventana, sin GFC.

¿Y mercado total? Desde 2004, VTI 9,91×, CAGR 10,6% contra
ITOT 9,62×, 10,4% y SPY 10,5%, con GFC incluida. Corr.
VTI-ITOT 0,998, betas a SPY 1,03/1,02 y comisiones 0,03%
ambos: mismo mercado, dos envoltorios.

Código y datos, reproducibles: [enlace al sitio, secciones CXLV–CXLVI]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/gaming_summary.json`
  y `outputs/totalmarket_summary.json`.
- NERD/HERO vivos en Yahoo (2019-06/2019-10), ESPO contraste
  del nicho; distribuciones irregulares (yield TTM, no SEC).
  Tracking error VTI-ITOT 1,03% inflado por diferencias
  mensuales de 2012-08/09 en Yahoo, declarado en el sitio.
