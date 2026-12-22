"""R17.2: preregistered one-at-a-time cross-pair orientation ablation."""
import argparse,hashlib,importlib.util,json,sys,unittest
from pathlib import Path
import numpy as np
import pandas as pd

BASE_SHA="0b0fbc277e55f3cc060baa00de5b8ffd739fd290828df8294a6af3d4b6cb5605"
BASE_PATH=Path(__file__).with_name("experimento_R17_1.py")
if not BASE_PATH.is_file():
    BASE_PATH=Path(__file__).resolve().parent.parent/"R17_1"/"experimento.py"
if hashlib.sha256(BASE_PATH.read_bytes()).hexdigest()!=BASE_SHA:
    raise SystemExit("STOP: R17.1 script SHA mismatch")
spec=importlib.util.spec_from_file_location("r171",BASE_PATH)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
H=base.H;M=base.M;PAIRS=base.PAIRS;SIGNS=base.SIGNS
CANDIDATES=tuple(PAIRS)
REFERENCES=("GEOM_R50","OWN")
MODELS=REFERENCES+CANDIDATES
NTESTS=48
YEARS=range(2020,2025)
EXPECT_N=[6424,6427,6428,5891]
EXPECT_SCORES=np.array([
 [0.4436609094405065,0.44376150162243067,0.44387558770547203],
 [0.43261858703613687,0.43264775270981276,0.4326467365942769],
 [0.4147824144912484,0.4150814502075219,0.4150922539901498],
 [0.3988075734176575,0.39881426650347845,0.3990633466663778],
])
EXPECT_PARITY={str(y):{"total":n,"exact":n} for y,n in zip(range(2016,2025),[950,1266,1276,1296,1299,1300,1257,1292,1301])}
PANEL_SHA="31b11fa923c5814efd700dc85bddb250b6d639ca839672288cfb31aaa0e720d0"


def load_prior(path,panel_sha):
    raw=path.read_bytes();d=json.loads(raw)
    if (d["stage"],d["status"],d["source_a4p_sha256"],d["reference_sha256"],d["script_sha256"],
        d["phase_parity"],d["holdout_accessed"])!=(
        "R17.1","EXPLORATORY_COMPLETE",PANEL_SHA,base.REF_SHA,BASE_SHA,EXPECT_PARITY,False):
        raise ValueError("R17.1 report identity differs from submitted terminal")
    if panel_sha!=PANEL_SHA:raise ValueError("panel receipt SHA differs")
    for j,h in enumerate(d["horizons"]):
        if (h["h"],h["n_common"],h["status"])!=(H[j],EXPECT_N[j],"NO_PASS"):
            raise ValueError("prior horizon cohort/status")
        values=[h["future_brier"][k] for k in ("GEOM_R50","OWN","USD_FACTOR")]
        np.testing.assert_allclose(values,EXPECT_SCORES[j],rtol=0,atol=1e-12)
    if len(d["horizons"])!=4:raise ValueError("prior horizon inventory")
    return d,hashlib.sha256(raw).hexdigest()


def returns(t,v,decision):
    wanted=np.array([decision-32*M,decision-2*M])
    ix=np.searchsorted(t,wanted)
    if np.any(ix>=len(t)) or not np.array_equal(t[ix],wanted):return None
    c=v[ix][:,[3,4,5,6,7,8,9]]
    if not np.all(np.isfinite(c)&(c>0)):return None
    ret=np.log(c[1]/c[0])*10000.
    ret[1:]*=SIGNS
    return ret


def extract(root,parts,r):
    n=len(r["row_id"]);X=np.full((n,4,9),np.nan);parity=np.zeros(n,bool)
    prev_t=np.array([],dtype=np.int64);prev_v=np.empty((0,10))
    for year in base.YEARS:
        print("Cotejo y extracción",year,flush=True)
        t,v=base.read_year(root,year,parts)
        if len(prev_t):
            t=np.r_[prev_t,t];v=np.concatenate((prev_v,v),axis=0)
        for i in np.flatnonzero(r["year"]==year):
            if base.phase_hash(t,v,int(r["start"][i]),int(r["duration"][i]))!=r["phase_sha"][i]:continue
            parity[i]=True
            for j,h in enumerate(H):
                if r["duration"][i]<=h:continue
                ret=returns(t,v,int(r["start"][i])+h*M)
                if ret is not None:X[i,j]=np.r_[r["prefix"][i,j],ret]
        prev_t=t[-64:].copy();prev_v=v[-64:].copy()
    if not parity.all():raise ValueError("parity regression vs R17.1")
    return X


def features_factor(X):
    return np.c_[X[:,:3],X[:,3:].mean(axis=1)]


def predictions(r,X,j,columns):
    y=r["year"];complete=np.isfinite(X[:,j]).all(1)
    eligible=(y>=2020)&(r["duration"]>H[j]);test=eligible&complete
    ix=np.flatnonzero(test); p=np.full(len(y),np.nan); train_counts={}
    for yy in YEARS:
        cutoff=pd.Timestamp(f"{yy}-01-01",tz="UTC").value
        tr=complete&(y<yy)&(r["end"]<=cutoff)&(r["orientation"][:,j]>=0)
        te=test&(y==yy)
        z=r["orientation"][tr,j]
        if len(z)<100 or len(np.unique(z))!=2 or not te.any():raise ValueError("insufficient original cohort")
        p[te]=base.fit_model(columns[tr],z).predict_proba(columns[te])[:,1]
        train_counts[str(yy)]=int(tr.sum())
    return ix,p[ix],train_counts


def coverage_for(r,X,j):
    y=r["year"];eligible=(y>=2020)&(r["duration"]>H[j]);common=eligible&np.isfinite(X[:,j]).all(1)
    return {str(yy):{"eligible":int((eligible&(y==yy)).sum()),"common":int((common&(y==yy)).sum()),
                     "rate":float((common&(y==yy)).sum()/(eligible&(y==yy)).sum())} for yy in YEARS}


def preflight(r,X,prior):
    entries=[]
    for j,h in enumerate(H):
        cov=coverage_for(r,X,j);prev=prior["horizons"][j]
        if cov!=prev["coverage"] or any(c["rate"]<.95 for c in cov.values()):
            raise ValueError(f"R17.1 common-sample parity h={h}")
        # Replicate all three R17.1 scores before fitting any novel model.
        ix,pown,counts=predictions(r,X,j,X[:,j,:3])
        kk,pfactor,counts2=predictions(r,X,j,features_factor(X[:,j]))
        if not np.array_equal(ix,kk) or counts!=counts2 or counts!=prev["train_counts"] or len(ix)!=EXPECT_N[j]:
            raise ValueError("R17.1 training/test parity")
        actual_y=r["future_y"][ix,j];q=r["future_probs"][ix,j]
        geom=base.loss(base.mix(np.full(len(ix),.5),q),actual_y)
        own=base.loss(base.mix(pown,q),actual_y)
        factor=base.loss(base.mix(pfactor,q),actual_y)
        observed=np.array([geom.mean(),own.mean(),factor.mean()])
        np.testing.assert_allclose(observed,EXPECT_SCORES[j],rtol=0,atol=1e-12)
        entries.append((ix,geom,own,float(np.max(np.abs(observed-EXPECT_SCORES[j]))),cov,counts))
    return entries


def bootstrap_matrix(losses,starts,n=50000,block=8):
    """Shared resamples for all 12 pairwise comparisons at one horizon."""
    begin=pd.Timestamp("2019-12-30",tz="UTC").value
    W=int((pd.Timestamp("2024-12-30",tz="UTC").value-begin)//(7*1440*M))+1
    week=((starts-begin)//(7*1440*M)).astype(int)
    if np.any((week<0)|(week>=W)):raise ValueError("week bounds")
    agg=np.zeros((W,len(MODELS)));np.add.at(agg,week,losses)
    rng=np.random.default_rng(172); samples=[]
    for offset in range(0,n,500):
        count=min(500,n-offset)
        starts=rng.integers(W,size=(count,(W+block-1)//block,1))
        ix=((starts+np.arange(block))%W).reshape(count,-1)[:,:W]
        totals=agg[ix].sum(1)
        cand=totals[:,2:,None];ref=totals[:,None,:2]
        samples.append(1-np.divide(cand,ref,out=np.full((count,6,2),np.nan),where=ref>0))
    values=np.concatenate(samples,axis=0)
    ci=[]
    for c in range(6):
        ci.append([])
        for k in range(2):
            v=values[:,c,k]
            ci[-1].append([float(x) for x in np.quantile(v,[.05/(2*NTESTS),1-.05/(2*NTESTS)])] if np.isfinite(v).all() else [None,None])
    return ci


def reduction(a,b):
    den=b.mean()
    return float(1-a.mean()/den) if den>0 else None


def passes(skill,ci,annual,coverage):
    return (skill is not None and skill>=.01 and ci[0] is not None and ci[0]>0
            and all(v is not None and v>0 for v in annual.values())
            and all(c["rate"]>=.95 for c in coverage.values()))


def compare(r,X,j,pre):
    ix,geom,own,error,cov,counts=pre
    y=r["year"][ix];q=r["future_probs"][ix,j]
    labels=r["future_y"][ix,j]
    losses=[geom,own];final={};orientation={}
    for k,pair in enumerate(CANDIDATES):
        cols=X[:,j,[0,1,2,k+3]]
        rows,p,cc=predictions(r,X,j,cols)
        if not np.array_equal(ix,rows) or cc!=counts:raise ValueError("candidate cohort mismatch")
        losses.append(base.loss(base.mix(p,q),labels))
        final[pair]=base.mean_or_none(base.loss(base.mix(p,r["final_probs"][ix,j]),r["final_y"][ix,j],r["pending"][ix,j]))
        z=r["orientation"][ix,j];orientation[pair]=base.mean_or_none(np.where(z>=0,(p-z)**2,np.nan))
    L=np.column_stack(losses)
    if not np.isfinite(L).all():raise ValueError("nonfinite primary scores")
    ci=bootstrap_matrix(L,r["start"][ix])
    contrasts=[];status={}
    for k,pair in enumerate(CANDIDATES):
        passed=[]
        for a,ref in enumerate(REFERENCES):
            s=reduction(L[:,k+2],L[:,a]);annual={str(yy):reduction(L[y==yy,k+2],L[y==yy,a]) for yy in YEARS}
            ok=passes(s,ci[k][a],annual,cov)
            contrasts.append({"pair":pair,"reference":ref,"relative_reduction":s,"ci_bonferroni_48":ci[k][a],
                              "annual_reduction":annual,"pass":bool(ok)})
            passed.append(ok)
        own_contrasts=contrasts[-2:]
        if any(c["ci_bonferroni_48"][0] is None or c["relative_reduction"] is None for c in own_contrasts):status[pair]="INCONCLUSIVE_INTERVAL"
        else:status[pair]="EXPLORATORY_PASS" if all(passed) else "NO_PASS"
    return {"h":H[j],"n_common":len(ix),"coverage":cov,"prior_parity_max_error":error,"train_counts":counts,
            "future_brier":{name:float(L[:,k].mean()) for k,name in enumerate(MODELS)},
            "final_brier_diagnostic":final,"orientation_brier_diagnostic":orientation,
            "contrast":contrasts,"pair_status":status}


def run(panel,ref,prior_path,out):
    if out.exists() or out.is_relative_to(panel):raise ValueError("output must be new outside panel")
    r=base.load_ref(ref);parts,panel_sha=base.load_panel_report(panel)
    prior,prior_sha=load_prior(prior_path,panel_sha)
    X=extract(panel,parts,r)
    pre=preflight(r,X,prior)
    print("Paridad R17.1 PASS, iniciando 6 pares por separado",flush=True)
    results=[]
    for j,h in enumerate(H):
        print("Horizonte",h,"min; 6 candidatos",flush=True);results.append(compare(r,X,j,pre[j]))
    report={"stage":"R17.2","status":"EXPLORATORY_COMPLETE","source_a4p_sha256":panel_sha,
            "reference_sha256":base.REF_SHA,"prior_report_sha256":prior_sha,
            "script_sha256":base.sha(Path(__file__)),"r171_script_sha256":BASE_SHA,
            "numpy":np.__version__,"pandas":pd.__version__,"sklearn":base.sklearn.__version__,
            "phase_parity":EXPECT_PARITY,"primary_contrasts":48,"horizons":results,
            "certification":"NOT_CERTIFIED","holdout_accessed":False}
    out.mkdir(parents=True,exist_ok=False)
    (out/"informe_R17_2.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    summary={"stage":"R17.2","status":report["status"],"phase_parity":11237,
             "contrasts_pass":sum(c["pass"] for h in results for c in h["contrast"]),
             "gates_pass":sum(s=="EXPLORATORY_PASS" for h in results for s in h["pair_status"].values()),
             "horizons":[{"h":h["h"],"n_common":h["n_common"],"prior_parity_max_error":h["prior_parity_max_error"],
                           "pair_reduction_vs_own_pct":{c["pair"]:100*c["relative_reduction"] if c["relative_reduction"] is not None else None for c in h["contrast"] if c["reference"]=="OWN"},
                           "pair_reduction_vs_geom_pct":{c["pair"]:100*c["relative_reduction"] if c["relative_reduction"] is not None else None for c in h["contrast"] if c["reference"]=="GEOM_R50"},
                           "status":h["pair_status"]} for h in results]}
    print(json.dumps(summary,indent=2));print("Informe:",out/"informe_R17_2.json")


class Tests(unittest.TestCase):
    def test_sign_lag_and_factor_parity(self):
        t=np.arange(40)*M;v=np.ones((40,10))
        v[36,3:]=[1.2,2,3,4,.5,.25,.1];v[37:,3:]=1000
        own=base.past_returns(t,v,38*M);ret=returns(t,v,38*M)
        self.assertTrue(np.allclose(own,[ret[0],ret[1:].mean()]))
        self.assertTrue(np.all(ret[1:]>0))
        self.assertTrue(np.allclose(features_factor(np.r_[0.,0.,ret][None,:])[0,2:],own))
        self.assertIsNone(returns(np.delete(t,36),np.delete(v,36,0),38*M))
    def test_matrix_bootstrap_exact(self):
        t=pd.Timestamp("2020-01-01",tz="UTC").value+np.arange(1000)*1440*M
        values=np.repeat(np.array([[1.,2.,.9,.8,1.1,1.,1.,1.]]),len(t),axis=0)
        ci=bootstrap_matrix(values,t,n=1000)
        self.assertTrue(np.allclose(ci[0][0],[.1,.1]))
        self.assertTrue(np.allclose(ci[0][1],[.55,.55]))
    def test_gate(self):
        annual={str(y):.02 for y in YEARS};cov={str(y):{"rate":.99} for y in YEARS}
        self.assertTrue(passes(.02,[.001,.03],annual,cov))
        self.assertFalse(passes(.009,[.001,.03],annual,cov))
        self.assertFalse(passes(.02,[-.001,.03],annual,cov))
        annual["2022"]=-.01;self.assertFalse(passes(.02,[.001,.03],annual,cov))
    def test_common_sample_and_year_purge(self):
        n=600;year=np.repeat(np.arange(2016,2025),[100,50,50,50,70,70,70,70,70])
        n=len(year)
        st=np.array([pd.Timestamp(f"{y}-01-02",tz="UTC").value for y in year])
        r={"year":year,"start":st,"end":st+M,"duration":np.full(n,120),"orientation":np.tile(np.arange(n)%2,(4,1)).T}
        X=np.zeros((n,4,9));X[-1,0,-1]=np.nan
        idx,p,counts=predictions(r,X,0,X[:,0,:3])
        self.assertEqual(counts["2020"],250);self.assertEqual(len(idx),349);self.assertTrue(np.allclose(p,.5,atol=.02))


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--panel",type=Path);p.add_argument("--reference",type=Path);p.add_argument("--prior-report",type=Path)
    p.add_argument("--out",type=Path);p.add_argument("--execute",action="store_true")
    a=p.parse_args()
    if a.self_test:return 0 if unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    if not all((a.panel,a.reference,a.prior_report,a.out,a.execute)):p.error("paths and explicit --execute required")
    try:run(a.panel.resolve(),a.reference.resolve(),a.prior_report.resolve(),a.out.resolve())
    except (OSError,ValueError,KeyError,AssertionError) as e:p.error(str(e))
    return 0


if __name__=="__main__":sys.exit(cli())
