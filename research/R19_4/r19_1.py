#!/usr/bin/env python3
"""R19.1: only authenticated inputs; no real fit in --verify."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[k]="2"
import argparse, hashlib, json, time
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
import preapertura_R18_0 as pre

PAIRS=("EURUSD","GBPUSD","USDJPY","USDCAD","AUDUSD","NZDUSD","USDCHF")
YEARS=tuple(range(2016,2020))
Q=(.1,.25,.5,.75,.9)
PARAM=dict(loss="quantile",max_iter=80,learning_rate=.06,max_leaf_nodes=15,
           min_samples_leaf=45,l2_regularization=2.,early_stopping=False,random_state=67)
REPORT_SHA="60c2b7bafec504787c94470770d96473be84bce22f93fb4dc992b14066923242"
PROTOCOL_SHA="01996b7a7437837d9fcaf5eb0cf82ec0e98b539af1354554158f29dcc0ba65b6"
AUDIT_SHA="131c3dffb087ab7127fbfb1cf7f359200dfc9beb213adb634bfe31ee512c3873"
M=60_000_000_000
KEYS=("start","end","year","phase","duration")
AUTH="R19.1_LOCAL_TRAINING_AUTHORIZED"

def require(ok,msg):
    if not ok: raise ValueError(msg)

def sha(p):
    with open(p,"rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def check(p,h):
    require(sha(p)==h,"SHA-256 distinto: "+str(p))
    return p

def read(p,h):
    with np.load(check(p,h),allow_pickle=False) as n: return dict(n)

def eq(a,b):
    a,b=np.asarray(a),np.asarray(b)
    return a.shape==b.shape and np.array_equal(a,b,equal_nan=True) if a.dtype.kind in "fc" and b.dtype.kind in "fc" else np.array_equal(a,b)

def dump(p,d):
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+"\n")

def embargo(y):
    require(y in YEARS,"Corte no autorizado")
    return (pd.Timestamp(f"{y}-01-01",tz="UTC")-pd.offsets.BDay(1)).value

def train_mask(d,y):
    return (d["year"]>=2006)&(d["year"]<y)&(d["end"]<embargo(y))&d["ready"]&d["observed"]

def emissions(d,y,delay=1):
    require(y in YEARS,"Año de emisión prohibido")
    return (d["year"]==y)&d["ready" if delay==1 else "ready2"]

def validate(d,z,names):
    n=len(z)
    for k in KEYS: require(eq(d[k],z[k].to_numpy()),"Agenda "+k)
    require(eq(d["names"],names) and len(set(names))==122,"Orden de características")
    for k in ("ready","ready2","observed","reference_ready","reference_ready2","window60"):
        require(d[k].shape==(n,) and d[k].dtype==np.bool_,"Máscara "+k)
    for suff,delay in (("",1),("2",2)):
        x=d["X"+suff];a=d["atr"+suff];r=d["ready"+suff];c=d["cut"+suff]
        require(x.shape==(n,122) and not np.isinf(x).any(),"X inválido")
        require(eq(c,d["start"]-delay*M),"Corte PRE")
        for k in ("prior_end","last_bar_end"):require((d[k+suff]<=c).all(),"Fuente futura "+k)
        count=x[:,list(names).index("ref_n")]
        ref=np.isfinite(count)
        require(((count[ref]>=40)&(count[ref]<=252)&(count[ref]==np.floor(count[ref]))).all(),"ref_n")
        require(eq(ref,d["reference_ready"+suff]) and eq(r,ref&np.isfinite(a)&(a>0)),"Elegibilidad")
        require(eq(a,x[:,list(names).index("ATR_anchor")]),"ATR / X")
        age=x[:,list(names).index("ATR_anchor_age")]
        require((age[np.isfinite(age)]>=delay).all(),"ATR futuro")
    require(eq(d["observed"],d["n_minutes"]==d["duration"]) and eq(d["observed"],np.isfinite(d["R"])),"Etiqueta completa")
    require(((d["n_minutes"]>=0)&(d["n_minutes"]<=d["duration"])).all(),"Conteos")
    r=d["R"][d["observed"]]
    require((r>=0).all() and (abs(r*10-np.rint(r*10))<1e-7).all(),"Unidad pips")

def authenticate(root,r180,r181):
    require(sklearn.__version__=="1.8.0","Versión sklearn distinta")
    p=json.loads(check(Path(__file__).with_name("R19_Prerregistro_C122.json"),PROTOCOL_SHA).read_text())
    require(p["modelos"]["parametros"]==PARAM and p["modelos"]["cuantiles"]==list(Q),"Parámetros distintos")
    a=json.loads(check(root/"informe_R19_0.json",REPORT_SHA).read_text())
    require(a["status"]=="AUDIT_PASS_PROVISIONAL" and a["protocol_sha256"]==PROTOCOL_SHA and a["script_sha256"]==AUDIT_SHA and a["source_years"]==[2006,2024] and not any(a[k] for k in ("training","holdout_accessed","predictions_generated")),"Recibo")
    require(a["outer"]["pass_gates"] and a["outer_PRE2_sensitivity"]["pass_gates"],"Cobertura R19.0")
    h=p["procedencia"]["huellas_declaradas_para_cotejar_en_ubuntu_sin_verificacion_fisica_en_R19"]
    anchor=read(r180/"PRE_1min.npz",h["PRE_1min.npz"])
    f=read(r181/"predicciones_OOF.npz",h["frozen_R18_1_prediction_sha256"])
    z=pre.schedule(2006,2024); names=anchor["names"]
    require(len(names)==122 and set(names)==set(pre.canonical_names()),"Nombres ancla")
    ledger=pd.read_csv(check(root/"agenda_R19_0.csv.gz",a["ledger_sha256"]),float_precision="round_trip")
    require(len(ledger)==len(z)*7 and not ledger.duplicated(["start","pair"]).any() and set(ledger.pair)==set(PAIRS),"Agenda larga")
    require(not ledger.forecast_emitted.any(),"Emisión previa no esperada")
    data={};counts={}
    for pair in PAIRS:
        v=a["pairs"][pair]
        require(len(v["prefix_PRE1"])==8 and all(x["status"]=="PASS" for x in v["prefix_PRE1"]) and v["prefix_PRE2"]["status"]=="PASS","Prefijos R19.0")
        d=read(root/f"PRE_{pair}.npz",v["matrix_sha256"])
        validate(d,z,names)
        ll=ledger.loc[ledger.pair==pair].sort_values("start")
        for k in KEYS+("cut","ready","observed","n_minutes","R","atr","reference_ready","prior_end","last_bar_end","ready2","window60"):
            require(eq(d[k],ll[k].to_numpy()),f"Agenda {pair} {k}")
        for k in ("ready","ready2","observed"):
            require(int(d[k].sum())==v[k],"Conteos "+pair)
        require(int(d["window60"].sum())==v["windows60"],"Ventana")
        if pair=="EURUSD":
            for k in KEYS+("names","X","cut","ready","observed","R","atr","prior_end","last_bar_end","n_minutes","reference_ready"):
                require(eq(d[k],anchor[k]) or (d[k].dtype.kind=="f" and np.allclose(d[k],anchor[k],rtol=0,atol=1e-9,equal_nan=True)),"Ancla "+k)
            for k in KEYS+("cut","ready","observed","R"):
                require(eq(d[k],f[k]),"B0 "+k)
        counts[pair]={str(y):{"train":int(train_mask(d,y).sum()),"emissions":int(emissions(d,y).sum()),"observed_emissions":int((emissions(d,y)&d["observed"]).sum()),"emissions_PRE2":int(emissions(d,y,2).sum())} for y in YEARS}
        require(all(c["train"]>=100 for c in counts[pair].values()),"Ajuste insuficiente "+pair)
        # Only pass 2006–2019 to the actual modelling functions.
        keep=d["year"]<=2019
        data[pair]={k:(val[keep] if k!="names" else val) for k,val in d.items()}
        print("Autenticado",pair,counts[pair],flush=True)
    keep=z.year.to_numpy()<=2019
    b=f["B0"][keep]
    e=(data["EURUSD"]["year"]>=2016)&data["EURUSD"]["ready"]
    require(b.shape==(len(e),5) and np.isfinite(b[e]).all() and np.isnan(b[~e]).all() and (b[e]>=0).all() and (np.diff(b[e],axis=1)>=0).all(),"B0 congelado")
    return data,b,counts

def fit_fold(d,y):
    m=train_mask(d,y)
    require(m.sum()>=100 and np.isfinite(d["R"][m]).all() and (d["atr"][m]>0).all(),"Ajuste insuficiente")
    x=d["X"][m]; a=d["atr"][m]; target=d["R"][m]/a
    models=[]
    for q in Q:
        model=HistGradientBoostingRegressor(quantile=q,**PARAM)
        model.fit(x,target,sample_weight=a/a.mean())
        models.append(model)
    return models

def predict(models,x,a):
    if not len(a): return np.empty((0,5)),np.empty((0,5))
    require(np.isfinite(a).all() and (a>0).all(),"ATR inválido")
    raw=np.column_stack([m.predict(x) for m in models])*a[:,None]
    require(np.isfinite(raw).all(),"Pronóstico inválido")
    return raw,np.sort(np.maximum(raw,0),axis=1)

def fold(d,y):
    require((d["year"]<=2019).all(),"Datos externos en ajuste")
    start=time.perf_counter();models=fit_fold(d,y);m=train_mask(d,y)
    result={}; report={"train":int(m.sum()),"max_train_end":int(d["end"][m].max()),"embargo":int(embargo(y))}
    for suffix,delay in (("",1),("2",2)):
        ix=np.flatnonzero(emissions(d,y,delay))
        raw,p=predict(models,d["X"+suffix][ix],d["atr"+suffix][ix])
        # Prefix/single-row inference on first, middle and last actual emission.
        require(len(ix)>0,"Sin emisión")
        for j in sorted(set((0,len(ix)//2,len(ix)-1))):
            k=ix[j];_,single=predict(models,d["X"+suffix][k:k+1],d["atr"+suffix][k:k+1])
            require(eq(single[0],p[j]),"Pronóstico cambia por lote")
        result[suffix]=(ix,raw,p)
        report["PRE"+str(delay)]={"emitted":len(ix),"crossings":int((np.diff(raw,axis=1)<0).any(1).sum()),"negative":int((raw<0).any(1).sum()),"prefix_inference":"PASS"}
    report["seconds"]=time.perf_counter()-start
    return result,report

def run(args):
    require(not args.execute or args.authorization==AUTH,"Falta autorización de entrenamiento")
    data,b,counts=authenticate(args.audit,args.r18_0,args.r18_1)
    if not args.execute:
        receipt={"stage":"R19.1","status":"INPUTS_VERIFIED_NO_TRAINING","fits":0,"training":False,"holdout_accessed":False,
                 "counts":counts,"audit_report_sha256":REPORT_SHA,"protocol_sha256":PROTOCOL_SHA,"script_sha256":sha(Path(__file__)),
                 "sklearn":sklearn.__version__}
        if getattr(args,"out",None) is not None:
            require(not any(args.out.resolve().is_relative_to(p.resolve()) for p in (args.audit,args.r18_0,args.r18_1)),"Salida dentro de fuentes")
            args.out.mkdir(parents=True,exist_ok=False)
            dump(args.out/"informe_PREP_R19_1.json",receipt)
            print("Informe:",args.out/"informe_PREP_R19_1.json",flush=True)
        print(json.dumps(receipt,indent=2),flush=True)
        return
    require(not any(args.out.resolve().is_relative_to(p.resolve()) for p in (args.audit,args.r18_0,args.r18_1)),"Salida dentro de fuentes")
    args.out.mkdir(parents=True,exist_ok=False)
    rec={"stage":"R19.1","status":"RUNNING","training":True,"holdout_accessed":False,"source_years":[2006,2024],"fit_and_emission_years":[2006,2019],"fits":0,"folds":{},"params":PARAM,"counts":counts,"audit_report_sha256":REPORT_SHA,"protocol_sha256":PROTOCOL_SHA,"script_sha256":sha(Path(__file__)),"sklearn":sklearn.__version__}
    report=args.out/"informe_R19_1.json";dump(report,rec)
    try:
        pred=[];labels=[]
        for pair,d in data.items():
            outer=(d["year"]>=2016)
            n=len(d["year"]);p=np.full((n,5),np.nan);raw=p.copy();p2=p.copy();raw2=p.copy()
            if pair=="EURUSD":p=b.copy()  # no new fit, no invented raw quantiles or PRE2 fixed-model forecasts
            else:
                for y in YEARS:
                    vals,r=fold(d,y)
                    for s,(ix,u,v) in vals.items():
                        if s: raw2[ix]=u;p2[ix]=v
                        else: raw[ix]=u;p[ix]=v
                    rec["fits"]+=5;rec["folds"][f"{pair}|{y}"]=r
                    dump(report,rec);print(pair,y,r,flush=True)
            require(np.isfinite(p[outer&d["ready"]]).all() and np.isnan(p[~(outer&d["ready"])]).all(),"Cobertura PRE1")
            if pair!="EURUSD":require(np.isfinite(p2[outer&d["ready2"]]).all(),"Cobertura PRE2")
            out=pd.DataFrame({k:d[k][outer] for k in KEYS+("cut","cut2","ready","ready2","atr","atr2","prior_end","last_bar_end","prior_end2","last_bar_end2")})
            out["pair"]=pair;out["emitted"]=d["ready"][outer]
            out["emitted_PRE2"]=d["ready2"][outer] & (pair!="EURUSD")
            out["source"]="B0_FROZEN" if pair=="EURUSD" else "L"
            for i,q in enumerate((10,25,50,75,90)):
                for name,v in ((f"P{q}",p),(f"raw_P{q}",raw),(f"PRE2_P{q}",p2),(f"PRE2_raw_P{q}",raw2)):
                    out[name]=v[outer,i]
            pred.append(out)
            lab=pd.DataFrame({k:d[k][outer] for k in KEYS+("observed","R","n_minutes")});lab["pair"]=pair;lab["resolved_at"]=np.where(lab.observed,lab.end,-1);labels.append(lab)
        require(rec["fits"]==120,"Conteo ajustes")
        for name,frames in (("emisiones_OOF.csv.gz",pred),("desenlaces_OOF.csv.gz",labels)):
            f=args.out/name;pd.concat(frames,ignore_index=True).sort_values(["start","pair"]).to_csv(f,index=False,compression="gzip");rec[name+"_sha256"]=sha(f)
        rec.update(status="INTERNAL_OOF_COMPLETE",calibration="PENDING_R19_2",power="PENDING_R19_3",EURUSD_PRE2="UNAVAILABLE_FIXED_B0_WEIGHTS",external_evaluation=False)
    except Exception as error:
        rec.update(status="STOP_CONTROL_FAILURE",error=str(error));dump(report,rec);raise
    dump(report,rec);print("Informe:",report,flush=True)

def main():
    ap=argparse.ArgumentParser();act=ap.add_mutually_exclusive_group(required=True)
    act.add_argument("--verify",action="store_true");act.add_argument("--execute",action="store_true")
    for k in ("audit","r18-0","r18-1"):ap.add_argument("--"+k,type=Path,required=True)
    ap.add_argument("--out",type=Path);ap.add_argument("--authorization")
    args=ap.parse_args()
    if args.execute and (args.authorization!=AUTH or args.out is None):ap.error("Requiere autorización separada y salida")
    run(args)
if __name__=="__main__": main()
