#!/usr/bin/env python3
"""R18.1, registered design. --prepare never fits; --execute requires separate consent.
Only pinned 2006–2024 inputs. No trading/direction analysis or 2025–26 access.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[k]="2"
import argparse
import json
import time
import resource
import sys
from collections import defaultdict, deque
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import average_precision_score
import preapertura_R18_0 as pre
import ampliar_C122 as src
import R18_0_verificar_C122 as receipt

M=src.M
Q=receipt.Q
PHASES=tuple(src.PHASES)
PAIRS=pre.PAIRS
PARAM=dict(max_iter=80,learning_rate=.06,max_leaf_nodes=15,min_samples_leaf=45,
           l2_regularization=2.,early_stopping=False,random_state=67)
C11=("duration","weekday","hour","cal_TK","cal_TK_LD","cal_LD","cal_LD_NY","cal_NY","ATR_anchor","ATR_anchor_age","p1_gap")
BRANCHES=("B0","B1","M","C11","PLACEBO","B0_PRE2","CALENDAR","ATR_MOVIL")
FITS=BRANCHES[:6]
PRE_SHA="78384b60505249d30e3b853eb32e985bf7c52acc9f532ef41be3c068ea854e11"
LEDGER_SHA="34aea38ed7a81a2f8dada4d1b15b5f777c8e6addc0959126e0dea2450163ae63"
SOURCE_HASHES={"ampliar_C122.py":pre.SRC_SHA,
 "preapertura_R18_0.py":"3a48806432cd304a0096b03f4ccf1cedc6bf330b40fe27773241c24f9e309548",
 "R18_0_verificar_C122.py":"d5ad0074cba2cfda0919b671b2e10ffef3f2bf1463c3685691fa3de5441aebb1"}
EPS=1e-8
NBOOT=10000
ALPHA=.05/3
WEEK=7*1440*M
MONDAY=pd.Timestamp("1970-01-05",tz="UTC").value

def require(ok,msg):
    if not ok: raise ValueError(msg)

def dump(p,obj):
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+"\n")

def same(a,b):
    return np.allclose(a,b,rtol=0,atol=1e-9,equal_nan=True)

def equal(a,b):
    return np.array_equal(a,b)

def read_npz(p):
    with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}

def sources():
    require(sklearn.__version__=="1.8.0","Requiere sklearn 1.8.0 (receta congelada)")
    for k,h in SOURCE_HASHES.items():src.expect(Path(__file__).parent/k,h)

def check_time(d):
    z=pre.schedule(2006,2024)
    for k in ("start","end","year","phase","duration"):
        require(equal(d[k],z[k].to_numpy()),"Agenda no coincide: "+k)
    require(equal(d["cut"],d["start"]-M),"Corte PRE incorrecto")
    require(d["X"].shape==(len(z),122) and equal(d["names"],pre.canonical_names()),"122 columnas/orden")
    require(not np.isinf(d["X"]).any(),"Inf en X")
    require((d["last_bar_end"]<=d["cut"]).all() and (d["prior_end"]<=d["cut"]).all(),"Fuente futura")
    require(equal(d["ready"],d["reference_ready"]&np.isfinite(d["atr"])&(d["atr"]>0)),"Elegibilidad técnica")
    require(equal(d["observed"],np.isfinite(d["R"])) and (d["R"][d["observed"]]>=0).all(),"Etiqueta incompleta")
    return z

def window_vol(t,b,c):
    """b: (minutos,6,4) BID. Exactly 60 starts in [c-60m,c)."""
    lo,hi=np.searchsorted(t,[c-60*M,c])
    out=np.full(6,np.nan)
    if hi-lo!=60 or not equal(t[lo:hi],np.arange(c-60*M,c,M,dtype=np.int64)):
        return out
    seg=b[lo:hi]
    valid=np.isfinite(seg).all(axis=(0,2))
    if valid.any():
        # Close of each consecutive five-minute block, first opening.
        prices=np.concatenate([seg[0:1,:,0],seg[4::5,:,3]],axis=0)[:,valid]
        require((prices>0).all(),"Precio no positivo")
        out[valid]=np.sqrt(np.square(np.log(prices[1:]/prices[:-1])).sum(0))
    return out

def normalize(v,phase,duration):
    """Last 252 scheduled, even if invalid; same phase/duration, current excluded."""
    z=np.full_like(v,np.nan);n=np.zeros(v.shape,dtype=np.int16)
    med=np.full_like(v,np.nan)
    history=defaultdict(lambda:deque(maxlen=252))
    for i,key in enumerate(zip(phase,duration)):
        h=history[key]
        if h:
            a=np.array(h);n[i]=np.isfinite(a).sum(0)
            for j in np.flatnonzero((n[i]>=60)&np.isfinite(v[i])):
                med[i,j]=np.median(a[np.isfinite(a[:,j]),j])
                z[i,j]=np.log((v[i,j]+EPS)/(med[i,j]+EPS))
        h.append(v[i].copy())
    return z,n,med

def factor(z,phase):
    f=np.full(len(z),np.nan);lag=f.copy();last={}
    k=np.isfinite(z[:,1:]).sum(1)
    for i,p in enumerate(phase):
        lag[i]=last.get(p,np.nan)
        if k[i]>=4:f[i]=np.median(z[i,1:][np.isfinite(z[i,1:])])
        last[p]=f[i] # previous scheduled same phase, even if missing
    return f,lag,k

def scan_panel(root,agenda,prefix_ids):
    """Read exactly 19 authenticated partitions. Stream auxiliaries by year."""
    p=root/"informe_A4P.json";src.expect(p,src.PANEL_SHA)
    manifest=json.loads(p.read_text())
    require(manifest["status"]=="COMPLETE_PROVISIONAL" and manifest["timezone"]=="EET_CIVIL_EU_PROVISIONAL","Panel no autorizado")
    parts={x["file"]:x for x in manifest["partitions"]}
    require(set(parts)=={f"panel_{y}.csv.gz" for y in range(2006,2025)} and len(manifest["partitions"])==19,"Particiones fuera de alcance")
    t0=np.empty(0,np.int64);b0=np.empty((0,6,4));last=-1
    ts=[];bs=[];v=np.full((len(agenda),6),np.nan);pref={}
    counts=[]
    for y in range(2006,2025):
        name=f"panel_{y}.csv.gz";p=root/name;m=parts[name]
        src.expect(p,m["sha256"]);require(p.stat().st_size==m["bytes"],"Tamaño")
        d=pd.read_csv(p,usecols=["timestamp_utc"]+pre.NAMES,dtype={k:"float64" for k in pre.NAMES})
        dt=pd.to_datetime(d.timestamp_utc,format="%Y-%m-%d %H:%M:%SZ",utc=True)
        require((dt.dt.year==y).all() and len(d)==m["minutes"],"Partición/año")
        t=dt.to_numpy(dtype="datetime64[ns]").astype(np.int64)
        require(len(t)>0 and t[0]>last and (t%M==0).all() and (np.diff(t)>0).all(),"Reloj")
        b=d[pre.NAMES].to_numpy().reshape(-1,6,4);del d
        ok=np.isfinite(b).all(2)
        require((ok|np.isnan(b).all(2)).all(),"OHLC parcial")
        a=b[ok];require((a>0).all() and (a[:,1]>=np.maximum(a[:,0],a[:,3])).all() and (a[:,2]<=np.minimum(a[:,0],a[:,3])).all(),"OHLC inválido")
        own=b[:,0,:][ok[:,0]]*100000;rounded=np.rint(own)
        require((abs(own-rounded)<=1e-6).all(),"Gramática EURUSD")
        ts.append(t[ok[:,0]]);bs.append(rounded.astype(np.int64));del own,rounded,a
        tt=np.concatenate((t0,t));bb=np.concatenate((b0,b))
        c=agenda.start.to_numpy()-M
        # For Jan 1 midnight openings, cut belongs to preceding year. Include
        # first 60 minutes of current calendar year as well as predecessor tail.
        for i in np.flatnonzero(agenda.year.to_numpy()==y):
            v[i]=window_vol(tt,bb,c[i])
            if i in prefix_ids:
                j=np.searchsorted(tt,c[i]);pref[i]=window_vol(tt[:j],bb[:j],c[i])
                require(same(pref[i],v[i]),"Fuga ventana externa")
        t0=t[-60:].copy();b0=b[-60:].copy();last=t[-1]
        counts.append({"year":y,"minutes":len(t),"sha256":m["sha256"],"bid":dict(zip(PAIRS,ok.sum(0).astype(int).tolist()))})
        print("Panel y ventanas verificados",y,flush=True)
    t,b=np.concatenate(ts),np.concatenate(bs);pre.validate_bars(t,b)
    return t,b,v,pref,counts

def baseline(d,year):
    """R09 CAL annual and ATR_MOVIL, adapted to PRE and additional embargo.
    CAL uses all eligible annual training rows by phase/duration, frozen.
    ATR_MOVIL uses last 252 eligible complete resolved phases of that group.
    """
    n=len(d["start"]); cal=np.full((n,5),np.nan);atr=cal.copy()
    eligible=d["ready"]&d["observed"]
    train=train_mask(d,year,d["ready"])
    group=defaultdict(list)
    for j in np.flatnonzero(train):
        group[(d["phase"][j],int(d["duration"][j]))].append(j)
    fixed={key:np.quantile(d["R"][ix],Q) for key,ix in group.items()}
    hist=defaultdict(lambda:deque(maxlen=252));ptr=0
    for i in np.flatnonzero(d["year"]==year):
        while ptr<i and d["end"][ptr]<=d["cut"][i]:
            if eligible[ptr]:hist[(d["phase"][ptr],int(d["duration"][ptr]))].append(ptr)
            ptr+=1
        if not d["ready"][i]:continue
        key=(d["phase"][i],int(d["duration"][i]))
        h=np.array(hist[key],int)
        require(key in fixed and len(h)>0,"Referencia R09 sin antecedentes")
        cal[i]=fixed[key];atr[i]=np.quantile(d["R"][h]/d["atr"][h],Q)*d["atr"][i]
    return cal,atr

def audit_inputs(r180,r17):
    a=json.loads((r180/"informe_R18_0.json").read_text())
    require(a["status"]=="TECHNICAL_AUDIT_PROVISIONAL" and a["receipt_status"]=="RECEIPT_REPRODUCED" and a["source_years"]==[2006,2024] and a["holdout_accessed"] is False and a["training"] is False,"R18.0 no coincide")
    require(a["reference_parity"]=={"n":24262,"features":2959964,"features_equal":2959964},"Paridad")
    require(a["pre_sha256"]==PRE_SHA and a["ledger_sha256"]==LEDGER_SHA,"Huellas R18.0")
    src.expect(r180/"PRE_1min.npz",PRE_SHA);src.expect(r180/"agenda_PRE_1min.csv.gz",LEDGER_SHA)
    d=read_npz(r180/"PRE_1min.npz");agenda=check_time(d)
    led=pd.read_csv(r180/"agenda_PRE_1min.csv.gz")
    for k in ("start","end","year","phase","duration","cut","ready","observed","n_minutes","prior_end","last_bar_end"):
        require(equal(led[k].to_numpy(),d[k]),"Ledger: "+k)
    require(not led.forecast_emitted.any(),"Agenda original alterada")
    ds=r17/"dataset/C122_dataset.npz";fc=r17/"resultados/predicciones_OOF.csv.gz"
    src.expect(ds,receipt.DATA);src.expect(fc,receipt.CSV)
    ref=read_npz(ds)
    require(len(ref["year"])==24262 and ((ref["year"]>=2006)&(ref["year"]<=2024)).all(),"R17 dataset")
    meta=pd.DataFrame({k:ref[k] for k in ("start","end","year","phase","R")})
    key,p=receipt.align(meta,pd.read_csv(fc,float_precision="round_trip"))
    require(key.groupby("year").size().to_dict()==receipt.YEAR_COUNTS,"R17 claves")
    loc=pd.MultiIndex.from_frame(agenda[receipt.KEY]).get_indexer(pd.MultiIndex.from_frame(key[receipt.KEY]))
    require((loc>=0).all() and len(np.unique(loc))==6449 and same(d["R"][loc],key.R) and equal(d["phase"][loc],key.phase),"Paridad de etiquetas")
    require(d["ready"][loc].all() and d["observed"][loc].all(),"Claves PRE sin etiqueta o emisión")
    return d,agenda,led,loc,p["C122_2006"]

def prep_run(panel,r17,r180,out):
    sources()
    d,agenda,led,archive,ref=audit_inputs(r180,r17)
    # Fixed sample: one March TK+LD per fitted year, independent of outcome.
    months=pd.to_datetime(agenda.start,utc=True).dt.month.to_numpy()
    ids=[]
    for yr in range(2016,2025):
        ix=np.flatnonzero((d["year"]==yr)&(months==3)&(d["phase"]=="TK+LD")&d["ready"])
        require(len(ix)>0,"Sin prefijo fijo");ids.append(int(ix[0]))
    t,b,v,vprefix,inventory=scan_panel(panel,agenda,set(ids))
    for j,p in enumerate(PAIRS):
        require(equal(np.isfinite(v[:,j]),led[p+"_window60_complete"].to_numpy()),"Ventana no coincide R18.0 "+p)
    z,n,med=normalize(v,d["phase"],d["duration"]);f,lag,k=factor(z,d["phase"])
    x2,s2=pre.features(t,b,agenda,d["names"].tolist(),2)
    require(equal(s2["observed"],d["observed"]) and same(s2["R"],d["R"]),"Objetivo PRE2 alterado")
    require(s2["ready"][archive].all(),"PRE2 no emite en archivo")
    prefixes=[]
    for i in ids:
        row={}
        for delay in (1,2):
            cut=d["start"][i]-delay*M;j=np.searchsorted(t,cut)
            x,s=pre.features(t[:j],b[:j],agenda.iloc[:i+1],d["names"].tolist(),delay)
            expected=d["X"][i] if delay==1 else x2[i]
            require(same(x[-1],expected) and not s["observed"][-1] and s["ready"][-1],"Fuga prefijo EURUSD")
            row[delay]=(x[-1],s["atr"][-1])
        vv=v[:i+1].copy();vv[-1]=vprefix[i]
        zz,_,_=normalize(vv,d["phase"][:i+1],d["duration"][:i+1])
        ff,ll,_=factor(zz,d["phase"][:i+1])
        require(same(zz[-1],z[i]) and same([ff[-1],ll[-1]],[f[i],lag[i]]),"Fuga prefijo factor")
        prefixes.append((row[1][0],row[1][1],row[2][0],row[2][1],zz[-1,0],ff[-1],ll[-1]))
        print("Prefijo verificado",d["year"][i],"PRE1/PRE2 y factor",flush=True)
    d.update(X2=x2,atr2=s2["atr"],ready2=s2["ready"],V=v,Z=z,F=f,F_lag=lag,ref_counts=n,ref_medians=med,k_external=k,
             archive=archive,R17=ref,prefix_ids=np.array(ids),
             prefix_X=np.array([x[0] for x in prefixes]),prefix_atr=np.array([x[1] for x in prefixes]),
             prefix_X2=np.array([x[2] for x in prefixes]),prefix_atr2=np.array([x[3] for x in prefixes]),
             prefix_Z=np.array([x[4:] for x in prefixes]))
    out.mkdir(parents=True)
    p=out/"R18_1_PRE.npz";np.savez_compressed(p,**d)
    ledger=agenda.copy()
    for name in ("cut","ready","observed","n_minutes","k_external"):ledger[name]=d[name]
    for j,pair in enumerate(PAIRS):
        ledger[pair+"_raw_valid"]=np.isfinite(v[:,j]);ledger[pair+"_z_valid"]=np.isfinite(z[:,j]);ledger[pair+"_ref_n"]=n[:,j]
    ledger["F_valid"]=np.isfinite(f);ledger["F_lag_valid"]=np.isfinite(lag);ledger["forecast_emitted"]=False
    ledger["archived"]=np.isin(np.arange(len(v)),archive)
    ledger.to_csv(out/"agenda_PRE.csv.gz",index=False,compression="gzip")
    report=dict(stage="R18.1-PREP",status="PREPARED_NO_TRAINING",source_years=[2006,2024],scheduled=len(v),clock="EET_CIVIL_EU_PROVISIONAL",m1_semantics="START_ASSUMED_NOT_INDEPENDENTLY_CERTIFIED",
      latency="ZERO_ASSUMED",holdout_accessed=False,training=False,archive=len(archive),prefix_cases=len(ids),prefix_model="PENDING_AUTHORIZATION",power="PENDING_INTERNAL_OOF",
      input_sha256={"PRE":PRE_SHA,"ledger":LEDGER_SHA,"R17_dataset":receipt.DATA,"R17_OOF":receipt.CSV,"panel_manifest":src.PANEL_SHA},
      panel_inventory=inventory,coverage=coverage(d),prepared_sha256=src.sha(p),ledger_sha256=src.sha(out/"agenda_PRE.csv.gz"),script_sha256=src.sha(Path(__file__)))
    dump(out/"informe_PREP.json",report)
    print(json.dumps({k:v for k,v in report.items() if k!="panel_inventory"},indent=2),flush=True)

def coverage(d):
    # Denominator: every technically eligible emission, before knowing R.
    out={}
    for family,groups in (("year",d["year"]),("phase",d["phase"])):
        out[family]={}
        for g in np.unique(groups):
            mask=(groups==g)&d["ready"];N=int(mask.sum())
            vals={p:int((mask&np.isfinite(d["Z"][:,j])).sum()) for j,p in enumerate(PAIRS)}
            F=int((mask&np.isfinite(d["F"])).sum());both=int((mask&np.isfinite(d["F"])&np.isfinite(d["Z"][:,0])).sum())
            out[family][str(g)]={"eligible":N,"valid_z":vals,"F":F,"F_rate":F/N if N else None,"own_F":both,"joint_rate":both/N if N else None}
    return out

def train_mask(d,year,ready):
    # Extra embargo = previous UTC weekday, from its midnight, no labels after it.
    cut=(pd.Timestamp(f"{year}-01-01",tz="UTC")-pd.offsets.BDay(1)).value
    return (d["year"]<year)&(d["end"]<cut)&ready&d["observed"]

def design(d):
    own=d["Z"][:,0];x=d["X"];c11=[list(d["names"]).index(k) for k in C11]
    return {"B0":x,"B1":np.column_stack((x,own)),"M":np.column_stack((x,own,d["F"])),
          "C11":x[:,c11],"PLACEBO":np.column_stack((x,own,d["F_lag"])),"B0_PRE2":d["X2"]}

def valid_masks(d,yr):
    b=train_mask(d,yr,d["ready"]);j=b&np.isfinite(d["Z"][:,0])&np.isfinite(d["F"])
    return {"B0":b,"B1":j,"M":j,"C11":b,
        "PLACEBO":j,"B0_PRE2":train_mask(d,yr,d["ready2"])}

def fit_models(X,y,a,mask):
    require(mask.sum()>=100 and np.isfinite(y[mask]).all() and (a[mask]>0).all(),"Ajuste insuficiente")
    models=[]
    for level in Q:
        model=HistGradientBoostingRegressor(loss="quantile",quantile=level,**PARAM)
        model.fit(X[mask],y[mask]/a[mask],sample_weight=a[mask]/a[mask].mean());models.append(model)
    return models

def predict(models,X,a):
    require(np.isfinite(a).all() and (a>0).all(),"Ancla no válida")
    raw=np.column_stack([m.predict(X) for m in models])*a[:,None]
    require(np.isfinite(raw).all(),"Predicción inválida")
    return np.sort(np.maximum(raw,0),axis=1),int((np.diff(raw,axis=1)<0).any(1).sum())

def fold(d,designs,year):
    """Fit exactly 6 HGB specs; emit all ready rows irrespective of observed label."""
    masks=valid_masks(d,year);N=len(d["start"]);p={k:np.full((N,5),np.nan) for k in BRANCHES}
    te=(d["year"]==year)&d["ready"];own=np.isfinite(d["Z"][:,0]);fv=np.isfinite(d["F"]);lv=np.isfinite(d["F_lag"])
    # Separate valid raw output from published fallback.
    valid={"B0":te,"B1":te&own,"M":te&own&fv,"C11":te,
       "PLACEBO":te&own&lv,"B0_PRE2":(d["year"]==year)&d["ready2"]}
    pfx=int(np.flatnonzero(d["year"][d["prefix_ids"]]==year)[0]);idx=int(d["prefix_ids"][pfx])
    x=d["prefix_X"][pfx];a=d["prefix_atr"][pfx];z,f,l=d["prefix_Z"][pfx]
    cols=[list(d["names"]).index(k) for k in C11]
    prefix={"B0":x,"B1":np.r_[x,z],"M":np.r_[x,z,f],"C11":x[cols],"PLACEBO":np.r_[x,z,l],"B0_PRE2":d["prefix_X2"][pfx]}
    report={"train":{},"crossings_before_sort":{},"prefix_model_comparisons":{},"batch_inference_seconds":{}}
    for name in FITS:
        a0=d["atr2"] if name=="B0_PRE2" else d["atr"];k=masks[name];ok=valid[name]
        model=fit_models(designs[name],d["R"],a0,k)
        tick=time.perf_counter()
        if ok.any():p[name][ok],cross=predict(model,designs[name][ok],a0[ok])
        else:cross=0
        report["batch_inference_seconds"][name]={"rows":int(ok.sum()),"seconds":time.perf_counter()-tick}
        report["train"][name]=int(k.sum());report["crossings_before_sort"][name]=cross
        if ok[idx]:
            q,_=predict(model,prefix[name][None,:],np.array([d["prefix_atr2"][pfx] if name=="B0_PRE2" else a]))
            require(equal(q[0],p[name][idx]),"Cambio de pronóstico al truncar prefijo "+name)
            report["prefix_model_comparisons"][name]="PASS"
        else:report["prefix_model_comparisons"][name]="FALLBACK_OR_NOT_EMITTED"
        del model
    p["B1"][te&~own]=p["B0"][te&~own]
    p["M"][te&~(own&fv)]=p["B1"][te&~(own&fv)]
    p["PLACEBO"][te&~(own&lv)]=p["B1"][te&~(own&lv)]
    p["CALENDAR"],p["ATR_MOVIL"]=baseline(d,year)
    for name in BRANCHES:
        ok=valid[name] if name=="B0_PRE2" else te
        require(np.isfinite(p[name][ok]).all() and np.isnan(p[name][~ok]).all(),"Emisión incompleta "+name)
    print("Corte",year,"ajustes",report["train"],flush=True)
    return p,report

def weeks(d,mask,mat,year):
    # Entire UTC calendar year; include weeks with no comparison row.
    lo=(pd.Timestamp(f"{year}-01-01",tz="UTC").value-MONDAY)//WEEK
    hi=(pd.Timestamp(f"{year}-12-31",tz="UTC").value-MONDAY)//WEEK
    ix=mask&(d["year"]==year)
    w=(d["start"][ix]-MONDAY)//WEEK-lo
    sums=np.zeros((hi-lo+1,mat.shape[1]));np.add.at(sums,w,mat[ix])
    return sums

def resample(sums,rng,block,n=NBOOT):
    W=len(sums)
    ids=((rng.integers(W,size=(n,(W+block-1)//block,1))+np.arange(block))%W).reshape(n,-1)[:,:W]
    return sums[ids].sum(1)

def pb(y,p):
    return receipt.pin(y,p).mean(1)

def reduction(a,b):
    if not len(a) or b.sum()<=0:return None
    return float(1-a.sum()/b.sum())

def bootstrap(d,mask,a,b,block,n=NBOOT):
    rng=np.random.default_rng(67);mat=np.column_stack((a,b));tot=np.zeros((n,2))
    for yr in np.unique(d["year"][mask]):
        tot+=resample(weeks(d,mask,mat,int(yr)),rng,block,n)
    require((tot[:,1]>0).all(),"Bootstrap denominador cero")
    delta=1-tot[:,0]/tot[:,1]
    return {"point":reduction(a[mask],b[mask]),"CI95":np.quantile(delta,[.025,.975]).tolist(),
        "CI98_333":np.quantile(delta,[ALPHA/2,1-ALPHA/2]).tolist(),"bootstrap_median":float(np.median(delta))}

def power(d,loss_M,loss_B1,mask,n=NBOOT):
    """Centered internal paired differences; project five year-block draws.
    A constant absolute improvement per phase is injected relative to prior mean B1.
    Empirical pivotal rejection threshold, model-based planning estimate, not test result.
    """
    require(set(d["year"][mask])=={2017,2018,2019},"Potencia solo 2017–19")
    base=loss_B1[mask].mean();diff=(loss_B1-loss_M)
    center=diff[mask].mean()
    require(base>0,"Pérdida control nula")
    mat=np.column_stack((diff-center,loss_B1,np.ones(len(diff))))
    rng=np.random.default_rng(67);tot=np.zeros((n,3))
    for _ in range(5):
        choose=rng.integers(0,3,size=n)
        for j,yr in enumerate((2017,2018,2019)):
            ok=choose==j
            if ok.any():tot[ok]+=resample(weeks(d,mask,mat,yr),rng,4,int(ok.sum()))
    require((tot[:,1:]>0).all(),"Potencia denominador nulo")
    null=tot[:,0]/tot[:,1]
    critical=float(np.quantile(null,1-ALPHA/2))
    needed=(critical*tot[:,1]-tot[:,0])/(base*tot[:,2])
    mde=max(0.,float(np.quantile(needed,.8)))
    return {"method":"block-centered internal loss, projected 5 resampled years, fixed paired loss shift",
       "inner_years":[2017,2018,2019],"n_internal":int(mask.sum()),"replications":n,
       "alpha_bilateral":ALPHA,"MDE80":mde,"power_at_1pct":float((needed<=.01).mean()),
       "power_at_3pct":float((needed<=.03).mean()),"adequate_at_1pct":mde<=.01,
       "assumptions":"Historical dependence and variance transportable; retrospective; approximate, conditional on fixed forecasts"}

def analyze(d,p,archive_mask,pow_report):
    y=d["R"];mask=archive_mask
    loss={k:pb(y,v) for k,v in p.items()}
    b=loss["B1"];m=loss["M"];b0=loss["B0"]
    actual=np.isfinite(d["Z"][:,0])&np.isfinite(d["F"]);common=mask&actual
    # All primary rows mandatory; no pairwise deletion or threshold tuning.
    for k in p:
        require(np.isfinite(loss[k][mask]).all(),"Falta pronóstico archivo "+k)
    ci={str(w):bootstrap(d,mask,m,b,w) for w in (4,2,8)}
    annual={str(yr):reduction(m[mask&(d["year"]==yr)],b[mask&(d["year"]==yr)]) for yr in range(2020,2025)}
    phases={ph:reduction(m[mask&(d["phase"]==ph)],b[mask&(d["phase"]==ph)]) for ph in PHASES}
    loo={str(yr):reduction(m[mask&(d["year"]!=yr)],b[mask&(d["year"]!=yr)]) for yr in range(2020,2025)}
    metrics={k:receipt.score(y[mask],q[mask]) for k,q in p.items()}
    # Same paired rows for all competitors and every bootstrap.
    contrasts={k:bootstrap(d,mask,m,loss[k],4) for k in p if k not in ("M","B1")}
    joint=coverage(d)
    f_year=all(joint["year"][str(yr)]["F_rate"]>=.90 for yr in range(2020,2025))
    # Outer period phase denominator, not 2006 warm-up.
    external=d["ready"]&(d["year"]>=2020)
    f_phase={ph:float(np.isfinite(d["F"][external&(d["phase"]==ph)]).mean()) for ph in PHASES}
    mae=metrics["M"]["mae_P50"]/metrics["B0"]["mae_P50"]
    is80=metrics["M"]["interval80"]["IS"]/metrics["B0"]["interval80"]["IS"]
    r0=reduction(m[mask],b0[mask]);rc=reduction(m[common],b[common])
    gates={"point_ge_1pct":ci["4"]["point"]>=.01,"adjusted_LI_positive":ci["4"]["CI98_333"][0]>0,
        "better_B0":r0>0,"better_B1_common":rc is not None and rc>0,
        "f_coverage_year":f_year,"f_coverage_phase":all(v>=.8 for v in f_phase.values()),
        "MAE_guard":mae<=1.01,"IS80_guard":is80<=1.01,"4_of_5_years":sum(v>0 for v in annual.values())>=4,
        "3_of_5_phases":sum(v>0 for v in phases.values())>=3,"no_phase_worse_3pct":all(v>=-.03 for v in phases.values()),
        "block_sign":all(ci[str(w)]["bootstrap_median"]>0 for w in (2,8)),
        "leave_year_sign":all(v>0 for v in loo.values())}
    passed=all(gates.values())
    substantial=passed and ci["4"]["point"]>=.03 and r0>=.03 and ci["4"]["CI98_333"][0]>.01 and mae<=1 and is80<=1
    additional=(d["year"]>=2020)&d["ready"]&d["observed"]&~mask
    placebo=common&np.isfinite(d["F_lag"])
    def subset(ix,models):
        return {k:receipt.score(y[ix],p[k][ix]) for k in models} if ix.any() else {}
    details={}
    for group in ("year","phase","duration"):
        details[group]={str(g):subset(mask&(d[group]==g),list(p)) for g in np.unique(d[group][mask])}
    for yr in range(2020,2025):
        details.setdefault("year_phase",{})[str(yr)]={ph:subset(mask&(d["year"]==yr)&(d["phase"]==ph),list(p)) for ph in PHASES}
    age=d["X"][:,list(d["names"]).index("ATR_anchor_age")]
    # Descriptive freshness groups, no selection. A 15-minute age means no fresh M15 within its nominal cadence.
    details["anchor_age"]={"<=15min":subset(mask&(age<=15),list(p)),">15min":subset(mask&(age>15),list(p))}
    for group,ix in (("own_and_F",common),("additional",additional),("placebo_common",placebo)):
        models=[k for k in BRANCHES if np.isfinite(p[k][ix]).all()]
        details[group]=subset(ix,models)
    # Interpret placebo only as diagnostic; compare on shared actual/lagged support.
    plc=reduction(m[placebo],loss["PLACEBO"][placebo])
    classification="EXPLORATORY_PASS" if passed else "NO_PROMOTE"
    if ci["4"]["CI98_333"][1]<.01:classification="CLOSE_BELOW_PRACTICAL"
    elif not pow_report["adequate_at_1pct"]:classification="EXPLORATORY_UNDERPOWERED" if passed else "NO_PROMOTE_UNDERPOWERED"
    return {"status":classification,"gates":gates,"substantial":bool(substantial and pow_report["adequate_at_1pct"]),
      "primary_M_vs_B1":ci,"vs_B0":r0,"vs_B1_common":rc,
      "common_M_vs_B1_CI":bootstrap(d,common,m,b,4) if common.any() else None,"year":annual,"phase":phases,"leave_year_out":loo,
      "F_coverage_phase":f_phase,"metrics":metrics,"contrasts":contrasts,"details":details,
      "placebo_reduction":plc,"placebo_common_CI":bootstrap(d,placebo,m,loss["PLACEBO"],4) if placebo.any() else None,
      "B1_vs_B0":bootstrap(d,mask,b,b0,4),
      "B0_vs_R17":bootstrap(d,mask,b0,loss["R17"],4),
      "close_factor_if_not_passed":not passed,"n_archive":int(mask.sum()),"n_common":int(common.sum()),"n_additional":int(additional.sum()),
      "point_improvement_vs_B0":mae<=.99 and metrics["M"]["rmse_P50"]<=metrics["B0"]["rmse_P50"],
      "interval80_narrower_vs_B0":metrics["M"]["interval80"]["width"]<=.98*metrics["B0"]["interval80"]["width"] and .78<=metrics["M"]["interval80"]["coverage"]<=.82 and abs(metrics["M"]["interval80"]["coverage"]-.8)<=abs(metrics["B0"]["interval80"]["coverage"]-.8)+.005}

def diagnostic_alert(d,p,report_out):
    """No probability claims. Fixed P90 forecast score, per-phase historical 90th percentile."""
    out={}
    ref_q80=d["X"][:,list(d["names"]).index("ref_q80")]
    for yr in range(2020,2025):
        out[str(yr)]={}
        prior=(d["year"]>=yr-3)&(d["year"]<yr)&d["ready"]
        # Archive-only test; threshold only prior emitted OOF, not dependent on current outcome.
        af=np.zeros(len(d["start"]),bool);af[d["archive"]]=True
        test=af&(d["year"]==yr)
        for ph in PHASES:
            i=prior&(d["phase"]==ph);j=test&(d["phase"]==ph)
            tab={}
            for model in ("B0","B1","M"):
                # prior predictions were generated at their own annual fold and cutoff.
                h=p[model][i,4];h=h[np.isfinite(h)]
                require(len(h)>=40,"Historial de avisos")
                th=float(np.quantile(h,.9))
                pred=p[model][j,4]>=th
                y=d["R"][j]
                event=y>=40
                rel=y>=ref_q80[j]
                tab[model]={"threshold_P90":th,"n":len(y),"notice_rate":float(pred.mean()),
                   "events":int(event.sum()),"alerts":int(pred.sum()),"hits":int((pred&event).sum()),
                   "precision":float(event[pred].mean()) if pred.any() and event.sum()>=30 and (~event).sum()>=30 else None,
                   "recall":float(pred[event].mean()) if event.sum()>=30 and (~event).sum()>=30 else None,
                   "base_rate":float(event.mean()),
                   "average_precision_P90":float(average_precision_score(event,p[model][j,4])) if event.sum()>=30 and (~event).sum()>=30 else None,
                   "gain_over_base":float(event[pred].mean()/event.mean()) if pred.any() and event.sum()>=30 and (~event).sum()>=30 else None,
                   "relative_P80_prior_events":int(rel.sum()),
                   "relative_P80_prior_hits":int((rel&pred).sum())}
            tab["comparable_rate_M_B1"]=abs(tab["M"]["notice_rate"]-tab["B1"]["notice_rate"])<=.02
            out[str(yr)][ph]=tab
    return out

def regimes(d,p):
    out={}
    own=d["Z"][:,0]
    af=np.zeros(len(own),bool);af[d["archive"]]=True
    for yr in range(2020,2025):
        tr=valid_masks(d,yr)["B1"]
        out[str(yr)]={}
        for ph in PHASES:
            h=tr&(d["phase"]==ph);ix=af&(d["year"]==yr)&(d["phase"]==ph)&np.isfinite(own)&np.isfinite(d["F"])
            q=np.quantile(own[h],[1/3,2/3]);f=np.quantile(d["F"][h],[1/3,2/3])
            out[str(yr)][ph]={"own_terciles":q.tolist(),"F_terciles":f.tolist()}
            for name,sel in (("own_low_external_high",ix&(own<=q[0])&(d["F"]>=f[1])),
                             ("own_high_external_low",ix&(own>=q[1])&(d["F"]<=f[0]))):
                n=int(sel.sum());v={"n":n}
                if n>=60:
                    v["M_vs_B1"]=reduction(pb(d["R"][sel],p["M"][sel]),pb(d["R"][sel],p["B1"][sel]))
                out[str(yr)][ph][name]=v
    return out

def execute_run(prepared,out):
    sources()
    report=json.loads((prepared/"informe_PREP.json").read_text())
    require(report["status"]=="PREPARED_NO_TRAINING" and report["holdout_accessed"] is False and report["source_years"]==[2006,2024] and report["training"] is False,"Preparación no válida")
    require(report["script_sha256"]==src.sha(Path(__file__)) and report["archive"]==6449 and report["prefix_cases"]==9,"Código o protocolo distinto")
    src.expect(prepared/"R18_1_PRE.npz",report["prepared_sha256"]);src.expect(prepared/"agenda_PRE.csv.gz",report["ledger_sha256"])
    d=read_npz(prepared/"R18_1_PRE.npz");check_time(d)
    require(len(d["archive"])==6449 and len(set(d["archive"]))==6449,"Archivo")
    N=len(d["start"]);arch=np.isin(np.arange(N),d["archive"])
    require((d["year"][arch]>=2020).all() and (d["ready"]&d["observed"])[arch].all(),"Cohorte archivo")
    require((d["year"][d["prefix_ids"]]==np.arange(2016,2025)).all(),"Pruebas por año")
    # All raw input provenance was pinned in prepare; verify reconstructed factor again.
    zz,nn,mm=normalize(d["V"],d["phase"],d["duration"]);ff,ll,kk=factor(zz,d["phase"])
    require(same(zz,d["Z"]) and equal(nn,d["ref_counts"]) and same(mm,d["ref_medians"]) and same(ff,d["F"]) and same(ll,d["F_lag"]) and equal(kk,d["k_external"]),"Factor no reproducible")
    designs=design(d);out.mkdir(parents=True)
    pp={k:np.full((N,5),np.nan) for k in BRANCHES}
    folds={};begin=time.perf_counter();cpu=time.process_time()
    # Do not fit or score any 2020–24 model before writing the internal power receipt.
    for yr in range(2016,2020):
        p,r=fold(d,designs,yr)
        for k in BRANCHES:pp[k][d["year"]==yr]=p[k][d["year"]==yr]
        folds[str(yr)]=r
    internal=(d["year"]>=2017)&(d["year"]<=2019)&d["ready"]&d["observed"]
    pow_report=power(d,pb(d["R"],pp["M"]),pb(d["R"],pp["B1"]),internal)
    dump(out/"potencia_PRE_EXTERNA.json",pow_report)
    print("POTENCIA PREVIA A 2020:",json.dumps(pow_report),flush=True)
    for yr in range(2020,2025):
        p,r=fold(d,designs,yr)
        for k in BRANCHES:pp[k][d["year"]==yr]=p[k][d["year"]==yr]
        folds[str(yr)]=r
    pp["R17"]=np.full((N,5),np.nan);pp["R17"][d["archive"]]=d["R17"]
    result=analyze(d,pp,arch,pow_report)
    result["alerts"]=diagnostic_alert(d,pp,out);result["regimes"]=regimes(d,pp)
    f=out/"predicciones_OOF.npz"
    np.savez_compressed(f,**{k:d[k] for k in ("start","end","cut","year","phase","duration","ready","ready2","observed","R","archive")},**pp)
    loss=out/"perdidas_pareadas.npz"
    np.savez_compressed(loss,start=d["start"],end=d["end"],year=d["year"],phase=d["phase"],archive=arch,
        **{k:receipt.pin(d["R"],v) for k,v in pp.items()})
    ledger=pd.read_csv(prepared/"agenda_PRE.csv.gz")
    ledger["forecast_emitted"]=(d["year"]>=2016)&d["ready"]
    ledger["B1_fallback_B0"]=ledger.forecast_emitted&~np.isfinite(d["Z"][:,0])
    ledger["M_fallback_B1"]=ledger.forecast_emitted&~(np.isfinite(d["Z"][:,0])&np.isfinite(d["F"]))
    ledger["B0_PRE2_emitted"]=(d["year"]>=2016)&d["ready2"]
    ledger.to_csv(out/"agenda_emisiones.csv.gz",index=False,compression="gzip")
    result.update(stage="R18.1",training=True,holdout_accessed=False,historical_development_only=True,
        clock="PROVISIONAL",power=pow_report,folds=folds,coverage=coverage(d),fits=270,
        params=PARAM,versions={"python":sys.version.split()[0],"numpy":np.__version__,"pandas":pd.__version__,"sklearn":sklearn.__version__},
        wall_seconds=time.perf_counter()-begin,cpu_seconds=time.process_time()-cpu,max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        prepared_sha256=report["prepared_sha256"],predictions_sha256=src.sha(f),loss_sha256=src.sha(loss),
        ledger_sha256=src.sha(out/"agenda_emisiones.csv.gz"),script_sha256=src.sha(Path(__file__)),
        forecast_prefix="PASS_AT_PREDECLARED_SAMPLES",calibration="OOF_DIAGNOSTICS_NO_RECALIBRATION",
        decision_scope="Retrospective, no confirmation; no further variants authorized")
    dump(out/"informe_R18_1.json",result)
    print(json.dumps({k:result[k] for k in ("stage","status","primary_M_vs_B1","gates","power","substantial","n_archive","n_common")},indent=2),flush=True)
    print("Informe:",out/"informe_R18_1.json")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument("--prepare",action="store_true");g.add_argument("--execute",action="store_true")
    p.add_argument("--panel",type=Path);p.add_argument("--r17",type=Path);p.add_argument("--r18-0",type=Path)
    p.add_argument("--prepared",type=Path);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--authorization",choices=["R18.1_TRAINING_AUTHORIZED"])
    a=p.parse_args()
    require(not a.out.exists(),"Usar salida nueva")
    for path in (a.panel,a.r17,a.r18_0,a.prepared):
        if path:require(not a.out.resolve().is_relative_to(path.resolve()),"Salida dentro de entrada")
    if a.prepare:
        require(a.panel and a.r17 and a.r18_0 and not a.authorization and not a.prepared,"PREP: falta entrada o argumento indebido")
        prep_run(a.panel,a.r17,a.r18_0,a.out)
    else:
        require(a.prepared and a.authorization=="R18.1_TRAINING_AUTHORIZED" and not(a.panel or a.r17 or a.r18_0),
            "Ajuste bloqueado: requiere autorización posterior y una preparación verificada")
        execute_run(a.prepared,a.out)

if __name__=="__main__":main()
