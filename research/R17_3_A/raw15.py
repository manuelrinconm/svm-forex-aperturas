"""R17.3-A: raw 15x15 EURUSD M15, magnitude-only, retrospective."""
import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[k]="1"
import argparse, hashlib,json, warnings,unittest
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.exceptions import ConvergenceWarning

M=60_000_000_000; H=(5,15,30,60); YEARS=range(2020,2025); P=15
T_SHA="30694def1b79eea2112b454e585b1fc70b72465657ada57f6ef633bc357212c4"
B_SHA="607c880051ccadb112eaf349678faeb163599f92c309f3ac2056bec0008e5afa"
R_SHA="0fd3aaa6d3f39fc555e0478c582822b072350214d9f1b71e99683843f999542e"
FEATURES=["ret_1","body","range","upper_wick","lower_wick","gap",
          "body_fraction","close_location","ret_3","ret_5","rv_5",
          "mean_tr_5","range_to_tr_5","efficiency_5","close_location_5"]
PHASES=["TK","TK+LD","LD","LD+NY","NY"]
CLASSES=[(a,b) for a in range(5) for b in range(a,5)]
MAP=np.array([[int(a>=q)+2*int(b>=q) for q in range(1,5)] for a,b in CLASSES])
MAP_R=np.array([[int(b>=q)+2*int(a>=q) for q in range(1,5)] for a,b in CLASSES])
PROJECT=(np.eye(4)[MAP]+np.eye(4)[MAP_R])/2

def sha(p):
    with open(p,"rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def verify(root,ref):
    tp=root/"R12_2/tmp/t.npy"; bp=root/"R12_2/tmp/b.npy"
    for p,w in ((tp,T_SHA),(bp,B_SHA),(ref,R_SHA)):
        if sha(p)!=w:raise ValueError(f"SHA mismatch {p}")
    t=np.load(tp,mmap_mode="r"); b=np.load(bp,mmap_mode="r")
    with np.load(ref,allow_pickle=False) as z:r={k:z[k] for k in z.files}
    if t.shape!=(3367239,) or b.shape!=(3367239,4) or len(r["year"])!=11237:raise ValueError("historical cohort")
    if t[0]<pd.Timestamp("2016-01-01",tz="UTC").value or t[-1]>=pd.Timestamp("2025-01-01",tz="UTC").value or np.any(np.diff(t)<=0):raise ValueError("historical clock")
    if not np.array_equal(np.isfinite(r["future_probs"][:,:,0,0,0]).sum(0),[6449,6449,6449,5917]):raise ValueError("reference emissions")
    return t,b,r

def aggregate(t,b):
    # Fixed UTC M15: retain only complete consecutive 15-minute bars.
    idx=np.flatnonzero(t%(P*M)==0); idx=idx[idx+P<=len(t)]
    idx=idx[(t[idx+P-1]-t[idx])==(P-1)*M]
    z=b[idx[:,None]+np.arange(P)]
    # Because M1 clock is strictly increasing and integral minutes, matching endpoints guarantees continuity.
    return t[idx]+P*M,np.stack([z[:,0,0],z[:,:,1].max(1),z[:,:,2].min(1),z[:,-1,3]],1).astype(float)/10

def div(a,b):
    return np.divide(a,b,out=np.zeros_like(a,dtype=float),where=b>0)

def features(end,bar):
    o,hi,lo,c=bar.T; n=len(c)
    if n<6:raise ValueError("short bars")
    prev=np.r_[np.nan,c[:-1]]; ret=c-prev; rng=hi-lo
    tr=np.maximum(rng,np.maximum(abs(hi-prev),abs(lo-prev)))
    ix=np.arange(5,n); w=ix[:,None]-np.arange(4,-1,-1); re=ret[w]
    mean_tr=tr[w].mean(1); hp=hi[w].max(1); lp=lo[w].min(1)
    X=np.full((n,15),np.nan)
    X[ix]=np.column_stack([ret[ix],c[ix]-o[ix],rng[ix],hi[ix]-np.maximum(o[ix],c[ix]),
              np.minimum(o[ix],c[ix])-lo[ix],o[ix]-prev[ix],div(c[ix]-o[ix],rng[ix]),
              div(c[ix]-lo[ix],rng[ix]),c[ix]-c[ix-3],c[ix]-c[ix-5],
              np.sqrt((re**2).mean(1)),mean_tr,div(rng[ix],mean_tr),
              div(abs(c[ix]-c[ix-5]),abs(re).sum(1)),div(c[ix]-lp,hp-lp)])
    # No crossing weekend/gap for warmup (6 bars), nor missing minutes.
    X[ix[(end[ix]-end[ix-5])!=5*P*M]]=np.nan
    return X

def window(end,F,decision):
    # Latest complete M15 bar ending no later than decision minus one minute.
    finish=((decision-M)//(P*M))*(P*M)
    j=np.searchsorted(end,finish)
    if j>=len(end) or j<14 or end[j]!=finish or end[j]-end[j-14]!=14*P*M:return None
    x=F[j-14:j+1]
    return x if np.isfinite(x).all() else None

def extract(t,b,r):
    if np.any(t%M):raise ValueError("nonminute timestamps")
    end,bar=aggregate(t,b); F=features(end,bar)
    X=np.full((len(r["year"]),4,15,15),np.nan,dtype=np.float32); matched=0
    for i,(start,dur) in enumerate(zip(r["start"],r["duration"])):
        start=int(start);dur=int(dur)
        j=np.searchsorted(t,start); k=j+dur
        if k>len(t) or not np.array_equal(t[j:k],start+np.arange(dur)*M):raise ValueError("phase continuity")
        if hashlib.sha256(np.asarray(b[j:k],dtype="<i8",order="C").tobytes()).hexdigest().encode()!=r["phase_sha"][i]:raise ValueError("phase parity")
        matched+=1
        for jh,h in enumerate(H):
            if dur<=h:continue
            x=window(end,F,start+h*M)
            if x is not None:X[i,jh]=x
    return X,matched,len(end)

def labels(states):
    if np.any((states<0)|(states>3)):raise ValueError("label state")
    up=(states&1)>0; dn=(states&2)>0
    if np.any(np.diff(up.astype(int),axis=1)>0) or np.any(np.diff(dn.astype(int),axis=1)>0):raise ValueError("nonmonotone labels")
    # unordered bins 0..4, reflect mass exactly equally, no directional edge.
    a=np.minimum(up.sum(1),dn.sum(1)); b=np.maximum(up.sum(1),dn.sum(1))
    return np.array([CLASSES.index((x,y)) for x,y in zip(a,b)])

def predict(train_x,y,test_x):
    s=StandardScaler().fit(train_x); x=np.clip(s.transform(train_x),-8,8); q=np.clip(s.transform(test_x),-8,8)
    model=MLPClassifier(hidden_layer_sizes=(32,),activation="relu",solver="adam",alpha=.01,
                batch_size=min(128,len(x)),learning_rate_init=.001,max_iter=40,tol=0.,n_iter_no_change=41,
                shuffle=True,random_state=173,early_stopping=False)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",ConvergenceWarning) # fixed budget, not converged claim
        model.fit(x,y)
    p=np.zeros((len(q),15));p[:,model.classes_]=model.predict_proba(q)
    return np.einsum("nc,ctk->ntk",p,PROJECT),int(model.n_iter_)

def losses(p,states):
    return ((p-np.eye(4)[states])**2).sum(-1).mean(-1)

def any_loss(p,states):
    return ((1-p[:,:,0]-(states!=0))**2).mean(-1)

def shifts(c,r,start):
    base=pd.Timestamp("2019-12-30",tz="UTC").value; W=262
    wk=((start-base)//(7*1440*M)).astype(int)
    if wk.min()<0 or wk.max()>=W:raise ValueError("week bounds")
    agg=np.zeros((W,2));np.add.at(agg,wk,np.c_[c,r]);rng=np.random.default_rng(173)
    sims=[]
    for i in range(50):
        begins=rng.integers(W,size=(1000,(W+7)//8,1))
        ids=((begins+np.arange(8))%W).reshape(1000,-1)[:,:W]
        a=agg[ids].sum(1);sims.extend(1-np.divide(a[:,0],a[:,1],out=np.full(1000,np.nan),where=a[:,1]>0))
    if not np.isfinite(sims).all():return [None,None]
    return np.quantile(sims,[.05/16,1-.05/16]).tolist()

def evaluate(r,X,j):
    h=H[j]; year=r["year"]; eligible=(year>=2020)&(r["duration"]>h)
    complete=np.isfinite(X[:,j]).all((1,2))&np.isfinite(r["prefix"][:,j]).all(1)
    common=eligible&complete
    cov={str(y):{"n":int((common&(year==y)).sum()),"eligible":int((eligible&(year==y)).sum())} for y in YEARS}
    levels=[v["n"]/v["eligible"] for v in cov.values()]
    result={"h":h,"coverage":cov,"min_coverage":min(levels),"n":int(common.sum()),"contrasts":[]}
    if min(levels)<.80:
        result["status"]="INCONCLUSIVE_NO_FIT";return result
    aux=np.c_[r["prefix"][:,j],(r["duration"]-h)/60.,np.stack([r["phase"]==p for p in PHASES],1)]
    xx=X[:,j]; own=np.c_[aux,xx[:,-1]]; raw=np.c_[aux,xx.reshape(len(xx),225)]
    pred={k:np.full((len(xx),4,4),np.nan) for k in ("LAST15","RAW225")}
    counts={}
    for y in YEARS:
        cutoff=pd.Timestamp(f"{y}-01-01",tz="UTC").value
        tr=complete&(year<y)&(r["end"]<=cutoff)&(r["duration"]>h)
        te=common&(year==y); z=labels(r["future_y"][tr,j])
        if tr.sum()<100 or np.unique(z).size<2:raise ValueError("train count")
        counts[str(y)]={"train":int(tr.sum()),"test":int(te.sum())}
        for k,a in (("LAST15",own),("RAW225",raw)):
            pred[k][te],epochs=predict(a[tr],z,a[te]);counts[str(y)][k+"_epochs"]=epochs
    ix=np.flatnonzero(common); actual=r["future_y"][ix,j]
    probs={k:v[ix] for k,v in pred.items()};probs["GEOM_R50"]=r["future_probs"][ix,j].mean(1)
    for p in probs.values():
        if not np.isfinite(p).all() or np.any(p<0) or not np.allclose(p.sum(-1),1,atol=1e-10):raise ValueError("probability")
        if not np.allclose(p[:,:,1],p[:,:,2],atol=1e-10):raise ValueError("symmetry")
    scores={k:losses(p,actual) for k,p in probs.items()}
    for k in ("GEOM_R50","LAST15"):
        a=scores["RAW225"];b=scores[k];pt=float(1-a.mean()/b.mean())
        annual={str(y):float(1-a[year[ix]==y].mean()/b[year[ix]==y].mean()) for y in YEARS}
        ci=shifts(a,b,r["start"][ix])
        ok=bool(min(levels)>=.95 and pt>=.01 and ci[0] is not None and ci[0]>0 and min(annual.values())>0)
        result["contrasts"].append({"reference":k,"reduction":pt,"ci_bonferroni_8":ci,"annual":annual,"pass":ok})
    result.update(status="INCONCLUSIVE_COVERAGE" if min(levels)<.95 else "EXPLORATORY_PASS" if all(q["pass"] for q in result["contrasts"]) else "NO_PASS",
                  counts=counts,brier={k:float(v.mean()) for k,v in scores.items()},
                  any_reach_brier_diagnostic={k:float(any_loss(p,actual).mean()) for k,p in probs.items()})
    return result

class Tests(unittest.TestCase):
    def test_aggregate(self):
        t=np.arange(45)*M;b=np.tile([100,120,90,110],(45,1))
        e,v=aggregate(t,b);self.assertEqual(len(e),3);self.assertTrue(np.allclose(v[0],[10,12,9,11]))
        e,_=aggregate(np.delete(t,17),np.delete(b,17,0));self.assertEqual(len(e),2)
    def test_window_causal(self):
        end=np.arange(1,31)*15*M;f=np.arange(450).reshape(30,15)
        x=window(end,f,30*15*M);self.assertTrue(np.array_equal(x,f[14:29]))
        self.assertIsNone(window(np.delete(end,25),np.delete(f,25,0),30*15*M))
    def test_features(self):
        end=np.arange(1,26)*15*M;b=np.tile([10.,12.,9.,11.],(25,1));x=features(end,b)
        self.assertTrue(np.isfinite(x[5:]).all());self.assertTrue(np.isnan(x[:5]).all())
        self.assertEqual(x[5,0],0);self.assertEqual(x[5,2],3)
    def test_labels_projection(self):
        s=np.array([[3,1,1,0],[3,2,2,0],[0,0,0,0]])
        y=labels(s);self.assertEqual(y[0],y[1]);self.assertTrue(np.allclose(PROJECT.sum(-1),1))
        self.assertTrue(np.allclose(PROJECT[:,:,1],PROJECT[:,:,2]))
        self.assertTrue(np.all(np.diff(1-PROJECT[:,:,0],axis=1)<=0))
    def test_model(self):
        rng=np.random.default_rng(2);a=rng.normal(size=(100,4));y=np.arange(100)%15
        p,e=predict(a,y,a[:5]);self.assertEqual(e,40);self.assertEqual(p.shape,(5,4,4));self.assertTrue(np.allclose(p.sum(-1),1))
    def test_block(self):
        t=pd.Timestamp("2020-01-01",tz="UTC").value+np.arange(262)*7*1440*M
        self.assertTrue(np.allclose(shifts(np.ones(262)*.9,np.ones(262),t),[.1,.1]))

def cli():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--root",type=Path);p.add_argument("--ref",type=Path);p.add_argument("--out",type=Path);p.add_argument("--execute",action="store_true")
    a=p.parse_args()
    if a.self_test:
        unittest.main(argv=["raw15.py"],verbosity=2);return
    if not a.execute or not all((a.root,a.ref,a.out)):p.error("explicit execution and paths required")
    if a.out.exists():p.error("new output directory required")
    t,b,r=verify(a.root,a.ref);X,match,nb=extract(t,b,r)
    print("Paridad",match,"M15 completas",nb,flush=True)
    result={"stage":"R17.3-A","status":"EXPLORATORY_COMPLETE","phase_parity":match,"m15_complete":nb,
      "feature_names":FEATURES,"shape":list(X.shape),"source_sha256":{"timestamps":T_SHA,"bars":B_SHA,"ref":R_SHA,"script":sha(Path(__file__))},
      "versions":{"numpy":np.__version__,"pandas":pd.__version__,"sklearn":sklearn.__version__},
      "source":"reconstructed historical EURUSD BID, not newly moved panel","holdout_accessed":False,"horizons":[]}
    for j,h in enumerate(H):
        z=evaluate(r,X,j);result["horizons"].append(z)
        print(h,z["status"],z["n"],z["min_coverage"],[(c["reference"],c["reduction"]) for c in z["contrasts"]],flush=True)
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/"informe_R17_3_A.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    # Private reusable input for same-cohort GAF comparison, no labels/holdout.
    np.savez_compressed(a.out/"raw15_context.npz",X=X,row_id=r["row_id"])
    print("Informe",a.out/"informe_R17_3_A.json",flush=True)
if __name__=="__main__":cli()
