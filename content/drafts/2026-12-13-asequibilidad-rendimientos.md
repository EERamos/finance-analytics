# Borrador — Asequibilidad y rendimientos DE/JP (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXVI–LXVII del sitio,
  `macro/housing_affordability.py`,
  `macro/international_yields.py`, FRED 2025 (precio/ingreso),
  2026-11 (alquiler/OER) y 2026-10 (rendimientos OCDE).
  Análisis/educación, no asesoramiento.

## Texto propuesto

La casa mediana nueva en EE. UU. cuesta 4,75 años de ingreso
mediano (2025; máximo 5,85 en 2022, 5,29 en 2006). Case-Shiller
sube +2,1% interanual contra ingreso disponible +5,51%: la
asequibilidad mejora por el denominador, no por caída de
precios. En el IPC, alquiler +3,03% y OER +3,54%: en interanual
se mueven casi a la vez (corr. 0,89); el suavizado borra el
rezago.

Rendimientos: 10 años US 5,13%, Alemania 3,42%, Japón 2,75%.
Pero cubierto a dólares, el Bund rinde ≈4,90% (−0,23 pp vs
Treasury) y el JGB ≈5,31%: la cobertura paga el diferencial de
tipos cortos. El bono extranjero «barato» sin cubrir es, en
gran parte, una apuesta de divisa.

Código y datos, reproducibles: [enlace al sitio, secciones LXVI–LXVII]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/affordability_summary.json`
  y `outputs/intlyields_summary.json`.
- Vivienda nueva, no todo el parque; ingreso pasado a nominal
  con IPC; cubierto = paridad cubierta aproximada sin base
  cross-currency ni costes; corto JP con rezago (base 2026-09).
