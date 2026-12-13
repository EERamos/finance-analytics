# Borrador — Energía limpia vs XLE y correlación bono-acción (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXI–LXII del sitio,
  `strategies/clean_energy_relative.py`,
  `risk/bond_equity_correlation.py`, yfinance/FRED al 2026-11.
  Análisis/educación, no asesoramiento.

## Texto propuesto

La transición física avanzó; el accionista limpio, no. Desde
2008-06: XLE 2,50× (CAGR +5,1%), ICLN 0,43× (−4,5%), TAN 0,20×
(−8,5%), SPY 7,98×. El ratio ICLN/XLE está 86% bajo su pico de
2021. Hubo era limpia (2020–2021: TAN +58% anualizado) y era fósil
después (2022–2026: XLE +21,8% anualizado, ICLN −5,8%).

Y el 60/40 depende del régimen: correlación SPY-IEF −0,30 con
inflación 2–4% contra +0,64 con inflación >6% (16 meses, casi solo
2021–2023), donde el 60/40 rindió −8,9% anualizado. Hoy la
correlación rodante 36m es +0,34 (percentil 83): la ventana aún
arrastra 2022 aunque la inflación ya bajó a 3,7%.

Código y datos, reproducibles: [enlace al sitio, secciones LXI–LXII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/cleanenergy_summary.json` y
  `outputs/bondequity_summary.json`.
- Proxies cotizados desde 2008/2002: sin burbuja solar 2007 ni
  inflación de los setenta; régimen >6% = 16 meses solapados en
  espíritu, declarado.
