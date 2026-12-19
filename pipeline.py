"""Build the offline research database. Optional SEC Company Facts cross-check."""
import json, sqlite3, csv, argparse, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def read(name):
    with (ROOT/'data'/f'{name}.csv').open() as f:
        return [{k:v if k in ('company','target','date','buyer') else float(v)
                 for k,v in r.items()} for r in csv.DictReader(f)]

def build_db():
    path=ROOT/'output/research.sqlite'
    path.parent.mkdir(exist_ok=True)
    conn=sqlite3.connect(path)
    with conn:
        for name in ('history','management','peers','deals'):
            rows=read(name)
            cols=','.join(k+(' text' if isinstance(v,str) else ' real')+
                          (' primary key' if i==0 else '') for i,(k,v) in enumerate(rows[0].items()))
            conn.execute('drop table if exists '+name)
            conn.execute(f'create table {name} ({cols})')
            conn.executemany(f'insert into {name} values ('+','.join('?'*len(rows[0]))+')',
                             [tuple(r.values()) for r in rows])
        conn.execute('drop view if exists ratios')
        conn.execute('create view ratios as '+(ROOT/'ratios.sql').read_text())
        result=conn.execute('select * from ratios order by year').fetchall()
        assert len(result)==5
        d=json.loads((ROOT/'inputs.json').read_text())
        for k in ('sales','ebit','da','capex'):
            if read('history')[-1][k]!=d[k]:
                raise ValueError('FY24 mismatch '+k)
    conn.close()
    return result

def audit(facts):
    tags={'sales':['RevenueFromContractWithCustomerExcludingAssessedTax','SalesRevenueNet','Revenues'],
          'cogs':['CostOfRevenue','CostOfGoodsAndServicesSold','CostOfGoodsSold'],
          'ebit':['OperatingIncomeLoss'],'da':['DepreciationDepletionAndAmortization','DepreciationAndAmortization'],
          'capex':['PaymentsToAcquirePropertyPlantAndEquipment'],
          'cfo':['NetCashProvidedByUsedInOperatingActivities']}
    report=[]
    for row in read('history'):
        y=int(row['year'])
        for k,keys in tags.items():
            candidates=[(tag,z) for tag in keys for z in facts.get(tag,{}).get('units',{}).get('USD',[])
                        if z['form']=='10-K' and z['end']==f'{y}-12-31' and
                        z.get('start')==f'{y}-01-01' and z['filed']<'2025-05-05']
            if not candidates:
                report.append([y,k,row[k],None,None,'MISSING',''])
                continue
            tag,z=max(candidates,key=lambda x:x[1]['filed'])
            actual=z['val']/1e6
            report.append([y,k,row[k],actual,tag,'OK' if abs(actual-row[k])<.0005 else 'REVIEW',z['accn']])
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--contact',help='Real name and email for SEC User-Agent')
    p.add_argument('--cache',type=Path)
    a=p.parse_args()
    print('Historical observations',len(build_db()))
    if a.contact or a.cache:
        if a.cache:
            raw=a.cache.read_bytes()
        else:
            if '@' not in a.contact: p.error('Include a contact email')
            req=urllib.request.Request('https://data.sec.gov/api/xbrl/companyfacts/CIK0001065837.json',
                                       headers={'User-Agent':a.contact})
            raw=urllib.request.urlopen(req,timeout=40).read()
            (ROOT/'output/companyfacts.json').write_bytes(raw)
        report=audit(json.loads(raw)['facts']['us-gaap'])
        with (ROOT/'output/sec_audit.csv').open('w',newline='') as f:
            w=csv.writer(f)
            w.writerow(['year','field','snapshot','reported','tag','status','accession'])
            w.writerows(report)
        if any(r[5]!='OK' for r in report): raise SystemExit('Review output/sec_audit.csv')
