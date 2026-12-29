#!/usr/bin/env python3
"""R18.3. QRF de magnitud, sólo PRE autenticado 2006–24. Sin operaciones ni dirección."""
import os
for _key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[_key]="2"
import argparse
import hashlib
import json
import time
from collections import defaultdict, deque
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import average_precision_score
import r18_1 as old
import r18_2 as prior
from R18_0_verificar_C122 import score, pin, Q

req=old.require
PHASES=old.PHASES
G=np.array([10.,20.,30.,40.])
LEAVES=(150,60) # exact tie -> 150
PARAM=dict(n_estimators=300,random_state=67,bootstrap=True,criterion="squared_error",
           max_features=.5,n_jobs=2)
CONTROLS=("B0_DIST","ATR_DIST","FREQ252")
RAW=("B0","C11","CALENDAR","ATR_MOVIL","R17","B0_PRE2")
AUTH="R18.3_QRF_AUTHORIZED"
NBOOT=10000
# row: P10...P90, mean, P(R>=10/20/30/40), CRPS (only if label known)
NSTAT=11
FROZEN={"r18_1.py":"89982273ad05ed882acfdeacd5802e60501d79b014d45e98d288cb588896973e",
        "r18_2.py":"a9f2815dc047338b2b46fe98fd6b97fe7ce31190032ede8c6adfde39bff7bd4f"}

def sources():
    old.sources()
    for k,v in FROZEN.items():req(prior.sha(Path(__file__).parent/k)==v,"Fuente congelada distinta "+k)
    req(sklearn.__version__=="1.8.0","Entorno no congelado")

def mass(x,w):
    # Support ordered, no jitter, no smoothing, no extrapolation. Each element may tie.
    x=np.asarray(x,dtype=np.float64);w=np.asarray(w,dtype=np.float64)
    req(x.ndim==w.ndim==1 and len(x)==len(w)>0 and np.isfinite(x).all()
        and np.isfinite(w).all() and (x>=0).all() and (w>0).all(),"Soporte/masa inválida")
    req(np.isclose(w.sum(),1.,rtol=0,atol=1e-10),"Masa total distinta de 1")
    order=np.argsort(x,kind="stable");x=x[order];w=w[order]/w.sum()
    # Merge ties to canonical distribution, preserving inclusivity at threshold.
    first=np.r_[0,np.flatnonzero(np.diff(x)!=0)+1]
    w=np.add.reduceat(w,first);x=x[first];w/=w.sum()
    return x,w

def distribution(x,w):
    x,w=mass(x,w)
    c=np.cumsum(w);c[-1]=1.
    # ECDF left inverse; tolerance only for cumulative floating-point arithmetic.
    qs=x[np.minimum(np.searchsorted(c,Q-1e-12,side="left"),len(x)-1)]
    # Sum masses >= threshold directly, including exact equality (no threshold jitter).
    tail=np.r_[np.cumsum(w[::-1])[::-1],0.]
    pp=tail[np.searchsorted(x,G,side="left")]
    req((np.diff(qs)>=0).all() and (np.diff(pp)<=1e-14).all()
        and (pp>=0).all() and (pp<=1+1e-14).all(),"Cruce de cuantiles o probabilidades")
    pp=np.clip(pp,0.,1.)
    return np.r_[qs,np.dot(w,x),pp],x,w

def fingerprint(x,w):
    return hashlib.sha256(np.column_stack((x,w)).astype("<f8").tobytes()).hexdigest()

def crps(x,w,y):
    req(np.isfinite(y) and y>=0,"Etiqueta CRPS")
    c=np.cumsum(w)[:-1]
    # half E|X-Y| = sum (x[i+1]-x[i])*F_i*(1-F_i)
    v=float(np.dot(w,np.abs(x-y))-np.dot(np.diff(x),c*(1-c)))
    req(np.isfinite(v) and v>=-1e-9,"CRPS inválido")
    return max(0.,v)

def packed(x,w,y=np.nan):
    # Forecast is built first, then scored. Changing y cannot change q, mean, p or hash.
    s,x,w=distribution(x,w)
    return np.r_[s,crps(x,w,y) if np.isfinite(y) else np.nan],fingerprint(x,w)

def uniform(x):
    return np.full(len(x),1./len(x))

class Forest:
    """QRF with empirical in-bag leaf distribution, bootstrap multiplicities retained."""
    def __init__(self,X,z,leaf):
        req(leaf in LEAVES and X.ndim==2 and X.shape[1]==122 and len(X)==len(z)
            and len(z)>=100 and np.isfinite(z).all() and (z>=0).all() and not np.isinf(X).any(),
            "Entrada QRF inválida")
        self.model=RandomForestRegressor(min_samples_leaf=leaf,**PARAM)
        self.model.fit(X,z)
        order=np.argsort(z,kind="stable")
        self.z=z[order];rank=np.empty(len(z),int);rank[order]=np.arange(len(z))
        self.tables=[];nt=len(self.model.estimators_)
        for tr,boot in zip(self.model.estimators_,self.model.estimators_samples_,strict=True):
            labs=tr.apply(X[boot]);seq=np.argsort(labs,kind="stable")
            a=labs[seq];pos=np.r_[0,np.flatnonzero(np.diff(a))+1,len(a)]
            table={}
            for l,r in zip(pos[:-1],pos[1:]):
                node=int(a[l]);ids,counts=np.unique(rank[boot[seq[l:r]]],return_counts=True)
                req(abs(tr.tree_.weighted_n_node_samples[node]-(r-l))<1e-9,"Multiplicidad bootstrap")
                table[node]=(ids,counts.astype(float)/((r-l)*nt))
            req(sum(len(v[0]) for v in table.values())==len(np.unique(boot)),"Duplicación de hojas")
            self.tables.append(table)
    def forecast(self,X,a,y=None):
        req(X.shape==(len(a),122) and np.isfinite(a).all() and (a>0).all() and not np.isinf(X).any(),"Ancla/X de predicción")
        if y is None:y=np.full(len(a),np.nan)
        req(len(y)==len(a),"Etiqueta longitud")
        labs=self.model.apply(X);target_mean=self.model.predict(X)*a
        s=np.empty((len(a),NSTAT)); hashes=np.empty(len(a),dtype="U64")
        # At most one dense vector of length train per query; no dense query x train tensor.
        for i,row in enumerate(labs):
            refs=[table[int(node)] for table,node in zip(self.tables,row,strict=True)]
            w=np.bincount(np.concatenate([r[0] for r in refs]),
                          weights=np.concatenate([r[1] for r in refs]),minlength=len(self.z))
            keep=w>0
            s[i],hashes[i]=packed(self.z[keep]*a[i],w[keep],y[i])
        req(np.allclose(s[:,5],target_mean,rtol=1e-10,atol=1e-9),"Media QRF distinta del bosque bootstrap")
        return s,hashes

def history(d,f,limit=None):
    """Yield only eligible emissions, with prior row indices; no current/future label."""
    n=len(d["start"]) if limit is None else limit
    req((np.diff(d["cut"][:n])>0).all() and (np.diff(d["end"][:n])>=0).all()
        and (d["end"][:n]>d["cut"][:n]).all(),"Cronología historiales")
    ready=d["ready"];obs=d["observed"];p50=f["B0"][:,2]
    global_b=deque(maxlen=500);local={p:deque(maxlen=252) for p in PHASES}
    group=defaultdict(lambda:deque(maxlen=252));j=0
    for i in range(n):
        while j<i and d["end"][j]<=d["cut"][i]:
            if ready[j] and obs[j]:
                group[(d["phase"][j],int(d["duration"][j]))].append(j)
                if np.isfinite(p50[j]):
                    global_b.append(j);local[d["phase"][j]].append(j)
            j+=1
        if d["year"][i]<2016 or not ready[i]:continue
        req(np.isfinite(p50[i]),"Falta P50 B0 emitida")
        h=np.array(group[(d["phase"][i],int(d["duration"][i]))],int)
        if min(map(len,local.values()))>=100:
            b=np.array(local[d["phase"][i]],int);mode="LOCAL252"
        elif len(global_b)==500:
            b=np.array(global_b,int);mode="GLOBAL500"
        else:
            b=np.empty(0,int);mode="NO_EMISSION_WARMUP"
        for ix in (b,h):
            req((ix<i).all() and (d["end"][ix]<=d["cut"][i]).all(),"Fuga en historial")
        req(len(h)>0,"Sin antecedentes ATR/frecuencia")
        counts=np.array([len(global_b),*[len(local[p]) for p in PHASES],len(h)],int)
        yield i,b,h,mode,counts

def control_preflight(d,f):
    N=len(d["start"]);mode=np.full(N,"NOT_ELIGIBLE",dtype="U24");ns=np.zeros((N,7),int)
    for i,b,h,m,c in history(d,f):
        mode[i]=m;ns[i]=c
        # Authenticate the exact old control on prior indices, without a candidate or new fit.
        z=d["R"][h]/d["atr"][h]
        req(np.allclose(np.quantile(z,Q)*d["atr"][i],f["ATR_MOVIL"][i],rtol=0,atol=1e-9),"Paridad ATR_MOVIL preflight")
    eligible=d["ready"]&(d["year"]>=2016)
    required=eligible&(d["year"]>=2017)
    req(np.isin(mode[required],["LOCAL252","GLOBAL500"]).all(),"Sin distribución B0-DIST en años requeridos")
    req((ns[eligible,-1]>0).all(),"Sin historial por fase/duración")
    return mode,ns

def controls(d,f,limit=None,only=None):
    n=len(d["start"]) if limit is None else limit
    stats={k:np.full((n,NSTAT),np.nan) for k in CONTROLS}
    hashes={k:np.full(n,"",dtype="U64") for k in CONTROLS}
    mode=np.full(n,"NOT_ELIGIBLE",dtype="U24");ns=np.zeros((n,7),int)
    latest=np.full((n,2),-1,np.int64)
    for i,b,h,m,c in history(d,f,n):
        if only is not None and i!=only:continue
        mode[i]=m;ns[i]=c
        y=d["R"][i];a=d["atr"][i]
        if len(b):
            x=d["R"][b]/np.maximum(f["B0"][b,2],.1)*max(f["B0"][i,2],.1)
            stats["B0_DIST"][i],hashes["B0_DIST"][i]=packed(x,uniform(x),y)
            latest[i,0]=d["end"][b[-1]]
        x=d["R"][h];z=x/d["atr"][h]
        # Compare against the frozen legacy ATR_MOVIL linear-quantile recipe.
        req(np.allclose(np.quantile(z,Q)*a,f["ATR_MOVIL"][i],rtol=0,atol=1e-9),"Paridad histórica ATR_MOVIL")
        stats["ATR_DIST"][i],hashes["ATR_DIST"][i]=packed(z*a,uniform(z),y)
        stats["FREQ252"][i],hashes["FREQ252"][i]=packed(x,uniform(x),y)
        latest[i,1]=d["end"][h[-1]]
    return stats,hashes,mode,ns,latest

def temporal_slice(d,n):
    keys=("start","end","cut","year","phase","duration","ready","observed","R","atr")
    return {k:d[k][:n].copy() for k in keys}

def prefix_controls(d,f,c,indices):
    # Repeat on true prefix, hide labels unresolved by current prediction.
    p,h,m,ns,latest=c;checks=[]
    for i in indices:
        i=int(i);z=temporal_slice(d,i+1)
        z["R"][z["end"]>z["cut"][-1]]=np.nan
        z["observed"]=np.isfinite(z["R"])
        b={k:f[k][:i+1] for k in ("B0","ATR_MOVIL")}
        q,qh,qm,qn,ql=controls(z,b,only=i)
        for k in CONTROLS:
            req(np.array_equal(q[k][-1,:10],p[k][i,:10],equal_nan=True)
                and qh[k][-1]==h[k][i],"Prefijo control "+k)
        req(qm[-1]==m[i] and np.array_equal(qn[-1],ns[i]) and np.array_equal(ql[-1],latest[i]),"Prefijo historial")
        checks.append(int(d["year"][i]))
    return checks

def check_input(pre,run):
    sources()
    req(pre.name=="R18_1_PREP_FIX01_20261228_212258" and run.name=="R18_1_resultados_FIX01_20261228_214306",
        "Usar exclusivamente directorios autenticados R18.1")
    d,f,arch=prior.load_inputs(pre,run)
    req(np.array_equal(d["archive"],np.flatnonzero(arch)) and (d["ready"]&d["observed"])[arch].all(),"Cohorte")
    req(np.array_equal(d["year"][d["prefix_ids"]],np.arange(2016,2025)),"Prefijos anuales")
    req(all(old.same(d["prefix_X"][k],d["X"][i]) and old.same(d["prefix_atr"][k],d["atr"][i])
        and d["ready"][i] for k,i in enumerate(d["prefix_ids"])),"Prefijo de entrada")
    req(np.isfinite(d["atr"][d["ready"]]).all() and (d["atr"][d["ready"]]>0).all(),"ATR")
    req(np.isfinite(d["X"][d["ready"],list(d["names"]).index("ref_q80")]).all(),"P80 histórico")
    additional=(d["year"]>=2020)&d["ready"]&d["observed"]&~arch
    req(additional.sum()==25,"Cohorte adicional")
    req(np.array_equal(f["B0"][arch],f["B0_PRE2"][arch]),"Paridad PRE2 archivo")
    modes,ns=control_preflight(d,f)
    # Synthetic NaN probe only, never trained on historical rows in verify.
    nan_probe()
    return d,f,arch,modes,ns

def nan_probe():
    # Minimal standalone probe of the pinned library (not a real fit).
    X=np.tile(np.arange(8.)[:,None],(1,2));X[3,0]=np.nan
    rf=RandomForestRegressor(n_estimators=2,random_state=67,bootstrap=True,criterion="squared_error",max_features=.5,min_samples_leaf=2)
    rf.fit(X,np.arange(8.));req(np.isfinite(rf.predict(X)).all() and len(rf.estimators_samples_)==2,"Sklearn NaN/bootstrap")

def inner_mask(d,yr):
    lim=(pd.Timestamp(f"{yr}-01-01",tz="UTC")-pd.offsets.BDay(1)).value
    return (d["year"]>=yr-3)&(d["year"]<yr)&(d["end"]<lim)&d["ready"]&d["observed"]

def brier(y,p):
    return (p-(y[:,None]>=G))**2

def choose(d,variants,yr):
    m=inner_mask(d,yr)
    req(set(d["year"][m])==set(range(yr-3,yr)),"Validación interna incompleta")
    loss={}
    for k in LEAVES:
        p=variants[k][m,6:10]
        req(np.isfinite(p).all(),"OOF interna ausente")
        loss[k]=float(brier(d["R"][m],p).mean())
    leaf=min(LEAVES,key=lambda k:loss[k])
    return leaf,{"years":list(range(yr-3,yr)),"n":int(m.sum()),"Brier":{str(k):v for k,v in loss.items()},"selected_leaf":leaf}

def fit_fold(d,yr,variants,vhash):
    train=old.train_mask(d,yr,d["ready"]);test=(d["year"]==yr)&d["ready"]
    req(train.sum()>=100 and test.any(),"Corte sin suficientes filas")
    # Immutable per-year train; predict all eligible, including unresolved/unobserved.
    ix=np.flatnonzero(d["year"][d["prefix_ids"]]==yr);req(len(ix)==1,"Prefijo anual")
    k=int(ix[0]);i=int(d["prefix_ids"][k]);req(test[i],"Prefijo no elegible")
    report={"n_train":int(train.sum()),"n_emitted":int(test.sum()),"max_train_end":int(d["end"][train].max()),"models":{}}
    X=d["X"][train];z=d["R"][train]/d["atr"][train]
    for leaf in LEAVES:
        tick=time.perf_counter()
        model=Forest(X,z,leaf)
        v,h=model.forecast(d["X"][test],d["atr"][test],d["R"][test])
        variants[leaf][test]=v;vhash[leaf][test]=h
        pp,ph=model.forecast(d["prefix_X"][k:k+1],d["prefix_atr"][k:k+1])
        req(np.array_equal(pp[0,:10],variants[leaf][i,:10]) and ph[0]==vhash[leaf][i],"Prefijo QRF")
        report["models"][str(leaf)]={"prefix":"PASS","seconds":time.perf_counter()-tick}
        del model
    print("QRF corte",yr,json.dumps(report),flush=True)
    return report

def row_losses(d,dist,raw):
    y=d["R"];obs=d["observed"];out={}
    for k,p in {**{k:v[:,:5] for k,v in dist.items()},**raw}.items():
        v=pin(y,p).mean(1);mae=np.abs(y-p[:,2]);sq=(y-p[:,2])**2
        for name,a in (("PB",v),("MAE",mae),("SQ_P50",sq)):
            out[f"{k}/{name}"]=np.where(obs,a,np.nan)
        for name,l,h,alpha in (("IS80",0,4,.2),("IS50",1,3,.5)):
            a=p[:,h]-p[:,l]+2/alpha*(np.maximum(p[:,l]-y,0)+np.maximum(y-p[:,h],0))
            out[f"{k}/{name}"]=np.where(obs,a,np.nan)
    for k,p in dist.items():
        b=brier(y,p[:,6:10])
        for j,g in enumerate(G):out[f"{k}/Brier{int(g)}"]=np.where(obs,b[:,j],np.nan)
        out[f"{k}/Brier"]=np.where(obs,b.mean(1),np.nan)
        out[f"{k}/CRPS"]=np.where(obs,p[:,10],np.nan)
        out[f"{k}/SQ_mean"]=np.where(obs,(y-p[:,5])**2,np.nan)
    return out

def reliability(y,p):
    e=y.astype(bool);valid=e.sum()>=30 and (~e).sum()>=30
    a=np.searchsorted(np.arange(1,10)/10.,p,side="right")
    bins=[]
    for j in range(10):
        m=a==j
        bins.append({"low":j/10,"high":(j+1)/10,"n":int(m.sum()),"events":int(e[m].sum()),
                     "mean_p":float(p[m].mean()) if m.any() else None,
                     "frequency":float(e[m].mean()) if m.any() else None})
    alert=p>=.5;hits=int((alert&e).sum())
    precision=hits/int(alert.sum()) if valid and alert.any() else None
    return {"n":len(e),"events":int(e.sum()),"nonevents":int((~e).sum()),"base_rate":float(e.mean()),
            "brier":float(np.square(p-e).mean()),"bins":bins,"subgroup_conclusions_allowed":bool(valid),
            "average_precision":float(average_precision_score(e,p)) if valid else None,
            "fixed_p_ge_0_5_diagnostic":{"alerts":int(alert.sum()),"hits":hits,"notice_rate":float(alert.mean()),
                "precision":precision,"sensitivity":hits/int(e.sum()) if valid else None,
                "gain":precision/float(e.mean()) if precision is not None else None}}

def suppress_small_alerts(s):
    for v in s["alerts_P50_ge_g"].values():
        ok=v["events"]>=30 and s["n"]-v["events"]>=30
        v["subgroup_conclusions_allowed"]=ok
        if not ok:v["precision"]=v["sensitivity"]=None
    return s

def dist_score(y,p):
    req(np.isfinite(p).all() and (np.diff(p[:,:5],axis=1)>=0).all() and (np.diff(p[:,6:10],axis=1)<=1e-14).all()
        and (p[:,6:10]>=0).all() and (p[:,6:10]<=1).all(),"Distribución publicada inválida")
    s=suppress_small_alerts(score(y,p[:,:5]))
    s.update(Brier=float(brier(y,p[:,6:10]).mean()),Brier_by_goal={str(int(g)):float(brier(y,p[:,6:10])[:,j].mean()) for j,g in enumerate(G)},
             CRPS=float(p[:,10].mean()),rmse_mean=float(np.sqrt(np.square(y-p[:,5]).mean())),
             reliability={str(int(g)):reliability(y>=g,p[:,6+j]) for j,g in enumerate(G)})
    return s

def subset_scores(d,dist,raw,mask):
    if not mask.any():return {}
    y=d["R"][mask];s={}
    for k,p in dist.items():
        req(np.isfinite(p[mask]).all(),"Distribución ausente en cohorte "+k)
        s[k]=dist_score(y,p[mask])
    for k,p in raw.items():
        if np.isfinite(p[mask]).all():s[k]=suppress_small_alerts(score(y,p[mask]))
        elif k!="R17":raise ValueError("Falta referencia "+k)
    return s

def shared_bootstrap(d,mask,loss,block):
    """Identical calendar-block draws for all saved model/metric columns, including empty weeks."""
    names=list(loss);mat=np.column_stack([loss[k] for k in names])
    req(mask.any() and np.isfinite(mat[mask]).all(),"Pérdida no finita en bootstrap")
    rng=np.random.default_rng(67);tot=np.zeros((NBOOT,len(names)))
    for yr in np.unique(d["year"][mask]):
        sums=old.weeks(d,mask,mat,int(yr));W=len(sums)
        ids=((rng.integers(W,size=(NBOOT,(W+block-1)//block,1))+np.arange(block))%W).reshape(NBOOT,-1)[:,:W]
        for i in range(0,NBOOT,250):tot[i:i+250]+=sums[ids[i:i+250]].sum(1)
    return {k:(float(mat[mask,j].sum()),tot[:,j]) for j,k in enumerate(names)}

def contrast(s,a,b,mandatory=False):
    sa,ra=s[a];sb,rb=s[b]
    if sb<=0 or (rb<=0).any():
        req(not mandatory,"Denominador nulo en contraste obligatorio")
        return None
    delta=1-ra/rb
    return {"point":float(1-sa/sb),"CI95":np.quantile(delta,[.025,.975]).tolist(),
            "CI98_333":np.quantile(delta,[old.ALPHA/2,1-old.ALPHA/2]).tolist(),
            "bootstrap_median":float(np.median(delta))}

def make_gates(primary,annual,phases,loo,metrics,power):
    q,b=metrics["QRF"],metrics["B0_DIST"];ci=primary["4"]
    req(all(v is not None for v in [*annual.values(),*phases.values(),*loo.values()]),"Reducción indefinida en desglose")
    gates={"Brier_reduction_ge_1pct":ci["point"]>=.01,"adjusted_LI_positive":ci["CI98_333"][0]>0,
           "better_ATR_DIST":q["Brier"]<metrics["ATR_DIST"]["Brier"],"better_FREQ252":q["Brier"]<metrics["FREQ252"]["Brier"],
           "Brier30_no_worse":q["Brier_by_goal"]["30"]<=b["Brier_by_goal"]["30"],
           "Brier40_no_worse":q["Brier_by_goal"]["40"]<=b["Brier_by_goal"]["40"],
           "CRPS_no_worse_1pct":q["CRPS"]<=1.01*b["CRPS"],"no_crossings":True,
           "4_of_5_years":sum(v>0 for v in annual.values())>=4,"3_of_5_phases":sum(v>0 for v in phases.values())>=3,
           "no_phase_worse_3pct":all(v>=-.03 for v in phases.values()),
           "block_sign":all(primary[str(w)]["bootstrap_median"]>0 for w in (2,8)),
           "leave_year_sign":all(v>0 for v in loo.values())}
    passed=all(gates.values());status="EXPLORATORY_PASS" if passed else "NO_PROMOTE"
    if ci["CI98_333"][1]<.01:status="CLOSE_BELOW_PRACTICAL"
    elif not power["adequate_at_1pct"]:status="EXPLORATORY_UNDERPOWERED" if passed else "NO_PROMOTE_UNDERPOWERED"
    return gates,status

def alert_diagnostic(d,variants,dist,choices,arch):
    out={};ref=d["X"][:,list(d["names"]).index("ref_q80")]
    for yr in range(2020,2025):
        out[str(yr)]={}
        lim=(pd.Timestamp(f"{yr}-01-01",tz="UTC")-pd.offsets.BDay(1)).value
        prev=(d["year"]>=yr-3)&(d["year"]<yr)&d["ready"]&(d["end"]<lim)
        leaf=choices[str(yr)]["selected_leaf"]
        for ph in PHASES:
            a=prev&(d["phase"]==ph);m=arch&(d["year"]==yr)&(d["phase"]==ph)
            y=d["R"][m];e=y>=40;rel=y>=ref[m]
            req(m.any() and np.isfinite(ref[m]).all(),"Diagnóstico fase/relativo")
            valid=e.sum()>=30 and (~e).sum()>=30
            block={}
            for name,p in dist.items():
                hist=(variants[leaf] if name=="QRF" else p)[a,9]
                req(len(hist)>=40 and np.isfinite(hist).all(),"Historial P40")
                th=float(np.quantile(hist,.9));v=p[m,9];alert=v>=th
                hits=int((e&alert).sum())
                precision=hits/int(alert.sum()) if valid and alert.any() else None
                block[name]={"threshold_prior_P40_q90":th,"n":int(m.sum()),"n_history":len(hist),"events":int(e.sum()),
                    "nonevents":int((~e).sum()),"alerts":int(alert.sum()),"hits":hits,"notice_rate":float(alert.mean()),
                    "precision":precision,"sensitivity":hits/int(e.sum()) if valid else None,
                    "average_precision":float(average_precision_score(e,v)) if valid else None,
                    "base_rate":float(e.mean()),"gain_over_base":precision/float(e.mean()) if precision is not None else None,
                    "relative_P80_events":int(rel.sum()),"relative_P80_hits":int((rel&alert).sum()),
                    "subgroup_conclusions_allowed":bool(valid)}
            block["comparable_notice_rate_vs_B0_DIST"]={k:abs(block[k]["notice_rate"]-block["B0_DIST"]["notice_rate"])<=.02
                for k in dist if k!="B0_DIST"}
            out[str(yr)][ph]=block
    return out

def analysis(d,f,arch,variants,selected,c,power,choices,out):
    cs,ch,mode,ns,latest=c
    dist={"QRF":selected,**cs};raw={k:f[k] for k in RAW}
    eligible=(d["year"]>=2020)&d["ready"];additional=eligible&d["observed"]&~arch
    common=arch&np.isin(mode,["LOCAL252","GLOBAL500"])
    req(np.array_equal(common,arch),"Soporte común incompleto")
    # Outcome-independent coverage, including technically eligible but unlabelled.
    for k,p in dist.items():
        req(np.isfinite(p[eligible,:10]).all(),"Emisión incompleta "+k)
        req(np.isnan(p[eligible&~d["observed"],10]).all(),"CRPS sin etiqueta "+k)
    metrics=subset_scores(d,dist,raw,arch)
    loss=row_losses(d,dist,raw)
    m=loss["QRF/Brier"];b=loss["B0_DIST/Brier"]
    summaries={str(w):shared_bootstrap(d,arch,loss,w) for w in (4,2,8)}
    primary={w:contrast(s,"QRF/Brier","B0_DIST/Brier",True) for w,s in summaries.items()}
    diagnostics={}
    for w,s in summaries.items():
        diagnostic={k:{met:contrast(s,"QRF/"+met,k+"/"+met) for met in ("Brier","Brier10","Brier20","Brier30","Brier40","CRPS","SQ_mean")}
                    for k in CONTROLS}
        for k in (*CONTROLS,*RAW):
            diagnostic.setdefault(k,{}).update({met:contrast(s,"QRF/"+met,k+"/"+met) for met in ("PB","MAE","SQ_P50","IS80","IS50")})
        diagnostics[w]=diagnostic
    annual={str(v):old.reduction(m[arch&(d["year"]==v)],b[arch&(d["year"]==v)]) for v in range(2020,2025)}
    phase={p:old.reduction(m[arch&(d["phase"]==p)],b[arch&(d["phase"]==p)]) for p in PHASES}
    loo={str(v):old.reduction(m[arch&(d["year"]!=v)],b[arch&(d["year"]!=v)]) for v in range(2020,2025)}
    gates,status=make_gates(primary,annual,phase,loo,metrics,power)
    details={field:{str(v):subset_scores(d,dist,raw,arch&(d[field]==v)) for v in np.unique(d[field][arch])}
             for field in ("year","phase","duration")}
    details["year_phase"]={str(v):{p:subset_scores(d,dist,raw,arch&(d["year"]==v)&(d["phase"]==p)) for p in PHASES}
                           for v in range(2020,2025)}
    q=metrics["QRF"];r=metrics["B0"]
    s80=q["interval80"];r80=r["interval80"]
    # Keep all paired row losses, localized, including additional and inner controls.
    lp=out/"perdidas_pareadas.npz"
    np.savez_compressed(lp,start=d["start"],end=d["end"],cut=d["cut"],year=d["year"],phase=d["phase"],
                        duration=d["duration"],archive=arch,additional=additional,common=common,
                        **{k.replace("/","__"):v for k,v in loss.items()},
                        **{k.replace("/","__"):v for k,v in row_losses(d,{f"QRF{l}":variants[l] for l in LEAVES},{}).items()})
    return dict(status=status,primary=primary,gates=gates,metrics=metrics,contrasts_by_block=diagnostics,year=annual,
        phase=phase,leave_year_out=loo,details=details,alerts=alert_diagnostic(d,variants,dist,choices,arch),
        extra={"common":subset_scores(d,dist,raw,common),"additional":subset_scores(d,dist,raw,additional)},
        counts={"archive":int(arch.sum()),"common":int(common.sum()),"additional":int(additional.sum()),
                "eligible":int(eligible.sum()),"eligible_unlabelled":int((eligible&~d["observed"]).sum()),
                "scheduled_outer":int((d["year"]>=2020).sum()),
                "not_eligible_outer":int(((d["year"]>=2020)&~d["ready"]).sum()),
                "control_modes":{k:int((mode[eligible]==k).sum()) for k in np.unique(mode[eligible])}},
        point_improvement_vs_B0=q["mae_P50"]<=.99*r["mae_P50"] and q["rmse_P50"]<=r["rmse_P50"],
        narrower80_vs_B0=s80["width"]<=.98*r80["width"] and .78<=s80["coverage"]<=.82 and abs(s80["coverage"]-.8)<=abs(r80["coverage"]-.8)+.005,
        loss_sha256=prior.sha(lp))

def evaluate(d,f,arch,out,preflight=None,synthetic=False,input_paths=None):
    t0=time.perf_counter();N=len(d["start"])
    variants={k:np.full((N,NSTAT),np.nan) for k in LEAVES}
    vhash={k:np.full(N,"",dtype="U64") for k in LEAVES}
    selected=np.full((N,NSTAT),np.nan);selected_hash=np.full(N,"",dtype="U64");selection=np.zeros(N,int)
    n0=int((d["year"]<2020).sum())
    internal_c=controls(d,f,n0)
    # Strictly no outer candidate forecast before power receipt.
    folds={}
    for yr in range(2016,2020):folds[str(yr)]=fit_fold(d,yr,variants,vhash)
    leaf,choice=choose(d,variants,2020);internal=inner_mask(d,2020)
    bc=np.full(N,np.nan);bc[:n0]=brier(d["R"][:n0],internal_c[0]["B0_DIST"][:,6:10]).mean(1)
    mv=brier(d["R"],variants[leaf][:,6:10]).mean(1)
    req(np.isfinite(bc[internal]).all() and np.isfinite(mv[internal]).all(),"Potencia sin cohorte común")
    power=old.power(d,mv,bc,internal,NBOOT)
    power.update(scope="Conditional on leaf selection using same inner years; approximate, not confirmation",
                 selection_for_2020=choice,embargo_applied=True)
    old.dump(out/"potencia_PRE_EXTERNA.json",power)
    print("POTENCIA PREVIA A 2020:",json.dumps(power),flush=True)
    c=controls(d,f)
    for k in CONTROLS:
        req(np.array_equal(c[0][k][:n0],internal_c[0][k],equal_nan=True)
            and np.array_equal(c[1][k][:n0],internal_c[1][k]),"Historial interno cambiado")
    if preflight is not None:
        req(np.array_equal(c[2],preflight[0]) and np.array_equal(c[3],preflight[1]),"Disponibilidad cambió")
    pfx=prefix_controls(d,f,c,d["prefix_ids"])
    choices={}
    for yr in range(2020,2025):
        leaf,ch=choose(d,variants,yr)
        if yr==2020:req(ch==choice,"Selector 2020 cambiado")
        choices[str(yr)]=ch
        print("Selección",yr,json.dumps(ch),flush=True)
        folds[str(yr)]=fit_fold(d,yr,variants,vhash)
        m=(d["year"]==yr)&d["ready"]
        selected[m]=variants[leaf][m];selected_hash[m]=vhash[leaf][m];selection[m]=leaf
    # Save prediction identity and metrics; full distributions reproducible from authenticated inputs and fixed fits.
    pp=out/"predicciones_QRF_OOF.npz"
    np.savez_compressed(pp,start=d["start"],end=d["end"],cut=d["cut"],year=d["year"],phase=d["phase"],duration=d["duration"],
        archive=arch,ready=d["ready"],observed=d["observed"],R=d["R"],selection=selection,QRF=selected,
        QRF_hash=selected_hash,QRF150=variants[150],QRF60=variants[60],QRF150_hash=vhash[150],QRF60_hash=vhash[60],
        **c[0],**{k+"_hash":v for k,v in c[1].items()},control_mode=c[2],control_counts=c[3],control_last_end=c[4],
        **{k:f[k] for k in RAW})
    report=analysis(d,f,arch,variants,selected,c,power,choices,out)
    report.update(stage="R18.3",source_years=[2006,2024],history_development_only=True,clock="PROVISIONAL",holdout_accessed=False,
        synthetic=synthetic,power=power,choices=choices,folds=folds,prefix_years=pfx,fit_count=2*len(folds),
        quantile_levels=Q.tolist(),goals=G.tolist(),stat_columns=["P10","P25","P50","P75","P90","mean","p10","p20","p30","p40","CRPS"],
        params={**PARAM,"leaf_candidates":list(LEAVES)},seconds=time.perf_counter()-t0,
        predictions_sha256=prior.sha(pp),prepared_sha256=prior.PRE if not synthetic else None,
        frozen_R18_1_prediction_sha256=prior.OOF if not synthetic else None,
        report_R18_1_sha256=prior.REPORT if not synthetic else None,
        script_sha256=prior.sha(Path(__file__)),
        distribution_encoding="Per-row full support+weight SHA256; quantiles and exceedances; replay forest with pinned inputs/parameters",
        control_2016_modes={k:int((c[2][d["year"]==2016]==k).sum()) for k in np.unique(c[2][d["year"]==2016])})
    if not synthetic:
        req(input_paths is not None,"Faltan rutas autenticadas para revisión posterior")
        pre,run=input_paths
        for path,expected in ((pre/"R18_1_PRE.npz",prior.PRE),(run/"predicciones_OOF.npz",prior.OOF),(run/"informe_R18_1.json",prior.REPORT)):
            req(prior.sha(path)==expected,"Entrada cambió durante ejecución "+path.name)
        report["input_bytes_rechecked_after"]=True
    old.dump(out/"informe_R18_3.json",report)
    print(json.dumps({k:report[k] for k in ("stage","status","primary","gates","power","counts","choices","fit_count")},indent=2),flush=True)
    print("Informe:",out/"informe_R18_3.json",flush=True)
    return report

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--verify",action="store_true");g.add_argument("--execute",action="store_true")
    ap.add_argument("--prepared",type=Path,required=True);ap.add_argument("--r18-1",type=Path,required=True)
    ap.add_argument("--out",type=Path);ap.add_argument("--authorization")
    a=ap.parse_args()
    if a.execute:
        req(a.authorization==AUTH and a.out is not None and not a.out.exists(),"Falta autorización explícita o salida no nueva")
        req(not any(a.out.resolve().is_relative_to(p.resolve()) for p in (a.prepared,a.r18_1)),"Salida dentro de entradas")
    else:req(a.authorization is None and a.out is None,"Verificación sin experimento")
    d,f,arch,modes,ns=check_input(a.prepared,a.r18_1)
    print("INPUTS_VERIFIED",int(arch.sum()),"B0 intacto; X=122; sklearn",sklearn.__version__,flush=True)
    for yr in range(2016,2025):
        m=(d["year"]==yr)&d["ready"]
        print("Disponibilidad",yr,{k:int((modes[m]==k).sum()) for k in np.unique(modes[m])},
              "min historial fase/duración",int(ns[m,-1].min()),flush=True)
    if a.verify:
        print("R18.3_PREFLIGHT_PASS — NO HISTORICAL FITS; NO CANDIDATE FORECASTS",flush=True)
        return
    a.out.mkdir(parents=True)
    evaluate(d,f,arch,a.out,(modes,ns),input_paths=(a.prepared,a.r18_1))

if __name__=="__main__":main()
