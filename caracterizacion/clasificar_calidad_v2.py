"""Clasificación ordinal experimental por consenso de dos ejes V2.
No constituye clases naturales, etiquetas aprobadas ni predicción.
Python 3.11+, sin dependencias externas.
"""
import argparse, csv, hashlib, json
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

H=(5,10,15,30,60,120)
CATS=('alta','media','baja','mixta','indeterminada')
OBJ=('apertura','sesion')

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def rango(x,ref):
    if not ref: raise ValueError('Referencia vacía')
    return F(bisect_left(ref,x)+bisect_right(ref,x),2*len(ref))

def categoria(p,l,u,corte=F(1,3)):
    if not 0<=p<=1 or not 0<=l<=u<=1 or not 0<corte<F(1,2): raise ValueError('Rango inválido')
    def nivel(x): return 0 if x<corte else 2 if x>=1-corte else 1
    a,b,c=map(nivel,(p,l,u))
    if b==c==a: return ('baja','media','alta')[a]
    if a<b or a>c: return 'mixta'
    return 'indeterminada'

def ejes(r,obj):
    if obj=='sesion':
        return F(r['D_pips']),F(r['U_inf_exacto']),F(r['U_sup_exacto'])
    d=F(r['apertura_d_pips'])
    if not d: return d,F(0),F(0)
    return d,d/(d+F(r['apertura_m_sup_pips'])),d/(d+F(r['apertura_m_inf_pips']))

def base(g): return tuple(sorted(x[i] for x in g) for i in (0,2,1))

def posiciones(x,b): return tuple(rango(v,ref) for v,ref in zip(x,b))

def cargar(path,man):
    m=json.loads(man.read_text(encoding='utf-8'))
    if m['periodo']!='2016–2024' or m['sesiones']!=6998 or sha(path)!=m['salida_sha256']: raise ValueError('Manifiesto o hash incompatible')
    with path.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
    keys={(r['fecha'],r['sesion'],int(r['h'])) for r in rows}
    if len(rows)!=48986 or len(keys)!=len(rows) or any(not 2016<=int(f[:4])<=2024 for f,p,h in keys): raise ValueError('Cohorte inválida')
    ids={(f,p) for f,p,h in keys}
    if len(ids)!=6998 or keys!={(f,p,h) for f,p in ids for h in (*H,540)}: raise ValueError('Horizontes inválidos')
    if {p for f,p in ids}!={'Tokio','Londres','Nueva York'}: raise ValueError('Plazas inválidas')
    return rows

def calcular(rows):
    grupos=defaultdict(list)
    for r in rows:
        h=int(r['h'])
        if h not in H: continue
        for obj in OBJ:
            x=ejes(r,obj)
            if not 0<=x[1]<=x[2]<=1 or x[0]<0: raise ValueError('Ejes inválidos')
            grupos[obj,r['sesion'],h].append((r,x))
    out=[]; sen=defaultdict(Counter)
    for (obj,p,h),g in grupos.items():
        cal=[(r,x) for r,x in g if r['fecha'][:4]<='2019']; b=base([x for r,x in cal])
        alternativas={f'sin_{y}':base([x for r,x in cal if int(r['fecha'][:4])!=y]) for y in range(2016,2020)}
        moviles={y:base([x for r,x in g if int(r['fecha'][:4])<y]) for y in range(2020,2025)}
        for r,x in g:
            y=int(r['fecha'][:4]); pos=posiciones(x,b); c=categoria(*pos)
            if obj=='sesion' and any(abs(float(v)*100-float(r[k]))>1e-10 for v,k in zip(pos,('p_D','p_fino_inf','p_fino_sup'))): raise ValueError('Percentiles V2 no coinciden')
            variantes={'cuartiles':categoria(*pos,F(1,4)),'40_60':categoria(*pos,F(2,5))}
            if y>=2020:
                variantes.update({k:categoria(*posiciones(x,v)) for k,v in alternativas.items()})
                variantes['movil']=categoria(*posiciones(x,moviles[y]))
                for k,v in variantes.items():
                    z=sen[obj,h,p,k]; z['n']+=1; z['igual']+=c==v; z['alta_base']+=c=='alta'; z['alta_alt']+=v=='alta'; z['alta_ambas']+=c==v=='alta'
            out.append(dict(fecha=r['fecha'],sesion=p,h=h,objeto=obj,periodo=r['periodo'],D_pips=float(x[0]),U_inf=float(x[1]),U_sup=float(x[2]),p_D=float(pos[0])*100,p_forma_inf=float(pos[1])*100,p_forma_sup=float(pos[2])*100,categoria=c,**variantes))
    return out,sen

def escribir(p,rows):
    campos=list(dict.fromkeys(k for r in rows for k in r))
    with p.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=campos); w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--perfil',type=Path,required=True);p.add_argument('--manifiesto',type=Path,required=True);p.add_argument('--salida',type=Path,required=True);a=p.parse_args()
    out,sen=calcular(cargar(a.perfil,a.manifiesto));a.salida.mkdir(parents=True,exist_ok=False)
    escribir(a.salida/'categorias.csv',out)
    counts=defaultdict(Counter)
    for r in out: counts[r['objeto'],r['h'],r['sesion'],r['fecha'][:4]][r['categoria']]+=1
    escribir(a.salida/'frecuencias_anuales.csv',[dict(objeto=o,h=h,sesion=p,anio=y,n=sum(c.values()),**{k:c[k] for k in CATS}) for (o,h,p,y),c in sorted(counts.items())])
    escribir(a.salida/'sensibilidad.csv',[dict(objeto=o,h=h,sesion=p,variante=v,**{k:c[k] for k in ('n','igual','alta_base','alta_alt','alta_ambas')}) for (o,h,p,v),c in sorted(sen.items())])
    m=dict(version='2.1-ordinal-experimental',filas=len(out),sesiones=6998,referencia='2016–2019 por plaza, horizonte y objeto',cortes=['1/3','2/3'],nota='Convención ordinal relativa, no clases naturales ni probabilidad de éxito; 2020–2024 retrospectivo',perfil_sha256=sha(a.perfil),salidas={f.name:sha(f) for f in a.salida.glob('*.csv')})
    (a.salida/'manifiesto.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(m,ensure_ascii=False))

if __name__=='__main__': main()
