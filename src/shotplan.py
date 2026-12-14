"""60 Hz flight schedule. Non-overlapping 2s recovery units with a five-frame temporal runway on isolated restart."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def make():
    (ROOT/'qa').mkdir(exist_ok=True)
    b=[];units=[]
    for i in range(0,118,2):
        if i<2: ns=22
        elif i<8: ns=32
        elif i<14: ns=22
        elif i<32: ns=18
        elif i<36: ns=20
        elif i<46:ns=34
        elif i<58:ns=18
        elif i<64:ns=28
        elif i<72:ns=36
        elif i<78:ns=20
        elif i<86:ns=32
        elif i<94:ns=18
        elif i<100:ns=20
        elif i<106:ns=28
        elif i<114:ns=48
        else:ns=32
        sp=round(ns*.766/2)*2
        a=i*60;b0=a+120;name='w%04d'%a
        b.append(f'{a} {b0} {ns} {sp} {name}')
        units.append(dict(start=a,stop=b0,fpv=ns,sphere=sp,key=name))
    header='3840 1 1 1 5 15 0.887 2\n'
    for name,rows in [('full',b),('first',b[:2]),('rest',b[2:])]:
        (ROOT/'qa'/f'{name}.txt').write_text(header+'\n'.join(rows)+'\n',encoding='ascii')
    (ROOT/'qa'/'shots.json').write_text(json.dumps(units,indent=1),'utf8')
    print(len(b),'segments',sum(u['fpv'] for u in units)/len(b),sum(u['sphere']for u in units)/len(b))
if __name__=='__main__':make()
