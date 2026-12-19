from model import *
from pipeline import read, build_db
hist=build_db()
mg=read('management')
peers=read('peers')
deals=read('deals')
wacc=(1-d['wd'])*(d['rf']+d['beta']*d['erp'])+d['wd']*d['kd']*(1-d['tax'])
def value(v):
    return (v-debt-minority+liquid)/shares

def dcf(rows,k=wacc,g=d['perpetuity']):
    if k<=g:
        raise ValueError('Discount rate must exceed growth')
    pv=sum(r[-1]/(1+k)**t for t,r in enumerate(rows,1))
    terminal=rows[-1][-1]*(1+g)/(k-g)/(1+k)**5
    return value(pv+terminal),pv,terminal

def reverse():
    lo,hi=5,25
    for _ in range(60):
        mid=(hi+lo)/2
        if dcf(underwrite(margin=mid)['rows'])[0]<d['offer']: lo=mid
        else: hi=mid
    return mid

def stress():
    for label,params in [('Base',{}),('Downside',dict(g=2,margin=11,multiple=7)),
        ('Upside',dict(g=10,margin=15,multiple=10)),('Tariff proxy, 150 bp',dict(tariff=1.5)),
        ('Rates +200 bp',dict(rate=10)),('Combined',dict(rate=10,tariff=1.5)),
        ('Historical capex',dict(capex=d['capex']/d['sales']*100)),('Margin 15%',dict(margin=15))]:
        a=underwrite(**params)
        yield [label,None if a['gap'] else a['irr'],a['gap'],min(r[13] for r in a['rows']),max(r[16] for r in a['rows'])]

def historical(n=10000):
    # Five resampled years supply a joint shock to growth, margins and reinvestment.
    rng=random.Random(42)
    draws=hist[1:]
    mu=[statistics.mean(x[j] for x in draws) for j in (2,3,4)]
    paths=[]
    for _ in range(n):
        sample=rng.choices(draws,k=5)
        x=[0,0]+[statistics.mean(v[j] for v in sample) for j in (2,3,4)]
        g,m,c=[100*(x[j]-mu[j-2]) for j in (2,3,4)]
        a=underwrite(6+g,13+m,4.5,rng.triangular(6,10,8),4+c,rng.triangular(6,11,8.5))
        paths.append(a['irr'] if not a['gap'] else None)
    return dict(hit=sum(x is not None and x>=20 for x in paths)/n,gaps=paths.count(None),
                growth_sd=statistics.stdev(x[2] for x in draws),margin_sd=statistics.stdev(x[3] for x in draws))

def report():
    a=underwrite()
    rows=a['rows']
    interest=rows[0][4]
    deficits=list(itertools.accumulate(x['ufcf']-interest*(1-d['tax']) for x in mg))
    bridge=[(rows[-1][1]-ebitda)*ev/ebitda,(8.5-ev/ebitda)*rows[-1][1],
            rows[0][9]-rows[-1][11],rows[-1][12],-equity*d['fee']-d['reserve']]
    assert abs(sum(bridge)+a['sponsor']-a['exit'])<1e-6
    return dict(d=d,h=read('history'),mg=mg,peers=peers,deals=deals,
        wacc=wacc,dcf=dcf(rows),reverse=reverse(),stress=list(stress()),historical=historical(),
        mc=simulate(),bridge=bridge,liquidity=deficits,
        trading=value(statistics.median(x['ev25'] for x in peers)*mg[0]['ebitda']),
        precedent=value(statistics.median(x['ltm'] for x in deals)*ebitda),base=a)

if __name__=='__main__':
    r=report()
    (ROOT/'output/research.json').write_text(json.dumps(r,indent=2))
    build()
    print({k:v for k,v in r.items() if k not in ('d','h','mg','peers','deals','base')})
    print({k:v for k,v in r['base'].items() if k!='rows'})
