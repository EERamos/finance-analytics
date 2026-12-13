# Borrador — REITs/commodities e híbridos en un 60/40 (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XXIX–XXX del sitio, `risk/reit_commodity.py` y
  `strategies/convertible_preferred.py`, yfinance retorno total,
  rebalanceo anual, coste 10 pb. Análisis/educación, no asesoramiento.

## Texto propuesto

Meter «diversificadores» en un 60/40, medido (2006 → 2026):

• 60/40 SPY/AGG: 4.86×, CAGR 7.88%, Sharpe 0.73, DD −34.0%
• +10% VNQ (REITs): 4.86×, 7.88%, Sharpe 0.67, DD −38.8%
• +10% DBC (commodities): 4.54×, 7.53%, Sharpe 0.71, DD −35.1%

VNQ solo: beta 1.11, DD −73.1%, y en la GFC −69.3% (SPY −55.2%).
DBC solo: CAGR 1.96% — el roll de futuros se come el spot. Su único
trabajo claro: 2021–2022, +68.7% contra AGG −14.6%.

¿Y los híbridos? CWB (convertibles) CAGR 10.44% desde 2009 con
captura 73% alcista / 73% bajista: simétrica. PFF (preferentes)
6.38%, y en la GFC −63.7% en el bloque largo desde 2007.

Diversificar en activos malos también diversifica el retorno. Y el
híbrido hereda lo peor de cada casa en estrés.

Código y datos, reproducibles: [enlace al sitio, secciones XXIX–XXX]

Análisis y educación, no asesoramiento de inversión. Rentabilidad
pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/reitcommodity_summary.json` y
  `outputs/convertible_summary.json`.
- CWB en Yahoo empieza en 2009 (sin valle GFC): el texto lo acota a
  «desde 2009» y el dato GFC es de PFF en el bloque largo.
