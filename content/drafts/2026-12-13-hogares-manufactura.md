# Borrador — Balance de hogares y manufactura (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LIV–LV del sitio, `macro/household_balance_sheet.py`,
  `macro/manufacturing_cycle.py`, FRED al 2026-07 (morosidad), 2026-04
  (TDSP) y 2026-10 (IPMAN/TCU). Análisis/educación, no asesoramiento.

## Texto propuesto

El hogar de EE. UU. no está ahogado: servicio de deuda 11.1% del
ingreso disponible (percentil 22 desde 2005; máximo 15.9% en 2007),
hipoteca equivalente a 58% de un año de ingreso contra ~100% en
2007, morosidad de tarjetas 2.62%.

Pero la morosidad no es reloj de recesión: su pico llegó después
del inicio en 2 de 3 recesiones desde 1991. Confirma el daño, no
lo anticipa.

Manufactura sin ISM (NAPM ya no está en FRED): producción +2.0%
interanual, capacidad 76.8%. La correlación con SPY es 0.54
contemporánea y ~0 hacia adelante: la bolsa se mueve antes que
la fábrica.

Código y datos, reproducibles: [enlace al sitio, secciones LIV–LV]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/household_summary.json` y
  `outputs/manufacturing_summary.json`.
- TDSP/deuda-PIB desde 2005 (pocos ciclos); morosidad = saldos en
  bancos comerciales; NBER ex post; forward solapado.
