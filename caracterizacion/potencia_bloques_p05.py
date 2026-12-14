"""P05.4B: potencia de diseño con pérdidas internas congeladas, no entrenamiento."""
import argparse
import csv
import hashlib
import json
import math
from datetime import date,timedelta
from pathlib import Path

import numpy as np
from scipy.stats import norm

SHA="256e57d118cf44a563d428e612d4c302369b633388fe41769779897c7e4749e9"
YEARS=(2018,2019)
SIZES=(262,261,260,260,262)
PLAZAS=("Tokio","Londres","Nueva York")
TARGETS=("d_pips","u_inf","u_sup")
ALPHA=.05/42
B=20000


def fechas(y):
    d=date(y,1,1)
    out=[]
    while d.year==y:
        if d.weekday()<5:
            out.append(d.isoformat())
        d+=timedelta(days=1)
    return out


def contrasts():
    out=[]
    for s in PLAZAS:
        for t in TARGETS:
            cand="M1" if t=="d_pips" else "M2"
            for base in (("B0","B1","B2","B3") if t=="d_pips" else ("B0","B1","B2","B3","M1")):
                out.append((s,t,cand,base))
    return out


def load(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=SHA:
            raise ValueError("Predicciones no coinciden con piloto congelado")
    rows={}
    n=0
    with path.open(newline="",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n+=1
            year=int(r["year"])
            if year not in YEARS or not r["fecha"].startswith(str(year)):
                raise ValueError("Fuera del piloto")
            if r["lam"] not in ("","0.01") or r["observable"]!="1":
                continue
            k=(r["fecha"],r["sesion"],r["method"])
            if k in rows:
                raise ValueError("Duplicado")
            rows[k]=r
    if n!=18696:
        raise ValueError("Recuento distinto")
    return rows


def build(rows):
    specs=contrasts()
    source=[]; deltas=[]; observed=[]; supports=[]
    for year in YEARS:
        dates=fechas(year)
        v=np.zeros((len(dates),42))
        mask=np.zeros(v.shape,dtype=np.int64)
        ref=np.zeros(42)
        means=np.zeros(42)
        for j,(s,t,cand,base) in enumerate(specs):
            errors=[]
            for i,d in enumerate(dates):
                b=rows.get((d,s,base)); c=rows.get((d,s,cand))
                if (b is None)!=(c is None):
                    raise ValueError("Soporte no emparejado")
                if b is None:
                    continue
                if float(b[t])!=float(c[t]):
                    raise ValueError("Objetivo no coincide")
                eb=abs(float(b[t])-float(b["pred_"+t]))
                ec=abs(float(c[t])-float(c["pred_"+t]))
                if not np.isfinite(eb+ec):
                    raise ValueError("No finito")
                errors.append(eb)
                mask[i,j]=1
                v[i,j]=.98*eb-ec if t=="d_pips" else eb-ec-.005
            n=mask[:,j].sum()
            if n==0:
                raise ValueError("Sin soporte")
            means[j]=v[:,j].sum()/n
            ref[j]=np.mean(errors)
            v[:,j]-=mask[:,j]*means[j]
        if np.max(np.abs(v.sum(axis=0)))>1e-9:
            raise ValueError("Centrado fallido")
        source.append((v,mask))
        deltas.append(np.array([.02*ref[j] if t=="d_pips" else .005 for j,(_,t,_,_) in enumerate(specs)]))
        observed.append(means)
        supports.append(mask.sum(axis=0).tolist())
    return source,np.mean(deltas,axis=0),np.mean(observed,axis=0),supports


def blocks(a,L):
    # Cada fila es la suma de un bloque circular que empieza en esa fila.
    return sum(np.roll(a,-i,axis=0) for i in range(L))


def simulate(source,L,rng,n=B,batch=128,sizes=SIZES):
    k=source[0][0].shape[1]
    lengths={L,*[s%L for s in sizes if s%L]}
    cache={(y,l):(blocks(v,l),blocks(m,l)) for y,(v,m) in enumerate(source) for l in lengths}
    out=np.empty((n,k))
    for begin in range(0,n,batch):
        nb=min(batch,n-begin)
        total=np.zeros((nb,k))
        valid=np.ones((nb,k),dtype=bool)
        for size in sizes:
            chosen=rng.integers(0,len(source),size=nb)
            for y,(v,_) in enumerate(source):
                ids=np.flatnonzero(chosen==y)
                if not len(ids):
                    continue
                q,r=divmod(size,L)
                sums=np.zeros((len(ids),k))
                counts=np.zeros((len(ids),k),dtype=np.int64)
                for l,num in ((L,q),(r,int(r>0))):
                    if not num:
                        continue
                    vals,masks=cache[y,l]
                    starts=rng.integers(0,len(v),size=(len(ids),num))
                    sums+=vals[starts].sum(axis=1)
                    counts+=masks[starts].sum(axis=1)
                valid[ids]&=counts>0
                total[ids]+=np.divide(sums,counts,out=np.zeros_like(sums),where=counts>0)
        total/=len(sizes)
        total[~valid]=np.nan
        out[begin:begin+nb]=total
    return out


def wilson(k,n):
    p=k/n; z=norm.ppf(.975)
    center=(p+z*z/(2*n))/(1+z*z/n)
    radius=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return [float(center-radius),float(center+radius)]


def ejecutar(path,salida):
    if salida.exists():
        raise FileExistsError(salida)
    rows=load(path)
    source,delta,obs,supports=build(rows)
    specs=contrasts()
    result=[dict(sesion=s,target=t,candidato=c,referencia=b,delta=float(delta[i]),
                 diferencial_interno=float(obs[i]),soporte=[q[i] for q in supports],bloques={})
            for i,(s,t,c,b) in enumerate(specs)]
    for L in (5,10,20):
        rng=np.random.Generator(np.random.PCG64(4205+L))
        null=simulate(source,L,rng)
        alt=simulate(source,L,rng)
        for j,row in enumerate(result):
            a=null[:,j]; b=alt[:,j]
            if (not np.all(np.isfinite(a)) or not np.all(np.isfinite(b))
                    or np.std(a)<=0 or delta[j]<=0):
                row["bloques"][str(L)]=dict(estado="invalido")
                continue
            crit=float(np.quantile(a,1-ALPHA,method="higher"))
            nwin=int(np.sum(b+delta[j]>crit))
            row["bloques"][str(L)]=dict(estado="ok",critico=crit,potencia=nwin/B,
                wilson95=wilson(nwin,B),tasa_nula_simulada=float(np.mean(a>crit)))
    counts={str(L):sum(r["bloques"][str(L)].get("potencia",-1)>=.8 for r in result) for L in (5,10,20)}
    group=[]
    for s in PLAZAS:
        for obj in ("magnitud","forma"):
            r=[a for a in result if a["sesion"]==s and (a["target"]=="d_pips")== (obj=="magnitud")]
            group.append(dict(sesion=s,objetivo=obj,total=len(r),
                pasan={str(L):sum(a["bloques"][str(L)].get("potencia",-1)>=.8 for a in r) for L in (5,10,20)},
                minimo10=min(a["bloques"]["10"].get("potencia",-1) for a in r)))
    out=dict(version="P05.4B.1",input_sha256=SHA,years_internal=list(YEARS),
        external_errors_accessed=False,holdout_accessed=False,alpha=ALPHA,
        replicas_per_sample=B,sizes=list(SIZES),counts=counts,group=group,contrasts=result,
        estado="potencia simulada condicional; puerta externa no automatica")
    salida.mkdir(parents=True,exist_ok=False)
    (salida/"potencia_bloques.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,allow_nan=False),flush=True)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--predicciones",type=Path,required=True)
    p.add_argument("--salida",type=Path,required=True)
    a=p.parse_args()
    ejecutar(a.predicciones,a.salida)


if __name__=="__main__":
    main()
