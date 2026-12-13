#!/usr/bin/env python3
"""Tests ola 22: rotación laboral JOLTS, amplitud de la inflación,
infraestructura PAVE/IGF ante tipos, momentum MTUM contra calidad
QUAL en vivo.
Uso: .venv/bin/python tests/test_wave22.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import labor_turnover_jolts as jt
import inflation_breadth as ib
import infrastructure_rates as ip
import momentum_quality_live as mq

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("JOLTS sintético: ratio, churn y buckets 3,5/3,9/4,3",
      jt.hires_per_layoff(5365, 1567) == 3.42
      and jt.churn_rate(3.4, 1.0) == 4.4
      and jt.bucket_of(3.4) == "Fría (<3,5%)"
      and jt.bucket_of(3.5) == "Normal (3,5–3,9%)"
      and jt.bucket_of(3.9) == "Caliente (3,9–4,3%)"
      and jt.bucket_of(4.3) == "Fiebre (>4,3%)")
check("amplitud sintética: 6/8 >3% = 75% y buckets 25/50/75",
      ib.breadth_share([14.07, 5.72, 4.25, 3.78, 3.64, 3.25,
                        2.23, 1.62]) == 75.0
      and ib.bucket_of(12.5) == "Estrecha (<25%)"
      and ib.bucket_of(25) == "Moderada (25–50%)"
      and ib.bucket_of(50) == "Amplia (50–74%)"
      and ib.bucket_of(75) == "Generalizada (≥75%)")
check("beta sintética PAVE: retorno = 0,31 x Δ10a",
      ip.slope_to(pd.Series([0.31, -0.62, 0.93, -1.24]),
                  pd.Series([1.0, -2.0, 3.0, -4.0])) == 0.31
      and ip.implied_return(-2.335, 1) == -2.33
      and ip.implied_return(-1.918, -0.5) == 0.96
      and ip.bucket_of(-0.3) == "10a cae >0,25 pp"
      and ip.bucket_of(0.3) == "10a sube >0,25 pp")
check("mezcla MTUM sintética: 50/50 de +10% y 0% = +5% mensual",
      mq.mix_stats(pd.DataFrame({"MTUM": [10.0], "QUAL": [0.0]}),
                   50)["multiple"] == 1.05
      and mq.beta_to(pd.Series([2.0, -4.0]),
                     pd.Series([1.0, -2.0])) == 2.0)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

j = load("jolts_summary.json")
check("JOLTS 5365k contrata (3,4%, p31,5), 1567k despide (1,0%)",
      j["current"]["hires_k"] == 5365
      and j["current"]["hires_rate_pct"] == 3.4
      and j["current"]["hires_rate_percentile"] == 31.5
      and j["current"]["layoffs_k"] == 1567
      and j["current"]["layoff_rate_pct"] == 1.0
      and j["current"]["hires_per_layoff"] == 3.42
      and j["current"]["asof"] == "2026-10-31"
      and j["current"]["unrate_latest_pct"] == 4.0)
check("contratación fría no ordena paro; caliente concentra recesión",
      j["buckets"][0]["unrate_chg6_median_pp"] == -0.3
      and j["buckets"][0]["recession_share_pct"] == 11.8
      and j["buckets"][2]["recession_share_pct"] == 31.6
      and sum(b["months"] for b in j["buckets"]) == 297
      and j["current"]["corr_hires_dunrate6"] == -0.057
      and j["scenario_grid"][2]["bucket"] == "Fría (<3,5%)")

b = load("breadth_summary.json")
check("amplitud 6/8 >3% (75%, p97,5), IPC 3,73%, trimmed 2,37%",
      b["current"]["components_above_3"] == 6
      and b["current"]["breadth3_pct"] == 75.0
      and b["current"]["breadth3_percentile"] == 97.5
      and b["current"]["headline_pct"] == 3.73
      and b["current"]["core_pct"] == 2.93
      and b["current"]["trimmed_pct"] == 2.37
      and b["current"]["median_cpi_pct"] == 3.49
      and b["current"]["asof"] == "2026-11-30")
check("amplitud generalizada precede bajada del IPC (reversión)",
      b["buckets"][3]["cpi_fwd12_median_pct"] == 3.2
      and b["buckets"][3]["cpi_chg12_median_pp"] == -3.47
      and b["buckets"][0]["cpi_fwd12_median_pct"] == 1.75
      and sum(x["months"] for x in b["buckets"]) == 380
      and b["current"]["corr_breadth_cpi_chg12"] == -0.47
      and b["components"][0]["component"] == "Energía"
      and b["components"][0]["yoy_pct"] == 14.07
      and b["scenario_grid"][-1]["bucket"] == "Generalizada (≥75%)")

i = load("infra_summary.json")
check("PAVE 3,776x CAGR 14,73% vs IGF 2,07x 7,82% vs SPY 14,18%",
      i["current"]["pave"]["multiple"] == 3.776
      and i["current"]["pave"]["cagr_pct"] == 14.73
      and i["current"]["igf"]["multiple"] == 2.07
      and i["current"]["spy"]["cagr_pct"] == 14.18
      and i["current"]["months"] == 116
      and i["current"]["start"] == "2017-03-08"
      and i["current"]["y10_pct"] == 4.97)
check("beta PAVE +0,31 completa, -1,918 rodante; IGF -2,335",
      i["current"]["beta_pave_10"] == 0.31
      and i["current"]["beta_roll36"] == -1.918
      and i["current"]["beta_igf_10"] == -2.335
      and i["current"]["beta_tlt_10"] == -14.301
      and i["current"]["corr_pave_spy"] == 0.86
      and sum(x["months"] for x in i["buckets"]) == 116
      and i["eras"][2]["beta_pave_10"] == -4.028
      and i["current"]["igf_long"]["max_dd_monthly_pct"] == -53.2
      and i["scenario_grid"][-1]["igf_implied_beta_pct"] == -2.33)

m = load("momqual_summary.json")
check("MTUM 5,573x CAGR 13,75% vs QUAL 5,262x 13,26% desde 2013-07",
      m["current"]["mtum"]["multiple"] == 5.573
      and m["current"]["mtum"]["cagr_pct"] == 13.75
      and m["current"]["qual"]["multiple"] == 5.262
      and m["current"]["qual"]["cagr_pct"] == 13.26
      and m["current"]["spy"]["cagr_pct"] == 13.53
      and m["current"]["months"] == 160
      and m["current"]["start"] == "2013-07-18")
check("misma beta, distinto nombre: corr 0,818, betas ~1,0",
      m["current"]["corr_mtum_qual"] == 0.818
      and m["current"]["beta_mtum_spy"] == 0.998
      and m["current"]["beta_qual_spy"] == 0.99
      and m["current"]["excess36_pct"] == 11.32
      and m["current"]["mtum_capture"]["down_capture"] == 0.873
      and m["scenario_grid"][5]["cagr_pct"] == 13.64
      and m["eras"][2]["mtum_pct"] == 86.0
      and m["eras"][2]["qual_pct"] == 86.0)

# notebooks ola 22
for nb_name in ("jolts_y_amplitud_inflacion.ipynb",
                "infraestructura_y_momentum_calidad.ipynb"):
    nb = json.loads((ROOT / "notebooks" / nb_name).read_text())
    code = ["\n".join(c_["source"]) for c_ in nb["cells"]
            if c_["cell_type"] == "code"]
    check(f"notebook {nb_name}: sin outputs guardados",
          all(not c_.get("outputs") for c_ in nb["cells"]
              if c_["cell_type"] == "code"))
    ns = {}
    try:
        for src in code:
            exec(compile(src, nb_name, "exec"), ns)
        ok = True
    except Exception as ex:  # noqa: BLE001
        ok = False
        print("  error notebook:", ex)
    check(f"notebook {nb_name}: celdas ejecutan contra outputs/", ok)

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 22: todo OK")
sys.exit(1 if FAIL else 0)
