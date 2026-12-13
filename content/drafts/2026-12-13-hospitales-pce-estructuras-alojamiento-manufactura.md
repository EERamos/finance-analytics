# Borrador — Hospitales: mitad precio, mitad volumen (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CCXIX–CCXX del sitio,
  `macro/pce_hospitals_price_volume.py`,
  `macro/structures_lodging_manufacturing.py`,
  FRED anual corte 2025. Análisis/educación, no asesoramiento.

## Texto propuesto

Desde 2019 el gasto hospitalario del PCE multiplicó
por 1,41. El precio explica 52% de ese crecimiento y
el volumen 48%. En médicos el precio solo explica
27%: ahí crece sobre todo la cantidad.

Manufactura es 87% de alojamiento+manufactura en
estructuras, percentil 76 desde 1929. El hotel pesa
13% del par. Comercial contra manufactura ya salió
antes: por eso el par nuevo es este.

Código y datos, reproducibles: [enlace al sitio, secciones CCXIX–CCXX]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/pcehospitals_summary.json`
  y `outputs/structlodgmanuf_summary.json`.
- Hospitales contra médicos nominal en CLXXI, seguro
  neto en CCXV; detalle trimestral inexistente en FRED.
  Pivote declarado: comercial/manufactura en CLXIV/CCVIII.
