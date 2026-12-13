"""Fase 2B: comparación predictiva cronológica con 2016–2024.
B0: frecuencia por sesión; B1: actividad; M: ocho características.
No se consulta 2025–2026, no se hacen operaciones, no se ajusta un umbral operativo.
"""
import argparse
import csv
import hashlib
import json
from datetime import date,datetime,timedelta,timezone
from pathlib import Path

import numpy as np
import scipy
import sklearn
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.metrics import average_precision_score,roc_auc_score

from construir_preapertura import FEATURES
from potencial_eurusd import ZONAS,ancla

UTC=timezone.utc
PLAZAS=tuple(ZONAS)
LAMBDAS=(.001,.01,.1,1.)
MODELOS={"B1":("F01","F03"),"M":FEATURES}


def cargar(path):
    rows=[];seen=set()
    with open(path,newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        req={"fecha","sesion","t_utc","corte_utc","ultima_barra_admisible","pre_minutos_faltantes","previas_validas","Y","modelo_elegible",*FEATURES}
        if not req.issubset(reader.fieldnames or []):raise ValueError("Faltan columnas del dataset de preapertura")
        for r in reader:
            d=date.fromisoformat(r["fecha"])
            if not date(2016,1,1)<=d<=date(2024,12,31):raise ValueError("Se prohíbe leer filas del periodo reservado")
            t=datetime.fromisoformat(r["t_utc"])
            if t.utcoffset() is None:raise ValueError("Ancla sin zona")
            t=t.astimezone(UTC);s=r["sesion"]
            if t!=ancla(s,d) or (s,t) in seen:raise ValueError("Ancla incoherente/duplicada")
            seen.add((s,t))
            if r["modelo_elegible"] not in ("True","False"):raise ValueError("Elegibilidad inválida")
            if r["modelo_elegible"]=="False":continue
            if (r["Y"] not in ("0","1") or int(r["pre_minutos_faltantes"])!=0 or int(r["previas_validas"])<60
                or datetime.fromisoformat(r["corte_utc"])!=t-timedelta(minutes=1)
                or datetime.fromisoformat(r["ultima_barra_admisible"])!=t-timedelta(minutes=2)):
                raise ValueError("Fila elegible incumple requisitos")
            x={k:float(r[k]) if r[k]!="" else np.nan for k in FEATURES}
            if any(np.isinf(v) for v in x.values()):raise ValueError("Predictor infinito")
            rows.append(dict(fecha=d.isoformat(),year=d.year,sesion=s,t=t,y=int(r["Y"]),x=x))
    rows.sort(key=lambda r:r["t"])
    if not rows:raise ValueError("Sin eventos elegibles")
    return rows


def corte(rows,year):
    """Solo años anteriores; excluir solapamiento de ventanas inmediatas."""
    val=[r for r in rows if r["year"]==year]
    if not val:raise ValueError(f"Sin validación {year}")
    inicio_info=min(r["t"] for r in val)-timedelta(minutes=122)
    train=[r for r in rows if r["year"]<year and r["t"]+timedelta(minutes=30)<inicio_info]
    if not train or min(r["t"] for r in val)<=max(r["t"] for r in train):
        raise ValueError("Corte cronológico inválido")
    return train,val


def matriz(rows,params):
    cols=[np.array([float(r["sesion"]==s) for r in rows]) for s in PLAZAS[1:]]
    for k,med,mu,sd,continua,missing in params:
        raw=np.array([r["x"][k] for r in rows],dtype=float)
        absent=np.isnan(raw)
        if continua:cols.append((np.where(absent,med,raw)-mu)/sd)
        if missing:cols.append(absent.astype(float))
    return np.column_stack(cols)


def preparar(train,features):
    """Imputación, indicadores y escala aprendidos solo en entrenamiento."""
    params=[];names=["sesion_Londres","sesion_Nueva York"]
    for k in features:
        raw=np.array([r["x"][k] for r in train],dtype=float)
        absent=np.isnan(raw);valid=raw[~absent]
        if not len(valid):continue
        med=float(np.median(valid));fixed=np.where(absent,med,raw)
        mu=float(np.mean(fixed));sd=float(np.std(fixed))
        continua=sd>1e-12;missing=bool(absent.any() and not absent.all())
        params.append((k,med,mu,sd if continua else 1.,continua,missing))
        if continua:names.append(k)
        if missing:names.append(k+"_ausente")
    return params,names


def ajustar_logistica(X,y,lam,alpha):
    """Media de pérdida logística + λ[(1−α)||β||²/2 + α||β||₁].
    Intercepto no penalizado. L1 usa partes no negativas; no depende de convenciones C.
    """
    if len(np.unique(y))!=2:raise ValueError("Entrenamiento sin ambas clases")
    n,p=X.shape
    mean=float(np.mean(y));init=float(np.log(mean/(1-mean)))
    if alpha==0:
        z0=np.zeros(p+1);z0[0]=init
        def obj(z):
            b=z[1:];v=z[0]+X@b
            loss=np.mean(np.logaddexp(0,v)-y*v)+lam*np.dot(b,b)/2
            err=expit(v)-y
            return loss,np.r_[np.mean(err),X.T@err/n+lam*b]
        opt=minimize(obj,z0,jac=True,method="L-BFGS-B",options={"maxiter":1000,"ftol":1e-11,"gtol":1e-7})
        b=opt.x[1:]
    else:
        z0=np.zeros(1+2*p);z0[0]=init
        def obj(z):
            bp=z[1:1+p];bn=z[1+p:];b=bp-bn;v=z[0]+X@b
            loss=np.mean(np.logaddexp(0,v)-y*v)+lam*((1-alpha)*np.dot(b,b)/2+alpha*np.sum(bp+bn))
            err=expit(v)-y;g=X.T@err/n+lam*(1-alpha)*b
            return loss,np.r_[np.mean(err),g+lam*alpha,-g+lam*alpha]
        opt=minimize(obj,z0,jac=True,method="L-BFGS-B",bounds=[(None,None)]+[(0,None)]*(2*p),options={"maxiter":1000,"ftol":1e-11,"gtol":1e-7})
        b=opt.x[1:1+p]-opt.x[1+p:]
    if not opt.success or not np.all(np.isfinite(opt.x)):
        raise RuntimeError(f"No convergió la logística: {opt.message}")
    return float(opt.x[0]),b


def predecir(train,test,features,lam,alpha):
    decoder,names=preparar(train,features)
    xt=matriz(train,decoder);xv=matriz(test,decoder)
    y=np.array([r["y"] for r in train])
    inter,beta=ajustar_logistica(xt,y,lam,alpha)
    prob=expit(inter+xv@beta)
    return prob,dict(lambda_=lam,alpha=alpha,intercepto=inter,coeficientes=dict(zip(names,map(float,beta))),
                     transformaciones=[dict(feature=k,mediana=med,media=mu,sd=sd,continua=cont,indicador_ausencia=mis)
                                     for k,med,mu,sd,cont,mis in decoder])


def b0(train,test):
    tasas={}
    for s in PLAZAS:
        ys=[r["y"] for r in train if r["sesion"]==s]
        if not ys:raise ValueError(f"Sin entrenamiento para {s}")
        tasas[s]=(sum(ys)+1)/(len(ys)+2)
    return np.array([tasas[r["sesion"]] for r in test]),tasas


def macro_brier(rows,p):
    dif=(np.array([r["y"] for r in rows])-p)**2
    means=[]
    for s in PLAZAS:
        ix=np.array([r["sesion"]==s for r in rows])
        if not ix.any():raise ValueError(f"Sin evaluación de {s}")
        means.append(np.mean(dif[ix]))
    return float(np.mean(means))


def elegir(rows,year,modelo):
    features=MODELOS[modelo]
    candidates=[]
    for lam in LAMBDAS:
        for alpha in ((0.,) if modelo=="B1" else (0.,.5,1.)):
            scores=[]
            for v in (year-3,year-2,year-1):
                tr,va=corte(rows,v)
                p,_=predecir(tr,va,features,lam,alpha)
                scores.append(macro_brier(va,p))
            candidates.append(dict(lambda_=lam,alpha=alpha,brier_anios=scores,
                    media=float(np.mean(scores)),se=float(np.std(scores,ddof=1)/np.sqrt(len(scores)))))
    mejor=min(candidates,key=lambda r:r["media"])
    # Regla de un error estándar, con desempate predefinido de mayor regularización.
    margen=mejor["media"]+mejor["se"]
    chosen=max((c for c in candidates if c["media"]<=margen+1e-15),key=lambda c:(c["lambda_"],c["alpha"],-c["media"]))
    return chosen,candidates


def metricas(y,p):
    y=np.asarray(y,dtype=float);p=np.asarray(p,dtype=float)
    if not len(y):return None
    safe=np.clip(p,1e-6,1-1e-6)
    both=len(np.unique(y))==2
    bins=[]
    for i in range(5):
        mask=(p>=i*.2)&((p<(i+1)*.2) if i<4 else (p<=1))
        bins.append(dict(intervalo=f"{i*.2:.1f}–{(i+1)*.2:.1f}",n=int(mask.sum()),
                         prob_media=float(np.mean(p[mask])) if mask.any() else None,
                         frecuencia=float(np.mean(y[mask])) if mask.any() else None))
    return dict(n=len(y),positivos=int(sum(y)),prevalencia=float(np.mean(y)),
                prob_media=float(np.mean(p)),brier=float(np.mean((p-y)**2)),
                logloss=float(np.mean(-y*np.log(safe)-(1-y)*np.log(1-safe))),
                ap=float(average_precision_score(y,p)) if both else None,
                auc=float(roc_auc_score(y,p)) if both else None,calibracion=bins)


def comparar(preds):
    return {m:metricas([r["Y"] for r in preds],[r[m] for r in preds]) for m in ("B0","B1","M")}


def paired_bootstrap(preds,n_boot=5000,seed=2718,block=10):
    """Diferencia Brier B1−M emparejada por fecha, plazas y año. Bloques circulares."""
    rng=np.random.default_rng(seed);cells=[];original=[]
    for year in sorted({r["anio"] for r in preds}):
        group=[r for r in preds if r["anio"]==year]
        dates=sorted({r["fecha"] for r in group});n=len(dates)
        idx={d:i for i,d in enumerate(dates)};sidx={s:i for i,s in enumerate(PLAZAS)}
        mat=np.full((n,3),np.nan)
        for r in group:mat[idx[r["fecha"]],sidx[r["sesion"]]]=(r["B1"]-r["Y"])**2-(r["M"]-r["Y"])**2
        if np.any(np.all(np.isnan(mat),axis=0)):raise ValueError("Falta plaza en bootstrap")
        original.extend(np.nanmean(mat,axis=0))
        starts=rng.integers(n,size=(n_boot,n));reset=rng.random((n_boot,n))<1/block
        sampled=np.empty_like(starts);sampled[:,0]=starts[:,0]
        for k in range(1,n):sampled[:,k]=np.where(reset[:,k],starts[:,k],(sampled[:,k-1]+1)%n)
        # Cada una de las tres plazas comparte exactamente el mismo remuestreo de fechas.
        a=mat[sampled]
        count=np.sum(np.isfinite(a),axis=1);tot=np.nansum(a,axis=1)
        with np.errstate(divide="ignore",invalid="ignore"):
            cells.append(np.where(count>0,tot/count,np.nan))
    full=np.concatenate(cells,axis=1)
    valid=full[np.all(np.isfinite(full),axis=1)]
    if not len(valid):raise ValueError("Ninguna réplica definida")
    dist=np.mean(valid,axis=1)
    return dict(delta=float(np.mean(original)),IC95=[float(x) for x in np.quantile(dist,[.025,.975])],
                replicas_validas=len(valid),replicas=n_boot,semilla=seed,longitud_media_bloque=block,
                lectura="positivo favorece M; intervalo que incluye cero deja la mejora incierta")


def evaluar(rows,n_boot=5000,verbose=True):
    preds=[];details={}
    for year in range(2020,2025):
        tr,va=corte(rows,year)
        if verbose:print(f"Evaluando {year}: entrenar con años anteriores ({len(tr)} casos), evaluar {len(va)}...",flush=True)
        pb,tasas=b0(tr,va);ps={"B0":pb};fits={}
        for m in MODELOS:
            chosen,candidates=elegir(rows,year,m)
            ps[m],fit=predecir(tr,va,MODELOS[m],chosen["lambda_"],chosen["alpha"])
            fits[m]=dict(elegido=chosen,candidatos=candidates,ajuste=fit)
        year_preds=[dict(fecha=r["fecha"],sesion=r["sesion"],anio=year,Y=r["y"],
                    **{m:float(ps[m][i]) for m in ps}) for i,r in enumerate(va)]
        preds.extend(year_preds)
        details[str(year)]=dict(entrenamiento=len(tr),evaluacion=len(va),tasas_B0=tasas,modelos=fits,
                            metricas=comparar(year_preds),
                            por_sesion={s:comparar([r for r in year_preds if r["sesion"]==s]) for s in PLAZAS},
                            delta_B1_M=macro_brier(va,ps["B1"])-macro_brier(va,ps["M"]))
    total=comparar(preds)
    macro={m:float(np.mean([x["por_sesion"][s][m]["brier"] for x in details.values() for s in PLAZAS])) for m in ("B0","B1","M")}
    return preds,dict(total=total,brier_macro_anio_sesion=macro,por_anio=details,
                      por_sesion={s:comparar([r for r in preds if r["sesion"]==s]) for s in PLAZAS},
                      contraste_primario=paired_bootstrap(preds,n_boot=n_boot))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dataset",required=True,type=Path)
    p.add_argument("--salida",required=True,type=Path)
    args=p.parse_args()
    path=args.dataset.parent/"resumen_preapertura.json"
    meta=json.loads(path.read_text(encoding="utf-8"))["meta"]
    if meta["columnas_permitidas_modelo"]!=["sesion",*FEATURES] or meta["reserva"]!="2025-2026 no procesado":
        raise SystemExit("El manifiesto no coincide con el protocolo")
    rows=cargar(args.dataset)
    pred,res=evaluar(rows)
    res["meta"]=dict(dataset=args.dataset.name,sha256=hashlib.sha256(args.dataset.read_bytes()).hexdigest(),
        n_elegibles=len(rows),features=list(FEATURES),numpy=np.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__,
        reserva="2025-2026 no procesado",criterio="Brier macro por año y sesión; no rentabilidad",
        seleccion="lambda/alpha por 3 años internos con regla de un error estándar; sin barajar fechas")
    args.salida.mkdir(parents=True,exist_ok=True)
    with open(args.salida/"predicciones_walkforward.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(pred[0]));w.writeheader();w.writerows(pred)
    (args.salida/"resumen_modelos.json").write_text(json.dumps(res,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf-8")
    print("\nAÑO  | N    | B0 Brier | B1 Brier | M Brier  | delta B1-M")
    for year,v in res["por_anio"].items():
        m=v["metricas"]; macro={k:np.mean([v["por_sesion"][s][k]["brier"] for s in PLAZAS]) for k in ("B0","B1","M")}
        print(f'{year} | {v["evaluacion"]:4d} | {macro["B0"]:.5f}  | {macro["B1"]:.5f}  | {macro["M"]:.5f}  | {v["delta_B1_M"]:+.5f}')
    print("\nBrier macro:",json.dumps(res["brier_macro_anio_sesion"]))
    print("Contraste primario B1 frente a M:",json.dumps(res["contraste_primario"],ensure_ascii=False))
    print("AP global (mayor es mejor):",json.dumps({m:v["ap"] for m,v in res["total"].items()}))
    print("Resumen:",args.salida/"resumen_modelos.json")


if __name__=="__main__":
    main()
