# Borrador — Dividendos vs recompra (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XX del sitio, `strategies/dividend_vs_buyback.py`,
  datos yfinance, corte 2026-12-11. Análisis/educación, no asesoramiento.

## Texto propuesto

¿Mejor cobrar dividendos o que la empresa recompre acciones?
Backtest en periodo común 2013→2026, retorno total:

• NOBL (aristócratas del dividendo): 3.77× · CAGR 10.60%
• PKW (proxy de recompra): 4.14× · CAGR 11.39%
• SPY (mercado, sin filtrar): 5.19× · CAGR 13.31%

En ventanas de 3 años, NOBL solo batió a SPY el 14.7% de las veces.
Amortiguaron en 2022 (−16% y −19% vs −24% de SPY), pero en el COVID
cayeron más. Seleccionar por cómo se devuelve la caja no batió al
mercado en la era megacap.

Código y ventanas de estrés, reproducibles: [enlace al sitio, sección XX]

Análisis y educación, no asesoramiento de inversión. Rentabilidad
pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/dividend_summary.json`.
- PKW es proxy cotizado de recompra, no buyback yield contable;
  el texto lo dice ("proxy") a propósito.
