import unittest
from unittest.mock import patch
import json, tempfile, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd
import r18_3 as r

def synthetic():
    # Explicitly synthetic date grid; never reads a data file.
    rng=np.random.default_rng(123)
    sizes=[55]*10+[650]*9
    yr=np.repeat(np.arange(2006,2025),sizes)
    start=np.concatenate([pd.Timestamp(f"{y}-01-02",tz="UTC").value+np.arange(n,dtype=np.int64)*13*3600*10**9 for y,n in zip(range(2006,2025),sizes)])
    N=len(yr);phase=np.resize(np.array(r.PHASES),N)
    X=rng.normal(size=(N,122));X[:,0]=40.;X[::13,3]=np.nan
    a=2+rng.random(N)
    R=np.maximum(0,26+12*X[:,1]+rng.normal(0,8,N))
    ready=np.ones(N,bool);ready[::107]=False
    observed=np.ones(N,bool);observed[::271]=False;R[~observed]=np.nan
    names=np.array(["ref_q80"]+[f"x{i}" for i in range(1,122)])
    d=dict(start=start,end=start+30*60*10**9,cut=start-60*10**9,year=yr,phase=phase,duration=np.full(N,30),
           ready=ready,observed=observed,R=R,atr=a,X=X,names=names)
    d["prefix_ids"]=np.array([np.flatnonzero((yr==y)&ready)[100] for y in range(2016,2025)])
    d["prefix_X"]=X[d["prefix_ids"]].copy();d["prefix_atr"]=a[d["prefix_ids"]].copy()
    arch=(yr>=2020)&ready&observed;arch[-20:]=False;d["archive"]=np.flatnonzero(arch)
    f={k:np.full((N,5),np.nan) for k in r.RAW}
    emit=ready&(yr>=2016)
    for k in r.RAW:
        f[k][emit]=np.tile([8.,16.,26.,38.,51.],(emit.sum(),1))
    f["R17"][~arch]=np.nan
    for i,b,h,m,c in r.history(d,f):
        f["ATR_MOVIL"][i]=np.quantile(R[h]/a[h],r.Q)*a[i]
    return d,f,arch

class Tests(unittest.TestCase):
    def test_frozen_params_sources_and_nan(self):
        r.sources();r.nan_probe()
        self.assertEqual(r.PARAM["n_estimators"],300)
        self.assertEqual(r.PARAM["random_state"],67)
        self.assertEqual(r.LEAVES,(150,60))
        self.assertTrue(r.PARAM["bootstrap"])
        self.assertEqual(r.PARAM["criterion"],"squared_error")
        self.assertEqual(r.PARAM["max_features"],.5)
    def test_empirical_ties_and_coherence(self):
        p,x,w=r.distribution([40,10,10,20,30],[.1,.2,.1,.3,.3])
        np.testing.assert_allclose(p[6:],[1,.7,.4,.1])
        np.testing.assert_array_equal(x,[10,20,30,40])
        np.testing.assert_allclose(w,[.3,.3,.3,.1])
        np.testing.assert_array_equal(p[:5],[10,10,20,30,30])
        self.assertAlmostEqual(p[5],22.)
        s,_=r.packed([40],[1.],40.)
        np.testing.assert_array_equal(s[6:10],[1,1,1,1]);self.assertEqual(s[10],0)
        with self.assertRaises(ValueError):r.distribution([1,2],[.5,.4])
        with self.assertRaises(ValueError):r.distribution([1,2],[1.1,-.1])
    def test_weighted_crps_direct(self):
        x=np.array([0.,10.,20.,40.]);w=np.array([.1,.2,.3,.4])
        for y in (0,10,13.83,40,100):
            brute=(w*np.abs(x-y)).sum()-.5*(np.outer(w,w)*np.abs(x[:,None]-x)).sum()
            self.assertAlmostEqual(r.crps(x,w,y),brute,places=12)
        v,h=r.packed(x,w,13.);q,j=r.packed(x,w,9999.)
        self.assertEqual(h,j);np.testing.assert_array_equal(v[:10],q[:10])
        self.assertNotEqual(v[-1],q[-1])
    def test_forest_300_bootstrap_manual_prefix(self):
        rng=np.random.default_rng(44);X=rng.normal(size=(325,122));X[3,1]=np.nan
        z=np.arange(len(X),dtype=float)/10
        m=r.Forest(X,z,60)
        self.assertEqual(len(m.tables),300)
        x=X[[3,45,100]];a=np.array([1.5,2.,.3]);y=np.array([10.,20.,np.nan])
        p,h=m.forecast(x,a,y)
        # Independently rebuild the first distribution from in-bag sample memberships.
        weight=np.zeros(len(z))
        for tree,boot in zip(m.model.estimators_,m.model.estimators_samples_):
            hit=tree.apply(X[boot])==tree.apply(x[:1])[0]
            np.add.at(weight,boot[hit],1/(300*hit.sum()))
        ok=weight>0
        p0,_=r.packed(z[ok]*a[0],weight[ok],y[0])
        np.testing.assert_allclose(p[0],p0,rtol=0,atol=1e-10)
        q,j=m.forecast(x[:1],a[:1],np.array([999.]))
        np.testing.assert_array_equal(q[0,:10],p[0,:10]);self.assertEqual(j[0],h[0]);self.assertTrue(np.isnan(p[2,10]))
        self.assertTrue((np.diff(p[:,6:10],axis=1)<=0).all())
    def test_history_fallback_and_mutation(self):
        d,f,arch=synthetic();m,ns=r.control_preflight(d,f)
        self.assertIn("NO_EMISSION_WARMUP",set(m));self.assertIn("GLOBAL500",set(m));self.assertIn("LOCAL252",set(m))
        self.assertTrue((ns[m=="GLOBAL500",0]==500).all())
        i=int(d["prefix_ids"][-1]);i+=0
        # Current target change cannot enter any of its controls.
        p=r.controls(d,f,only=i)
        edited=dict(d);edited["R"]=d["R"].copy();edited["R"][i:]=999.;edited["observed"]=np.isfinite(edited["R"])
        q=r.controls(edited,f,limit=i+1,only=i)
        for k in r.CONTROLS:
            np.testing.assert_array_equal(p[0][k][i,:10],q[0][k][i,:10])
            self.assertEqual(p[1][k][i],q[1][k][i])
        self.assertTrue((p[4][i]<=d["cut"][i]).all())
    def test_preflight_rejects_reference_change(self):
        d,f,arch=synthetic();i=int(d["prefix_ids"][-1])
        f["ATR_MOVIL"][i,2]+=.01
        with self.assertRaisesRegex(ValueError,"Paridad ATR_MOVIL preflight"):r.control_preflight(d,f)
    def test_unresolved_and_equal_end_boundary(self):
        # A history row finishing exactly at cut can enter; next minute cannot.
        d,f,arch=synthetic()
        i=int(d["prefix_ids"][-1]);last=i-1
        while not (d["ready"][last] and d["observed"][last]):last-=1
        # Use an isolated tiny artificial timeline, one phase, old B0 startup not material.
        n=4
        z=dict(start=np.arange(n)*100+10,cut=np.arange(n)*100,end=np.array([100,201,250,400]),
               year=np.full(n,2016),phase=np.array(["TK"]*n),duration=np.full(n,30),ready=np.array([False,True,True,True]),
               observed=np.ones(n,bool))
        # row0 not ready -> no eligible history for row1, so create valid prior 2015 row.
        z["year"][0]=2015;z["ready"][0]=True
        p={"B0":np.tile([1.,2.,3.,4.,5.],(n,1))};p["B0"][0]=np.nan
        got=list(r.history(z,p))
        np.testing.assert_array_equal(got[0][2],[0])
        np.testing.assert_array_equal(got[1][2],[0]) # end201 > cutoff200
        np.testing.assert_array_equal(got[2][2],[0,1,2])
    def test_temporal_selection_and_embargo(self):
        d,f,arch=synthetic()
        mask=r.inner_mask(d,2020);self.assertEqual(set(d["year"][mask]),{2017,2018,2019})
        t=r.old.train_mask(d,2020,d["ready"]);self.assertFalse((t&(d["year"]>=2020)).any())
        lim=(pd.Timestamp("2020-01-01",tz="UTC")-pd.offsets.BDay(1)).value
        self.assertTrue((d["end"][t]<lim).all())
        a=np.zeros((len(mask),r.NSTAT));a[:,6:10]=.5
        v={150:a.copy(),60:a.copy()}
        self.assertEqual(r.choose(d,v,2020)[0],150)
        v[60][d["year"]>=2020,6:10]=1
        self.assertEqual(r.choose(d,v,2020)[0],150)
        v[60][mask,6:10]=d["R"][mask,None]>=r.G
        self.assertEqual(r.choose(d,v,2020)[0],60)
    def test_bootstrap_joint_exact(self):
        d,f,arch=synthetic();a=np.arange(len(arch))%7+1.;b=a*2
        with patch.object(r,"NBOOT",200):
            s=r.shared_bootstrap(d,arch,{"a":a,"b":b,"c":a+3},4)
        v=r.contrast(s,"a","b",True)
        self.assertEqual(v["point"],.5)
        np.testing.assert_array_equal(v["CI98_333"],[.5,.5])
        # Compare inherited bootstrap on the same calendar draws including empty weeks.
        x=r.old.bootstrap(d,arch,a,b,4,200)
        self.assertEqual(v,x)
    def test_gate_and_reliability(self):
        met={"QRF":{"Brier":.19,"Brier_by_goal":{"30":.2,"40":.1},"CRPS":4.},
             "B0_DIST":{"Brier":.2,"Brier_by_goal":{"30":.21,"40":.1},"CRPS":4.},
             "ATR_DIST":{"Brier":.22},"FREQ252":{"Brier":.24}}
        ci={str(w):{"point":.05,"CI98_333":[.01,.09],"bootstrap_median":.05} for w in (2,4,8)}
        v={str(i):.05 for i in range(5)}
        g,s=r.make_gates(ci,v,v,v,met,{"adequate_at_1pct":True})
        self.assertTrue(all(g.values()));self.assertEqual(s,"EXPLORATORY_PASS")
        met["QRF"]["Brier_by_goal"]["40"]=.10001
        self.assertEqual(r.make_gates(ci,v,v,v,met,{"adequate_at_1pct":True})[1],"NO_PROMOTE")
        ci["4"]["CI98_333"]=[-.01,.009]
        self.assertEqual(r.make_gates(ci,v,v,v,met,{"adequate_at_1pct":True})[1],"CLOSE_BELOW_PRACTICAL")
        z=r.reliability(np.array([False,True,True]),np.array([0,.1,1.]))
        self.assertIsNone(z["average_precision"]);self.assertEqual(z["bins"][-1]["n"],1)
    def test_integrated_synthetic(self):
        # Full pipeline all nine temporal cuts and all controls. Only this synthetic test
        # reduces tree count and bootstrap replications for runtime; no CLI override.
        d,f,arch=synthetic();m=r.control_preflight(d,f)
        with tempfile.TemporaryDirectory() as tmp,patch.dict(r.PARAM,n_estimators=3),patch.object(r,"NBOOT",60):
            out=Path(tmp);v=r.evaluate(d,f,arch,out,m,synthetic=True)
            self.assertEqual(v["fit_count"],18);self.assertEqual(v["prefix_years"],list(range(2016,2025)))
            self.assertTrue(v["synthetic"]);self.assertEqual(v["counts"]["archive"],int(arch.sum()))
            self.assertEqual(set(v["contrasts_by_block"]),{"2","4","8"})
            self.assertTrue((out/"potencia_PRE_EXTERNA.json").exists());self.assertTrue((out/"perdidas_pareadas.npz").exists())
            with np.load(out/"predicciones_QRF_OOF.npz",allow_pickle=False) as p:
                self.assertTrue(np.isfinite(p["QRF"][arch]).all())
                self.assertTrue((np.diff(p["QRF"][arch,6:10],axis=1)<=0).all())
                self.assertTrue((p["QRF_hash"][arch]!="").all())
                unknown=(d["year"]>=2020)&d["ready"]&~d["observed"]
                self.assertTrue(unknown.any())
                self.assertTrue(np.isfinite(p["QRF"][unknown,:10]).all())
                self.assertTrue(np.isnan(p["QRF"][unknown,10]).all())
                self.assertTrue(np.array_equal(p["B0"],f["B0"],equal_nan=True))
            self.assertEqual(json.loads((out/"informe_R18_3.json").read_text())["predictions_sha256"],r.prior.sha(out/"predicciones_QRF_OOF.npz"))
    def test_authorization_and_wrong_source_fail_closed(self):
        x=subprocess.run([sys.executable,r.__file__,"--execute","--prepared","/missing","--r18-1","/missing","--out","/missing/out"],capture_output=True,text=True)
        self.assertNotEqual(x.returncode,0);self.assertIn("Falta autorización",x.stderr)
        with self.assertRaisesRegex(ValueError,"directorios autenticados"):r.check_input(Path("/2025"),Path("/2026"))
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"fake.npz";p.write_bytes(b"not npz")
            with self.assertRaisesRegex(ValueError,"SHA distinto"):r.prior.verified(p,r.prior.PRE)
if __name__=="__main__":unittest.main(verbosity=2)
