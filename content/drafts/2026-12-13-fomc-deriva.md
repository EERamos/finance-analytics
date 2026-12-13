# Borrador — Deriva FOMC (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XXII del sitio, `macro/fomc_event_study.py`, fechas
  del calendario oficial de la Fed, corte 2026-12-11.
  Análisis/educación, no asesoramiento.

## Texto propuesto

¿Deriva la bolsa alrededor de las decisiones de la Fed?
Estudio de eventos: 47 decisiones FOMC programadas 2021–2026,
SPY de −5 a +5 sesiones.

• Día FOMC: +0.021% de media (t = 0.11)
• Día previo: −0.004% (t = −0.03)
• Día normal: +0.054%

Ningún offset supera |t| = 1.42. En esta muestra no hay deriva que
cobrar; lo que hay es más volatilidad el día de la decisión
(desviación 1.29% vs 1.06% normal) y extremos de +3.05% a −2.98%.

La media esconde la dispersión. Operar la ventana pagaría costes
por una media indistinguible de cero.

Código y los 47 eventos, reproducibles: [enlace al sitio, sección XXII]

Análisis y educación, no asesoramiento de inversión. Rentabilidad
pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/fomc_summary.json`.
- Muestra pequeña y un solo régimen: el texto dice "en esta muestra".
