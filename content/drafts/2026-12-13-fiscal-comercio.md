# Borrador — Sostenibilidad fiscal y comercio (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LIX–LX del sitio, `macro/fiscal_sustainability.py`,
  `macro/trade_import_prices.py`, FRED al 2026-04 (deuda), 2025
  (déficit), 2026-10 (balanza) y 2026-09 (precios de importación).
  Análisis/educación, no asesoramiento.

## Texto propuesto

El problema fiscal de EE. UU. ya no es solo el déficit (5,75% del
PIB en 2025): es el stock. Deuda federal total 121,2% del PIB
(percentil 97 desde 1966) e intereses que absorben 21,8% de los
ingresos, +8,8 pp en 5 años. El déficit primario proxy es 1,8% del
PIB: más de la mitad del déficit total ya es interés compuesto.

Aritmética, no previsión: si el tipo medio de toda la deuda subiera
1 pp y todo se refinanciara al instante, serían +1,21% del PIB al
año en intereses (cota superior; en la práctica vence una fracción
cada año).

Comercio: balanza −120 mil millones USD en octubre, −3,6% del PIB,
precios de importación +8,1% interanual. ¿Cuánto pasa al IPC? La
correlación es máxima a 1 mes de rezago (0,67) y la pendiente a 6
meses es 0,13: traslado parcial y rápido, coincide más que adelanta.

Código y datos, reproducibles: [enlace al sitio, secciones LIX–LX]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/fiscal_summary.json` y
  `outputs/trade_summary.json`.
- Deuda total (incluye intra-gobierno/Fed), no solo público;
  pass-through descriptivo, no causal; oct-2025 sin dato IR/IPC.
