# Borrador — BETZ no pagó el nicho y VUG/IVW son el mismo beta de crecimiento (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXLI–CXLII del sitio,
  `strategies/sports_betting_betz_pej.py`,
  `strategies/growth_large_vug_ivw.py`, yfinance ajustado.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Apuestas cotizadas desde 2020: BETZ rindió 1,11×, CAGR
1,6% con vol 29,0% y drawdown mensual −59,0%; PEJ (ocio
amplio) 2,41×, 14,7%, y SPY 16,0%. Corr. BETZ-PEJ 0,79 y
captura bajista de BETZ 1,53: nicho con beta, sin prima en
esta ventana. LCA y BJK ya no existen en Yahoo: no se
fingen.

¿Y crecimiento large cap? Desde 2004, VUG 12,51×, CAGR
11,7% contra IVW 11,94×, 11,5% e IWF (solo contraste)
11,5%, con SPY 10,5%. Betas a SPY 1,08/1,02 y corr.
VUG-IVW 0,99: dos definiciones, un beta de crecimiento.

Código y datos, reproducibles: [enlace al sitio, secciones CXLI–CXLII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/betting_summary.json`
  y `outputs/growthlarge_summary.json`.
- Sin sección previa de apuestas; LCA (SPAC Landcadia que
  pasó a GNOG) y BJK devuelven vacío en Yahoo, pivote
  declarado a PEJ con XLY de contraste. BETZ distribuye de
  forma irregular: yield TTM 6,1% no es renta estable.
  IWF solo contraste (crecimiento Russell ya en XXIV),
  valor large ya en CXXXVII; yield TTM, no SEC.
