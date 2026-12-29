#!/usr/bin/env python3
"""R19.0: auditoría técnico-documental de siete pares, sin ajustes ni predicciones."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="2"
import argparse, gc, hashlib, json, tempfile, time, platform, resource
from pathlib import Path
from collections import defaultdict, deque
from importlib.metadata import version, PackageNotFoundError
import numpy as np
import pandas as pd
import preapertura_R18_0 as pre
import ampliar_C122 as src
import R18_0_verificar_C122 as receipt

M=src.M
PAIRS=("EURUSD","GBPUSD","USDJPY","USDCAD","AUDUSD","NZDUSD","USDCHF")
FIELDS=("open","high","low","close")
NAMES=[f"{p}_bid_{f}" for p in PAIRS for f in FIELDS]
AUD_ASK=["AUDUSD_ask_open","AUDUSD_ask_close"]
YEARS=tuple(range(2006,2025))
FILES=tuple(f"panel_{y}.csv.gz" for y in YEARS)
PROTOCOL="01996b7a7437837d9fcaf5eb0cf82ec0e98b539af1354554158f29dcc0ba65b6"
AUTH="R19.0_AUDIT_AUTHORIZED"
H={
 "ampliar_C122.py":"7209d005a55703de0be3f56d1d424bfadb0463f3c97102e35f3bcda4ad36314d",
 "preapertura_R18_0.py":"3a48806432cd304a0096b03f4ccf1cedc6bf330b40fe27773241c24f9e309548",
 "R18_0_verificar_C122.py":"d5ad0074cba2cfda0919b671b2e10ffef3f2bf1463c3685691fa3de5441aebb1",
 "R19_Prerregistro_C122.json":PROTOCOL,
}
req=pre.require
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):h.update(block)
    return h.hexdigest()
def checked(p,h):
    req(p.is_file() and not p.is_symlink(),f"Archivo ausente o enlace: {p}")
    req(sha(p)==h,f"Huella distinta: {p}")
    return p
def dump(p,d):
    tmp=p.with_suffix(p.suffix+".tmp")
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    tmp.replace(p)
def npz(p,h):
    with np.load(checked(p,h),allow_pickle=False) as f:return {k:f[k] for k in f.files}
def eq(a,b):
    a,b=np.asarray(a),np.asarray(b)
    if a.shape!=b.shape:return False
    return np.array_equal(a,b) if a.dtype.kind in "bOUSiu" or b.dtype.kind in "bOUSiu" else pre.same(a,b).all()
def require_eq(a,b,name):req(eq(a,b),f"Paridad {name}")

def manifest(root,expected=src.PANEL_SHA):
    d=json.loads(checked(root/"informe_A4P.json",expected).read_text())
    req(d["status"]=="COMPLETE_PROVISIONAL" and d["timezone"]=="EET_CIVIL_EU_PROVISIONAL","Estado del panel")
    parts=d["partitions"]
    req(len(parts)==len(FILES) and set(x["file"] for x in parts)==set(FILES),"Inventario fuera de 2006–2024")
    return d,{x["file"]:x for x in parts}

def integer_bid(x,pair):
    x=np.asarray(x,dtype=np.float64)
    req(x.ndim==2 and x.shape[1]==4,"OHLC dimensión")
    ok=np.isfinite(x).all(1)
    req((ok|np.isnan(x).all(1)).all(),f"OHLC parcial/no finito {pair}")
    v=x[ok]
    req((v>0).all() and (v[:,1]>=np.maximum(v[:,0],v[:,3])).all() and
        (v[:,2]<=np.minimum(v[:,0],v[:,3])).all(),f"OHLC inválido {pair}")
    scaled=v*(1000 if pair=="USDJPY" else 100000)
    rounded=np.rint(scaled)
    req((abs(scaled-rounded)<=1e-6).all() and (rounded>0).all() and (rounded<2**53).all(),
        f"Precisión fuera de décimas de pip: {pair}")
    b=rounded.astype(np.int64)
    req((b[:,1]>=np.maximum(b[:,0],b[:,3])).all() and (b[:,2]<=np.minimum(b[:,0],b[:,3])).all(),"OHLC después de escala")
    return ok,b

def read_panel(root,spool,expected=src.PANEL_SHA):
    """Una pasada por los 19 archivos. Binarios temporales independientes por par."""
    d,parts=manifest(root,expected)
    total={p:0 for p in PAIRS}; inv=[]; last=-1
    ts=[];ms=[];aud_cross={"open":0,"close":0}
    for y,name in zip(YEARS,FILES):
        m=parts[name]; f=checked(root/name,m["sha256"])
        req(f.stat().st_size==m["bytes"],f"Bytes {name}")
        a=pd.read_csv(f,usecols=["timestamp_utc"]+NAMES+AUD_ASK,dtype={k:"float64" for k in NAMES+AUD_ASK})
        req(len(a)==m["minutes"] and len(a)>0,f"Minutos {name}")
        dt=pd.to_datetime(a["timestamp_utc"],format="%Y-%m-%d %H:%M:%SZ",utc=True)
        req((dt.dt.year==y).all(),f"Año {name}")
        t=dt.to_numpy(dtype="datetime64[ns]").astype(np.int64)
        req(t[0]>last and (t%M==0).all() and (np.diff(t)>0).all(),f"Reloj {name}")
        last=int(t[-1]);mask=np.zeros(len(t),np.uint8);counts={}
        for j,p in enumerate(PAIRS):
            try:ok,b=integer_bid(a[[f"{p}_bid_{k}" for k in FIELDS]].to_numpy(),p)
            except ValueError as exc:raise ValueError(f"{name}: {exc}") from exc
            cnt=int(ok.sum());counts[p]=cnt;total[p]+=cnt
            mask|=ok.astype(np.uint8)<<j
            with (spool/f"{p}.bin").open("ab") as dest:
                np.column_stack((t[ok],b)).astype("<i8").tofile(dest)
        # Solo comprobación de microestructura de AUD/USD; jamás entra en X ni ready.
        va=a[AUD_ASK].to_numpy()
        req((np.isfinite(va).all(1)|np.isnan(va).all(1)).all(),"AUDUSD ASK extremos parciales")
        matched=np.isfinite(va).all(1)&((mask&(1<<PAIRS.index("AUDUSD")))!=0)
        crosses={}
        for i,k in enumerate(("open","close")):
            n=int((matched&(va[:,i]<a[f"AUDUSD_bid_{k}"].to_numpy())).sum())
            crosses[k]=n;aud_cross[k]+=n
        ts.append(t);ms.append(mask)
        inv.append(dict(audusd_ask_lt_bid=crosses,year=y,minutes=len(t),bytes=m["bytes"],sha256=m["sha256"],bid_complete=counts,complete_7=int((mask==127).sum())))
        print("Panel autenticado",y,len(t),flush=True)
        del a,b,ok
    u,mask=map(np.concatenate,(ts,ms))
    req(len(u)==d["union_minutes"],"Total de minutos A4P")
    for p in PAIRS:req(total[p]==d["overall"]["feeds_present"][p+"_bid"],f"Reconciliación BID {p}")
    req((np.diff(u)>0).all(),"Reloj global")
    # Cruces ASK/BID se conservan como el antecedente autenticado del informe,
    # sin usar ASK como predictor ni excluir retrospectivamente esos minutos.
    cross={k:d["overall"][k] for k in ("ask_lt_bid_open","ask_lt_bid_close")}
    for k in ("open","close"):req(aud_cross[k]==cross["ask_lt_bid_"+k]["AUDUSD"],"Cruces AUDUSD no reconciliados "+k)
    return u,mask,total,inv,cross

def windows60(t,z,delay):
    c=z.start.to_numpy()-delay*M
    l=np.searchsorted(t,c-60*M);r=np.searchsorted(t,c)
    return r-l==60

def independent_checks(t,z,X,state,names,delay):
    """Censo de tiempos de resolución y de fuentes usadas, independiente del ledger PRE."""
    s,e,dur=z.start.to_numpy(),z.end.to_numpy(),z.duration.to_numpy()
    c=s-delay*M
    require_eq(state["cut"],c,"cortes")
    n=np.searchsorted(t,e)-np.searchsorted(t,s)
    require_eq(state["n_minutes"],n,"minutos por fase")
    observed=n==dur
    require_eq(state["observed"],observed,"etiqueta observada")
    req(np.array_equal(np.isfinite(state["R"]),observed),"Rango sin fase completa")
    ph=z.phase.to_numpy();last=-1;j=0;groups=defaultdict(lambda:deque(maxlen=252))
    prior=np.full(len(z),-1,np.int64);counts=np.full(len(z),np.nan)
    for i,cut in enumerate(c):
        while j<i and e[j]<=cut:
            if observed[j]:
                last=int(e[j]);groups[(ph[j],dur[j])].append(j)
            j+=1
        prior[i]=last;num=len(groups[(ph[i],dur[i])])
        if num>=40:counts[i]=num
    require_eq(state["prior_end"],prior,"fuente última fase resuelta")
    require_eq(X[:,names.index("ref_n")],counts,"referencia 40/252")
    require_eq(state["reference_ready"],np.isfinite(counts),"referencia disponible")
    ready=np.isfinite(counts)&np.isfinite(state["atr"])&(state["atr"]>0)
    require_eq(state["ready"],ready,"elegibilidad")
    # M5/M15/M30/H1: contar minutos por bloque con índice temporal entero.
    latest=np.full(len(z),-1,np.int64)
    for tf in (5,15,30,60):
        key=t//(tf*M)
        starts=np.r_[0,np.flatnonzero(np.diff(key))+1]
        ends=np.r_[starts[1:],len(t)]
        good=(ends-starts)==tf
        close=(key[starts[good]]+1)*tf*M
        ix=np.searchsorted(close,c,side="right")-1
        past=np.where(ix>=0,close[np.maximum(ix,0)],-1)
        req((past<=c).all(),"Fin futuro")
        age=np.where(ix>=0,(s-past)/M,np.nan)
        require_eq(X[:,names.index(f"i{tf}_bar_age")],age,f"edad M{tf}")
        latest=np.maximum(latest,past)
        del key,starts,ends,close
    require_eq(state["last_bar_end"],latest,"último cierre agregado")
    anchor_age=X[:,names.index("ATR_anchor_age")]
    have=np.isfinite(anchor_age)
    req((s[have]-np.rint(anchor_age[have]*M).astype(np.int64)<=c[have]).all(),"ATR de futuro")
    return {"rows_checked":len(z),"reference_and_aggregate_times":"PASS"}

def prefix_ids(z,w):
    dt=pd.to_datetime(z.start,unit="ns",utc=True)
    ids={}
    for day in ("2007-01-01","2008-01-01","2010-01-01","2020-03-09","2020-03-30","2020-10-26","2020-11-02"):
        phase="TK" if day.endswith("01-01") else "LD+NY"
        a=np.flatnonzero((dt.dt.strftime("%Y-%m-%d").to_numpy()==day)&(z.phase.to_numpy()==phase))
        req(len(a)==1,f"Caso de calendario {day}");ids[int(a[0])]=day+" "+phase
    gap=np.flatnonzero((z.year.to_numpy()>=2007)&(~w)&(z.phase.to_numpy()!="TK"))
    if len(gap):ids.setdefault(int(gap[0]),"primer hueco intradía desde 2007")
    return ids

def check_prefix(t,b,z,names,X,S,i,delay,alter=False):
    c=int(S["cut"][i]);k=np.searchsorted(t,c)
    Z=z.iloc[:i+1]
    req(k>0,"Prefijo vacío")
    q,v=pre.features(t[:k],b[:k],Z,names,delay)
    require_eq(q[-1],X[i],"122 columnas de prefijo")
    for key in ("ready","reference_ready","prior_end","last_bar_end","atr","cut"):
        require_eq(v[key][-1],S[key][i],"prefijo "+key)
    req(not v["observed"][-1] and np.isnan(v["R"][-1]),"Fuga de resultado")
    if alter:
        # Añadir un futuro artificial completo y muy distinto, desde el corte.
        # Los últimos minutos no se deben usar para decidir en el corte.
        tail=np.arange(c,int(Z.end.iloc[-1]),M,dtype=np.int64)
        base=int(b[k-1,3])
        changed=np.tile(np.array([base*2,base*2+800,base*2-5,base*2+100],np.int64),(len(tail),1))
        q2,v2=pre.features(np.concatenate((t[:k],tail)),np.concatenate((b[:k],changed)),Z,names,delay)
        require_eq(q2[-1],q[-1],"perturbación de futuro")
        for key in ("ready","reference_ready","prior_end","last_bar_end","atr","cut"):
            require_eq(v2[key][-1],v[key][-1],"perturbación "+key)
        req(v2["observed"][-1] and v2["R"][-1]>=80,"Perturbación sin efecto sobre etiqueta")
    return dict(row=i,cut=c,columns=122,ready=bool(S["ready"][i]),future_altered=alter,status="PASS")

def compare_pre(z,X,S,d,names):
    require_eq(d["names"],names,"nombres PRE")
    for k in ("start","end","year","phase","duration"):require_eq(z[k].to_numpy(),d[k],k)
    for k in S:require_eq(S[k],d[k],k)
    require_eq(X,d["X"],"matriz PRE completa")
    return {"rows":len(X),"cells":int(X.size),"equal":int(X.size)}

def coverage(z,ready,observed,windows):
    rows=[]
    for keys in (["year"],["phase"],["year","phase"],["year","phase","duration"]):
        for key,ix in z.groupby(keys).indices.items():
            key=key if isinstance(key,tuple) else (key,)
            n=len(ix);r=ready[ix];o=observed[ix];w=windows[ix]
            row=dict(zip(keys,[int(v) if k!="phase" else str(v) for k,v in zip(keys,key)]))
            row.update(scheduled=n,all7_ready=int(r.all(1).sum()),all7_observed=int(o.all(1).sum()),
              all7_ready_and_observed=int((r&o).all(1).sum()),
              by_pair={p:dict(ready=int(r[:,j].sum()),observed=int(o[:,j].sum()),
               ready_observed=int((r[:,j]&o[:,j]).sum()),ready_unlabelled=int((r[:,j]&~o[:,j]).sum()),
               windows60=int(w[:,j].sum())) for j,p in enumerate(PAIRS)})
            rows.append(row)
    mask=z.year.to_numpy()>=2020;r=ready[mask].all(1);o=observed[mask].all(1);ext=z.loc[mask].reset_index(drop=True)
    by={}
    for key,limit in (("year",.90),("phase",.80)):
        by[key]={str(k):dict(n=len(ix),eligible=int(r[ix].sum()),rate=float(r[ix].mean()),pass_gate=bool(r[ix].mean()>=limit)) for k,ix in ext.groupby(key).indices.items()}
    return rows,by,dict(scheduled=int(mask.sum()),all7_ready=int(r.sum()),all7_ready_and_observed=int((r&o).sum()),
                       pass_gates=all(x["pass_gate"] for a in by.values() for x in a.values()))

def references(a,z,hashes):
    # Todas las huellas están fijadas en el prerregistro, antes de leer contenido.
    r17=npz(a.r17/"dataset/C122_dataset.npz",hashes["C122_dataset.npz"])
    checked(a.r17/"resultados/predicciones_OOF.csv.gz",receipt.CSV)
    d=npz(a.r18_0/"PRE_1min.npz",hashes["PRE_1min.npz"])
    led=pd.read_csv(checked(a.r18_0/"agenda_PRE_1min.csv.gz",hashes["agenda_PRE_1min.csv.gz"]))
    for k in ("start","end","year","phase","duration","cut","ready","observed","n_minutes","prior_end","last_bar_end"):
        require_eq(led[k].to_numpy(),d[k],"ledger R18.0 "+k)
    r18=npz(a.prepared/"R18_1_PRE.npz",hashes["prepared_sha256"])
    f=npz(a.r18_1/"predicciones_OOF.npz",hashes["frozen_R18_1_prediction_sha256"])
    report=json.loads(checked(a.r18_1/"informe_R18_1.json",hashes["report_R18_1_sha256"]).read_text())
    req(report["holdout_accessed"] is False and report["predictions_sha256"]==hashes["frozen_R18_1_prediction_sha256"],"Recibo R18.1")
    for k in ("start","end","year","phase","duration"):
        for label,data in (("PRE",d),("PRE FIX01",r18),("OOF",f)):require_eq(z[k].to_numpy(),data[k],label+" "+k)
    for k in ("cut","ready","observed","R"):
        require_eq(d[k],f[k],"OOF "+k)
    for k in ("X","atr","names","ready","observed","R","cut","prior_end","last_bar_end"):require_eq(d[k],r18[k],"FIX01 "+k)
    names=d["names"].tolist()
    req(len(names)==len(set(names))==122 and set(names)==set(pre.canonical_names()),"122 nombres")
    require_eq(r17["names"],d["names"],"R17 nombres")
    req(len(r17["year"])==24262 and np.isin(r17["year"],YEARS).all(),"Cohorte R17")
    emit=(d["year"]>=2016)&d["ready"]
    req(f["B0"].shape==(len(z),5) and np.isfinite(f["B0"][emit]).all() and np.isnan(f["B0"][~emit]).all(),"B0 OOF emisiones")
    req((np.diff(f["B0"][emit],axis=1)>=0).all() and (f["B0"][emit]>=0).all(),"B0 cuantiles")
    outer=(d["year"]>=2020)&d["ready"]
    arc=f["archive"]
    req(len(arc)==6449 and len(np.unique(arc))==6449 and (outer&d["observed"])[arc].all(),"B0 archivo")
    req(int(outer.sum())==6525 and int((outer&~d["observed"]).sum())==51,"B0 cohorte PRE")
    return r17,d,r18,led,names,{"B0_frozen_sha256":hashes["frozen_R18_1_prediction_sha256"],"OOF_existing_emissions":int(emit.sum()),"outer_archive":6449,"outer_extra_labelled":25,"outer_unlabelled":51}

def run(a):
    start=time.perf_counter()
    pkg=Path(__file__).resolve().parent
    for name,h in H.items():checked(pkg/name,h)
    p=json.loads((pkg/"R19_Prerregistro_C122.json").read_text())
    hashes=p["procedencia"]["huellas_declaradas_para_cotejar_en_ubuntu_sin_verificacion_fisica_en_R19"]
    req(hashes["informe_A4P.json"]==src.PANEL_SHA,"Protocolo manifiesto")
    roots=(a.panel,a.r17,a.r18_0,a.prepared,a.r18_1)
    for root in roots:
        req(not a.out.resolve().is_relative_to(root.resolve()) and not a.scratch.resolve().is_relative_to(root.resolve()),"Salida o temporales dentro de fuentes")
    a.out.mkdir(parents=True,exist_ok=False);a.scratch.mkdir(parents=True,exist_ok=True)
    result=dict(stage="R19.0",status="STARTED",training=False,predictions_generated=False,holdout_accessed=False,
      source_years=[2006,2024],clock="EET_CIVIL_EU_PROVISIONAL",m1_semantics="START_ASSUMED_NOT_INDEPENDENTLY_CERTIFIED",
      latency="ZERO_ASSUMED",protocol_sha256=PROTOCOL,script_sha256=sha(Path(__file__)),
      forecast_prefix="PENDING_R19_1",calibration="PENDING_R19_2",confirmation="PENDING_CLOCK_AND_FUTURE_INDEPENDENT_DATA")
    path=a.out/"informe_R19_0.json";dump(path,result)
    try:
        z=pre.schedule(2006,2024)
        req(len(z)==24785 and (z.year>=2020).sum()==6525,"Agenda aprobada")
        r17,d,prep,old_ledger,names,b0=references(a,z,hashes)
        result["reference_custody"]=b0
        ready=np.zeros((len(z),7),bool);obs=ready.copy();win=ready.copy();ready2=ready.copy()
        ledgers=[];details={}
        with tempfile.TemporaryDirectory(prefix="R19_0_",dir=a.scratch) as tmp:
            spool=Path(tmp)
            u,mask,total,inv,cross=read_panel(a.panel,spool)
            result["inventory"]=inv;result["bid_counts"]=total;result["recorded_A4P_crosses"]=cross;result["AUDUSD_cross_reconciliation"]="PASS_DIAGNOSTIC_ONLY"
            result["union_minutes"]=len(u);result["complete_7_bid_minutes"]=int((mask==127).sum())
            del u,mask
            for j,pair in enumerate(PAIRS):
                print("Auditoría de",pair,flush=True)
                f=spool/f"{pair}.bin"
                req(f.stat().st_size==total[pair]*40,"Temporal inconsistente")
                a1=np.memmap(f,dtype="<i8",mode="r",shape=(total[pair],5))
                t=np.ascontiguousarray(a1[:,0]);b=np.ascontiguousarray(a1[:,1:])
                del a1
                pre.validate_bars(t,b)
                if pair=="EURUSD":
                    X0,S0=pre.features(t,b,z,names,0)
                    parity=pre.compare_archive(z,X0,S0,r17)
                    req(parity==dict(n=24262,features=2959964,features_equal=2959964),"Paridad R17")
                    result["R17_parity"]=parity;del X0,S0
                X,S=pre.features(t,b,z,names,1)
                record={"PRE1":independent_checks(t,z,X,S,names,1)}
                w=windows60(t,z,1)
                if pair in pre.PAIRS:
                    require_eq(w,old_ledger[pair+"_window60_complete"].to_numpy(),"ventana 60 R18.0 "+pair)
                    record["windows60_R18_0_parity"]="PASS"
                if pair=="EURUSD":result["PRE1_parity"]=compare_pre(z,X,S,d,names)
                ready[:,j]=S["ready"];obs[:,j]=S["observed"];win[:,j]=w
                ids=prefix_ids(z,w);checks=[]
                for i,label in ids.items():
                    q=check_prefix(t,b,z,names,X,S,i,1,alter=(label=="2020-03-09 LD+NY"))
                    q["case"]=label;checks.append(q);print(pair,"PRE1",label,"PASS",flush=True)
                record["prefix_PRE1"]=checks
                X2,S2=pre.features(t,b,z,names,2)
                record["PRE2"]=independent_checks(t,z,X2,S2,names,2)
                if pair=="EURUSD":
                    for k,old in (("X","X2"),("atr","atr2"),("ready","ready2")):
                        require_eq(X2 if k=="X" else S2[k],prep[old],"PRE2 "+k)
                    result["PRE2_parity"]={"rows":len(z),"cells":int(X2.size)}
                ready2[:,j]=S2["ready"]
                require_eq(S2["R"],S["R"],"etiquetas PRE1/PRE2")
                i=next(i for i,lab in ids.items() if lab=="2020-03-09 LD+NY")
                record["prefix_PRE2"]=check_prefix(t,b,z,names,X2,S2,i,2,alter=True)
                # Matriz local para revisión ulterior; no pronósticos.
                dest=a.out/f"PRE_{pair}.npz"
                np.savez_compressed(dest,**{k:z[k].to_numpy(dtype="U8" if k=="phase" else None) for k in ("start","end","year","phase","duration")},
                    names=np.array(names,dtype="U"),X=X,X2=X2,**S,atr2=S2["atr"],ready2=S2["ready"],
                    reference_ready2=S2["reference_ready"],cut2=S2["cut"],last_bar_end2=S2["last_bar_end"],prior_end2=S2["prior_end"],window60=w)
                led=z.copy();led["pair"]=pair
                for k,v in S.items():led[k]=v
                led["ready2"]=S2["ready"];led["window60"]=w;led["forecast_emitted"]=False
                led["ineligibility"]=np.select([~S["reference_ready"]&~(S["atr"]>0),~S["reference_ready"],~(S["atr"]>0)],
                    ["REF_AND_ATR","REF","ATR"],default="NONE")
                ledgers.append(led)
                record.update(ready=int(ready[:,j].sum()),ready2=int(ready2[:,j].sum()),observed=int(obs[:,j].sum()),windows60=int(w.sum()),
                  matrix_sha256=sha(dest))
                details[pair]=record;result["pairs"]=details;dump(path,result)
                print(pair,{k:record[k] for k in ("ready","ready2","observed","windows60")},flush=True)
                del X,S,X2,S2,t,b;gc.collect()
                f.unlink()
        ledger=pd.concat(ledgers,ignore_index=True).sort_values(["start","pair"])
        req(len(ledger)==173495 and not ledger.duplicated(["start","pair"]).any(),"Agenda larga")
        lp=a.out/"agenda_R19_0.csv.gz";ledger.to_csv(lp,index=False,compression="gzip")
        by,gates,outer=coverage(z,ready,obs,win)
        _,g2,outer2=coverage(z,ready2,obs,win)
        result.update(status="AUDIT_PASS_PROVISIONAL" if outer["pass_gates"] else "BLOCKED_COVERAGE",
          decision="REVIEW_BEFORE_R19_1_NO_TRAINING_AUTHORIZATION" if outer["pass_gates"] else "STOP_REVIEW_COVERAGE",
          scheduled=len(z),scheduled_pair_phase=len(ledger),outer=outer,outer_PRE2_sensitivity=outer2,
          gates=gates,gates_PRE2_sensitivity=g2,coverage=by,ledger_sha256=sha(lp),
          seconds=time.perf_counter()-start,max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
          versions={k:version(k) for k in ("numpy","pandas","scipy")},python=platform.python_version())
        try:result["tzdata"]=version("tzdata")
        except PackageNotFoundError:result["tzdata"]="system zoneinfo"
        zone=Path("/usr/share/zoneinfo/tzdata.zi")
        if zone.is_file():result["system_tzdata_first_line"]=zone.open().readline().strip()
        dump(path,result)
        print(json.dumps({k:result[k] for k in ("stage","status","decision","scheduled","scheduled_pair_phase","R17_parity","PRE1_parity","PRE2_parity","outer","gates","holdout_accessed","training","seconds")},indent=2),flush=True)
        print("Informe:",path,flush=True)
        return 0 if outer["pass_gates"] else 2
    except BaseException as exc:
        result.update(status="BLOCKED_CONTROL",decision="STOP_NO_TRAINING",error=f"{type(exc).__name__}: {exc}")
        dump(path,result);print("Control bloqueado. Informe:",path,flush=True)
        raise

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--audit",action="store_true")
    p.add_argument("--authorization")
    for k in ("panel","r17","r18-0","prepared","r18-1","out","scratch"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if not (a.audit and a.authorization==AUTH and all(getattr(a,k) for k in ("panel","r17","r18_0","prepared","r18_1","out","scratch"))):
        p.error("Solo R19.0 autorizado. Se requieren las rutas indicadas y --authorization "+AUTH)
    raise SystemExit(run(a))
if __name__=="__main__":main()
