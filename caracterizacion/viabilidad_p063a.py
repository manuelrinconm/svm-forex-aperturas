"""P06.3A conditional planning and descriptive diagnostics; no refits."""
import argparse,hashlib,json,math
from pathlib import Path
from datetime import date,timedelta
import numpy as np
from scipy.stats import norm
from sklearn.metrics import average_precision_score,roc_auc_score
from caracterizacion.contrato_p06 import seal, METHODS,CLOCK
from caracterizacion.controles_p06 import summarize

HASHES={"emisiones.json":"77064d907c5f29e74c4fc8da068a8603d1c5ab265b8cc406535a79b8cc59332d",
"evaluaciones.json":"826ba657ab5c5aadd2ee6096ab7ffe53d107fd267e1ac7b0bd2b3dcd823d5ead"}
PLAZAS=tuple(CLOCK)
SIZES=(262,261,260,260,262)
DELTA=np.array([.05,.05,.0025,.0025])
ALPHA=.05/3
def dates(y):
    d=date(y,1,1);out=[]
    while d.year==y:
        if d.weekday()<5:out.append(d.isoformat())
        d+=timedelta(days=1)
    return out

def load(p):
    out=[]
    for n,h in HASHES.items():
        b=(p/n).read_bytes()
        if hashlib.sha256(b).hexdigest()!=h:raise ValueError("Frozen hash mismatch")
        out.append(json.loads(b))
    em,ev=out
    if len(em)!=6232 or len(ev)!=1558:raise ValueError("Counts")
    index={}
    for r in em:
        k=(r["plaza"],r["t"],r["method"])
        if k in index or r["t"][:4] not in ("2018","2019") or seal({a:b for a,b in r.items() if a!="seal"})!=r["seal"]:
            raise ValueError("Invalid emission")
        index[k]=r
    seen=set()
    for r in ev:
        k=tuple(r["key"])
        if k in seen or r["day"]!=k[1][:10]:raise ValueError("Evaluation key")
        seen.add(k)
        for m in METHODS:
            e=index[(*k,m)]
            if e["seal"]!=r["seals"][m] or e["p_inf"]!=r["p"][m] or e["p_sup"]!=r["p_sup"][m] or (e["state"]=="selected")!=r["s"][m]:
                raise ValueError("Evaluation mismatch")
        if r["eligible"]!=all(index[(*k,m)]["state"]!="warmup" for m in ("P2","P3")):
            raise ValueError("Warmup")
    if sum(r["y"] is not None for r in ev)!=1556:raise ValueError("Pair count")
    return index,ev

def diagnostics(index,ev):
    out=[]
    for y in (2018,2019):
        for p in PLAZAS:
            rows=[r for r in ev if r["key"][0]==p and r["day"].startswith(str(y))]
            eligible=[r for r in rows if r["eligible"]]
            valid=[r for r in rows if r["y"] is not None]
            s=summarize(rows)
            # Positive weights give maximum possible difference for any common binary outcomes.
            for label,pool in (("emissions",eligible),("scored",[r for r in eligible if r["y"] is not None])):
                n2=sum(r["s"]["P2"] for r in pool);n3=sum(r["s"]["P3"] for r in pool)
                common=sum(r["s"]["P2"] and r["s"]["P3"] for r in pool)
                s["overlap_"+label]=dict(n2=n2,n3=n3,common=common,upper_ppv=(1-common/max(n2,n3)) if min(n2,n3)>0 else None)
            scores=[]
            for m in METHODS:
                for j,side in enumerate(("inf","sup")):
                    a=np.array([r["y"][j] for r in valid])
                    raw=np.array([index[(*r["key"],m)]["p_"+side+"_raw"] for r in valid])
                    pr=np.array([index[(*r["key"],m)]["p_"+side] for r in valid])
                    q=np.clip(pr,1e-15,1-1e-15)
                    row=dict(method=m,target=side,n=len(a),brier_raw=float(np.mean((raw-a)**2)),brier=float(np.mean((pr-a)**2)),
                        logloss=float(-np.mean(a*np.log(q)+(1-a)*np.log1p(-q))),AP=float(average_precision_score(a,pr)),AUC=float(roc_auc_score(a,pr)),mean_p=float(pr.mean()),rate=float(a.mean()),groups={})
                    for state in ("warmup","selected","abstain"):
                        mask=np.array([index[(*r["key"],m)]["state"]==state for r in valid])
                        row["groups"][state]=dict(n=int(mask.sum()),mean_p=float(pr[mask].mean()) if mask.any() else None,rate=float(a[mask].mean()) if mask.any() else None)
                    scores.append(row)
            s.update(year=y,plaza=p,scores=scores)
            out.append(s)
    return out

# Sufficient statistics by date/plaza: eligible emissions, selections,
# eligible scored, positives, selected scored, selected hits, scored, Brier differences.
def array(ev,y):
    ds=dates(y); idx={d:i for i,d in enumerate(ds)};a=np.zeros((len(ds),3,12))
    for r in ev:
        if not r["day"].startswith(str(y)):continue
        k=idx[r["day"]];p=PLAZAS.index(r["key"][0]); v=a[k,p]
        eligible=r["eligible"];s2=r["s"]["P2"];s3=r["s"]["P3"]
        if eligible:v[:3]=[1,s2,s3]
        if r["y"] is None:continue
        b=r["y"][0]
        if eligible:v[3:9]=[1,b,s2,s3,s2*b,s3*b]
        v[9:]=[1,(r["p"]["P2"]-b)**2-(r["p"]["P3"]-b)**2,(r["p"]["P0"]-b)**2-(r["p"]["P3"]-b)**2]
    return a

def metrics(a):
    with np.errstate(divide="ignore",invalid="ignore"):
        pp2=a[...,7]/a[...,5];pp3=a[...,8]/a[...,6]
        g=np.stack([pp3-pp2,pp3-a[...,4]/a[...,3],a[...,10]/a[...,9],a[...,11]/a[...,9]],axis=-1)
        c2=a[...,1]/a[...,0];c3=a[...,2]/a[...,0]
    quota=(c2>=.15)&(c2<=.25)&(c3>=.15)&(c3<=.25)&(abs(c2-c3)<=.020000000001)
    return g,quota

def blocks(a,L):return sum(np.roll(a,-i,axis=0) for i in range(L))
def simulate(src,L,rng,n):
    sizes={L,*[s%L for s in SIZES if s%L]}
    cache={(i,l):blocks(a,l) for i,a in enumerate(src) for l in sizes}
    centers=[metrics(a.sum(axis=0))[0] for a in src]
    out=np.empty((n,3,4));quota=np.ones((n,3),dtype=bool)
    for start in range(0,n,128):
        nb=min(128,n-start);total=np.zeros((nb,3,4));ok=np.ones((nb,3),bool)
        for size in SIZES:
            source=rng.integers(0,2,size=nb)
            for i,a in enumerate(src):
                ids=np.flatnonzero(source==i)
                if not len(ids):continue
                q,r=divmod(size,L);sumstats=np.zeros((len(ids),3,12))
                for l,num in ((L,q),(r,int(r>0))):
                    if num:
                        draw=rng.integers(0,len(a),size=(len(ids),num))
                        sumstats+=cache[i,l][draw].sum(axis=1)
                g,allowed=metrics(sumstats)
                total[ids]+=g-centers[i];ok[ids]&=allowed
        out[start:start+nb]=total/len(SIZES);quota[start:start+nb]=ok
    return out,quota

def wilson(k,n):
    p=k/n;z=norm.ppf(.975);d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [float(max(0,c-h)),float(min(1,c+h))]

def planning(src):
    result=[]
    for L in (5,10,20,60):
        rng=np.random.Generator(np.random.PCG64(60600+L))
        null,_=simulate(src,L,rng,20000);alt,quota=simulate(src,L,rng,10000)
        for i,p in enumerate(PLAZAS):
            a=null[:,i,:];b=alt[:,i,:]
            valid=np.isfinite(a).all(axis=1);valid_b=np.isfinite(b).all(axis=1)
            # Conservative: undefined null replicate becomes +infinity.
            a[~valid]=np.inf
            critical=np.quantile(a,1-ALPHA,axis=0,method="higher")
            if not np.isfinite(critical).all():
                result.append(dict(L=L,plaza=p,estado="invalid_null",invalid_null=int((~valid).sum())));continue
            passed=valid_b&np.all(b+DELTA>critical,axis=1)
            both=passed&quota[:,i]
            k=int(passed.sum());kq=int(both.sum())
            result.append(dict(L=L,plaza=p,critical=critical.tolist(),invalid_null=int((~valid).sum()),invalid_alt=int((~valid_b).sum()),
                conditional_joint=k/10000,wilson95=wilson(k,10000),quota_all=float(quota[:,i].mean()),joint_with_quota=kq/10000,wilson_quota=wilson(kq,10000)))
    return result

def main(p,out):
    if out.exists():raise FileExistsError(out)
    idx,ev=load(p);diag=diagnostics(idx,ev);src=[array(ev,y) for y in (2018,2019)]
    for y,a in zip((2018,2019),src):
        g,_=metrics(a.sum(axis=0))
        for i,p in enumerate(PLAZAS):
            expected=next(d["G"] for d in diag if d["year"]==y and d["plaza"]==p)
            np.testing.assert_allclose(g[i],expected,atol=1e-12,rtol=0)
    result=dict(version="P06.3A-v1",source_hashes=HASHES,years=[2018,2019],external=False,reserve=False,training=False,
                null_replicas=20000,alt_replicas=10000,delta=DELTA.tolist(),diagnostics=diag,planning=planning(src),
                estado="conditional planning only; no complete gate")
    out.mkdir(parents=True)
    (out/"diagnostico.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="diagnostics"},allow_nan=False),flush=True)
    print(json.dumps({"annual":[{k:v for k,v in d.items() if k!="scores"} for d in diag],"score_P3":[dict(year=d["year"],plaza=d["plaza"],scores=[s for s in d["scores"] if s["method"]=="P3"]) for d in diag]},allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();main(a.source,a.out)
