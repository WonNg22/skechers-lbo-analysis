"""Reconcile the formula caches in the saved Excel file with Python."""
import sys, zipfile, xml.etree.ElementTree as ET, math
from pathlib import Path
from research import underwrite, dcf, ROOT, report

def verify(path):
    n=0
    with zipfile.ZipFile(path) as z:
        sheets={}
        for j in range(1,15):
            root=ET.fromstring(z.read(f'xl/worksheets/sheet{j}.xml'))
            sheets[j]={}
            for cell in root.findall('.//{*}c'):
                assert cell.get('t')!='e',(j,cell.get('r'))
                if cell.find('{*}f') is not None:
                    n+=1
                    sheets[j][cell.get('r')]=cell.findtext('{*}v')
    scenario=sheets[1]['C6']
    params={'Base':(), 'Downside':(2,11,4.5,8,4,7), 'Upside':(10,15,4.5,8,4,10)}
    result=underwrite(*params[scenario])
    checks=0
    def check(j,addr,v):
        nonlocal checks
        actual=float(sheets[j][addr])
        assert math.isclose(actual,v,abs_tol=1e-6),(j,addr,actual,v)
        checks+=1
    for col,row in zip('CDEFG',result['rows']):
        for sheet,num,index in [(5,6,0),(5,8,1),(5,9,2),(5,10,3),(6,8,4),(6,9,5),
                    (5,11,6),(5,13,7),(6,10,8),(6,15,10),(6,18,11),(6,19,12),
                    (6,21,13),(6,16,14),(6,17,15),(6,20,16),(5,15,17)]:
            check(sheet,col+str(num),row[index])
        check(7,col+'30',0)
        check(7,col+'31',0)
    for addr,v in [('C8',result['irr']/100),('C10',result['moic']),('C11',result['bid']),
                   ('C12',result['required']),('C14',dcf(result['rows'])[0]),('C22',0)]:
        check(1,addr,v)
    check(12,'E9',result['irr']/100)
    check(12,'E18',dcf(result['rows'])[0])
    if scenario=='Base':
        q=report()
        for key,addr in [('reverse','C15'),('trading','C16'),('precedent','C17')]:
            check(1,addr,q[key]/(100 if key=='reverse' else 1))
        for j,v in enumerate(q['bridge'],18):
            check(8,'C'+str(j),v)
    print(f'{scenario}: {n} formulas, {checks} checks passed')
if __name__=='__main__':
    for p in sys.argv[1:] or [ROOT/'output/Skechers.xlsx']: verify(p)
