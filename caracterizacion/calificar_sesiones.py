"""Calificación experimental relativa por plaza y horizonte, sin puntuación global."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

H = (5, 10, 15, 30, 60, 120)
METRICAS = ('magnitud', 'retroceso', 'continuidad', 'frecuencia')

def medir(v, a, b, r, a50, b50):
    d,m,kden,sg,L,Lmin,mi,ms=v.T
    nz=d>0
    k=np.divide(d.astype(float)**2,kden,out=np.zeros(len(d)),where=nz)
    grande=nz & (d>=a)
    bueno=grande & (m<=b)
    n=len(d); q=int(grande.sum()); j=int(bueno.sum())
    cond=lambda z: int(z.sum())/q if q else None
    return dict(n=n,n_magnitud=q,n_conjunto=j,
        magnitud=q/n,retroceso=j/q if q else None,
        continuidad=cond(grande & (k>=r)),frecuencia=j/n,
        frecuencia_con_k=int((bueno & (k>=r)).sum())/n,
        frecuencia_cota_inf=int((grande & (ms<=b)).sum())/n,
        frecuencia_cota_sup=int((grande & (mi<=b)).sum())/n,
        frecuencia_a50=int((nz & (d>=a50) & (m<=b)).sum())/n,
        frecuencia_b50=int((grande & (m<=b50)).sum())/n)

def percentil(x, ref):
    if x is None or not len(ref): return None
    return 50*(np.searchsorted(ref,x,'left')+np.searchsorted(ref,x,'right'))/len(ref)

def calcular(carpeta):
    man=json.loads((carpeta/'manifiesto.json').read_text(encoding='utf-8'))
    if man['periodo']!='2016–2024' or man['campos_npz']!=['d','m','k_den','signo','longitud','longitud_min_ohlc','m_inf','m_sup']:
        raise ValueError('Manifiesto incompatible')
    rej=man['rejilla_calibracion_2016_2019'];rows=[];ids=set()
    for y in range(2016,2025):
        with np.load(carpeta/f'ventanas_{y}.npz',allow_pickle=False) as z:
            claves=[tuple(map(str,row)) for row in z['ids']]
            if len(set(claves))!=len(claves) or ids.intersection(claves) or any(int(f[:4])!=y for f,p in claves):
                raise ValueError('IDs incompatibles')
            ids.update(claves)
            for h in H:
                R=rej[str(h)];a=R['d_ticks'][-1];b=R['m_ticks'][0];r=R['k'][len(R['k'])//2]
                V=z[f'h{h}']
                if V.shape!=(len(claves),541-h,8): raise ValueError('Dimensión inesperada')
                for (f,p),v in zip(claves,V):
                    row=medir(v,a,b,r,R['d_ticks'][len(R['d_ticks'])//2],R['m_ticks'][len(R['m_ticks'])//2])
                    rows.append(dict(fecha=f,sesion=p,h=h,periodo='referencia' if y<=2019 else 'evaluacion_retrospectiva',a_pips=a/10,b_pips=b/10,r=r,**row))
    if len(ids)!=man['sesiones']: raise ValueError('Sesiones incompletas')
    # Control independiente del cálculo de frecuencia frente al CSV de perfiles v1.
    ref={}
    with (carpeta/'comparacion_perfiles.csv').open(encoding='utf-8',newline='') as f:
        for r in csv.DictReader(f):
            h=int(r['h'])
            if h not in H: continue
            R=rej[str(h)]
            if float(r['r'])==1 and round(float(r['a_pips'])*10)==R['d_ticks'][-1] and round(float(r['b_pips'])*10)==R['m_ticks'][0]:
                ref[(r['periodo'],r['sesion'],h)]=float(r['media_fraccion'])
    grupos={}
    for row in rows:
        k=(row['sesion'],row['h']);grupos.setdefault(k,[]).append(row)
    for (p,h),g in grupos.items():
        for periodo,nombre in [('referencia','2016–2019'),('evaluacion_retrospectiva','2020–2024')]:
            obs=np.mean([r['frecuencia'] for r in g if r['periodo']==periodo])
            if abs(obs-ref[(nombre,p,h)])>1e-10: raise ValueError('Frecuencia no coincide con v1')
        cal=[r for r in g if r['periodo']=='referencia']
        for m in METRICAS:
            base=np.sort([r[m] for r in cal if r[m] is not None])
            for r in g:
                r['p_'+m]=percentil(r[m],base)
                r['n_ref_'+m]=len(base)
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--perfiles',type=Path,required=True);p.add_argument('--salida',type=Path,required=True);a=p.parse_args()
    rows=calcular(a.perfiles)
    a.salida.parent.mkdir(parents=True,exist_ok=True)
    with a.salida.open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(dict(sesiones=len(rows)//len(H),filas=len(rows),horizontes=H,referencia='2016–2019 por plaza y horizonte',comparaciones_v1=36),ensure_ascii=False))

if __name__=='__main__': main()
