"""P05.4: piloto interno 2018–2019, sin evaluación externa ni operaciones."""
import argparse
import json
import math
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.stats import norm

from caracterizacion.preparar_ensayo_p05 import (
    KEY, FEATURES, TARGETS, SOURCE, digest, leer, ejecutar as preparar, escribir)

PLAZAS=("Tokio","Londres","Nueva York")
METHODS=("B0","B1","B2","B3","M1","M2")
LAMBDAS=(0.,.01,.1)
YEARS=(2018,2019)


def iqr(a,axis=None):
    return np.quantile(a,.75,axis=axis)-np.quantile(a,.25,axis=axis)


def matriz(x,method,knots):
    a=np.log1p(x[:,0])
    cols=[a,*[np.maximum(a-k,0) for k in knots]]
    if method in ("M1","M2"):
        cols.append(x[:,1])
    if method=="M2":
        cols.extend((x[:,2],x[:,3]))
    return np.column_stack(cols)


def dual_factible(p,lim):
    # Proyeccion sobre caja y suma cero (intercepto no penalizado).
    lo=float(p.min()-lim)
    hi=float(p.max()+lim)
    for _ in range(45):
        m=(lo+hi)/2
        if np.clip(p-m,-lim,lim).sum()>0:
            lo=m
        else:
            hi=m
    return np.clip(p-(lo+hi)/2,-lim,lim)


def resolver(A,y,lam):
    n,k=A.shape
    if lam==0:
        # Minimizacion exacta de MAE mediante holguras lineales.
        from scipy.sparse import csr_matrix, eye, hstack, vstack
        M=csr_matrix(A); I=eye(n,format="csr")
        res=linprog(np.r_[np.zeros(k),np.ones(n)/n],
            A_ub=vstack([hstack([M,-I]),hstack([-M,-I])]),
            b_ub=np.r_[y,-y],bounds=[(None,None)]*k+[(0,None)]*n,
            method="highs")
        if not res.success:
            raise RuntimeError("LP: "+res.message)
        beta=res.x[:k]
        gap=abs(np.mean(abs(y-A@beta))-res.fun)
        if gap>1e-6:
            raise RuntimeError("LP no factible")
        return beta,dict(solver="highs",gap=float(gap),iterations=int(res.nit))
    # ADMM con objetivo equivalente sum(abs(residuo))+n*lambda*||beta||^2.
    rho=1.
    P=np.eye(k); P[0,0]=0
    H=A.T@A+2*n*lam/rho*P
    L=np.linalg.solve(H,A.T)
    beta=np.zeros(k); r=y.copy(); u=np.zeros(n)
    for it in range(1,30001):
        beta=L@(y-r-u)
        z=y-A@beta-u
        r=np.sign(z)*np.maximum(abs(z)-1/rho,0)
        u+=A@beta+r-y
        if it%25==0:
            p=dual_factible(rho*u/n,1/n)
            primal=np.mean(abs(y-A@beta))+lam*np.sum(beta[1:]**2)
            dual=-p@y-np.sum((A[:,1:].T@p)**2)/(4*lam)
            gap=float(primal-dual)
            if -1e-9<=gap<=1e-6:
                return beta,dict(solver="admm",gap=gap,iterations=it)
    raise RuntimeError("ADMM sin certificado primal-dual")


def ajustar(x,y,z,method,lam):
    knots=np.quantile(np.log1p(x[:,0]),[1/3,2/3])
    D=matriz(x,method,knots)
    E=matriz(z,method,knots)
    med=np.median(D,axis=0); scale=iqr(D,axis=0)
    keep=scale>0
    ym=float(np.median(y)); ys=float(iqr(y))
    meta=dict(knots=knots.tolist(),center=med.tolist(),scale=scale.tolist(),
              keep=keep.tolist(),y_center=ym,y_scale=ys)
    if ys==0:
        return np.full(len(z),ym),{**meta,"solver":"mediana_IQR_y_cero","gap":0.,"iterations":0}
    A=np.column_stack([np.ones(len(x)),(D[:,keep]-med[keep])/scale[keep]])
    B=np.column_stack([np.ones(len(z)),(E[:,keep]-med[keep])/scale[keep]])
    beta,diag=resolver(A,(y-ym)/ys,lam)
    return ym+ys*(B@beta),{**meta,**diag,"beta":beta.tolist()}


def proyectar(raw):
    v=np.array(raw,copy=True)
    v[:,0]=np.maximum(v[:,0],0)
    v[:,1:]=np.clip(v[:,1:],0,1)
    cross=v[:,1]>v[:,2]
    v[cross,1:]=v[cross,1:].mean(axis=1)[:,None]
    return v


def base_tercil(x,y,z):
    cuts=np.quantile(x[:,0],[1/3,2/3])
    a=np.searchsorted(cuts,x[:,0],side="left")
    b=np.searchsorted(cuts,z[:,0],side="left")
    med=np.median(y,axis=0)
    pred=np.empty((len(z),3)); fallback=0
    for j in range(3):
        g=y[a==j]
        pred[b==j]=np.median(g,axis=0) if len(g)>=30 else med
        if len(g)<30:
            fallback+=int(sum(b==j))
    return pred,fallback


def datos(prep):
    m=json.loads((prep/"manifiesto.json").read_text())
    if m["source"]!=SOURCE or not m["idealizado"] or m["columnas_X"]!=list(FEATURES):
        raise ValueError("Manifiesto P05 incompatible")
    for n,h in m["sha256_salidas"].items():
        if digest(prep/n)!=h:
            raise ValueError("Hash P05 incompatible")
    X=leer(prep/"entradas.csv")
    Y=leer(prep/"objetivos.csv")
    if set(X)!=set(Y) or len(X)!=7044:
        raise ValueError("Union invalida")
    rows=[]
    for k,x in sorted(X.items(),key=lambda kv:kv[0][2]):
        year=int(x["fecha_utc"][:4])
        if not 2016<=year<=2024:
            raise ValueError("Reserva prohibida")
        if year>2019:
            continue
        y=Y[k]
        rows.append(dict(fecha=x["fecha_utc"],sesion=x["sesion"],year=year,
            t=x["apertura_utc"],corte=x["corte_utc"],end=y["etiqueta_fin_utc"],
            start=x["inicio_pre60_utc"],emit=x["emision_teorica"]=="1",
            obs=y["observable"]=="1",
            x=[float(x[q]) for q in FEATURES] if x["emision_teorica"]=="1" else None,
            y=[float(y[q]) for q in TARGETS] if y["observable"]=="1" else None))
    return rows


def vector(rows,k):
    return np.array([r[k] for r in rows],dtype=float)


def piloto(rows):
    records=[]; fits=[]; errors=[]
    for year in YEARS:
        agenda_te=[r for r in rows if r["year"]==year]
        boundary=min(r["start"] for r in agenda_te)
        purge={r["fecha"] for r in rows if r["year"]<year and r["end"]>boundary}
        for s in PLAZAS:
            tr=[r for r in rows if r["year"]<year and r["sesion"]==s and r["fecha"] not in purge and r["emit"] and r["obs"]]
            te=[r for r in agenda_te if r["sesion"]==s and r["emit"]]
            if not tr or not te or max(r["end"] for r in tr)>boundary:
                raise ValueError("Particion invalida")
            X,Y,Z=vector(tr,"x"),vector(tr,"y"),vector(te,"x")
            fixed=vector([r for r in tr if r["year"]<=2017],"y")
            b0=np.tile(np.median(fixed,axis=0),(len(te),1))
            # B1 solo usa etiquetas de dias UTC previos, incluso durante el piloto.
            b1=[]; past=list(tr)
            for r in te:
                known=[q for q in past if q["fecha"]<r["fecha"] and q["end"]<=r["corte"]]
                b1.append(np.median(vector(known,"y"),axis=0))
                if r["obs"]:
                    past.append(r)
            b2,fb=base_tercil(X,Y,Z)
            preds={("B0",None):b0,("B1",None):np.array(b1),("B2",None):b2}
            fits.append(dict(year=year,sesion=s,method="B2",fallback=fb,n=len(tr)))
            for method in ("B3","M1","M2"):
                for lam in LAMBDAS:
                    cols=[]
                    for j,target in enumerate(TARGETS):
                        try:
                            p,meta=ajustar(X,Y[:,j],Z,method,lam)
                            cols.append(p)
                            fits.append(dict(year=year,sesion=s,method=method,lam=lam,target=target,n=len(tr),**meta))
                        except RuntimeError as e:
                            errors.append(dict(year=year,sesion=s,method=method,lam=lam,target=target,error=str(e)))
                            cols.append(None)
                    if all(p is not None for p in cols):
                        preds[method,lam]=np.column_stack(cols)
            for (method,lam),raw in preds.items():
                pred=proyectar(raw)
                for r,a,b in zip(te,raw,pred):
                    records.append(dict(fecha=r["fecha"],year=year,sesion=s,method=method,
                        lam=lam,observable=int(r["obs"]),
                        **{k:v for k,v in zip(TARGETS,r["y"] or [None]*3)},
                        **{f"raw_{k}":float(v) for k,v in zip(TARGETS,a)},
                        **{f"pred_{k}":float(v) for k,v in zip(TARGETS,b)}))
    return records,fits,errors


def hac(v,lag):
    a=np.asarray(v,dtype=float)
    a=a-a.mean()
    n=len(a)
    out=float(a@a/n)
    for j in range(1,min(lag,n-1)+1):
        out+=2*(1-j/(lag+1))*float(a[j:]@a[:-j]/n)
    return max(0.,out)


def potencia(rows,records):
    # Configuracion fija lambda .01, no seleccion por resultado externo.
    maps={}
    for r in records:
        if r["observable"] and r["lam"] in (None,.01):
            maps[(r["year"],r["sesion"],r["method"],r["fecha"])]=r
    out=[]
    z=float(norm.ppf(1-.05/42)+norm.ppf(.8))
    for s in PLAZAS:
        for t in TARGETS:
            cand="M1" if t=="d_pips" else "M2"
            refs=METHODS[:4] if t=="d_pips" else METHODS[:5]
            for base in refs:
                estimates=[]; ref_mae=[]; cand_mae=[]; support=[]
                for year in YEARS:
                    dates=sorted({r["fecha"] for r in rows if r["year"]==year and r["sesion"]==s})
                    pairs=[]
                    for i,d in enumerate(dates):
                        b=maps.get((year,s,base,d)); c=maps.get((year,s,cand,d))
                        if b is None or c is None:
                            continue
                        eb=abs(b[t]-b["pred_"+t]); ec=abs(c[t]-c["pred_"+t])
                        diff=.98*eb-ec if t=="d_pips" else eb-ec-.005
                        pairs.append((i,eb,ec,diff))
                    if not pairs:
                        continue
                    arr=np.array(pairs); rate=len(pairs)/len(dates)
                    influence=np.zeros(len(dates))
                    influence[arr[:,0].astype(int)]=(arr[:,3]-arr[:,3].mean())/rate
                    estimates.append([hac(influence,l) for l in (4,9,19)])
                    ref_mae.append(float(arr[:,1].mean()))
                    cand_mae.append(float(arr[:,2].mean()))
                    support.append(dict(year=year,n=len(pairs),agenda=len(dates)))
                if len(estimates)!=2:
                    out.append(dict(sesion=s,target=t,candidato=cand,referencia=base,estado="sin soporte"))
                    continue
                delta=.02*np.mean(ref_mae) if t=="d_pips" else .005
                vars=np.mean(estimates,axis=0)
                req=[math.ceil(z*z*v/(delta*delta)) if delta>0 else None for v in vars]
                out.append(dict(sesion=s,target=t,candidato=cand,referencia=base,
                    mae_ref=float(np.mean(ref_mae)),mae_candidato=float(np.mean(cand_mae)),
                    delta=float(delta),n_requerido_hac4_9_19=req,soporte=support,
                    n_externo_agenda_teorico=1305, # cinco años: 262+261+260+260+262
                    potencia_aproximada_n1305=float(norm.cdf(math.sqrt(1305)*delta/math.sqrt(vars[1])-norm.ppf(1-.05/42))) if vars[1]>0 and delta>0 else None,
                    estado="aproximacion interna; falta simulacion de bloques"))
    return out


def ejecutar(source,salida):
    if salida.exists():
        raise FileExistsError(salida)
    salida.mkdir(parents=True,exist_ok=False)
    preparar(source,salida/"preparacion")
    rows=datos(salida/"preparacion")
    records,fits,errors=piloto(rows)
    power=potencia(rows,records)
    escribir(salida/"predicciones_internas.csv",records)
    (salida/"ajustes.json").write_text(json.dumps(fits,indent=2,allow_nan=False)+"\n")
    (salida/"potencia.json").write_text(json.dumps(power,indent=2,allow_nan=False)+"\n")
    res=dict(version="P05.4-piloto-interno.0",source=SOURCE,
        years_fit_max=2018,years_evaluated=list(YEARS),externos_evaluados=False,
        reloj_confirmado=False,recepcion_historica_confirmada=False,idealizado=True,
        ajustes_penalizados=sum("solver" in f for f in fits),fallos=errors,
        registros=len(records),contrastes=len(power),
        potencia_80_aproximada=sum((r.get("potencia_aproximada_n1305") or 0)>=.8 for r in power),
        potencia_resumen=[{k:r.get(k) for k in ("sesion","target","referencia","mae_ref","mae_candidato","n_requerido_hac4_9_19","potencia_aproximada_n1305")} for r in power],
        sha256_salidas={n:digest(salida/n) for n in ("predicciones_internas.csv","ajustes.json","potencia.json")},
        estado="piloto interno; puerta externa pendiente")
    (salida/"resumen.json").write_text(json.dumps(res,indent=2,allow_nan=False)+"\n")
    print(json.dumps(res,allow_nan=False),flush=True)
    return res


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",required=True,type=Path)
    p.add_argument("--salida",required=True,type=Path)
    a=p.parse_args()
    ejecutar(a.source,a.salida)


if __name__=="__main__":
    main()
