"""R16.15-C, conditional intensity transport, no orientation or scale update."""
import sys
from pathlib import Path
# Import the locked implementation of controls, data checks and loss functions.
B=Path(__file__).resolve().parent.parent/"R16_15_B"
sys.path.insert(0,str(B))
import experimento as base
import numpy as np
import pandas as pd

B_SHA="fcbfed552c8a31d8f720f4700b58b478b7354b5bfc42b73e91a9dfb98be802b5"
def intensity(v):
    v=np.asarray(v); q=v.sum(1)
    return np.divide(np.abs(v[:,0]-v[:,1]),q,out=np.zeros(len(v)),where=q>0)

def midrank(a):
    # The same observed intensity must map to the same percentile, including ties.
    _,idx,c=np.unique(a,return_inverse=True,return_counts=True)
    mass=(np.cumsum(c)-c/2)/len(a)
    return mass[idx]

def transport(raw,x,z,scale):
    if len(raw)<30 or not np.isfinite(scale) or scale<=0:
        raise ValueError("invalid transport input")
    if not np.isfinite(raw).all() or (raw<0).any() or not np.isfinite(x).all() or not np.isfinite(z).all():
        raise ValueError("nonfinite scenario/context")
    # Reflection-invariant state: range/ATR and absolute prefix concentration.
    s=np.c_[x[:,0],np.abs(x[:,3])]
    state=np.array([z[0],abs(z[3])])
    std=np.maximum(s.std(0),1e-6)
    dist=np.mean(((s-state)/std)**2,axis=1)
    near=np.argsort(dist,kind="stable")[:min(64,len(raw))]
    q=raw.sum(1); shape=intensity(raw); positive=q>0
    v=raw*scale; out=v.copy()
    if not positive.any():return out,0
    median=np.median(q[positive]); active=0
    for bin_mask in (positive&(q<=median),positive&(q>median)):
        ids=np.flatnonzero(bin_mask); local=near[bin_mask[near]]
        if len(ids)<16 or len(local)<16:continue
        target=np.quantile(shape[local],midrank(shape[ids]),method="linear")
        new=np.clip(.5*shape[ids]+.5*target,0,1)
        total=v[ids].sum(1); hi=total*(1+new)/2; lo=total-hi
        upward=v[ids,0]>=v[ids,1]
        out[ids,0]=np.where(upward,hi,lo)
        out[ids,1]=np.where(upward,lo,hi)
        active+=1
    np.testing.assert_allclose(out.sum(1),v.sum(1),rtol=1e-14,atol=1e-12)
    if (out<0).any():raise ValueError("negative excursion")
    return out,active

def scenarios(raw,x,z,atr,scale):
    if not np.isfinite(atr) or atr<=0:raise ValueError("ATR")
    sym=base.symmetric(raw*scale); w=np.ones(len(sym))/len(sym)
    v,active=transport(raw,x,z,scale)
    return active,{"COND_SHAPE":(base.symmetric(v),w),"GEOM_R50":(sym,w),
                   "DIST_ATR":(sym*atr/scale,w),"UNSIGNED":(sym,base.unsigned_weights(x,z))}

def score(v,w,p,f,truth):
    s=base.score(v,w,p,f,truth)
    s["shape_crps"]=base.crps(intensity(v),w,float(intensity(f[None,:])[0]))
    q=base.four(v,w)
    hit=f[:,None]>=base.T;y=np.eye(4)[hit[0].astype(int)+2*hit[1].astype(int)]
    s["future_joint"]=float(np.mean(np.sum((q-y)**2,axis=1)))
    return s

from collections import defaultdict, deque

def replay(root):
    d,r50,truth,t,b=base.verify_inputs(root)
    starts=np.searchsorted(t,d.start); ends=np.searchsorted(t,d.end)
    atr=d.ATR_anchor.to_numpy(); rv=d.R.to_numpy()
    rows=[]; ledger=[]
    for h in base.H:
        exact=defaultdict(lambda:deque(maxlen=252)); phase=defaultdict(lambda:deque(maxlen=252))
        X=np.full((len(d),5),np.nan); F=np.full((len(d),2),np.nan)
        for i,row in enumerate(d.itertuples(index=False)):
            if row.duration<=h:continue
            tb=t[starts[i]:ends[i]]; bb=b[starts[i]:ends[i]].astype(np.int64)
            if not np.array_equal(tb,row.start+np.arange(row.duration)*base.M):raise ValueError("M1 continuity")
            if not np.isfinite(atr[i]) or atr[i]<=0:raise ValueError("ATR")
            p,z=base.prefix(bb[:h],atr[i]); X[i]=z
            k=(row.phase,row.duration); pool=exact[k] if len(exact[k])>=30 else phase[row.phase]
            candidate=None; reason="NO_HISTORY"
            if row.year>=2020:
                if len(pool)>=30:
                    ix=np.array(pool)
                    if not np.all(d.end.to_numpy()[ix]<=row.start) or not np.all(ix<i):raise ValueError("Future history")
                    scale=r50[i]/np.median(rv[ix]/atr[ix])
                    candidate=scenarios(F[ix]/atr[ix,None],X[ix],z,atr[i],scale)
                    reason="EMITTED" if candidate is not None else "INVALID_SCALE"
                ledger.append(dict(row_id=row.row_id,year=row.year,start=row.start,h=h,status=reason))
            # Adjudicate only after prediction. Current future cannot enter histories before this point.
            c=int(bb[h-1,3])
            f=np.array([max(0,int(bb[h:,1].max())-c),max(0,c-int(bb[h:,2].min()))])/10
            np.testing.assert_allclose(base.project(f,p),truth[i],rtol=0,atol=1e-10)
            if candidate is not None:
                active,mods=candidate
                for name,(v,w) in mods.items():
                    rows.append(dict(row_id=row.row_id,year=row.year,start=row.start,h=h,
                                     model=name,active_bins=active,phase=row.phase,n_pending=int((p[:2,None]<base.T).all(0).sum()),
                                     **score(v,w,p,f,truth[i])))
            F[i]=f; exact[k].append(i); phase[row.phase].append(i)
    ledger=pd.DataFrame(ledger); rows=pd.DataFrame(rows)
    for h,n in zip(base.H,[6449,6449,6449,5917]):
        if (ledger.h==h).sum()!=n:raise ValueError("Horizon cohort mismatch")
    return rows,ledger

def weekly_boot(loss,ref,week,W,L,n=50000,seed=16152):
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
    return tuple(np.quantile(result,[.05/(2*36),1-.05/(2*36)]))

def analyze(rows,ledger):
    alpha=pd.Timestamp("2019-12-30",tz="UTC").value
    omega=pd.Timestamp("2024-12-30",tz="UTC").value
    W=int((omega-alpha)//(7*1440*base.M))+1
    cov=ledger.assign(emitted=ledger.status.eq("EMITTED")).groupby(["year","h"]).emitted.agg(["sum","count","mean"]).reset_index()
    out=[]
    for h in base.H:
        for metric in ("joint","future_joint","shape_crps"):
            candidate=rows[(rows.h==h)&(rows.model=="COND_SHAPE")].sort_values("row_id")
            for name in base.REFS:
                r=rows[(rows.h==h)&(rows.model==name)].sort_values("row_id")
                np.testing.assert_array_equal(candidate.row_id.to_numpy(),r.row_id.to_numpy())
                x=candidate[metric].to_numpy();y=r[metric].to_numpy()
                valid=np.isfinite(x)&np.isfinite(y)
                if not np.array_equal(np.isfinite(x),np.isfinite(y)):raise ValueError("Unpaired losses")
                n=valid.sum(); denominator=np.mean(y[valid]) if n else np.nan
                skill=1-np.mean(x[valid])/denominator if denominator>0 else np.nan
                # Reference week boundaries identical across contrasts and seed.
                week=((candidate.start.to_numpy()-alpha)//(7*1440*base.M)).astype(int)
                if np.any((week<0)|(week>=W)):raise ValueError("Week bounds")
                lo,hi=weekly_boot(x,y,week,W,8)
                s4=weekly_boot(x,y,week,W,4);s13=weekly_boot(x,y,week,W,13)
                years=[]
                for yy in range(2020,2025):
                    m=valid&(candidate.year.to_numpy()==yy)
                    years.append(bool(m.any() and np.mean(x[m])<np.mean(y[m])))
                coverage=bool((cov.loc[cov.h==h,"mean"]>=.95).all())
                passed=bool(coverage and skill>=.01 and lo>0 and all(years))
                out.append(dict(h=h,metric=metric,reference=name,n=int(n),ref_loss=denominator,
                               candidate_loss=float(np.mean(x[valid])) if n else np.nan,skill=skill,
                               lo=lo,hi=hi,lo4=s4[0],hi4=s4[1],lo13=s13[0],hi13=s13[1],
                               favorable_years=sum(years),coverage_pass=coverage,PASS=passed))
    return pd.DataFrame(out),cov

def main():
    import argparse,json
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--execute",action="store_true")
    a=p.parse_args()
    if not a.execute:raise SystemExit("Historical execution requires explicit authorization")
    if base.sha(B/"experimento.py")!=B_SHA:raise ValueError("B reference code hash mismatch")
    rows,ledger=replay(a.root)
    if rows.empty:raise ValueError("INCONCLUSIVE: no common emissions")
    parity=base.check_parity(rows,a.root)
    g=rows[rows.model=="GEOM_R50"].set_index(["row_id","h"])
    c=rows[rows.model=="COND_SHAPE"].set_index(["row_id","h"]).loc[g.index]
    error=float(np.max(np.abs(g.crps-c.crps)))
    np.testing.assert_allclose(g.crps,c.crps,rtol=0,atol=1e-10)
    result,cov=analyze(rows,ledger)
    a.out.mkdir(parents=True,exist_ok=False)
    for name,df in [("perdidas",rows),("contrastes",result),("cobertura",cov),("ledger",ledger)]:df.to_csv(a.out/(name+".csv"),index=False)
    receipt={"historical_2016_2024_only":True,"n_emissions":len(ledger),"n_contrasts":len(result),"baseline_parity_max_error":parity,
             "crps_sum_preservation_max_error":error,"gates":{str(h):bool(result.loc[result.h==h,"PASS"].all()) for h in base.H},"inputs":base.HASHES,"B_code_sha":B_SHA}
    (a.out/"recibo.json").write_text(json.dumps(receipt,indent=2))
if __name__=="__main__":main()
