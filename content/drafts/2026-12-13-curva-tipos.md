# Borrador — Curva de tipos (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn.
- Fuente: sección XVII del sitio, `macro/yield_curve.py`, datos
  yfinance (^IRX/^FVX/^TNX/^TYX), corte 2026-12-11.
  Análisis/educación, no asesoramiento.

## Texto propuesto

La curva de tipos de EE. UU. hoy: 4.24% a 3 meses, 4.73% a 5 años,
4.88% a 10 años, 5.27% a 30. Spread 10a−3m: +0.64 pp, percentil 30
desde 1962. Normalita, en apariencia.

Lo interesante es la historia: la curva ha estado invertida el 12.6%
de los días desde 1962, en 17 episodios de 20+ sesiones. El más
largo: noviembre 2022 → noviembre 2024, 503 sesiones, mínimo −1.70 pp.
El más profundo: −3.73 pp en diciembre de 1980.

¿Y la bolsa después de invertirse? Con SPY disponible solo hay 3
episodios largos, y cuentan historias opuestas:

• 2000: SPY −37.2% a 24 meses
• 2006: SPY −2.0% a 24 meses (antes subió +17.1% a 12)
• 2022: SPY +55.8% a 24 meses

La inversión describe expectativas de tipos. No es un reloj de
caídas, y con n=3 nadie debería venderte una señal.

Historia completa desde 1962: [enlace al sitio, sección XVII]

Análisis y educación, no asesoramiento de inversión.

## Notas para Eduardo

- Cifras verificadas contra `outputs/yield_summary.json`.
- ^IRX es la letra a 13 semanas, no el DGS3MO oficial de FRED
  (declarado en el sitio).
- Alternativa lista si prefieres otro tema: el simulador de retiro
  (sección XIX, modelo): 4% a 30 años = 74.2% de éxito con μ 5%/σ 15%.
