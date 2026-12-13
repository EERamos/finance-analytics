# Borrador — JOLTS congelado y amplitud de inflación (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XCIV–XCV del sitio,
  `macro/labor_turnover_jolts.py`, `macro/inflation_breadth.py`,
  FRED serie a serie al 2026-10/11. Análisis/educación, no
  asesoramiento.

## Texto propuesto

¿Mercado laboral roto? Congelado, más bien: contratación 3,4%
(percentil 32 desde 2000) y despidos 1,0% (percentil 12), 3,4
contrataciones por despido y paro 4,0%. La contratación fría no
ha anunciado paro (corr. −0,06 con el cambio a 6 meses); el
bucket caliente concentra más recesión posterior (32%) que el
frío (12%). El termómetro es el despido, no la contratación.

¿Inflación de un componente? No: 6 de 8 componentes del IPC
suben >3% interanual (75%, percentil 98 desde 1994), mediana
3,7%, IPC general 3,7% contra trimmed PCE 2,4%. Energía lidera
(+14%) y medicina frena (+1,6%). Ojo: amplitud extrema precedió
bajadas del IPC (−3,5 pp mediano a 12 meses): marca el shock ya
ocurrido, no promete desinflación. Proxy sin ponderar, declarado.

Código y datos, reproducibles: [enlace al sitio, secciones XCIV–XCV]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/jolts_summary.json` y
  `outputs/breadth_summary.json`.
- JOLTS rezagado 2 meses; amplitud sin ponderar de componentes
  solapados (CPICOMSL no existe en FRED).
