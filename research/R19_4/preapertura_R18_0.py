#!/usr/bin/env python3
"""R18.0: calendario, integridad, reconstrucción PRE y libro de emisiones.
Auditoría sin ajuste ni predicción, solo 2006-2024 (o referencia 2016-2024).
Barras BID, semántica de inicio y latencia supuestas, UTC provisional.
No toca las entradas originales. No usa datos posteriores a 2024-12-31.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="2"
import argparse
import hashlib
import json
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from collections import defaultdict, deque
from pathlib import Path
import numpy as np
import pandas as pd
import ampliar_C122 as src
import R18_0_verificar_C122 as receipt

M=src.M
PAIRS=("EURUSD","GBPUSD","USDJPY","USDCAD","AUDUSD","NZDUSD")
FIELDS=("open","high","low","close")
NAMES=[f"{p}_bid_{v}" for p in PAIRS for v in FIELDS]
SRC_SHA="7209d005a55703de0be3f56d1d424bfadb0463f3c97102e35f3bcda4ad36314d"
END=pd.Timestamp("2025-01-01",tz="UTC").value
START=pd.Timestamp("2006-01-01",tz="UTC").value
CUT=int(M)
TOL=1e-9

def require(ok,msg):
    if not ok: raise ValueError(msg)

def same(x,y):
    return np.isclose(x,y,rtol=0,atol=TOL,equal_nan=True)

def schedule(first,last):
    require(2006<=first<=last<=2024,"Calendario fuera del intervalo permitido")
    rows=[]
    for date in pd.bdate_range(f"{first}-01-01",f"{last}-12-31"):
        bounds=src.bounds(date)
        for i,phase in enumerate(src.PHASES):
            s,e=bounds[i:i+2]
            rows.append((date.year,phase,s,e,int((e-s)//M),len(rows)))
    d=pd.DataFrame(rows,columns=["year","phase","start","end","duration","row_id"])
    require(d.start.is_unique and d.end.is_unique and (d.end>d.start).all(),"Calendario inválido")
    require((d.end.to_numpy()[:-1]<=d.start.to_numpy()[1:]).all(),"Calendario solapado")
    require((d.start%M==0).all() and (d.end%M==0).all(),"Límite no M1")
    return d

def validate_bars(t,b):
    require(t.ndim==1 and b.shape==(len(t),4) and len(t)>0,"Dimensiones OHLC")
    require((t>=START).all() and (t<END).all() and (t%M==0).all() and (np.diff(t)>0).all(),"Tiempo inválido")
    require((b>0).all() and (b[:,1]>=np.maximum(b[:,0],b[:,3])).all() and (b[:,2]<=np.minimum(b[:,0],b[:,3])).all(),"OHLC inválido")

def read_panel(root):
    path=root/"informe_A4P.json"
    src.expect(path,src.PANEL_SHA)
    m=json.loads(path.read_text())
    require(m["status"]=="COMPLETE_PROVISIONAL" and m["timezone"]=="EET_CIVIL_EU_PROVISIONAL","Estado de panel inesperado")
    parts={x["file"]:x for x in m["partitions"]}
    expected={f"panel_{y}.csv.gz" for y in range(2006,2025)}
    require(set(parts)==expected and len(m["partitions"])==19,"Particiones fuera del conjunto permitido")
    ts=[];bs=[];us=[];ms=[];inv=[]
    for year in range(2006,2025):
        n=f"panel_{year}.csv.gz";p=root/n;a=parts[n]
        src.expect(p,a["sha256"])
        require(p.stat().st_size==a["bytes"],f"Tamaño incorrecto {n}")
        d=pd.read_csv(p,usecols=["timestamp_utc"]+NAMES,dtype={k:"float64" for k in NAMES})
        require(len(d)==a["minutes"],f"Número de minutos {year}")
        dt=pd.to_datetime(d.timestamp_utc,format="%Y-%m-%d %H:%M:%SZ",utc=True)
        require((dt.dt.year==year).all(),f"Partición fuera de año {year}")
        t=dt.to_numpy(dtype="datetime64[ns]").astype(np.int64)
        require((t%M==0).all() and (np.diff(t)>0).all(),f"Reloj {year}")
        mask=np.zeros(len(t),dtype=np.uint8)
        for j,pair in enumerate(PAIRS):
            x=d[[f"{pair}_bid_{k}" for k in FIELDS]].to_numpy()
            ok=np.isfinite(x).all(1)
            require((ok|np.isnan(x).all(1)).all(),f"OHLC parcial {pair} {year}")
            v=x[ok]
            require((v>0).all() and (v[:,1]>=np.maximum(v[:,0],v[:,3])).all() and (v[:,2]<=np.minimum(v[:,0],v[:,3])).all(),f"OHLC inválido {pair} {year}")
            mask|=ok.astype(np.uint8)<<j
            if j==0:
                scaled=v*100000
                rounded=np.rint(scaled)
                require((abs(scaled-rounded)<=1e-6).all(),f"Gramática EURUSD {year}")
                ts.append(t[ok]);bs.append(rounded.astype(np.int64))
        us.append(t);ms.append(mask)
        inv.append(dict(year=year,minutes=len(t),sha256=a["sha256"],six_bid_complete=int((mask==63).sum()),per_pair={p:int(((mask>>j)&1).sum()) for j,p in enumerate(PAIRS)}))
        print("Panel verificado",year,len(t),flush=True)
    t,b,u,mask=map(np.concatenate,(ts,bs,us,ms))
    validate_bars(t,b)
    require((np.diff(u)>0).all(),"Reloj panel global")
    return t,b,u,mask,inv

def labels(t,b,z):
    s=z.start.to_numpy();e=z.end.to_numpy()
    left,right=np.searchsorted(t,s),np.searchsorted(t,e)
    n=right-left
    obs=n==z.duration.to_numpy()
    keys=("duration","up","down","R","phase_rv","phase_rvlog","phase_net","phase_eff","phase_meanbar","phase_norm_R","phase_norm_RV")
    a=np.full((len(z),len(keys)),np.nan)
    for i in np.flatnonzero(obs):
        j,k=left[i],right[i];bars=b[j:k];d=int(n[i])
        require(t[j]==s[i] and t[k-1]==e[i]-M and np.all(np.diff(t[j:k])==M),"Fase completa inconsistente")
        o,h,l,c=bars.T
        cp=np.r_[o[0],c];dp=np.diff(cp)/10.;rv=np.sqrt(np.sum(dp**2))
        R=(h.max()-l.min())/10.
        a[i]=[d,(h.max()-o[0])/10.,(o[0]-l.min())/10.,R,rv,1e4*np.sqrt(np.sum(np.diff(np.log(cp.astype(float)))**2)),(c[-1]-o[0])/10.,abs(c[-1]-o[0])/10./max(.1,np.abs(dp).sum()),(h-l).mean()/10.,R/np.sqrt(d),rv/np.sqrt(d)]
    return a,keys,obs,n

def features(t,b,z,names,delay=1):
    """Todas las filas programadas; elegibilidad decidida por estado conocido al corte.
    Las etiquetas están separadas y solo entran al historial tras end <= cut.
    delay=0: control de paridad R17; delay=1: PRE; delay=2: sensibilidad latencia.
    """
    require(delay in (0,1,2),"Retardo fuera del protocolo")
    z=z.reset_index(drop=True).copy()
    s,e=z.start.to_numpy(),z.end.to_numpy()
    c=s-delay*M;phase=z.phase.to_numpy();dur=z.duration.to_numpy();N=len(z)
    y,keys,obs,n=labels(t,b,z);hist=pd.DataFrame(y,columns=keys)
    dt=pd.to_datetime(s,utc=True)
    z["weekday"]=dt.weekday;z["month"]=dt.month;z["hour"]=dt.hour
    for ph in src.PHASES:z["cal_"+ph.replace("+","_")]=(phase==ph).astype(int)
    # A cada corte, adelantar solo la cola de fases completas que ya cerraron.
    rr=np.array([float(f"{v:.12g}") for v in hist.R])
    rv=np.array([float(f"{v:.12g}") for v in hist.phase_rv])
    ref=np.full((N,6),np.nan);prior=np.full(N,-1,dtype=int);sgroup=defaultdict(lambda:deque(maxlen=252));pgroup=defaultdict(lambda:deque(maxlen=60));past_same=[];ptr=0;last=-1
    for i in range(N):
        while ptr<i and e[ptr]<=c[i]:
            if obs[ptr]:
                sgroup[(phase[ptr],dur[ptr])].append(ptr)
                pgroup[phase[ptr]].append(ptr)
                last=ptr
            ptr+=1
        prior[i]=last
        ix=np.array(sgroup[(phase[i],dur[i])],int)
        past_same.append(np.array(pgroup[phase[i]],int))
        if len(ix)>=40:
            require(e[ix].max()<=c[i],"Referencia futura")
            a=hist.R.to_numpy()[ix];q=np.quantile(a,[.25,.5,.75,.8])
            ref[i]=[len(ix),q[1],q[3],q[0],q[2],a.mean()]
    ok=prior>=0;safe=np.maximum(prior,0)
    require((e[safe[ok]]<=c[ok]).all(),"Fase previa futura")
    for j,k in enumerate(("ref_n","ref_med","ref_q80","ref_q25","ref_q75","ref_mean")): z[k]=ref[:,j]
    for k in keys:z["p1_"+k]=np.where(ok,hist[k].to_numpy()[safe],np.nan)
    z["p1_gap"]=np.where(ok,(s-e[safe])/M,np.nan)
    z["p1_scheduled_distance"]=np.where(ok,z.row_id.to_numpy()-z.row_id.to_numpy()[safe],np.nan)
    latest_bar_end=np.full(N,-1,dtype=np.int64)
    for tf in (5,15,30,60):
        z=z.copy()
        st,o,h,l,cl=src.complete_tf(t,b,tf)
        require(len(st)>0,f"No hay barras M{tf} para auditoría")
        ends=st+tf*M
        v=src.indicators(st,o,h,l,cl,tf)
        ix=np.searchsorted(ends,c,side="right")-1;present=ix>=0;j=np.maximum(ix,0)
        require((ends[j[present]]<=c[present]).all(),"Barra futura")
        # Las edades conservan sus unidades y origen de R17 (apertura objetivo).
        # La selección de información usa el corte c.
        z[f"i{tf}_bar_age"]=np.where(present,(s-ends[j])/M,np.nan)
        latest_bar_end=np.maximum(latest_bar_end,np.where(present,ends[j],-1))
        for k,val in v.items():z[k]=np.where(present,val[j],np.nan)
        if tf==15:
            a=v["i15_atr14"];good=np.flatnonzero(np.isfinite(a)&(a>0))
            require(len(good)>0,"Sin ATR válido")
            ix=np.searchsorted(ends[good],c,side="right")-1;present=ix>=0;k=good[np.maximum(ix,0)]
            require((ends[k[present]]<=c[present]).all(),"ATR futuro")
            z["ATR_anchor"]=np.where(present,a[k],np.nan)
            z["ATR_anchor_age"]=np.where(present,(s-ends[k])/M,np.nan)
    A=np.array([float(f"{v:.12g}") for v in z.ATR_anchor])
    Rat=rr/A
    ref_med=np.array([float(f"{v:.12g}") for v in z.ref_med])
    same_names=["last_R","last_Rnorm","last_R_ATR","last_RVnorm","last_minutes","gap_hours","m3_Rnorm","m5_Rnorm","m20_Rnorm","m60_Rnorm","m5_R_ATR","m20_R_ATR","m5_RVnorm","m20_RVnorm","m5_m20","m20_m60","iqr20","prev_rank20","mean_excess20","mean_excess60"]
    vals={k:np.full(N,np.nan) for k in same_names}
    for i,ix in enumerate(past_same):
        if not len(ix):continue
        require(e[ix].max()<=c[i],"Persistencia futura")
        j=ix[-1];rn=rr[ix]/np.sqrt(dur[ix]);rvn=rv[ix]/np.sqrt(dur[ix])
        for k,v in dict(last_R=rr[j],last_Rnorm=rn[-1],last_R_ATR=Rat[j],last_RVnorm=rvn[-1],last_minutes=dur[j],gap_hours=(s[i]-e[j])/M/60).items():vals[k][i]=v
        for w in (3,5,20,60):
            if len(ix)>=w:vals[f"m{w}_Rnorm"][i]=np.median(rn[-w:])
        for w in (5,20):
            if len(ix)>=w:
                vals[f"m{w}_R_ATR"][i]=src.med(Rat[ix[-w:]])
                vals[f"m{w}_RVnorm"][i]=src.med(rvn[-w:])
        if len(ix)>=20:
            a=rn[-20:]
            vals["iqr20"][i]=np.quantile(a,.75)-np.quantile(a,.25)
            vals["prev_rank20"][i]=(np.sum(a[:-1]<a[-1])+.5*np.sum(a[:-1]==a[-1])+.5)/20
            vals["mean_excess20"][i]=src.med(rr[ix[-20:]]/np.maximum(.1,ref_med[ix[-20:]]))
        if len(ix)>=60:vals["mean_excess60"][i]=src.med(rr[ix[-60:]]/np.maximum(.1,ref_med[ix[-60:]]))
    vals["m5_m20"]=src.ratio(vals["m5_Rnorm"],vals["m20_Rnorm"])
    vals["m20_m60"]=src.ratio(vals["m20_Rnorm"],vals["m60_Rnorm"])
    z=pd.concat([z,pd.DataFrame({"same_"+k:v for k,v in vals.items()})],axis=1)
    X=z[names].to_numpy(float)
    require(X.shape==(N,122) and not np.isinf(X).any(),"Matriz no válida")
    ready=np.isfinite(z.ref_n.to_numpy()) & (z.ATR_anchor.to_numpy()>0)
    state=dict(cut=c,ready=ready,observed=obs,n_minutes=n,R=hist.R.to_numpy(),atr=z.ATR_anchor.to_numpy(),reference_ready=z.ref_n.notna().to_numpy(),prior_end=np.where(ok,e[safe],-1),last_bar_end=latest_bar_end)
    require((state["prior_end"]<=c).all() and (state["last_bar_end"]<=c).all(),"Fuente futura")
    return X,state

def partition_counts(tmask,mask,z,delay):
    """Solo cobertura técnica de ventanas 60 minutos; no calcula retornos/F."""
    c=z.start.to_numpy()-delay*M
    l,r=np.searchsorted(tmask,c-60*M),np.searchsorted(tmask,c)
    whole=r-l==60
    result=np.zeros((len(z),len(PAIRS)),dtype=bool)
    for j in range(len(PAIRS)):
        bad=np.r_[0,np.cumsum((mask&(1<<j))==0,dtype=np.int64)]
        result[:,j]=whole & ((bad[r]-bad[l])==0)
    return result

def compare_archive(z,X,state,dataset,require_all=True):
    eligible=state["ready"]&state["observed"]
    m={(int(s),int(e)):i for i,(s,e) in enumerate(zip(z.start,z.end)) if eligible[i]}
    ix=np.array([m.get((int(s),int(e)),-1) for s,e in zip(dataset["start"],dataset["end"])])
    require((ix>=0).all(),"Faltan claves archivadas")
    if require_all:require(len(m)==len(ix),"Cohorte histórica distinta")
    require(np.array_equal(z.year.to_numpy()[ix],dataset["year"]) and np.array_equal(z.phase.to_numpy()[ix],dataset["phase"]),"Etiquetas temporales distintas")
    require(np.all(same(state["R"][ix],dataset["R"])),"Rango distinto")
    require(np.all(same(state["atr"][ix],dataset["atr"])),"ATR distinto")
    eq=same(X[ix],dataset["X"])
    require(eq.all(),"Paridad de columnas fallida: "+str(np.array(dataset["names"])[~eq.all(0)].tolist()))
    return dict(n=len(ix),features=int(eq.size),features_equal=int(eq.sum()))

def prefix_checks(t,b,z,names,full,delay):
    X,state=full
    candidates=[]
    # Fechas elegidas por calendario, no por resultados: invierno, cambios DST,
    # lunes y cierre de cada universo. Indices se adaptan al alcance existente.
    for year in sorted(set([int(z.year.min())+1,2020,2024]) & set(z.year)):
        for month,phase in ((3,"TK+LD"),(10,"LD+NY")):
            ix=np.flatnonzero((z.year.to_numpy()==year)&(pd.to_datetime(z.start,utc=True).dt.month.to_numpy()==month)&(z.phase.to_numpy()==phase))
            if len(ix):candidates.append(int(ix[0]))
    candidates.append(len(z)-1)
    # Universo histórico pequeño puede empezar sin ATR. Prueba saltos y vacío por separado.
    results=[]
    for i in sorted(set(candidates)):
        c=state["cut"][i]
        k=np.searchsorted(t,c,side="left")
        require(k>0,"Prefijo sin datos")
        q,v=features(t[:k],b[:k],z.iloc[:i+1],names,delay)
        eq=same(q[-1],X[i])
        require(eq.all() and bool(v["ready"][-1])==bool(state["ready"][i]),f"Fuga por prefijo fila {i}")
        require(not v["observed"][-1] and np.isnan(v["R"][-1]),"Prefijo pudo observar etiqueta futura")
        results.append(dict(phase=z.phase.iloc[i],cut_utc=pd.Timestamp(c,unit="ns",tz="UTC").isoformat(),columns_equal=int(eq.sum()),eligible=bool(v["ready"][-1])))
        print("Prefijo",delay,results[-1]["cut_utc"],"122/122",flush=True)
    return results

def grouped(z,state,windows=None):
    records=[]
    for keys in [["year"],["phase"],["year","phase"]]:
        for key,idx in z.groupby(keys).indices.items():
            key=key if isinstance(key,tuple) else (key,)
            ready=state["ready"][idx];obs=state["observed"][idx]
            row={k:(int(v) if k=="year" else str(v)) for k,v in zip(keys,key)}
            row.update(scheduled=len(idx),label_observed=int(obs.sum()),label_partial=int(((state["n_minutes"][idx]>0)&~obs).sum()),label_empty=int((state["n_minutes"][idx]==0).sum()),feature_eligible=int(ready.sum()),eligible_labelled=int((ready&obs).sum()),eligible_without_label=int((ready&~obs).sum()),ineligible_reference=int((~state["reference_ready"][idx]).sum()),ineligible_atr=int((~(state["atr"][idx]>0)).sum()))
            if windows is not None:
                w=windows[idx];q=w[:,1:].sum(1)>=4
                row.update(windows60_by_pair={p:int(w[:,j].sum()) for j,p in enumerate(PAIRS)},external_at_least4=int(q.sum()),both_own_and4=int((w[:,0]&q).sum()))
            records.append(row)
    return records

def run(args):
    src.expect(Path(src.__file__),SRC_SHA)
    if args.out.exists():raise ValueError("Destino ya existe")
    if args.panel:
        receipt_data=receipt.audit(args.run)
        require(receipt_data["status"]=="RECEIPT_REPRODUCED","Auditor de predicciones no pasó")
        # La auditoría fija las huellas antes de abrir las matrices.
        with np.load(args.run/"dataset/C122_dataset.npz",allow_pickle=False) as a: dataset={k:a[k] for k in ("start","end","year","phase","R","atr","X","names")}
        t,b,u,mask,inventory=read_panel(args.panel);first=2006
    else:
        require(args.reference is not None,"Falta referencia histórica")
        dataset=src.verify_ref(args.reference)
        tp=args.historical/"R12_2/tmp/t.npy";bp=args.historical/"R12_2/tmp/b.npy"
        src.expect(tp,src.T_SHA);src.expect(bp,src.B_SHA)
        t=np.load(tp,mmap_mode="r");b=np.load(bp,mmap_mode="r")
        require((t>=pd.Timestamp("2016-01-01",tz="UTC").value).all(),"Referencia fuera de alcance")
        validate_bars(t,b)
        first=2016;u=mask=inventory=receipt_data=None
    z=schedule(first,2024);names=dataset["names"].tolist()
    X0,S0=features(t,b,z,names,0)
    parity=compare_archive(z,X0,S0,dataset)
    print("Paridad de referencia",parity,flush=True);del X0
    all_results={}
    for delay in (1,2):
        X,state=features(t,b,z,names,delay)
        tests=prefix_checks(t,b,z,names,(X,state),delay)
        w=partition_counts(u,mask,z,delay) if u is not None else None
        by=grouped(z,state,w)
        payload=dict(delay_minutes=delay,feature_eligible=int(state["ready"].sum()),label_observed=int(state["observed"].sum()),eligible_labelled=int((state["ready"]&state["observed"]).sum()),eligible_without_label=int((state["ready"]&~state["observed"]).sum()),prefix_checks=tests,counts=by)
        if w is not None:
            payload["windows60"]={"by_pair":{p:int(w[:,i].sum()) for i,p in enumerate(PAIRS)},"external_at_least4":int((w[:,1:].sum(1)>=4).sum()),"both_own_and4":int((w[:,0]&(w[:,1:].sum(1)>=4)).sum())}
        all_results[str(delay)]=payload
        if delay==1:
            args.out.mkdir(parents=True)
            # Salida local completa para R18.1, aún sin entrenamiento.
            np.savez_compressed(args.out/"PRE_1min.npz",X=X,names=dataset["names"],start=z.start.to_numpy(),end=z.end.to_numpy(),year=z.year.to_numpy(),phase=z.phase.to_numpy(dtype="U8"),duration=z.duration.to_numpy(),**state)
            ledger=z.copy()
            for key in ("cut","ready","observed","n_minutes","reference_ready","prior_end","last_bar_end"):ledger[key]=state[key]
            ledger["forecast_emitted"]=False
            if w is not None:
                for j,p in enumerate(PAIRS):ledger[p+"_window60_complete"]=w[:,j]
            ledger.to_csv(args.out/"agenda_PRE_1min.csv.gz",index=False,compression="gzip")
        print("Resumen PRE",delay,{k:v for k,v in payload.items() if k not in ("counts","prefix_checks")},flush=True)
    result=dict(stage="R18.0",status="TECHNICAL_AUDIT_PROVISIONAL" if args.panel else "HISTORICAL_AUDIT_PROVISIONAL",source_years=[first,2024],scheduled=len(z),clock="EET_CIVIL_EU_PROVISIONAL" if args.panel else "ARCHIVED_UTC_PROVISIONAL",m1_semantics="START_ASSUMED_NOT_INDEPENDENTLY_CERTIFIED",latency="ZERO_ASSUMED; delay=2 is one further minute",reference_parity=parity,panel_inventory=inventory,checks=all_results,training=False,predictions_generated=False,holdout_accessed=False,decision="NO_TRAINING_AUTHORIZATION",forecast_prefix_validation="PENDING_PRE_MODEL",calibration_validation="PENDING_PRE_OOF",pre_sha256=src.sha(args.out/"PRE_1min.npz"),ledger_sha256=src.sha(args.out/"agenda_PRE_1min.csv.gz"))
    if receipt_data:
        result["receipt_status"]=receipt_data["status"]
        (args.out/"cotejo_predicciones_R17.json").write_text(json.dumps(receipt_data,indent=2,allow_nan=False)+"\n")
    (args.out/"informe_R18_0.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("checks","panel_inventory")},indent=2),flush=True)
    print("Informe:",args.out/"informe_R18_0.json",flush=True)

class Tests(unittest.TestCase):
    def test_calendar(self):
        d=schedule(2020,2020)
        self.assertEqual(len(d),1310)
        self.assertEqual(set(d.phase),set(src.PHASES))
        self.assertTrue((d.end-d.start==d.duration*M).all())
        self.assertTrue((d.duration>0).all())
        with self.assertRaises(ValueError):schedule(2024,2025)
    def test_civil_dst(self):
        def hours(day):
            return [(pd.Timestamp(i,unit="ns",tz="UTC").hour) for i in src.bounds(pd.Timestamp(day))]
        self.assertEqual(hours("2024-03-08"),[0,8,9,13,17,22])
        self.assertEqual(hours("2024-03-11"),[0,8,9,12,17,21])
        self.assertEqual(hours("2024-04-01"),[0,7,9,12,16,21])
        self.assertEqual(hours("2024-10-28"),[0,8,9,12,17,21])
        self.assertEqual(hours("2024-11-04"),[0,8,9,13,17,22])
    def test_panel_schema(self):
        # Fixture artificial para el contrato de lectura; no usa precios históricos.
        with TemporaryDirectory() as td:
            root=Path(td);parts=[]
            for year in range(2006,2025):
                p=root/f"panel_{year}.csv.gz"
                df=pd.DataFrame({"timestamp_utc":[f"{year}-01-02 00:00:00Z"],**{k:[1.1] for k in NAMES}})
                df.to_csv(p,index=False,compression="gzip")
                parts.append(dict(file=p.name,bytes=p.stat().st_size,minutes=1,sha256=src.sha(p)))
            p=root/"informe_A4P.json"
            r=dict(status="COMPLETE_PROVISIONAL",timezone="EET_CIVIL_EU_PROVISIONAL",partitions=parts)
            p.write_text(json.dumps(r))
            with patch.object(src,"PANEL_SHA",src.sha(p)):
                t,b,u,m,inv=read_panel(root)
                self.assertEqual(len(t),19)
                self.assertTrue((m==63).all())
                self.assertEqual(len(inv),19)
                # La verificación SHA debe rechazar antes de procesar el archivo alterado.
                with (root/"panel_2006.csv.gz").open("ab") as f:f.write(b"x")
                with self.assertRaises(ValueError):read_panel(root)
            # La lista de particiones ajena al corte se rechaza sin abrir esa partición.
            r["partitions"].append(dict(file="panel_2025.csv.gz"))
            p.write_text(json.dumps(r))
            with patch.object(src,"PANEL_SHA",src.sha(p)):
                with self.assertRaises(ValueError):read_panel(root)
    def test_windows_with_gap(self):
        d=schedule(2020,2020).iloc[:1];c=d.start.iloc[0]-M
        t=np.arange(c-60*M,c,M,dtype=np.int64)
        mask=np.full(60,63,np.uint8)
        self.assertTrue(partition_counts(t,mask,d,1).all())
        mask[30]=59
        self.assertTrue(partition_counts(t,mask,d,1)[0,0])
        self.assertFalse(partition_counts(t,mask,d,1)[0,2])
        self.assertFalse(partition_counts(np.delete(t,10),np.delete(mask,10),d,1).any())
    def test_prefix_and_selection(self):
        d=schedule(2020,2020).iloc[:245]
        t=np.arange(d.start.iloc[0]-480*M,d.end.iloc[-1],M,dtype=np.int64)
        rng=np.random.default_rng(67)
        v=110000+np.cumsum(rng.integers(-2,3,size=len(t)))
        b=np.column_stack([v,v+2,v-2,v])
        # Names come from extractor order; probe minimal synthetic source:
        names=canonical_names()
        q,s=features(t,b,d,names,1)
        i=230
        k=np.searchsorted(t,s["cut"][i])
        x,a=features(t[:k],b[:k],d.iloc[:i+1],names,1)
        self.assertTrue(same(x[-1],q[i]).all())
        self.assertTrue(s["observed"][i]);self.assertFalse(a["observed"][-1])
        self.assertEqual(bool(a["ready"][-1]),bool(s["ready"][i]))
        self.assertTrue(a["ready"][-1])
        self.assertTrue((s["last_bar_end"]<=s["cut"]).all())
        self.assertTrue((s["prior_end"]<=s["cut"]).all())
        self.assertNotEqual(s["prior_end"][i],d.start.iloc[i])

def canonical_names():
    names=["duration","weekday","month","hour"]+["cal_"+p.replace("+","_") for p in src.PHASES]
    names+=["ref_"+x for x in ("n","med","q80","q25","q75","mean")]
    names+=["p1_"+x for x in ("duration","up","down","R","phase_rv","phase_rvlog","phase_net","phase_eff","phase_meanbar","phase_norm_R","phase_norm_RV","gap","scheduled_distance")]
    # Only used in synthetic self-test; on real data exact archive order is used.
    for tf in (5,15,30,60):
        names.extend(f"i{tf}_"+x for x in ("atr14","atr56","atr_ratio"))
        if tf==15:names+=["ATR_anchor","ATR_anchor_age"]
    names += [f"i{tf}_bar_age" for tf in (5,15,30,60)]
    for tf in (5,15,30,60):
        names += [f"v{tf}_"+x for x in ("atr5","atr10","atr28","atr112","atr224","ratio_5_28","ratio_10_56","ratio_14_112","ratio_28_224","ratio_56_224","accel14_3","accel56_12","span_112","gap_frac_112")]
    names += ["same_"+x for x in ("last_R","last_Rnorm","last_R_ATR","last_RVnorm","last_minutes","gap_hours","m3_Rnorm","m5_Rnorm","m20_Rnorm","m60_Rnorm","m5_R_ATR","m20_R_ATR","m5_RVnorm","m20_RVnorm","m5_m20","m20_m60","iqr20","prev_rank20","mean_excess20","mean_excess60")]
    return names

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    g=p.add_mutually_exclusive_group();g.add_argument("--historical",type=Path);g.add_argument("--panel",type=Path)
    p.add_argument("--reference",type=Path);p.add_argument("--run",type=Path);p.add_argument("--out",type=Path)
    p.add_argument("--audit",action="store_true")
    a=p.parse_args()
    if a.self_test:
        suite=unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
        result=unittest.TextTestRunner(verbosity=2).run(suite)
        raise SystemExit(0 if result.wasSuccessful() else 1)
    if not a.audit or not a.out or not(a.historical or a.panel) or (a.panel and not a.run):p.error("Indique --audit, --out y una fuente. Panel requiere --run.")
    for root in (a.panel,a.run,a.historical):
        if root and a.out.resolve().is_relative_to(root.resolve()):p.error("Salida fuera de las entradas.")
    run(a)
if __name__=="__main__":main()
