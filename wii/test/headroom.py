"""Compare identical paced and offline routes. Keep processing time, full
throughput and visible frame intervals separate. No change to the game clock.
"""
from pathlib import Path
from collections import defaultdict
import argparse
import csv
from sweep import table, out, names

routes=('Sweep','Long','Extra','Risk','Pier')

def index(capacity, route):
    with (out/(capacity+route+'-capacity.csv')).open() as f:
        return {int(v['id']):v for v in csv.DictReader(f)}

def compare(old, new, capacity):
    stages={k:v for k,v in names().items() if k>=256}
    totals=defaultdict(list)
    for route in routes:
        a,b,c=table(old+route),table(new+route),index(capacity,route)
        if not (a.keys()==b.keys()==c.keys()):
            raise ValueError(('Different maps',route,a.keys()^b.keys(),b.keys()^c.keys()))
        for k in b:
            if k not in stages:continue
            n=int(a[k]['n'])
            if not n or any(int(row['n'])!=n or row['name']!=stages[k] for row in (a[k],b[k],c[k])):
                raise ValueError((route,k,'different test windows'))
            if not (0<=int(c[k]['over60'])<=int(c[k]['over75'])<=n):
                raise ValueError((route,k,'invalid throughput counters'))
            totals[k].append((route,n,a[k],b[k],c[k]))
    if totals.keys()!=stages.keys():raise ValueError('Missing map')
    result={}
    for k,group in sorted(totals.items()):
        n=sum(x[1] for x in group)
        def mean(col,field):
            return sum(x[1]*float(x[col][field]) for x in group)/n
        def count(col,field):
            return sum(int(x[col][field]) for x in group)
        work=mean(3,'work_ms')
        full=mean(4,'mean_ms')
        result[k]=dict(id=f'0x{k:03X}',mapa=stages[k],muestras=n,
            trabajo_anterior_ms=mean(2,'work_ms'),trabajo_actual_ms=work,
            sobre_16_67_antes=count(2,'work_over_60hz'),sobre_16_67_ahora=count(3,'work_over_60hz'),
            sobre_16_antes=count(2,'work_over_16ms'),sobre_16_ahora=count(3,'work_over_16ms'),
            fps_con_sincronia=min(60000/1001,1000/mean(3,'mean_ms')),
            ms_sin_espera=full,fps_sin_espera=1000/full,
            media_al_menos_75=int(full<=1000/75),
            intervalos_sin_espera_sobre_13_33=count(4,'over75'),
            intervalos_sin_espera_sobre_16_67=count(4,'over60'),
            peor_intervalo_sin_espera_ms=max(float(x[4]['max_ms']) for x in group))
    return result

def write(rows,tag):
    with (out/(tag+'Summary.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=next(iter(rows.values())).keys())
        w.writeheader()
        for row in rows.values():
            w.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in row.items()})
    n=sum(v['muestras'] for v in rows.values())
    for field in ('sobre_16_67_antes','sobre_16_67_ahora','sobre_16_antes','sobre_16_ahora',
                  'intervalos_sin_espera_sobre_13_33','intervalos_sin_espera_sobre_16_67'):
        late=sum(v[field] for v in rows.values())
        clear=sum(v[field]==0 for v in rows.values())
        print(field,clear,'maps clear,',late,'of',n,'over')
    reaches=sum(v['media_al_menos_75'] for v in rows.values())
    print(reaches,'maps average at least 75 FPS offline')
    for v in rows.values():
        if not v['media_al_menos_75'] or v['sobre_16_67_ahora']:
            print(v['id'],round(v['fps_sin_espera'],2),v['sobre_16_67_ahora'],v['mapa'])
    return reaches

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('previous')
    p.add_argument('current')
    p.add_argument('capacity')
    p.add_argument('--require75',action='store_true',help='Exit nonzero if any map averages less than 75 offline')
    args=p.parse_args()
    rows=compare(args.previous,args.current,args.capacity)
    reached=write(rows,args.current)
    if args.require75 and reached<len(rows):raise SystemExit(1)
