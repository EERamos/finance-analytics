# Borrador — Alimentos en mínimo e IP casi alcanza al equipo (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLIX–CLX del sitio,
  `macro/pce_goods_detail.py`,
  `macro/equipment_ip_investment.py`, FRED serie a serie.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Dentro de bienes PCE: alimentos fuera del hogar 7,0% del
PCE, mínimo histórico desde 1959 (era 17,0% de mediana en
los sesenta), y vehículos 3,6% (percentil 8). Juntos
10,6% del PCE y 34,1% de bienes. La cuota cae aunque el
gasto suba: renta y precio relativo, no saciedad.

¿Y la inversión empresarial por dentro? Equipo 41,4% de
PNFI, propiedad intelectual 38,9% y estructuras 19,7%.
La IP es 48,5% de equipo+IP (percentil 92), tras superar
al equipo en 2020. Software e I+D ya casi pesan como las
máquinas.

Código y datos, reproducibles: [enlace al sitio, secciones CLIX–CLX]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/pcegoods_summary.json`
  y `outputs/equipip_summary.json`.
- Composición PCE ya en CLI, servicios en CLV; cuotas del
  PIB de equipo/IP ya en CXXV, aquí composición interna.
  Mensual de vehículos no existe en FRED (404).
