import unittest,csv
from model import ROOT, simulate
class CreditTests(unittest.TestCase):
    def test_screen(self):
        if not (ROOT/"output/credit.csv").exists():
            simulate(save=True)
        with (ROOT/'output/credit.csv').open() as f:
            rows=list(csv.DictReader(f))
        gaps=[a for a in rows if float(a['gap_m'])>0]
        self.assertEqual(len(rows),10000)
        self.assertEqual(len(gaps),94)
        self.assertEqual(sum(a['credit_flag']=='0' for a in gaps),64)
        self.assertTrue(all(not a['funded_irr_pct'] for a in gaps))
