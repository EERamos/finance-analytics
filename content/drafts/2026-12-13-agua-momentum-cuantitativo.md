# Borrador — Agua con beta y el envoltorio momentum (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLXXXI–CLXXXII del sitio,
  `strategies/water_pho_fiw.py`,
  `strategies/momentum_qmom_spmo.py`,
  yfinance ajustado. Análisis/educación, no asesoramiento.

## Texto propuesto

Agua cotizada desde 2007 (GFC dentro): PHO 4,192×,
CAGR 7,63%, vol 19,15% y DD mensual −50,3%; FIW
6,509×, 10,08%; SPY 10,35% y XLU 7,49%. Corr.
PHO-FIW 0,974, betas a SPY 1,058/1,039: agua con
beta, no utility defensiva. Comisiones declaradas
PHO 0,59%, FIW 0,50%.

Momentum desde 2015, sin GFC: QMOM 2,960×, CAGR
10,45% contra SPMO 5,539×, 16,98%, SPY 14,23% y
MTUM 13,59%. Betas 1,134/1,004, corr. 0,751. MTUM
ya titular en XCVII y VMOT muerto en Yahoo: pivote
declarado. Comisiones 0,28%/0,13%.

Código y datos, reproducibles: [enlace al sitio, secciones CLXXXI–CLXXXII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/water_summary.json`
  y `outputs/momentumq_summary.json`.
- PHO/FIW/QMOM/SPMO vivos en Yahoo al 2026-12-11;
  VMOT 404 sin historia, verificado 2026-12-13.
  Yield TTM, no SEC.
