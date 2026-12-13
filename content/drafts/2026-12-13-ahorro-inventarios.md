# Borrador — Ahorro e inventarios (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXXIV–LXXV del sitio,
  `macro/personal_savings.py`, `macro/inventories_cycle.py`,
  FRED al 2026-10 (ahorro) y 2026-09 (inventarios).
  Análisis/educación, no asesoramiento.

## Texto propuesto

El hogar de EE. UU. ahorra 4,1% de su ingreso disponible
(percentil 9 desde 1959; mediana 8,2%) con el ingreso real
creciendo 1,6% interanual. El «ahorro excedente» pandémico,
medido contra la tasa media de 2019, llegó a 2,22 billones USD
en 2021 y hoy queda en ~0: con esa base, el colchón se agotó.
Otra base, otro titular — por eso hay que declarar la base.

Inventarios: 1,33 meses de ventas, −6,3% interanual. El nivel
del ratio apenas difiere entre recesión (1,39) y expansión
(1,37); lo que coincide con la fábrica es el cambio
(correlación −0,58 con la producción manufacturera). Coincide,
no adelanta: el stock sobra cuando las ventas ya cayeron.

Código y datos, reproducibles: [enlace al sitio, secciones LXXIV–LXXV]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/savings_summary.json`
  y `outputs/inventories_summary.json`.
- Excedente = aritmética contra base 2019, no serie oficial;
  ISRATIO desde 1992, solo 3 recesiones en muestra; buckets
  solapados.
