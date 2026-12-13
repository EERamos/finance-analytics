# Borrador — Covered call honesto (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XXXIV del sitio, `strategies/covered_call.py`,
  yfinance retorno total + distribuciones, corte 2026-12-11.
  Análisis/educación, no asesoramiento.

## Texto propuesto

La distribución no es retorno. QYLD reparte un yield de 13.82%
(últimos 12 meses)… y su precio sin ajustar cayó de 25.04 a 16.66
(−33.5%) desde 2013. Buena parte de la «renta» es tu capital
volviendo.

Retorno total desde 2013-12-12: QYLD 2.66× (CAGR 7.81%) contra
QQQ 8.37× (17.76%). Captura mensual: ↑50% / ↓56% — renuncia a más
subida de la que evita de bajada. Nunca batió a QQQ en ventanas
de 3 años (0.0%).

JEPI es mejor diseño, misma aritmética: desde 2020-05-21, 1.93×
(CAGR 10.55%, vol 10.9%, DD −13.7%) contra SPY 2.62× (15.79%).
Yield 8.33%, captura ↑60%/↓54%. Y ojo: JEPI no ha visto una GFC.

Vender calls cubiertas es vender la subida. A veces compensa;
nunca es gratis.

Código y datos, reproducibles: [enlace al sitio, sección XXXIV]

Análisis y educación, no asesoramiento de inversión. Rentabilidad
pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/coveredcall_summary.json`.
- Sin impuestos: la distribución puede tributar peor que la
  ganancia de capital a largo plazo.
