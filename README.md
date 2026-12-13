# Finance Analytics

Quant finance analytics by **Eduardo Ramos, CFA** — backtests, risk,
volatility, sector rotation and macro, with reproducible code.

Every analysis shows its data source, assumptions, costs and cut-off date.
Backtests include transaction costs and drawdown, not just returns.

**Sitio interactivo:** https://eeramos.github.io/finance-analytics/
(GitHub Pages desde `main/docs`; sin build, HTML/CSS/JS vanilla.)

## Análisis insignia: SOXL con 3 señales

Backtest honesto de timing semanal sobre SOXL (ETF 3x diario de
semiconductores), 2010-04-16 → 2026-12-11, coste 10 pb/operación,
datos yfinance (precios ajustados), SMH como proxy de semiconductores:

| | Múltiplo | CAGR | Vol | Sharpe | Max DD |
|---|---|---|---|---|---|
| Estrategia 3 señales | 63.12× | 28.26% | 69.9% | 0.71 | −80.5% |
| Buy & hold SOXL | 42.64× | 25.27% | 94.5% | 0.72 | −90.5% |
| Buy & hold SPY | 7.90× | 13.21% | 17.2% | 0.81 | −33.7% |

18 entradas, 38.9% de aciertos, 72.3% del tiempo en mercado. El timing
mejoró el múltiplo pero no el Sharpe, y el drawdown siguió siendo brutal.
El sitio permite variar coste (0–50 pb) y umbral de calma (3–8%) sobre una
rejilla de 25 backtests precalculados, ver todas las operaciones, el decay
del 3x y la rotación sectorial XLP vs XLK (1998–2026).

## Cómo ejecutar

```bash
python3 -m venv .venv
.venv/bin/pip install pandas numpy matplotlib yfinance
.venv/bin/python strategies/soxl_timing.py --refresh   # regenera docs/soxl-data.js
.venv/bin/python strategies/sector_rotation.py          # regenera docs/sector-data.js
.venv/bin/python tests/test_soxl_timing.py              # tests
# sitio: abrir docs/index.html o servir docs/ con cualquier servidor estático
```

Ver `AUDIT.md` para comandos exactos, fuente, corte y límites conocidos.

| Folder | Focus |
|---|---|
| `strategies/` | Systematic strategies and honest backtests |
| `risk/` | Volatility, drawdown, VaR, options |
| `macro/` | Inflation, rates, Banxico / Fed |
| `docs/` | Interactive site (GitHub Pages) |
| `tests/` | Signal-logic + sanity tests |

Specialist analyst definitions live in `agents/`, including an editor/QA
agent that verifies every figure before publication. Nothing is published
without human approval.

**Disclaimer:** analysis and education only — not investment advice.
SOXL is a 3x daily leveraged ETF; leveraged-ETF decay applies.
