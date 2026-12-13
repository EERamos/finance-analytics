# Borrador — Riesgo de secuencia y glidepaths (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XXVII del sitio, `risk/sequence_glidepath.py`,
  MODELO lognormal etiquetado (sin datos de mercado), semilla 20261214.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Mismo conjunto de retornos (−30%, −20%, luego +8% × 28 años),
capital 100, retiro 4/año:

• Lo malo primero: terminas con 24
• Orden constante: 184
• Lo malo al final: 247
• Sin retiros: 483 en los tres casos

La secuencia manda más que la media. En Monte Carlo (modelo), éxito
a 30 años con retiro 4%: 60/40 estático 75.2%, decreciente 80→40
73.3%, creciente 40→80 75.8%, 100% acciones 69.4%.

Mover el retiro mueve más que la forma del glidepath.

Código y supuestos, reproducibles: [enlace al sitio, sección XXVII]

Análisis y educación, no asesoramiento de inversión ni un plan de
retiro. Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/glidepath_summary.json`.
- Es modelo, no historia: el texto lo dice en la fuente y el sitio
  lo etiqueta en el título de la sección.
