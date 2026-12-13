# Borrador — Convexidad e inmunización (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XXXIX del sitio,
  `macro/bond_convexity_immunization.py`, FRED DGS/DFII al
  2026-12-10 + modelo etiquetado de bonos hipotéticos.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Modelo con rendimientos reales de partida (FRED): Tesoro 10a
al 4.93% nominal, TIPS 10a al 2.80% real, breakeven 2.13 pp.

Un bono par hipotético a 30 años: duración modificada 14.86,
convexidad 332. A +200 pb la duración sola dice −29.7%; el
precio exacto es −24.1%. La convexidad no es un detalle.

Inmunizar un pasivo a 10 años con barbell de ceros 2a+30a
(misma duración, convexidad 244 vs 100 del bullet) deja
superávit ante shocks paralelos: +0.65 por 100 a +100 pb.

Pero un empinamiento de la curva (2a −100, 30a +100) lo deja
en −5.67 por 100. La inmunización protege del nivel de tipos,
no de la forma de la curva.

Código y modelo, reproducibles: [enlace al sitio, sección XXXIX]

Análisis y educación, no asesoramiento de inversión.

## Notas para Eduardo

- Cifras verificadas contra `outputs/convexity_summary.json`.
- Bonos hipotéticos par/cero, cupón anual, sin costes ni
  impuestos; etiquetado como modelo en el sitio y en el texto.
