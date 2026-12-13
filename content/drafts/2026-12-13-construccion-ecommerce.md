# Borrador — Construcción residencial en caída y e-commerce en máximo (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CIX–CX del sitio,
  `macro/construction_spending.py`, `macro/ecommerce_retail.py`,
  FRED serie a serie. Análisis/educación, no asesoramiento.

## Texto propuesto

¿El dólar residencial anuncia el ciclo? El gasto en
construcción residencial cae −7,2% interanual (cuota 39% del
total, contra 56,8% en 2005) con la hipoteca 30a al 7,2%. Pero
coincide más que anuncia: corr. 0,68 con inicios y solo 0,14
forward con SPY a 12 meses. Solo el desplome (<−10%) marcó
recesión: 67% de las veces en 12 meses; el resto, ruido cíclico.

¿Y la tienda? El e-commerce es ya el 17,9% de las ventas
minoristas, máximo de la serie, +0,8 pp interanual. El salto
COVID (10,9% → 16,0% en dos trimestres) nunca se devolvió. Pero
ojo al denominador: la cuota sube más cuando la tienda física
cae (corr. −0,35 con el crecimiento minorista). Adopción y
ciclo, mezclados en un solo número.

Código y datos, reproducibles: [enlace al sitio, secciones CIX–CX]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/construction_summary.json`
  y `outputs/ecommerce_summary.json`.
- Inicios ya en XLII y grupo de control en LXXXIX (pivotes a
  dólares residenciales y cuota en pp). ECOMPCT no existe con
  ese id en FRED: la cuota SA es ECOMPCTSA. Gasto nominal sin
  deflactar; cuota PRFI/PIB encadenada, aproximada.
