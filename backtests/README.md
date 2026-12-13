# Serie backtests honestos

Cuatro backtests con datos reales, mismo estándar que el flagship SOXL:
metodología, coste declarado, corte estampado, disclaimer visible y límites
escritos en cada página. Sin push: el coordinador hace el push en lote.

| Página | Pregunta | Ventana |
|---|---|---|
| `docs/backtests/dca-vs-lump-sum.html` | ¿De golpe o poco a poco en SPY? | ventanas rodantes 12/36/60 m desde 1993 |
| `docs/backtests/cartera-60-40.html` | 60/40 SPY/TLT, rebalanceo anual | desde 2002-07-30 (nace TLT) |
| `docs/backtests/oro.html` | GLD solo y 10% dentro del 60/40 | desde 2004-11-18 (nace GLD) |
| `docs/backtests/usd-mxn.html` | Depreciación del peso y SPY en MXN | desde 2003-12-01 (MXN=X) |

## Datos y supuestos

- Fuente: yfinance (Yahoo Finance). SPY/TLT/GLD con precios ajustados por
  dividendos y splits (`auto_adjust=True`); MXN=X es el spot USD/MXN
  (pesos por dólar), sin ajuste posible.
- Corte común: última sesión en que cotizaron los ETF al descargar
  (2026-12-11 en la primera construcción); una cotización FX posterior se
  descarta para alinear.
- Coste: 10 pb por operación, también sobre la rotación de cada rebalanceo
  anual y la compra inicial. Efectivo en espera al 0%. Sin impuestos.
- Sharpe con tasa libre de riesgo 0, solo para comparar series.
- TLT es el proxy de bonos: Tesoro >20 años, el extremo largo de la curva,
  no un índice agregado de bonos. Está documentado en la página.
- USD/MXN mide el tipo de cambio, no guardar efectivo: el efectivo en pesos
  ganaría Cetes y en dólares la tasa en dólares; aquí ambos ganan 0%.

## Reproducir

```bash
.venv/bin/python backtests/build_backtests.py --refresh  # datos + páginas
.venv/bin/python tests/test_backtests.py                 # sintéticos + artefactos
node --check docs/backtests/backtests.js
python3 -m http.server -d docs 8000   # /backtests/
```

El builder genera `docs/backtests/backtests-data.js`,
`outputs/backtests_summary.json` y las 5 páginas HTML (los números salen del
cálculo, no se escriben a mano). Caché gitignored `data/cache_backtests.csv`;
sin `--refresh` se reutiliza.

## Límites conocidos

- Una sola fuente gratuita (Yahoo), sin contraste con una segunda.
- Ventanas DCA solapadas: no son experimentos independientes.
- TLT/GLD/MXN=X no cubren las décadas duras anteriores a su nacimiento
  (inflación de los setenta, crisis del peso de 1994-95): escrito en cada página.
- Sin verificación visual en navegador real (igual que el resto del sitio);
  validación por tests, sintaxis JS y revisión de código.

Análisis y educación únicamente — no es asesoramiento de inversión.
