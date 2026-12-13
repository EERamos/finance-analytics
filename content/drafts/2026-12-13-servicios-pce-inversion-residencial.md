# Borrador — Salud y vivienda son medio servicios; la fija es empresarial (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLV–CLVI del sitio,
  `macro/pce_services_detail.py`,
  `macro/residential_nonresidential_investment.py`, FRED
  serie a serie. Análisis/educación, no asesoramiento.

## Texto propuesto

Dentro de servicios PCE, salud es 17,1% del PCE total
(percentil 98 desde 1959) y vivienda y suministros 18,0%:
juntas 35,1% del PCE y 51,0% de servicios. Finanzas y
seguros, 8,0%. Cuotas nominales: precio relativo y alquiler
imputado incluidos, no solo volumen. Forward SPY 0,25:
estructura de décadas, no señal.

¿Y la inversión fija? Residencial 3,55% del PIB (percentil
11) contra no residencial 15,01% (percentil 99): la vivienda
es 19% de la fija y cae −0,5% i.a. nominal mientras la
empresarial sube +12,5%. Cuota residencial baja no es suelo
garantizado; forward SPY −0,17.

Código y datos, reproducibles: [enlace al sitio, secciones CLV–CLVI]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/pceserv_summary.json`
  y `outputs/residnonres_summary.json`.
- Códigos mensuales de detalle PCE y A011/A007 no existen
  en FRED (verificado serie a serie): trimestral declarado,
  denominadores PCE/PCES promediados al trimestre.
