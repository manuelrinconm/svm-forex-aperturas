"""R16.15-B: causal conditional symmetric scale experiment; not a live model."""
import argparse
import hashlib
import json
from collections import defaultdict, deque
from pathlib import Path
import numpy as np
import pandas as pd

H=(5,15,30,60)
T=np.array([10.,20.,30.,40.])
REFS=("GEOM_R50","DIST_ATR","UNSIGNED")
MODELS=("COND_SCALE",)+REFS
M=60_000_000_000
HASHES={
 "R16_14_A/resultados/perdidas_pareadas.csv":"fe50d14576909c9b198dc6dc552ac8ab2b132687e6a7deb7fc0ff2559754db87",
 "R09_1_tensores/muestras.csv":"c7e4b6c5b273b3e281c5ebfd07406c6c15764b14d418f7c36d5591e69aca70a1",
 "R12_2/tmp/t.npy":"9dd882f161d57119ec5c7db84a53c0fe9e4dbafa32f5de220980a5f65d1460dd",
 "R12_2/tmp/b.npy":"1d30a917e3864821963cbbefc346f3666fbc34eb0323abdc1134ed29a9b480dd",
 "R16_AB/EURUSD_movimientos_A_B_2016_2024.csv":"971a31045f91c7a6fbe30447c47e535a89b112a185c7c607df133f0cb15dace9",
 "R09_distribucion/resultados/predicciones.csv":"a60ecfcb93b1ae9fdaeae552d0968109dbdf6d8efc91036a04c6474a4de15f42",
}
def sha(path):
    d=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1<<20),b""): d.update(block)
    return d.hexdigest()

def prefix(b,atr):
    o=int(b[0,0]); c=int(b[-1,3])
    a=int(b[:,1].max())-o; d=o-int(b[:,2].min()); delta=c-o
    r=a+d
    path=np.abs(np.diff(np.r_[o,b[:,3]])).sum()
    x=np.array([r/(10*atr),path/(10*atr),delta/(10*atr),
                (a-d)/r if r else 0,(2*delta+d-a)/r if r else 0])
    return np.array([a,d,delta])/10,x

def project(v,p):
    return np.maximum(v+[p[2],-p[2]],p[:2])

def symmetric(v):
    return np.r_[v,v[:,::-1]]

def unsigned_weights(x,z):
    # Exact UNSIGNED R16.3 weighting; no parameter search.
    rev=x.copy(); rev[:,2:]*=-1
    aug=np.r_[x,rev]; scale=np.maximum(aug.std(0),1e-6)
    dist=np.mean(((aug-z)/scale)**2,axis=1)
    w=np.exp(-.5*(dist-dist.min())); n=len(x)
    a=(w[:n]+w[n:])/2
    u=np.r_[a,a]
    return .5/len(u)+.5*u/u.sum()

def conditional_factor(x,z,c):
    """x = observed range / preopening ATR; c = past future range / past ATR."""
    if len(x)<30 or not np.all(np.isfinite(x)) or not np.all(np.isfinite(c)) or not np.isfinite(z) or np.any(c<0):
        return None
    # Stable order (history oldest first); ties resolved chronologically.
    ix=np.argsort(np.abs(x-z),kind="stable")[:min(64,len(x))]
    m0=np.median(c); m1=np.median(c[ix])
    if m0<=0 or m1<=0: return None
    k=np.sqrt(m1/m0)
    return float(k) if np.isfinite(k) and k>0 else None

def scenarios(p,x,z,raw,atr,scale):
    if not (np.isfinite(scale) and scale>0 and np.isfinite(atr) and atr>0): return None
    sym=symmetric(raw*scale)
    k=conditional_factor(x[:,0],z[0],raw.sum(1))
    if k is None:return None
    w=np.ones(len(sym))/len(sym)
    return k,{"COND_SCALE":(sym*k,w),"GEOM_R50":(sym,w),
              "DIST_ATR":(sym*atr/scale,w),
              "UNSIGNED":(sym,unsigned_weights(x,z))}

def four(v,w):
    a=v[:,0,None]>=T; b=v[:,1,None]>=T
    return np.stack([w@(~a&~b),w@(a&~b),w@(~a&b),w@(a&b)],axis=1)

def crps(v,w,y):
    ix=np.argsort(v,kind="stable"); v=v[ix]; w=w[ix]
    cw=np.cumsum(w)-w; cv=np.cumsum(w*v)-w*v
    # E|X-y| - 0.5 E|X-X'|
    return float(w@np.abs(v-y)-np.sum(w*(v*cw-cv)))

def score(v,w,p,f,truth):
    q=four(project(v,p),w)
    hit=truth[:,None]>=T
    y=np.eye(4)[hit[0].astype(int)+2*hit[1].astype(int)]
    mask=(p[:2,None]<T).all(0)
    loss=(q-y)**2
    diff=(q[:,1]-q[:,2]-y[:,1]+y[:,2])**2
    return {"joint":float(loss.sum(1)[mask].mean()) if mask.any() else np.nan,
            "delta":float(diff[mask].mean()) if mask.any() else np.nan,
            "crps":crps(v.sum(1),w,float(f.sum())),
            "pA":float((q[:,1]+q[:,3])[mask].mean()) if mask.any() else np.nan,
            "pB":float((q[:,2]+q[:,3])[mask].mean()) if mask.any() else np.nan,
            "obsA":float(hit[0,mask].mean()) if mask.any() else np.nan,
            "obsB":float(hit[1,mask].mean()) if mask.any() else np.nan}

def verify_inputs(root):
    for path,expected in HASHES.items():
        if sha(root/path)!=expected: raise ValueError("Hash mismatch: "+path)
    d=pd.read_csv(root/"R09_1_tensores/muestras.csv",nrows=11237,
                  usecols=["row_id","year","phase","start","end","duration","R","ATR_anchor"])
    if len(d)!=11237 or not d.year.between(2016,2024).all() or not d.row_id.is_unique or not (d.end.to_numpy()[:-1]<=d.start.to_numpy()[1:]).all():
        raise ValueError("Invalid cohort")
    r=pd.read_csv(root/"R09_distribucion/resultados/predicciones.csv").query('model=="HGB_C122"').set_index("row_id")
    ev=d[d.year>=2020]
    if len(r)!=6449 or not r.index.is_unique: raise ValueError("OOF cohort")
    np.testing.assert_array_equal(r.loc[ev.row_id,"start"],ev.start)
    np.testing.assert_allclose(r.loc[ev.row_id,"R"],ev.R,atol=1e-9,rtol=0)
    r50=r.P50.reindex(d.row_id).to_numpy()
    old=pd.read_csv(root/"R16_AB/EURUSD_movimientos_A_B_2016_2024.csv").set_index("id_fase").loc[d.row_id]
    truth=old[["A_alza_pips","B_baja_pips"]].to_numpy()
    np.testing.assert_allclose(truth.sum(1),d.R,atol=1e-9,rtol=0)
    t=np.load(root/"R12_2/tmp/t.npy",mmap_mode="r")[:3367239]
    b=np.load(root/"R12_2/tmp/b.npy",mmap_mode="r")[:3367239]
    if len(t)!=3367239 or t[-1]>=pd.Timestamp("2025-01-01",tz="UTC").value: raise ValueError("Cutoff")
    return d,r50,truth,t,b

def replay(root):
    d,r50,truth,t,b=verify_inputs(root)
    starts=np.searchsorted(t,d.start); ends=np.searchsorted(t,d.end)
    atr=d.ATR_anchor.to_numpy(); rv=d.R.to_numpy()
    rows=[]; ledger=[]
    for h in H:
        exact=defaultdict(lambda:deque(maxlen=252)); phase=defaultdict(lambda:deque(maxlen=252))
        X=np.full((len(d),5),np.nan); F=np.full((len(d),2),np.nan)
        for i,row in enumerate(d.itertuples(index=False)):
            if row.duration<=h:continue
            tb=t[starts[i]:ends[i]]; bb=b[starts[i]:ends[i]].astype(np.int64)
            if not np.array_equal(tb,row.start+np.arange(row.duration)*M):raise ValueError("M1 continuity")
            if not np.isfinite(atr[i]) or atr[i]<=0:raise ValueError("ATR")
            p,z=prefix(bb[:h],atr[i]); X[i]=z
            k=(row.phase,row.duration); pool=exact[k] if len(exact[k])>=30 else phase[row.phase]
            candidate=None; reason="NO_HISTORY"
            if row.year>=2020:
                if len(pool)>=30:
                    ix=np.array(pool)
                    if not np.all(d.end.to_numpy()[ix]<=row.start) or not np.all(ix<i):raise ValueError("Future history")
                    scale=r50[i]/np.median(rv[ix]/atr[ix])
                    candidate=scenarios(p,X[ix],z,F[ix]/atr[ix,None],atr[i],scale)
                    reason="EMITTED" if candidate is not None else "INVALID_SCALE"
                ledger.append(dict(row_id=row.row_id,year=row.year,start=row.start,h=h,status=reason))
            # Adjudicate only after prediction. Current future cannot enter histories before this point.
            c=int(bb[h-1,3])
            f=np.array([max(0,int(bb[h:,1].max())-c),max(0,c-int(bb[h:,2].min()))])/10
            np.testing.assert_allclose(project(f,p),truth[i],rtol=0,atol=1e-10)
            if candidate is not None:
                factor,mods=candidate
                for name,(v,w) in mods.items():
                    rows.append(dict(row_id=row.row_id,year=row.year,start=row.start,h=h,
                                     model=name,k=factor,phase=row.phase,n_pending=int((p[:2,None]<T).all(0).sum()),
                                     **score(v,w,p,f,truth[i])))
            F[i]=f; exact[k].append(i); phase[row.phase].append(i)
    ledger=pd.DataFrame(ledger); rows=pd.DataFrame(rows)
    for h,n in zip(H,[6449,6449,6449,5917]):
        if (ledger.h==h).sum()!=n:raise ValueError("Horizon cohort mismatch")
    return rows,ledger

def check_parity(rows,root):
    old=pd.read_csv(root/"R16_14_A/resultados/perdidas_pareadas.csv").set_index(["row_id","h"])
    if len(old)!=25264 or not old.index.is_unique:raise ValueError("A reference cohort")
    maxerr=0.
    for name,col in [("GEOM_R50","SYM"),("DIST_ATR","DIST_ATR")]:
        g=rows[rows.model==name].set_index(["row_id","h"])
        ref=old.loc[g.index]
        np.testing.assert_array_equal(g.n_pending,ref.n_pending)
        for metric in ("joint","delta"):
            x=g[metric].to_numpy(); y=ref[col+"_"+metric].to_numpy()
            np.testing.assert_array_equal(np.isfinite(x),np.isfinite(y))
            np.testing.assert_allclose(x,y,atol=1e-12,rtol=0,equal_nan=True)
            if np.isfinite(x).any():maxerr=max(maxerr,float(np.nanmax(np.abs(x-y))))
    return maxerr

def weekly_boot(loss,ref,week,W,L,n=50000,seed=16151):
    good=np.isfinite(loss)&np.isfinite(ref)
    if not good.any():return np.nan,np.nan
    arr=np.zeros((W,2)); np.add.at(arr,week[good],np.c_[loss[good],ref[good]])
    rng=np.random.default_rng(seed); result=[]
    for j in range(0,n,1000):
        count=min(1000,n-j)
        starts=rng.integers(W,size=(count,(W+L-1)//L,1))
        idx=((starts+np.arange(L))%W).reshape(count,-1)[:,:W]
        a=arr[idx].sum(1)
        result.extend(np.divide(a[:,0],a[:,1],out=np.full(count,np.nan),where=a[:,1]>0))
    result=1-np.array(result)
    if not np.isfinite(result).all():return np.nan,np.nan
    return tuple(np.quantile(result,[.05/(2*24),1-.05/(2*24)]))

def analyze(rows,ledger):
    alpha=pd.Timestamp("2019-12-30",tz="UTC").value
    omega=pd.Timestamp("2024-12-30",tz="UTC").value
    W=int((omega-alpha)//(7*1440*M))+1
    cov=ledger.assign(emitted=ledger.status.eq("EMITTED")).groupby(["year","h"]).emitted.agg(["sum","count","mean"]).reset_index()
    out=[]
    for h in H:
        for metric in ("joint","crps"):
            base=rows[(rows.h==h)&(rows.model=="COND_SCALE")].sort_values("row_id")
            for name in REFS:
                r=rows[(rows.h==h)&(rows.model==name)].sort_values("row_id")
                np.testing.assert_array_equal(base.row_id.to_numpy(),r.row_id.to_numpy())
                x=base[metric].to_numpy();y=r[metric].to_numpy()
                valid=np.isfinite(x)&np.isfinite(y)
                if not np.array_equal(np.isfinite(x),np.isfinite(y)):raise ValueError("Unpaired losses")
                n=valid.sum(); denominator=np.mean(y[valid]) if n else np.nan
                skill=1-np.mean(x[valid])/denominator if denominator>0 else np.nan
                # Reference week boundaries identical across contrasts and seed.
                week=((base.start.to_numpy()-alpha)//(7*1440*M)).astype(int)
                if np.any((week<0)|(week>=W)):raise ValueError("Week bounds")
                lo,hi=weekly_boot(x,y,week,W,8)
                s4=weekly_boot(x,y,week,W,4);s13=weekly_boot(x,y,week,W,13)
                years=[]
                for yy in range(2020,2025):
                    m=valid&(base.year.to_numpy()==yy)
                    years.append(bool(m.any() and np.mean(x[m])<np.mean(y[m])))
                coverage=bool((cov.loc[cov.h==h,"mean"]>=.95).all())
                passed=bool(coverage and skill>=.01 and lo>0 and all(years))
                out.append(dict(h=h,metric=metric,reference=name,n=int(n),ref_loss=denominator,
                               candidate_loss=float(np.mean(x[valid])) if n else np.nan,skill=skill,
                               lo=lo,hi=hi,lo4=s4[0],hi4=s4[1],lo13=s13[0],hi13=s13[1],
                               favorable_years=sum(years),coverage_pass=coverage,PASS=passed))
    return pd.DataFrame(out),cov

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--execute",action="store_true")
    a=p.parse_args()
    if not a.execute:raise SystemExit("Historical execution requires explicit --execute after authorization")
    rows,ledger=replay(a.root)
    if rows.empty:raise ValueError("INCONCLUSIVE: no common emissions")
    parity=check_parity(rows,a.root)
    result,cov=analyze(rows,ledger)
    a.out.mkdir(parents=True,exist_ok=False)
    for name,df in [("perdidas",rows),("contrastes",result),("cobertura",cov),("ledger",ledger)]:df.to_csv(a.out/(name+".csv"),index=False)
    receipt={"historical_2016_2024_only":True,"n_emissions":len(ledger),"n_contrasts":len(result),"baseline_parity_max_error":parity,
             "gates":{str(h):bool(result.loc[result.h==h,"PASS"].all()) for h in H},"inputs":HASHES}
    (a.out/"recibo.json").write_text(json.dumps(receipt,indent=2))
if __name__=="__main__":main()
