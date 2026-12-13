# Borrador — El cajón del PCE y la red eléctrica (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLXXXXI–CLXXXXII del sitio,
  `macro/pce_other_detail.py`,
  `macro/structures_power_communication.py`, FRED serie
  a serie. Análisis/educación, no asesoramiento.

## Texto propuesto

De cada 100 dólares en «otros servicios» del PCE, 43
van a un cajón que la BEA no separa aquí: cuidado
personal, servicios sociales, mantenimiento del hogar,
viajes netos y demás. La educación se lleva 20,98% y
comunicación 18,45% (anual 2025; el detalle trimestral
no existe en FRED).

¿Y en estructuras? Energía es 84,9% de
energía+comunicación, percentil 99 desde 1929, con
ratio 5,62× sobre comunicación. La red eléctrica pesa
mucho más que la fibra en inversión nominal.

Código y datos, reproducibles: [enlace al sitio, secciones CLXXXXI–CLXXXXII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/pceother_summary.json`
  y `outputs/structpowcomm_summary.json`.
- Resto de otros servicios: residuo calculado declarado,
  no una serie FRED única. Detalle trimestral muerto en
  FRED en ambos temas; solo el total DOTS trimestral vive.
