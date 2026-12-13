# Borrador — Internacional y efectivo real (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XXXII–XXXIII del sitio,
  `risk/international_diversification.py` (yfinance, corte
  2026-12-11) y `macro/cash_real_yields.py` (FRED TB3MS/DTB3/
  CPIAUCSL). Análisis/educación, no asesoramiento.

## Texto propuesto

Diversificar fuera de EE. UU. costó dos décadas. Periodo común
2003-09-29 → 2026-12-11, USD sin cobertura, rebalanceo anual:

• 100% SPY: 10.63×, CAGR 10.73%, DD −55.2%
• 60/30/10 SPY/EFA/EEM: 8.24×, CAGR 9.52%, DD −57.3%

EFA bate a SPY en solo el 0.8% de ventanas de 10 años. El ratio
EFA/SPY cayó −68.9% desde su pico de noviembre de 2007. En la GFC
EFA hizo −60.2% y EEM −59.1% contra SPY −55.2%: en estrés, la
correlación manda.

Y el efectivo no es refugio real: la letra a 3 meses tuvo
rendimiento real negativo el 38.1% de los meses desde 1948. Desde
2000, 1 en letras vale 0.84 en poder adquisitivo (CAGR real
−0.63%, sin impuestos). Hoy: nominal 4.12%, inflación 3.73%,
real +0.39 pp.

Diversificar y aparcar en efectivo tienen precio; conviene saber
cuál antes de pagarlos.

Código y datos, reproducibles: [enlace al sitio, secciones
XXXII–XXXIII]

Análisis y educación, no asesoramiento de inversión. Rentabilidad
pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/international_summary.json`
  y `outputs/cash_summary.json`.
- El periodo común internacional lo limita AGG (2003-09-29); EFA
  existe desde 2001 y EEM desde 2003-04 en Yahoo.
