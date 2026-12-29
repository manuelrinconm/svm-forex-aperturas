#!/usr/bin/env python3
"""R18.0 | Auditoría de predicciones ya existentes, sin ajuste de modelos.
Python 3.10+, numpy y pandas. Uso en WSL:
python R18_0_verificar_C122.py --self-test
python R18_0_verificar_C122.py --run "/mnt/c/Estrategia SVM Quant/Datos/R17_C122_20261221_235222" --out "$HOME/R18_verificacion.json"

Acepta únicamente los dos artefactos R17 identificados por sus SHA-256.
Sin conexión, sin leer paneles ni CSV originales, sin operaciones sobre el repositorio.
El resultado no certifica disponibilidad de la última vela en tiempo real.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd

DATA = "afdd0ba68cd5ae25b25b2d52278f658c5065a1dc3360af4cc09c6210f20b32f2"
CSV = "638ed73e8cc978893a8134185ffea26d7e926ad2d037815efe3a4a18c837f279"
MODELS = ("C122_2006", "C122_2016", "C122_RAW_archived")
NAMES = ["P10","P25","P50","P75","P90"]
Q = np.array([.1,.25,.5,.75,.9])
KEY = ["start","end","year"]
YEAR_COUNTS = {2020:1299,2021:1300,2022:1257,2023:1292,2024:1301}
WEEK = 7 * 86400 * 10**9
# Valores del recibo WSL R17-C122-B, SHA-256 f2fa8e0d...2506d264.
EXPECTED = {
    "C122_2006": [3.48682551224936,9.561956713528806,.8174910838889751,30.15688614030191],
    "C122_2016": [3.525373647470191,9.641650357257152,.7808962629865095,27.768996084170848],
    "C122_RAW_archived": [3.5382431122217812,9.662627708235123,.7819817025895488,27.71078619311195]
}
EXPECTED_SKILL = [.01093448215013837,.006303500572196358,.015439576043441454]
EXPECTED_YEAR = [.022738794087714065,.003225393590210346,.013885581355746912,.00577493373794391,.004289325991126969]
TOL = 1e-9

def require(test, message):
    if not test:
        raise ValueError(message)

def checked(path, expected):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, f"SHA-256 distinto en {path.name}. No se procesa.")
    return io.BytesIO(raw)

def within(values, expected, name):
    require(np.allclose(values,expected,atol=TOL,rtol=0), "Discrepancia con la consola R17 en " + name)

def pin(y,p):
    u = y[:,None]-p
    return np.maximum(Q*u,(Q-1)*u)

def interval(y,l,h,a):
    width=h-l
    s=width+2/a*(np.maximum(l-y,0)+np.maximum(y-h,0))
    return dict(coverage=float(((y>=l)&(y<=h)).mean()),width=float(width.mean()),IS=float(s.mean()),
                below=float((y<l).mean()),above=float((y>h).mean()))

def score(y,p):
    require(p.shape==(len(y),5) and np.isfinite(p).all() and (p>=0).all() and
            (np.diff(p,axis=1)>=0).all(), "Cuantiles inválidos o cruzados")
    require(np.isfinite(y).all() and (y>=0).all(), "Rango inválido")
    e=p[:,2]-y
    v=pin(y,p)
    i80=interval(y,p[:,0],p[:,4],.20)
    i50=interval(y,p[:,1],p[:,3],.50)
    wis=(.5*np.abs(e).mean()+.25*i50["IS"]+.1*i80["IS"])/2.5
    within(wis,2*v.mean(),"identidad WIS")
    out=dict(n=len(y),pinball=float(v.mean()),pinball_quantiles=v.mean(0).tolist(),WIS=float(wis),
             mae_P50=float(np.abs(e).mean()),rmse_P50=float(np.sqrt((e*e).mean())),
             abs_error_le10=float((np.abs(e)<=10).mean()),interval80=i80,interval50=i50,
             R_le_q=(y[:,None]<=p).mean(0).tolist(),R_lt_q=(y[:,None]<p).mean(0).tolist())
    out["alerts_P50_ge_g"]={}
    for g in (10,20,30,40):
        actual=y>=g
        predicted=p[:,2]>=g
        hit=int(np.sum(actual&predicted))
        out["alerts_P50_ge_g"][str(g)]=dict(events=int(actual.sum()),selected=int(predicted.sum()),hits=hit,
            prevalence=float(actual.mean()),precision=hit/int(predicted.sum()) if predicted.any() else None,
            sensitivity=hit/int(actual.sum()) if actual.any() else None)
    return out

def align(meta,fc):
    require(not meta.duplicated(KEY[:2]).any(),"Claves repetidas en el conjunto de fases")
    require(set(fc.model)==set(MODELS) and not fc.duplicated(KEY[:2]+["model"]).any(),"Modelos o claves OOF incorrectos")
    ref=None
    pred={}
    for m in MODELS:
        f=fc.loc[fc.model==m].sort_values("start").reset_index(drop=True)
        if ref is None:
            ref=f[KEY].merge(meta,on=KEY,how='left',validate="one_to_one",sort=False)
            require(not ref.isna().any().any(),"Fases OOF sin etiqueta")
        require(f[KEY].equals(ref[KEY]),"Cohortes distintas")
        pred[m]=f[NAMES].to_numpy(float)
    return ref,pred

def block_summary(ref,y,p1,p2,block=4,n=5000):
    # Las réplicas preservan pares, fases y semanas dentro del año.
    mats=[]
    for p in (p1,p2):
        a=np.abs(y-p[:,2])
        w=p[:,4]-p[:,0]
        cover=((y>=p[:,0])&(y<=p[:,4])).astype(float)
        is80=w+10*(np.maximum(p[:,0]-y,0)+np.maximum(y-p[:,4],0))
        mats.extend([pin(y,p).mean(1),a,is80,w,cover])
    m=np.column_stack(mats+[np.ones(len(y))])
    def stats(z):
        return np.column_stack([1-z[:,0]/z[:,5],1-z[:,1]/z[:,6],
            (z[:,2]-z[:,7])/z[:,10],(z[:,3]-z[:,8])/z[:,10],(z[:,4]-z[:,9])/z[:,10]])
    rng=np.random.default_rng(67)
    total=np.zeros((n,m.shape[1]))
    monday=pd.Timestamp("1970-01-05",tz="UTC").value
    for yr,part in ref.groupby("year",sort=True):
        win=(part.start.to_numpy()-monday)//WEEK
        win=win-win.min()
        W=int(win.max())+1
        sums=np.zeros((W,m.shape[1]))
        np.add.at(sums,win,m[part.index])
        index=((rng.integers(W,size=(n,(W+block-1)//block,1))+np.arange(block))%W).reshape(n,-1)[:,:W]
        for a in range(0,n,250):
            total[a:a+250]+=sums[index[a:a+250]].sum(1)
    require((total[:,[5,6,10]]>0).all(),"Denominador nulo en remuestreo")
    points=stats(m.sum(0,keepdims=True))[0]
    bounds=np.quantile(stats(total),[.025,.975],axis=0)
    return {k:[float(point),float(lo),float(hi)] for k,point,(lo,hi) in zip(
        ["reduction_pinball","reduction_MAE","delta_IS80","delta_width80","delta_coverage80"],
        points,bounds.T)}

def audit(root):
    ds=checked(root/"dataset/C122_dataset.npz",DATA)
    ff=checked(root/"resultados/predicciones_OOF.csv.gz",CSV)
    with np.load(ds,allow_pickle=False) as a:
        meta=pd.DataFrame({k:a[k] for k in KEY+["phase","R"]})
    require(len(meta)==24262 and meta.year.between(2006,2024).all(),"Universo diferente")
    for k in KEY[:2]:
        dt=pd.to_datetime(meta[k],unit="ns",utc=True)
        require((dt.dt.year==meta.year).all(),"Fecha fuera de rango o año inconsistente")
    require((meta.start<meta.end).all() and (meta.end.to_numpy()[:-1]<=meta.start.to_numpy()[1:]).all(),
            "Fases superpuestas o desordenadas")
    fc=pd.read_csv(ff,compression="gzip",float_precision="round_trip")
    ref,pred=align(meta,fc)
    require(ref.groupby("year").size().to_dict()==YEAR_COUNTS,"Conteos anuales OOF distintos")
    require(set(ref.phase)=={"TK","TK+LD","LD","LD+NY","NY"},"Fases inesperadas")
    y=ref.R.to_numpy(float)
    metrics={m:score(y,p) for m,p in pred.items()}
    for m,s in metrics.items():
        within([s["pinball"],s["mae_P50"],s["interval80"]["coverage"],s["interval80"]["width"]],EXPECTED[m],m)
    details={}
    for group in [["year"],["phase"],["year","phase"]]:
        details["_".join(group)]={}
        for key,idx in ref.groupby(group).indices.items():
            details["_".join(group)][str(key)]={m:score(y[idx],p[idx]) for m,p in pred.items()}
    p1,p2=[pred[m] for m in MODELS[:2]]
    year_gain=[float(1-pin(y[i],p1[i]).mean()/pin(y[i],p2[i]).mean()) for _,i in sorted(ref.groupby("year").indices.items())]
    within(year_gain,EXPECTED_YEAR,"reducción anual")
    ci={str(b):block_summary(ref,y,p1,p2,block=b) for b in (4,2,8)}
    within(ci["4"]["reduction_pinball"],EXPECTED_SKILL,"intervalo bootstrap")
    return dict(stage="R18.0",status="RECEIPT_REPRODUCED",dataset_sha256=DATA,forecast_sha256=CSV,
                n=len(ref),n_models=len(pred),n_oof_rows=len(fc),training=False,quantiles=Q.tolist(),
                scope="R17 ya emitido, sin certificar preapertura estricta. Alertas con P50, no probabilidades.",
                annual_reduction_2020_2024=year_gain,metrics=metrics,
                comparison="C122_2006 frente a C122_2016. Reducciones positivas favorecen 2006. Delta = 2006 menos 2016.",
                bootstrap="Por semanas, 5000 réplicas, semilla 67. Cada vector contiene estimación, límite inferior y superior nominales al 95%.",
                bootstrap_by_weeks=ci,details=details)

def self_test():
    y=np.array([5.,20.,40.,45.])
    p=np.array([[6,8,9,10,11],[10,12,19,25,30],[30,35,40,50,55],[10,20,25,30,40]],float)
    s=score(y,p)
    within(s["interval80"]["coverage"],.5,"cobertura")
    within(s["interval80"]["IS"],(5+20+25+30+10+50)/4,"IS80")
    within(s["alerts_P50_ge_g"]["40"]["sensitivity"],.5,"empate de umbral")
    meta=pd.DataFrame({"start":np.arange(4)*WEEK,"end":np.arange(4)*WEEK+10,"year":2020,"R":y})
    fc=pd.concat([meta[KEY].assign(model=m,**dict(zip(NAMES,p.T))) for m in MODELS],ignore_index=True)
    ref,preds=align(meta,fc.iloc[::-1])
    within(preds[MODELS[0]],p,"orden")
    ci=block_summary(ref,y,p,p,block=2,n=50)
    within(ci['reduction_pinball'],[0,0,0],"bootstrap pareado")
    for fun in [lambda:score(y,p[:,::-1]),lambda:align(meta,pd.concat([fc,fc.iloc[[0]]])),
                lambda:align(meta,fc.iloc[1:]),lambda:align(meta.iloc[1:],fc)]:
        try:
            fun()
        except ValueError:
            continue
        raise ValueError("La prueba negativa debía fallar")
    print("Comprobaciones internas correctas. No se han leído archivos R17.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    group=ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--self-test",action="store_true")
    group.add_argument("--run",type=Path,help="Carpeta R17_C122 que contiene dataset y resultados")
    ap.add_argument("--out",type=Path,help="JSON nuevo fuera de los originales. Sin esta opción imprime el JSON.")
    args=ap.parse_args()
    if args.self_test:
        self_test()
        return
    try:
        if args.out:
            require(not args.out.resolve().is_relative_to(args.run.resolve()),"Guarda el informe fuera de R17")
            require(not args.out.exists(),"El destino ya existe")
        result=audit(args.run)
        body=json.dumps(result,allow_nan=False,indent=2,ensure_ascii=False)
        if args.out:
            with args.out.open("x",encoding="utf-8") as out:
                out.write(body+"\n")
            print("Cotejo correcto. Informe guardado en",args.out)
            print(json.dumps({k:result[k] for k in ("status","n","bootstrap_by_weeks")},indent=2))
        else:
            print(body)
    except (ValueError,OSError,KeyError) as exc:
        ap.error(str(exc))
if __name__=="__main__":
    main()
