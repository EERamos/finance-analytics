# Borrador — XLU proxy de bono y VYMI vs VXUS (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XCI–XCII del sitio,
  `strategies/utilities_bond_proxy.py`,
  `strategies/intl_dividend_yield_trap.py`, yfinance/FRED al
  2026-11 (mensual). Análisis/educación, no asesoramiento.

## Texto propuesto

¿Utilities como bono? XLU tiene beta −2,8% por punto de subida del
10 años (rodante −5,2), contra −12,7 de TLT y +1,6 de SPY: signo de
bono, tamaño de acción defensiva. Desde 2002 rindió 9,8% anual
contra 10,9% de SPY, con yield de distribución 2,9% contra 1,1%.
Y la beta se triplicó en la era 2023–corte (−7,3): no es duración.

¿Trampa de yield internacional? En esta década, no: VYMI rindió
10,2% anual contra 8,7% de VXUS desde 2016, con yield 3,9% contra
2,5%, precio también acompañando (1,83× contra 1,78×) y
distribución creciendo +5,6% anual. El peaje: peor drawdown
(−30%) y peor mes (−19%), sin GFC en muestra ni retenciones.

Código y datos, reproducibles: [enlace al sitio, secciones XCI–XCII]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/utilities_summary.json` y
  `outputs/intlyield_summary.json`.
- Beta descriptiva sin alfa; yield de distribución TTM, no SEC;
  bloque VYMI desde 2016 sin GFC.
