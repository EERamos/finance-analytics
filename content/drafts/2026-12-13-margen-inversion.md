# Borrador — Margen corporativo en percentil 99,7 e IP en récord (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXXIV–CXXV del sitio,
  `macro/corporate_margin_valueadded.py`,
  `macro/business_investment_equipment.py`, FRED serie a serie.
  Análisis/educación, no asesoramiento.

## Texto propuesto

El margen corporativo no financiero de EE. UU. —beneficio tras
impuestos sobre valor añadido, no sobre ventas— está en 15,2%
(percentil 99,7 desde 1947; máximo 15,5% en 2021), con la
compensación en 54,0% del valor añadido. La cuota CPATAX/GDI
era 12,1%: otro denominador, otra pregunta. Margen alto no
adelantó bolsa mala en buckets históricos (SPY +4 trimestres
mediano +17,7% en el bucket >13%, 19 trimestres): marca el
ciclo ya cobrado.

¿Y la inversión? No residencial 15,0% del PIB (percentil
99,4), pero equipo solo 6,2% (percentil 57; máximo 8,1% en
1979) y propiedad intelectual 5,9%, récord. El capex de hoy
es software e I+D tanto como máquinas: mezcla
equipo/estructuras/IP 41/20/39.

Código y datos, reproducibles: [enlace al sitio, secciones CXXIV–CXXV]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/corpmargin_summary.json`
  y `outputs/bizinvest_summary.json`.
- Cuota de beneficio ya en LXX y pedidos core en XCIX; aquí
  denominador valor añadido y gasto realizado. Y032RC1Q027SBEA
  no existe con ese id y PNFIC96 está discontinuada (2017).
  Buckets solapados, SPY submuestra desde 1993.
