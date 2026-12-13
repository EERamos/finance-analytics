# Borrador — Personales mandan en impuestos federales y el volumen importado de bienes se dispara (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXXXIX–CXL del sitio,
  `macro/federal_tax_composition.py`,
  `macro/trade_volumes_goods_services.py`, FRED serie a serie.
  Análisis/educación, no asesoramiento.

## Texto propuesto

¿De qué impuestos vive el nivel federal en EE. UU.?
11,6% del PIB en impuestos corrientes, y la composición
manda: personales 71,3% del total, corporativo 17,6%,
producción/importaciones 10,0% (aduanas 7,2%, cerca de su
máximo de 9,8% a fin de 2025). En 1947–1969 los personales
eran 53,2% y el corporativo 29,0%: el desplazamiento es la
historia, no el nivel.

¿Y los volúmenes de comercio? Importación real de bienes
+13,7% interanual (percentil 82 desde 1947) contra servicios
−2,3%: brecha de 16,0 pp. Exportación de bienes +4,4%,
servicios −1,8%. Bienes y servicios no cuentan lo mismo;
apertura y precios ya los medimos aparte.

Código y datos, reproducibles: [enlace al sitio, secciones CXXXIX–CXL]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/fedtax_summary.json`
  y `outputs/tradevolumes_summary.json`.
- Flujos de gobierno ya en CXXIX, impuestos E/L en CXXXIV,
  apertura en CXXX y precios en CXXXV; aquí composición
  fiscal federal y volúmenes reales BEA bienes/servicios.
  Otros de producción es residuo etiquetado; contribuciones
  a la seguridad social (34,0% de ingresos) no son impuesto
  corriente. Buckets solapados, SPY submuestra desde 1993,
  bucket federal >12,5% con solo 6 trimestres de SPY.
