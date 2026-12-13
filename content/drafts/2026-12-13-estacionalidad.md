# Borrador — Estacionalidad / «sell in May» (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XXVIII del sitio, `strategies/seasonality.py`,
  yfinance SPY retorno total, 1993-01-29 → 2026-12-11 (406 meses).
  Análisis/educación, no asesoramiento.

## Texto propuesto

«Sell in May», con los números y sin autoengaño (SPY, 406 meses):

• Nov–abr: +1.17% mensual medio
• May–oct: +0.71% mensual medio
• Diferencia: +0.46 pp, t de Welch 1.09 → no significativa

Y operarlo: solo nov–abr hizo 7.83× (CAGR 6.27%, DD −36.8%) contra
29.32× de buy & hold (10.49%, DD −55.2%). Batió a buy & hold en 7 de
32 años completos.

Noviembre es el mejor mes medio (+2.29%, t 3.15) y septiembre el peor
(−0.47%). Efecto enero en SPY desde 1993: no hay (enero +0.76% vs
resto +0.95%).

El calendario describe el pasado; no paga el coste de perderse meses
buenos.

Código y datos, reproducibles: [enlace al sitio, sección XXVIII]

Análisis y educación, no asesoramiento de inversión. Rentabilidad
pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/seasonality_summary.json`.
- El t de Welch y el listón de Bonferroni van en el texto: la gracia
  del post es la honestidad estadística, no el efecto.
