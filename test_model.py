import unittest
from model import underwrite, simulate, grid, itertools, d, equity, debt, minority, liquid, shares, fixed

class ModelTests(unittest.TestCase):
    def test_grid(self):
        for args in itertools.product(*grid):
            r = underwrite(*args)
            rows = r['rows']
            self.assertAlmostEqual(r['sponsor']+rows[0][9]+liquid-d['reserve'],
                                   equity*(1+d['fee'])+debt+minority)
            cash = 0
            for row in rows:
                self.assertAlmostEqual(row[9]-row[10],row[11])
                self.assertGreaterEqual(row[11],0)
                self.assertAlmostEqual(cash+row[8]-row[10],row[12])
                cash = row[12]
            if r['gap']:
                continue
            check = r['bid']*shares*(1+d['fee'])+fixed-rows[0][9]
            self.assertAlmostEqual(check*(1+d['target'])**5,r['exit'])
            self.assertAlmostEqual(underwrite(*args[:-1],r['required'])['irr'],100*d['target'])
    def test_base(self):
        self.assertAlmostEqual(underwrite()['irr'],15.710984,places=5)
    def test_capex(self):
        self.assertLess(underwrite(capex=5)['irr'],underwrite()['irr'])
    def test_funding(self):
        self.assertGreater(underwrite(10,11,5.5,10,5,7)['gap'],0)
    def test_simulation(self):
        a = simulate()
        self.assertEqual(sum(a['bins'])+a['gaps'],a['n'])
        self.assertEqual(a,simulate())

class ResearchTests(unittest.TestCase):
    def test_reverse(self):
        from research import reverse, dcf
        self.assertAlmostEqual(dcf(underwrite(margin=reverse())['rows'])[0],63)
        with self.assertRaises(ValueError):
            dcf(underwrite()['rows'],.025,.025)
    def test_sec_selection(self):
        from pipeline import audit
        fact=dict(start='2024-01-01',end='2024-12-31',filed='2025-02-01',form='10-K',val=904257000,accn='demo')
        facts={'OperatingIncomeLoss':{'units':{'USD':[fact,dict(fact,filed='2025-06-01',val=0)]}}}
        rows=audit(facts)
        self.assertEqual(sum(row[5]=='OK' for row in rows),1)
        self.assertEqual(sum(row[5]=='MISSING' for row in rows),29)
    def test_tranches(self):
        for row in underwrite()['rows']:
            self.assertAlmostEqual(row[14]+row[15],row[11])
            if row[14]>0:self.assertAlmostEqual(row[15],1115.756)
    def test_joint_stress(self):
        r=underwrite(tariff=1.5,rate=10)
        self.assertGreater(r['gap'],12)
        self.assertGreater(min(x[13] for x in r['rows']),2)
    def test_cash_timing(self):
        from research import mg
        carry=underwrite()['rows'][0][4]*.75
        self.assertLess(mg[0]['ufcf']-carry,0)
        self.assertGreater(358-.75*carry,0)
