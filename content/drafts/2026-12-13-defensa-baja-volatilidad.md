# Borrador — Defensa ITA/XAR y baja volatilidad USMV/SPLV (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CI–CII del sitio,
  `strategies/defense_rates.py`, `strategies/low_vol_live.py`,
  yfinance ajustado + FRED DGS10 al 2026-11. Análisis/educación,
  no asesoramiento.

## Texto propuesto

¿Defensa como refugio? Desde 2011 ITA rindió 9,3× (CAGR
15,8%) y XAR 10,6× (16,8%) contra SPY 8,4× (15,1%), pero con
vol 19–20% contra 14%, betas a SPY 0,98/1,09 y drawdown
mensual −37%: beta plena, no refugio. Su beta al 10 años
cambia de signo (+3,0%/pp completa, −4,6 rodante). En bloque
largo con GFC, ITA cayó −54% mensual máximo.

¿Baja volatilidad entrega? USMV vol 11,2% contra SPY 13,8%
y drawdown −19% contra −24%, pagando CAGR 11,6% contra
14,4% y captura alcista 0,73. SPLV amortigua más en bajada
(0,53) y rinde menos (10,3%). Menos vol, peaje en retorno:
sin GFC en muestra.

Código y datos, reproducibles: [enlace al sitio, secciones CI–CII]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/defense_summary.json` y
  `outputs/lowvol_summary.json`.
- Bloques comunes sin GFC (ITA largo desde 2006-05 en Yahoo
  aparte); yield de distribución TTM, no SEC.
