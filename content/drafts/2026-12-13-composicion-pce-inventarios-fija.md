# Borrador — Servicios son el 69% del PCE y la estantería suma 1,64 pp (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLI–CLII del sitio,
  `macro/pce_composition.py`,
  `macro/inventory_fixed_investment.py`, FRED serie a serie.
  Análisis/educación, no asesoramiento.

## Texto propuesto

El consumo de EE. UU. ya es servicios: 68,8% del PCE nominal
(percentil 98 desde 1959), no duraderos 20,4% (percentil 3)
y duraderos 10,8%. En 1959–1969 la mediana de servicios era
48,1%: el desplazamiento bienes→servicios es de décadas
(precio relativo incluido), no del ciclo. Forward SPY 0,12:
composición, no señal.

¿Y la inversión que empuja el PIB? Fija +2,10 pp (no
residencial +2,22, residencial −0,13) e inventarios
+1,64 pp (percentil 81) suman I +3,74 pp. Pero inventarios
oscilan alrededor de cero (mediana −0,02 pp, positivos el
49% de trimestres): acumular estantería hoy resta mañana.
Forward SPY 0,00.

Código y datos, reproducibles: [enlace al sitio, secciones CLI–CLII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/pcecomp_summary.json`
  y `outputs/invfixed_summary.json`.
- Cuotas nominales (precio incluido, no volumen); duraderos
  solos ya en CXV. Equipo+IP es residuo calculado: la serie
  de equipo de FRED muere en 2013, declarado en el sitio.
