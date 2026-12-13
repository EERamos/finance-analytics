"""FIBRA fair-value explainer data. Education only, not investment advice.

Real public data only:
- Prices and distributions: Yahoo Finance via yfinance (unadjusted Close,
  split-adjusted by Yahoo; distributions as reported by Yahoo).
- Occupancy: manually verified from each FIBRA's 3Q26 public report/release
  (see OCCUPANCY below, with source + date). Not fetched automatically;
  re-verify before republishing after a new quarter.
- NAV per CBFI is NOT included: not verified homogeneously for the four
  names from a public source for this page.
- The "implied cap-rate proxy" is distributions (TTM) / price. It is the
  distribution yield, NOT a property cap rate (NOI / property value):
  distributions are after debt service, expenses, capex and retentions.
"""
import json
import pathlib

import pandas as pd
import yfinance as yf

TICKERS = {
    "FIBRAPL14.MX": "Fibra Prologis (industrial)",
    "FUNO11.MX": "Fibra Uno (diversificada)",
    "FMTY14.MX": "Fibra Monterrey (industrial/oficinas/comercial)",
    "DANHOS13.MX": "Fibra Danhos (comercial/oficinas/industrial)",
}

# Occupancy at 30-Sep-2026 (3Q26), verified 2026-12-13 from public sources.
# Definitions differ by issuer; the page says so and does not rank them.
OCCUPANCY = {
    "FIBRAPL14.MX": {
        "pct": 96.5, "period": "3T26 (30-sep-2026)",
        "definition": "ocupación al final del periodo (promedio del trimestre: 95.1%)",
        "rent_note": "renta neta efectiva en renovaciones +36.2% en 3T26",
        "source": "FIBRA Prologis, resultados 3T26 vía PRNewswire, 21-oct-2026",
        "url": "https://www.prnewswire.com/mx/comunicados-de-prensa/fibra-prologis-anuncia-sus-resultados-financieros-del-tercer-trimestre-de-2026-302916116.html",
    },
    "FUNO11.MX": {
        "pct": 95.6, "period": "3T26 (30-sep-2026)",
        "definition": "ocupación del portafolio operativo al cierre (industrial 97.8%, comercial 94.1%, oficinas 79.7%)",
        "rent_note": None,
        "source": "Fibra Uno, resultados 3T26, 28-oct-2026 (funo.mx)",
        "url": "https://funo.mx/site_media/uploads/documentos/documento-uKwld-1794333463.pdf",
    },
    "FMTY14.MX": {
        "pct": 93.9, "period": "3T26 (30-sep-2026)",
        "definition": "tasa de ocupación calculada por área bruta rentable (ABR), portafolio consolidado incl. Fibra Macquarie",
        "rent_note": None,
        "source": "Fibra Mty, resultados 3T26, 30-oct-2026 (comunicado reproducido por EmpreFinanzas; corroborado por Monex 30-oct-2026)",
        "url": "https://emprefinanzas.com.mx/2026/10/30/fibra-mty-avanza-simultaneamente-en-tres-frentes-estrategicos-comercializacion-de-espacios-reciclaje-de-activos-y-unificacion-con-fibra-macquarie/",
    },
    "DANHOS13.MX": {
        "pct": 90.2, "period": "3T26 (30-sep-2026)",
        "definition": "ocupación del portafolio en operación (mismas propiedades: 93.0%)",
        "rent_note": "lease spread +8.4% en renovaciones del portafolio en operación, 3T26",
        "source": "Fibra Danhos, Reporte Trimestral 3T26 ante la BMV, 9-nov-2026",
        "url": "https://bmv.com.mx/docs-pub/indrpfn/indrpfn_1603012_2026-03_1.pdf",
    },
}

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "fibras-valor-justo-data.js"


def naive(s):
    s = s.copy()
    s.index = pd.to_datetime(s.index).tz_localize(None).normalize()
    return s[~s.index.duplicated(keep="last")].sort_index()


rows, yield_series, dates_ref = {}, {}, None
for t, label in TICKERS.items():
    tk = yf.Ticker(t)
    hist = tk.history(period="max", auto_adjust=False)
    assert len(hist) > 1000, f"{t}: price history too short ({len(hist)})"
    close = naive(hist["Close"].dropna())
    div = naive(tk.dividends.dropna())
    assert len(div) >= 20, f"{t}: distribution history too short ({len(div)})"

    cutoff, price = close.index.max(), float(close.iloc[-1])
    ttm = div[(div.index > cutoff - pd.Timedelta(days=365)) & (div.index <= cutoff)]
    assert len(ttm) >= 4, f"{t}: only {len(ttm)} distributions in TTM window"
    dist_ttm = float(ttm.sum())
    yield_pct = dist_ttm / price * 100

    # Monthly TTM yield history: TTM distributions / month-end close.
    monthly = close.resample("ME").last().dropna()
    if monthly.index[-1] > cutoff:  # partial current month: label with cutoff, not month-end
        monthly.index = monthly.index[:-1].append(pd.DatetimeIndex([cutoff]))
    cum = div.cumsum()

    def ttm_at(dt):
        a = cum[cum.index <= dt]
        b = cum[cum.index <= dt - pd.Timedelta(days=365)]
        return float((a.iloc[-1] if len(a) else 0) - (b.iloc[-1] if len(b) else 0))

    yhist = pd.Series({dt: ttm_at(dt) / p * 100 for dt, p in monthly.items()})
    # 5y window only: Yahoo has gaps in FMTY distributions before 2020.
    y5 = yhist[yhist.index > cutoff - pd.Timedelta(days=5 * 365)]
    p5 = close[close.index > cutoff - pd.Timedelta(days=5 * 365)]
    p52 = close[close.index > cutoff - pd.Timedelta(days=365)]
    med_y5 = float(y5.median())

    rows[t] = {
        "label": label,
        "price": round(price, 2),
        "price_date": str(cutoff.date()),
        "dist_ttm": round(dist_ttm, 4),
        "dist_ttm_n": int(len(ttm)),
        "dist_ttm_detail": [[str(d.date()), round(float(v), 4)] for d, v in ttm.items()],
        # Distribution yield == implied cap-rate PROXY (same arithmetic).
        "yield_ttm_pct": round(yield_pct, 2),
        "yield_median_5y_pct": round(med_y5, 2),
        "yield_pctl_5y": round(float((y5 <= yhist.iloc[-1]).mean() * 100), 1),
        "yield_range_5y_pct": [round(float(y5.min()), 2), round(float(y5.max()), 2)],
        # Mechanical reference only: price if TTM yield equalled its 5y median.
        "price_at_median_yield": round(dist_ttm / (med_y5 / 100), 2),
        "price_pctl_5y": round(float((p5 <= price).mean() * 100), 1),
        "price_median_5y": round(float(p5.median()), 2),
        "high_52w": round(float(p52.max()), 2),
        "low_52w": round(float(p52.min()), 2),
        "vs_high_52w_pct": round((price / float(p52.max()) - 1) * 100, 1),
        "history_start": str(close.index.min().date()),
        "occupancy": OCCUPANCY[t],
    }
    ys = y5.round(2)
    yield_series[t] = ys.tolist()
    dates = [str(d.date()) for d in ys.index]
    if dates_ref is None:
        dates_ref = dates
    assert dates == dates_ref, f"{t}: monthly yield dates misaligned"

cutoffs = {r["price_date"] for r in rows.values()}
assert len(cutoffs) == 1, f"cutoffs differ across tickers: {cutoffs}"

data = {
    "meta": {
        "source": "Precios y distribuciones: Yahoo Finance vía yfinance (cierre sin ajustar por "
                  "distribuciones). Ocupación 3T26: reportes públicos de cada FIBRA, verificada "
                  "manualmente el 2026-12-13 (fuente y fecha por nombre). NAV por CBFI no incluido: "
                  "no verificado de forma homogénea para las cuatro. El proxy de cap rate implícito "
                  "es distribuciones 12m / precio (= yield de distribución), NO el cap rate de los "
                  "inmuebles (NOI / valor de propiedades). Análisis y educación, no asesoramiento.",
        "cutoff": cutoffs.pop(),
    },
    "rows": rows,
    "yield_dates": dates_ref,
    "yield_series": yield_series,
}
OUT.write_text("window.FIBRAS_VALOR_JUSTO_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")
print("cutoff", data["meta"]["cutoff"], "->", OUT.name)
for t, r in rows.items():
    print(t, "price", r["price"], "distTTM", r["dist_ttm"], f"(n={r['dist_ttm_n']})",
          "yield%", r["yield_ttm_pct"], "med5y%", r["yield_median_5y_pct"],
          "yieldPctl5y", r["yield_pctl_5y"], "pricePctl5y", r["price_pctl_5y"],
          "price@medYield", r["price_at_median_yield"], "occ%", r["occupancy"]["pct"])
