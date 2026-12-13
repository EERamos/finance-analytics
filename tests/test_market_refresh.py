import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/"outputs/market_refresh.json").read_text())
        cls.page=(ROOT/"docs/market-refresh.html").read_text()
    def test_sectors(self):
        s=self.d["sectors"]; self.assertEqual(len(s),11)
        self.assertEqual(sorted(r["rank_r3m"] for r in s),list(range(1,12)))
        for r in s: self.assertEqual(r["rank_change"],r["rank_r12m"]-r["rank_r3m"])
    def test_vix(self):
        v=self.d["vix"]; c={x["label"]:x["value"] for x in v["curve"]}
        self.assertAlmostEqual(v["slope_3m_minus_30d"],c["VIX3M"]-c["VIX"],places=2)
        self.assertEqual(v["regime"],"contango" if v["slope_3m_minus_30d"]>0 else "backwardation")
    def test_carry(self):
        m=self.d["mxn_carry"]
        self.assertAlmostEqual(m["carry_minus_spot_12m_pp"],m["diff_pp"]-m["spot_chg_12m_pct"],places=2)
        self.assertLess(m["diff_asof"],self.d["meta"]["cutoff"])  # FRED lag declared
    def test_page(self):
        for x in ["market-refresh-data.js","not investment advice","FRED","cut-off"]:
            self.assertIn(x,self.page)
if __name__=="__main__": unittest.main()
