# Borrador — Propiedad manda en impuestos locales y bienes encarecen el comercio (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXXXIV–CXXXV del sitio,
  `macro/state_local_taxes.py`,
  `macro/trade_prices_goods_services.py`, FRED serie a serie.
  Análisis/educación, no asesoramiento.

## Texto propuesto

¿De qué impuestos vive el nivel estatal/local en EE. UU.?
8,5% del PIB en total, y la composición manda: propiedad
29,3% del total, personales 23,9%, ventas 23,3% y
corporativo (residuo) 7,0%. En 1958 la propiedad era 45,3%:
el desplazamiento hacia renta y ventas es la historia, no
el nivel. Carga alta no adelantó bolsa mala en buckets
históricos.

¿Y los precios de comercio? Importación de bienes +8,9%
interanual (percentil 86 desde 1947) contra servicios
+4,4%: brecha de 4,6 pp. Exportación de bienes +10,0%.
Bienes y servicios no cuentan lo mismo; apertura y términos
BLS ya los medimos aparte.

Código y datos, reproducibles: [enlace al sitio, secciones CXXXIV–CXXXV]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/statelocaltax_summary.json`
  y `outputs/tradeprices_summary.json`.
- Flujos de gobierno ya en CXXIX, apertura en CXXX y términos
  BLS en CIV; aquí composición fiscal y precios BEA
  bienes/servicios. B250RC1Q027SBEA no existe con ese id en
  FRED (HTML de error verificado); corporativo/otros son
  residuos etiquetados. Buckets solapados, SPY submuestra
  desde 1993, buckets bajos de impuestos sin SPY.
