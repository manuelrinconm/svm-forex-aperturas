"""R17.1: single exploratory USD-factor orientation experiment, not a live model."""
import argparse, hashlib, json, sys, tempfile, unittest
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

REF_SHA="0fd3aaa6d3f39fc555e0478c582822b072350214d9f1b71e99683843f999542e"
A4_SHA="a2a3af5580485fcc17110ef91333ee14eed88477d3ec0c0ab2a5fe21a194b3ec"
A2_SHA="3b0c6031681eb855d1e6e4642625d426814ca117d662f50b47dea3f4143cdd3b"
H=(5,15,30,60); M=60_000_000_000
PAIRS=("GBPUSD","AUDUSD","NZDUSD","USDCAD","USDCHF","USDJPY")
SIGNS=np.array([1,1,1,-1,-1,-1])
OHLC=["EURUSD_bid_"+v for v in ("open","high","low","close")]
CLOSE=[p+"_bid_close" for p in PAIRS]
COL=["timestamp_utc"]+OHLC+CLOSE
YEARS=range(2016,2025)
TARGET_YEARS=range(2020,2025)


def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


def stat(p):
    s=p.stat();return s.st_size,s.st_mtime_ns,s.st_ino


def load_ref(path):
    if sha(path)!=REF_SHA: raise ValueError("historical reference SHA mismatch")
    with np.load(path,allow_pickle=False) as z:r={k:z[k] for k in z.files}
    if len(r["row_id"])!=11237 or not np.all((2016<=r["year"])&(r["year"]<=2024)):
        raise ValueError("reference cohort")
    ok=np.isfinite(r["future_probs"][:,:,0,0,0])
    if ok.sum()!=25264 or not np.array_equal(ok.sum(axis=0),[6449,6449,6449,5917]):
        raise ValueError("reference OOF emissions")
    return r


def load_panel_report(root):
    p=root/"informe_A4P.json"; raw=p.read_bytes(); d=json.loads(raw)
    if (d["stage"],d["status"],d["certification"],d["timezone"],d["script_sha256"],
        d["source_a2_sha256"],d["union_minutes"],d["complete_14_minutes"],d["observations_reconciled"])!=(
        "R17.0-A4P","COMPLETE_PROVISIONAL","NOT_CERTIFIED","EET_CIVIL_EU_PROVISIONAL",A4_SHA,A2_SHA,
        7115877,7040133,99544843):
        raise ValueError("A4P receipt differs from submitted terminal")
    parts={x["file"]:x for x in d["partitions"]}
    if set(parts)!={f"panel_{y}.csv.gz" for y in range(2006,2025)} or len(d["partitions"])!=19:
        raise ValueError("panel inventory")
    return parts,hashlib.sha256(raw).hexdigest()


def read_year(root,y,parts):
    n=f"panel_{y}.csv.gz"; r=parts[n]; p=root/n; before=stat(p)
    if before[0]!=r["bytes"] or sha(p)!=r["sha256"]:
        raise ValueError("panel integrity mismatch "+n)
    d=pd.read_csv(p,usecols=COL,dtype={k:"float64" for k in OHLC+CLOSE})
    if len(d)!=r["minutes"] or stat(p)!=before:raise ValueError("panel row count/stability "+n)
    t=pd.to_datetime(d.timestamp_utc,format="%Y-%m-%d %H:%M:%SZ",utc=True)
    if not (t.dt.year==y).all():raise ValueError("panel year mismatch")
    t=t.to_numpy(dtype="datetime64[ns]").astype(np.int64)
    if np.any(np.diff(t)<=0) or np.any(t%M):raise ValueError("invalid minute chronology")
    return t,d[OHLC+CLOSE].to_numpy(dtype=np.float64)


def phase_hash(t,v,start,duration):
    i=np.searchsorted(t,start); j=i+duration
    if j>len(t) or not np.array_equal(t[i:j],start+np.arange(duration)*M):
        return None
    a=v[i:j,:4]
    if not np.all(np.isfinite(a)&(a>0)):
        return None
    x=a*100000.; z=np.rint(x)
    if np.any(np.abs(x-z)>1e-6) or np.any(z>=np.iinfo(np.int64).max):
        return None
    return hashlib.sha256(np.asarray(z,dtype="<i8",order="C").tobytes()).hexdigest().encode()


def past_returns(t,v,decision):
    # Last strictly available price with a conservative one-minute buffer.
    wanted=np.array([decision-32*M,decision-2*M])
    idx=np.searchsorted(t,wanted)
    if np.any(idx>=len(t)) or not np.array_equal(t[idx],wanted):
        return None
    c=v[idx][:,[3,4,5,6,7,8,9]]
    if not np.all(np.isfinite(c)&(c>0)):
        return None
    r=np.log(c[1]/c[0])*10000.
    return np.array([r[0],np.mean(r[1:]*SIGNS)])


def extract(root,parts,r):
    N=len(r["row_id"]); X=np.full((N,4,4),np.nan)
    parity=np.zeros(N,bool); previous_t=np.array([],dtype=np.int64); previous_v=np.empty((0,10))
    for year in YEARS:
        print("Leyendo y cotejando",year,flush=True)
        t,v=read_year(root,year,parts)
        if len(previous_t):
            t=np.r_[previous_t,t];v=np.concatenate((previous_v,v),axis=0)
        for i in np.flatnonzero(r["year"]==year):
            actual=phase_hash(t,v,int(r["start"][i]),int(r["duration"][i]))
            if actual!=r["phase_sha"][i]:continue
            parity[i]=True
            for j,h in enumerate(H):
                if r["duration"][i]<=h:continue
                f=past_returns(t,v,int(r["start"][i])+h*M)
                if f is not None:
                    X[i,j]=[r["prefix"][i,j,0],r["prefix"][i,j,1],f[0],f[1]]
        previous_t=t[-64:].copy();previous_v=v[-64:].copy()
    return X,parity


def mix(p,q):
    """Scenario orientation mass; keep magnitudes, equal-orientation control."""
    return q[:,0]*p[:,None,None]+q[:,1]*(1-p[:,None,None])


def loss(probs,y,mask=None):
    y1=np.eye(4)[y]
    err=((probs-y1)**2).sum(axis=2)
    if mask is None:return err.mean(axis=1)
    n=mask.sum(axis=1)
    return np.divide((err*mask).sum(axis=1),n,out=np.full(len(n),np.nan),where=n>0)


def fit_model(x,y):
    return make_pipeline(StandardScaler(),LogisticRegression(C=1.,solver="lbfgs",
                         max_iter=1000,random_state=171)).fit(x,y)


def bootstrap(a,b,start,block=8,n=50000):
    base=pd.Timestamp("2019-12-30",tz="UTC").value
    W=int((pd.Timestamp("2024-12-30",tz="UTC").value-base)//(7*1440*M))+1
    wk=((start-base)//(7*1440*M)).astype(int)
    if np.any((wk<0)|(wk>=W)):raise ValueError("week bounds")
    agg=np.zeros((W,2));np.add.at(agg,wk,np.c_[a,b])
    rng=np.random.default_rng(171); samples=[]
    for off in range(0,n,1000):
        count=min(1000,n-off)
        starts=rng.integers(W,size=(count,(W+block-1)//block,1))
        ix=((starts+np.arange(block))%W).reshape(count,-1)[:,:W]
        s=agg[ix].sum(axis=1)
        samples.extend(1-np.divide(s[:,0],s[:,1],out=np.full(count,np.nan),where=s[:,1]>0))
    if not np.isfinite(samples).all():return [None,None]
    return [float(x) for x in np.quantile(samples,[.05/(2*8),1-.05/(2*8)])]


def mean_or_none(a):
    good=np.isfinite(a)
    return float(a[good].mean()) if good.any() else None


def compare_horizon(j,r,X):
    year=r["year"]; h=H[j]
    eligible=(year>=2020)&(r["duration"]>h)
    complete=np.isfinite(X[:,j]).all(1)
    oof=eligible&complete
    coverage={str(y):{"eligible":int((eligible&(year==y)).sum()),"common":int((oof&(year==y)).sum())}
              for y in TARGET_YEARS}
    for c in coverage.values():c["rate"]=c["common"]/c["eligible"] if c["eligible"] else 0.
    result={"h":h,"coverage":coverage,"contrast":[]}
    if any(c["rate"]<.80 for c in coverage.values()):
        result["status"]="INCONCLUSIVE_LOW_COVERAGE_NO_FIT";return result
    own=np.full(len(year),np.nan); ext=own.copy()
    train_counts={}
    for y in TARGET_YEARS:
        cutoff=pd.Timestamp(f"{y}-01-01",tz="UTC").value
        train=complete&(year<y)&(r["end"]<=cutoff)&(r["orientation"][:,j]>=0)
        test=oof&(year==y)
        z=r["orientation"][train,j]
        if len(z)<100 or len(np.unique(z))!=2 or not test.any():
            result["status"]="INCONCLUSIVE_TRAIN";return result
        own[test]=fit_model(X[train,j,:3],z).predict_proba(X[test,j,:3])[:,1]
        ext[test]=fit_model(X[train,j,:],z).predict_proba(X[test,j,:])[:,1]
        train_counts[str(y)]=int(train.sum())
    ix=np.flatnonzero(oof); actual_y=r["future_y"][ix,j]
    future=r["future_probs"][ix,j]; final=r["final_probs"][ix,j]
    if not np.isfinite(future).all() or not np.isfinite(final).all():raise ValueError("missing reference probabilities")
    predictions={"GEOM_R50":np.full(len(ix),.5),"OWN":own[ix],"USD_FACTOR":ext[ix]}
    scores={}; final_scores={};orientation_scores={}
    for name,p in predictions.items():
        scores[name]=loss(mix(p,future),actual_y)
        final_scores[name]=loss(mix(p,final),r["final_y"][ix,j],r["pending"][ix,j])
        z=r["orientation"][ix,j];orientation_scores[name]=mean_or_none(np.where(z>=0,(p-z)**2,np.nan))
    for name in ("GEOM_R50","OWN"):
        a=scores["USD_FACTOR"];b=scores[name]; denom=float(b.mean())
        skill=float(1-a.mean()/denom) if denom>0 else None
        by_year={str(y):float(1-a[year[ix]==y].mean()/b[year[ix]==y].mean())
                 if b[year[ix]==y].mean()>0 else None for y in TARGET_YEARS}
        ci=bootstrap(a,b,r["start"][ix])
        passed=(all(c["rate"]>=.95 for c in coverage.values()) and skill is not None and skill>=.01
                and ci[0] is not None and ci[0]>0 and all(v is not None and v>0 for v in by_year.values()))
        result["contrast"].append({"reference":name,"relative_reduction":skill,"ci_bonferroni_8":ci,
                                   "annual_reduction":by_year,"pass":bool(passed)})
    if any(c["rate"]<.95 for c in coverage.values()): status="INCONCLUSIVE_COVERAGE"
    elif any(c["ci_bonferroni_8"][0] is None or c["relative_reduction"] is None for c in result["contrast"]): status="INCONCLUSIVE_INTERVAL"
    else: status="EXPLORATORY_PASS" if all(c["pass"] for c in result["contrast"]) else "NO_PASS"
    result.update(status=status,
                  train_counts=train_counts,n_common=int(len(ix)),
                  future_brier={k:mean_or_none(v) for k,v in scores.items()},
                  final_brier_diagnostic={k:mean_or_none(v) for k,v in final_scores.items()},
                  orientation_brier_diagnostic=orientation_scores)
    return result


def run(root,ref,out):
    if out.exists() or out.is_relative_to(root):raise ValueError("new output dir outside panel required")
    r=load_ref(ref);parts,report_sha=load_panel_report(root)
    X,parity=extract(root,parts,r)
    result={"stage":"R17.1","status":"EXPLORATORY_COMPLETE","source_a4p_sha256":report_sha,
            "reference_sha256":REF_SHA,"script_sha256":sha(Path(__file__)),
            "numpy":np.__version__,"pandas":pd.__version__,"sklearn":sklearn.__version__,
            "phase_parity":{str(y):{"total":int((r["year"]==y).sum()),
               "exact":int((parity&(r["year"]==y)).sum())} for y in YEARS},
            "horizons":[],"certification":"NOT_CERTIFIED","holdout_accessed":False}
    for j,h in enumerate(H):
        print("Ensayo",h,"min",flush=True)
        result["horizons"].append(compare_horizon(j,r,X))
    if all(not x["contrast"] for x in result["horizons"]):
        result["status"]="INCONCLUSIVE_NO_FIT"
    out.mkdir(parents=True,exist_ok=False)
    (out/"informe_R17_1.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,indent=2,allow_nan=False))
    print("Informe:",out/"informe_R17_1.json")


class Tests(unittest.TestCase):
    def test_lag_and_sign(self):
        t=np.arange(40)*M;v=np.ones((40,10))
        v[36,3:]=[2,2,2,2,.5,.5,.5];v[37:,3:]=1000
        x=past_returns(t,v,38*M);self.assertTrue(np.allclose(x,10000*np.log(2)))
        self.assertIsNone(past_returns(np.delete(t,36),np.delete(v,36,0),38*M))
    def test_hash_exact(self):
        t=np.arange(2)*M;v=np.ones((2,10))*1.12345
        self.assertEqual(phase_hash(t,v,0,2),hashlib.sha256(np.full((2,4),112345,dtype="<i8").tobytes()).hexdigest().encode())
        v[1,1]+=0.000001;self.assertIsNone(phase_hash(t,v,0,2))
        self.assertIsNone(phase_hash(t,v,0,3))
    def test_mix_and_loss(self):
        q=np.zeros((2,2,4,4));q[:,0,:,1]=1;q[:,1,:,2]=1
        p=mix(np.array([1.,.5]),q);self.assertTrue(np.allclose(p.sum(-1),1))
        y=np.ones((2,4),int);self.assertTrue(np.allclose(loss(p,y),[0.,.5]))
        m=np.zeros((2,4),bool);self.assertTrue(np.isnan(loss(p,y,m)).all())
    def test_constant_model(self):
        x=np.zeros((200,3)); y=np.tile([0,1],100)
        self.assertTrue(np.allclose(fit_model(x,y).predict_proba(x)[:,1],.5))
    def test_block_ci(self):
        t=pd.Timestamp("2021-01-01",tz="UTC").value+np.arange(400)*1440*M
        ci=bootstrap(np.ones(400)*.9,np.ones(400),t,n=1000)
        self.assertTrue(np.allclose(ci,[.1,.1]))


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--panel",type=Path);p.add_argument("--reference",type=Path);p.add_argument("--out",type=Path)
    p.add_argument("--execute",action="store_true")
    a=p.parse_args()
    if a.self_test:return 0 if unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    if not all((a.panel,a.reference,a.out,a.execute)):p.error("paths and explicit --execute required")
    try:run(a.panel.resolve(),a.reference.resolve(),a.out.resolve())
    except (OSError,ValueError,KeyError) as e:p.error(str(e))
    return 0


if __name__=="__main__":sys.exit(cli())
