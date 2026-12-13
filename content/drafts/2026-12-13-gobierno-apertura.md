# Borrador — Gasto federal en percentil 92 y apertura comercial en 26,4% del PIB (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXXIX–CXXX del sitio,
  `macro/government_receipts_outlays.py`,
  `macro/trade_openness_gdp.py`, FRED serie a serie.
  Análisis/educación, no asesoramiento.

## Texto propuesto

El tamaño del Estado, en flujos brutos: ingresos federales
18,4% del PIB y gasto federal 23,9% (percentil 92 desde
1947; máximo 44,6% en 2020), con estatal/local en
12,9%/14,0%. La suma bruta de gasto es 37,9% del PIB, pero
duplica las transferencias entre gobiernos: no es el
gobierno consolidado, y no es el déficit (eso ya lo medimos
aparte). Estado grande no adelantó bolsa mala en buckets
históricos: marca la crisis ya gastada.

¿Y cuánto comercia EE. UU.? Exportaciones 11,4% del PIB e
importaciones 15,0%: apertura bruta 26,4% (percentil 84;
máximo 31,2% en 2011), con neto −3,7% (bienes −4,8%,
servicios +1,1%). Apertura alta coincide con ciclo global
maduro, no lo anuncia.

Código y datos, reproducibles: [enlace al sitio, secciones CXXIX–CXXX]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/govflows_summary.json`
  y `outputs/tradeopenness_summary.json`.
- Deuda/déficit ya en LIX, balanza en LX y términos en CIV;
  aquí flujos brutos y apertura bruta. SLRECPT no existe con
  ese id en FRED (HTML de error verificado). Buckets
  solapados, SPY submuestra desde 1993, bucket de apertura
  <18% sin SPY.
