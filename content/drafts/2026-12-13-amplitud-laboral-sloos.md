# Borrador — Amplitud laboral y SLOOS (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XLIX–L del sitio, `macro/labor_breadth.py`,
  `macro/sloos_credit.py`, FRED al 2026-11 (EPOP/quits) y 2026-10
  (SLOOS). Análisis/educación, no asesoramiento.

## Texto propuesto

El empleo de 25–54 años está en 80.7% de la población (percentil 94
desde 1948), pero las renuncias bajaron a 2.1%, 0.9 pp bajo el pico
de 2021. Amplitud sí, fiebre no: el salario medio crece 3.0%
interanual.

Dato honesto: las renuncias adelantan al salario en correlación
(0.63 contemporánea, 0.81 a 12 meses), pero la muestra JOLTS empieza
en 2000 y la domina el ciclo COVID. Parte del adelanto es el
suavizado interanual.

SLOOS: los bancos ni endurecen ni aflojan (neto +1.7%) y el crédito
a empresas crece 11.6% interanual. La encuesta adelanta al crédito
(corr −0.78 a 4 trimestres), no a la recesión: solo 3 de 6 episodios
de endurecimiento ≥20% trajeron recesión en 8 trimestres.

Código y datos, reproducibles: [enlace al sitio, secciones XLIX–L]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/labor_summary.json` y
  `outputs/sloos_summary.json`.
- JOLTS desde 2000-12; SLOOS desde 1990, % neto = dirección, no
  magnitud; NBER ex post.
