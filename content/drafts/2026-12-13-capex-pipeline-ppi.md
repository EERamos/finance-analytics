# Borrador — Pedidos de capex en boom y pipeline PPI (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XCIX–C del sitio,
  `macro/capex_orders.py`, `macro/ppi_pipeline.py`,
  FRED serie a serie al 2026-10. Análisis/educación, no
  asesoramiento.

## Texto propuesto

¿Inversión empresarial en boom? En nominal, sí: pedidos core
de capex +14,3% interanual (media 3m, percentil 97 desde 1993,
máximo nominal), envíos +8,3%. Pero la bolsa adelanta a la
fábrica: corr. contemporánea 0,50, máxima con SPY 4 meses
antes (0,60) y forward a 12 meses −0,01. El bucket plano
rindió más después (+18,4% mediano) que el boom (+13,5%).
Coincide con el ciclo, no lo predice.

¿Y la cadena de precios? PPI commodities +12,8% interanual
(percentil 90), demanda final +6,5% contra IPC +4,1%: brecha
de 8,7 pp. Ojo con el paso entero: históricamente el shock
del PPI precedió bajadas del IPC (−0,9 pp mediano a 12 meses,
nivel 5,9%): marca el pico, no promete más inflación.

Código y datos, reproducibles: [enlace al sitio, secciones XCIX–C]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/capex_summary.json` y
  `outputs/ppi_summary.json`.
- Capex nominal sin deflactar; DGORDER ya fue proxy en la
  sección LV y alquiler/OER en la LXVI (pivote declarado).
  WPUFD49104 no existe con ese id en FRED y PPIFGS terminó
  en 2015: no se fingió ninguno.
