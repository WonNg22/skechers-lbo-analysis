"""Historical case. Money and shares in millions. Run with Python 3.10+."""
from pathlib import Path
import json, random, math, itertools, csv, statistics

ROOT = Path(__file__).resolve().parent
d = json.loads((ROOT/'inputs.json').read_text())
shares = d['classA'] + d['classB']
debt = d['short'] + d['current'] + d['long']
minority = d['nci'] + d['redeemable']
liquid = d['cash'] + d['investments']
ebitda = d['ebit'] + d['da']
wc = (d['ar'] + d['inventory'] - d['ap']) / d['sales']
da = d['da'] / d['sales']
equity = shares * d['offer']
ev = equity + debt + minority - liquid
fixed = debt + minority - liquid + d['reserve']
fields = ['Sales','EBITDA','D&A','EBIT','Interest','Cash tax','Capex','Δ NWC',
          'After-interest FCF','Opening debt','Repayment','Closing debt','Excess cash','Coverage (x)','Senior close','Junior close','Debt / EBITDA','Unlevered FCF']

def underwrite(g=6, margin=13, leverage=4.5, rate=8, capex=4, multiple=8.5, tariff=0):
    """Growth, year-five EBITDA margin, interest and capex are percentage points."""
    opening = balance = ebitda * leverage
    junior = min(opening,d["junior"]*ebitda)
    senior_cost = rate/100-d["spread"]*junior/opening if opening else 0
    sponsor = equity * (1+d['fee']) + fixed - opening
    if sponsor <= 0:
        raise ValueError('Entry needs positive equity')
    sales, cash, rows = d['sales'], 0, []
    for t in range(1,6):
        change = sales*g/100
        sales += change
        m = (1-t/5)*ebitda/d['sales'] + t/5*margin/100
        op = sales*(m-tariff/100)
        depreciation = sales*da
        ebit = op-depreciation
        interest = balance*senior_cost+junior*d["spread"]
        tax = max(0, ebit-interest)*d['tax']
        spend = sales*capex/100
        flow = op-interest-tax-spend-change*wc
        # A negative cash balance is an unfinanced shortfall. Exclude such paths.
        payment = min(balance,max(0,cash+flow))
        cash += flow-payment
        junior = min(junior,balance-payment)
        rows.append([sales,op,depreciation,ebit,interest,tax,spend,change*wc,
                     flow,balance,payment,balance-payment,cash,op/interest if interest else None,
                     balance-payment-junior,junior,(balance-payment)/op,
                     op-max(0,ebit)*d["tax"]-spend-change*wc])
        balance -= payment
    exit_equity = max(0,op*multiple-balance+cash)
    moic = exit_equity/sponsor
    factor = (1+d['target'])**5
    ceiling = (exit_equity/factor+opening-fixed)/(shares*(1+d['fee']))
    required = (sponsor*factor+balance-cash)/op
    return dict(rows=rows, sponsor=sponsor, irr=100*(moic**.2-1), moic=moic,
                bid=ceiling, required=required, exit=exit_equity,
                gap=max(0,-min(row[12] for row in rows)))

grid = [[2,6,10],[11,13,15],[3.5,4.5,5.5],[6,8,10],[3,4,5],[7,8.5,10]]

def simulate(n=10000,seed=42,save=False):
    rng = random.Random(seed)
    returns = []
    results = []
    gaps = 0
    for _ in range(n):
        z = rng.gauss(0,1)
        g = min(16,max(-4,6+3*z))
        m = min(19,max(7,13+1.5*(.4*z+math.sqrt(.84)*rng.gauss(0,1))))
        r = underwrite(g,m,4.5,rng.triangular(6,10,8),rng.triangular(3,5,4),
                       rng.triangular(6,11,8.5))
        peak=max(v[16] for v in r['rows'])
        floor=min(v[13] for v in r['rows'] if v[13] is not None)
        results.append([g,m,r["gap"],peak,floor,int(peak>d["lev_limit"] or floor<d["cover_limit"]),
                        None if r["gap"] else r["irr"]])
        if r['gap']:
            gaps += 1
        else:
            returns.append(r['irr'])
    if save:
        with (ROOT/'output/credit.csv').open('w',newline='') as f:
            w=csv.writer(f)
            w.writerow(['growth_pct','terminal_margin_pct','gap_m','max_debt_ebitda',
                        'min_coverage','credit_flag','funded_irr_pct'])
            w.writerows(results)
    cuts = statistics.quantiles(returns,n=100,method='inclusive')
    return dict(n=n,gaps=gaps,flags=sum(v[5] for v in results),p10=cuts[9],median=cuts[49],p90=cuts[89],
                hit=100*sum(x>=100*d['target'] for x in returns)/n,
                bins=[sum(a<=x<b for x in returns) for a,b in
                      zip([-math.inf,0,5,10,15,20,25,30],[0,5,10,15,20,25,30,math.inf])])

def build():
    cases = {}
    with (ROOT/'output/scenarios.csv').open('w',newline='') as f:
        w = csv.writer(f)
        w.writerow(['growth_pct','margin_pct','debt_x','rate_pct','capex_pct','exit_x',
                    'funding_gap_m','irr_pct','moic','max_bid_usd'])
        for idx in itertools.product(range(3),repeat=6):
            args = [a[i] for a,i in zip(grid,idx)]
            r = underwrite(*args)
            w.writerow([*args,r['gap'],*(['']*3 if r['gap'] else [r['irr'],r['moic'],r['bid']])])
            cases[''.join(map(str,idx))] = r
    with (ROOT/'output/base.csv').open('w',newline='') as f:
        w = csv.writer(f)
        w.writerow(['Year',*fields])
        w.writerows([i,*row] for i,row in enumerate(underwrite()['rows'],1))
    payload = dict(d=d,grid=grid,cases=cases,mc=simulate(save=True),fields=fields,ev=ev,
                   equity=equity,debt=debt,minority=minority,liquid=liquid,ebitda=ebitda)
    page = (ROOT/'template.html').read_text().replace('/*PAYLOAD*/', json.dumps(payload,allow_nan=False))
    (ROOT/'output/Skechers.html').write_text(page)
if __name__ == '__main__':
    build()
