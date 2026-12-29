"""Pure synthetic automated checks. No real inputs, no market performance test."""
import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
import numpy as np
import pandas as pd
import r18_1 as r

def fixture():
    # 120 scheduled rows per year, artificial values and gaps.
    full=r.pre.schedule(2006,2024)
    a=pd.concat([g.iloc[np.concatenate([np.arange(i*5,i*5+5) for i in np.linspace(0,len(g)//5-1,24,dtype=int)])] for _,g in full.groupby("year")],ignore_index=True)
    n=len(a);rng=np.random.default_rng(31)
    X=rng.normal(size=(n,122));atr=np.full(n,3.);z=rng.normal(size=(n,6))
    names=np.array(r.pre.canonical_names());f,l,k=r.factor(z,a.phase.to_numpy())
    d={k:a[k].to_numpy() for k in ("start","end","year","phase","duration")}
    d.update(X=X,X2=X.copy(),names=names,atr=atr,atr2=atr.copy(),
       R=15+2*rng.random(n),cut=d["start"]-r.M,ready=np.ones(n,bool),ready2=np.ones(n,bool),
       observed=np.ones(n,bool),Z=z,F=f,F_lag=l,k_external=k)
    # Missing auxiliary and own rows, some labels missing.
    ix=np.flatnonzero(d["year"]==2020);d["F"][ix[1]]=np.nan;d["Z"][ix[2],0]=np.nan
    d["observed"][ix[3]]=False;d["R"][ix[3]]=np.nan
    q=np.tile([5,10,15,20,25],(n,1)).astype(float)
    ids=np.array([np.flatnonzero(d["year"]==yr)[0] for yr in range(2016,2025)])
    d.update(calendar=q,atr_mobile=q.copy(),prefix_ids=ids,prefix_X=X[ids],prefix_atr=atr[ids],
        prefix_X2=X[ids].copy(),prefix_atr2=atr[ids].copy(),prefix_Z=np.c_[d["Z"][ids,0],d["F"][ids],d["F_lag"][ids]])
    d["archive"]=np.flatnonzero((d["year"]>=2020)&d["observed"])
    return d

class Tests(unittest.TestCase):
    def test_source_versions(self):r.sources()
    def test_window_exact(self):
        t=np.arange(120,dtype=np.int64)*r.M
        b=np.ones((120,6,4))
        b[:60,:,0]=2;b[:60,:,3]=2
        b[4:60:5,:,3]=np.exp(np.arange(1,13)[:,None]*.01)*2
        v=r.window_vol(t,b,60*r.M)
        np.testing.assert_allclose(v,np.sqrt(12)*.01,rtol=1e-12)
        b[60:,:,:]=123
        np.testing.assert_array_equal(v,r.window_vol(t,b,60*r.M))
        b[10,2,:]=np.nan
        self.assertTrue(np.isnan(r.window_vol(t,b,60*r.M)[2]))
        self.assertTrue(np.isnan(r.window_vol(np.delete(t,10),np.delete(b,10,axis=0),60*r.M)).all())
    def test_panel_stream_manifest(self):
        import json
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);parts=[];rows=[]
            for yr in range(2006,2025):
                t=pd.date_range(f"{yr}-01-02 00:00",periods=60,freq="min",tz="UTC")
                df=pd.DataFrame({"timestamp_utc":t.strftime("%Y-%m-%d %H:%M:%SZ"),**{k:np.full(60,1.1) for k in r.pre.NAMES}})
                pp=root/f"panel_{yr}.csv.gz";df.to_csv(pp,index=False,compression="gzip")
                parts.append(dict(file=pp.name,bytes=pp.stat().st_size,minutes=60,sha256=r.src.sha(pp)))
                rows.append(dict(year=yr,start=t[-1].value+2*r.M))
            manifest=dict(status="COMPLETE_PROVISIONAL",timezone="EET_CIVIL_EU_PROVISIONAL",partitions=parts)
            p=root/"informe_A4P.json";p.write_text(json.dumps(manifest))
            with patch.object(r.src,"PANEL_SHA",r.src.sha(p)):
                t,b,v,pref,inv=r.scan_panel(root,pd.DataFrame(rows),{0,18})
                self.assertEqual(len(inv),19);self.assertTrue((v==0).all())
                self.assertTrue((pref[18]==0).all())
            manifest["partitions"].append(dict(file="panel_2025.csv.gz"));p.write_text(json.dumps(manifest))
            with patch.object(r.src,"PANEL_SHA",r.src.sha(p)):
                with self.assertRaisesRegex(ValueError,"fuera de alcance"):
                    r.scan_panel(root,pd.DataFrame(rows),set())
    def test_cross_year_pre1_stream_regression(self):
        # All partitions are artificial: 61 bars before the Jan 1 opening,
        # last bar at 23:59 excluded by PRE1. A missing pair and a missing
        # minute must stay missing; compare to independent R18.0 ledger.
        import json
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);parts=[];times=[];bars=[]
            for yr in range(2006,2025):
                t=pd.date_range(f"{yr}-01-02 00:00",periods=60,freq="min",tz="UTC")
                if yr in (2006,2007,2008):
                    tail=pd.date_range(f"{yr}-12-31 22:59",periods=61,freq="min",tz="UTC")
                    if yr==2008:tail=tail.delete(30) # true one-minute gap
                    t=t.append(tail)
                n=len(t)
                p0=1.1+np.arange(n)*.00001
                # 4 equal OHLC fields; distinct price level per pair.
                b=np.repeat((p0[:,None]+np.arange(6)[None,:]*.01)[:,:,None],4,axis=2)
                if yr==2007:b[60+20,2,:]=np.nan # USDJPY missing, other pairs valid
                if yr in (2006,2007,2008):b[-1]=3.0 # future w.r.t. 23:59 cutoff
                df=pd.DataFrame(b.reshape(-1,24),columns=r.pre.NAMES)
                df.insert(0,"timestamp_utc",t.strftime("%Y-%m-%d %H:%M:%SZ"))
                pp=root/f"panel_{yr}.csv.gz";df.to_csv(pp,index=False,compression="gzip")
                parts.append(dict(file=pp.name,bytes=pp.stat().st_size,minutes=n,sha256=r.src.sha(pp)))
                times.append(t.to_numpy(dtype="datetime64[ns]").astype(np.int64))
                # Compare the decoded CSV values, not pre-serialization floats.
                decoded=pd.read_csv(pp,usecols=r.pre.NAMES,dtype={k:"float64" for k in r.pre.NAMES})
                bars.append(decoded[r.pre.NAMES].to_numpy().reshape(-1,6,4))
            manifest=dict(status="COMPLETE_PROVISIONAL",timezone="EET_CIVIL_EU_PROVISIONAL",partitions=parts)
            p=root/"informe_A4P.json";p.write_text(json.dumps(manifest))
            agenda=pd.DataFrame({"year":[2007,2008,2009],
              "start":[pd.Timestamp(f"{y}-01-01",tz="UTC").value for y in (2007,2008,2009)]})
            time=np.concatenate(times);b=np.concatenate(bars)
            mask=np.zeros(len(time),np.uint8)
            for j in range(6):mask|=np.isfinite(b[:,j]).all(1).astype(np.uint8)<<j
            expected=r.pre.partition_counts(time,mask,agenda,1)
            self.assertTrue(expected[0].all())
            self.assertEqual(expected[1].sum(),5);self.assertFalse(expected[1,2])
            self.assertFalse(expected[2].any())
            with patch.object(r.src,"PANEL_SHA",r.src.sha(p)):
                _,_,v,pref,_=r.scan_panel(root,agenda,{0,1,2})
            np.testing.assert_array_equal(np.isfinite(v),expected)
            for i,s0 in enumerate(agenda.start):
                c=int(s0)-r.M
                full=r.window_vol(time,b,c)
                np.testing.assert_array_equal(v[i],full)
                np.testing.assert_array_equal(pref[i],full)
                j=np.searchsorted(time,c)
                np.testing.assert_array_equal(v[i],r.window_vol(time[:j],b[:j],c))
            # Independent arithmetic check for the first complete window.
            prices=1.1+np.r_[60,np.arange(64,120,5)]*.00001
            np.testing.assert_allclose(v[0,0],np.sqrt(np.sum(np.diff(np.log(prices))**2)),atol=1e-14,rtol=0)
    def test_normalization_scheduled_not_valid_count(self):
        V=np.ones((400,6));phase=np.full(400,"TK");dur=np.full(400,480)
        V[60]=2;V[61:313]=np.nan;V[313]=3
        z,n,m=r.normalize(V,phase,dur)
        self.assertTrue(np.isnan(z[:60]).all())
        np.testing.assert_allclose(z[60],np.log((2+r.EPS)/(1+r.EPS)))
        self.assertTrue((n[313]==0).all());self.assertTrue(np.isnan(z[313]).all())
        z2,_,_=r.normalize(V[:61],phase[:61],dur[:61]);self.assertTrue(r.same(z2,z[:61]))
    def test_duration_and_lag(self):
        V=np.ones((122,6));phase=np.full(122,"TK");dur=np.tile([480,420],61)
        z,n,m=r.normalize(V,phase,dur)
        self.assertTrue(np.isnan(z[:120]).all());self.assertTrue(np.isfinite(z[120:]).all())
        z=np.array([[0,1,2,3,4,100],[0,1,2,np.nan,np.nan,3],[0,np.nan,2,3,4,5],[0,0,0,0,0,0]])
        f,l,k=r.factor(z,np.array(["TK","LD","TK","LD"]))
        np.testing.assert_allclose(f,[3,np.nan,3.5,0],equal_nan=True)
        np.testing.assert_allclose(l,[np.nan,np.nan,3,np.nan],equal_nan=True)
        self.assertTrue(r.same(r.factor(np.c_[np.full(4,999),z[:,1:]],np.array(["TK","LD","TK","LD"]))[0],f))
    def test_embargo_and_shared_rows(self):
        d=fixture();m=r.valid_masks(d,2020)
        self.assertTrue(np.array_equal(m["B1"],m["M"]))
        self.assertTrue(np.array_equal(m["M"],m["PLACEBO"]))
        self.assertTrue((d["year"][m["B0"]]<2020).all())
        embargo=(pd.Timestamp("2020-01-01",tz="UTC")-pd.offsets.BDay(1)).value
        self.assertTrue((d["end"][m["B0"]]<embargo).all())
        d["end"][np.flatnonzero(m["B0"])[-1]]=embargo
        self.assertEqual(r.valid_masks(d,2020)["B0"].sum(),m["B0"].sum()-1)
    def test_baseline_prefix(self):
        d=fixture();cal,mob=r.baseline(d,2020)
        i=np.flatnonzero(np.isfinite(cal[:,0]))[-5];end=i+1
        p=r.baseline({k:d[k][:end] for k in ("start","end","cut","phase","duration","observed","ready","year","R","atr")},2020)
        self.assertTrue(r.same(cal[i],p[0][-1]));self.assertTrue(r.same(mob[i],p[1][-1]))
    def test_synthetic_fit_full_fold_and_fallback(self):
        d=fixture()
        # Keep exact recipe and train only generated artificial rows.
        p,report=r.fold(d,r.design(d),2020)
        ix=np.flatnonzero(d["year"]==2020)
        np.testing.assert_array_equal(p["M"][ix[1]],p["B1"][ix[1]])
        np.testing.assert_array_equal(p["B1"][ix[2]],p["B0"][ix[2]])
        np.testing.assert_array_equal(p["M"][ix[2]],p["B0"][ix[2]])
        self.assertTrue(np.isfinite(p["M"][ix[3]]).all()) # missing future label still emits
        self.assertEqual(report["train"]["B1"],report["train"]["M"])
        self.assertTrue(all(v=="PASS" for v in report["prefix_model_comparisons"].values()))
        for v in p.values():self.assertTrue((np.diff(v[ix],axis=1)>=0).all())
    def test_bootstrap_empty_weeks_and_pairing(self):
        d=fixture();mask=(d["year"]>=2020)&d["observed"];a=np.full(len(mask),.95);b=np.ones(len(mask))
        t=r.weeks(d,mask,np.c_[a,b],2020)
        self.assertGreaterEqual(len(t),52);self.assertTrue((t[:,1]==0).any())
        s=r.bootstrap(d,mask,a,b,4,n=300)
        np.testing.assert_allclose(s["CI98_333"],[.05,.05],rtol=0,atol=1e-12)
    def test_power_internal_only(self):
        d=fixture();mask=np.isin(d["year"],[2017,2018,2019]);b=np.ones(len(mask))
        z=r.power(d,b,b,mask,n=500)
        self.assertAlmostEqual(z["MDE80"],0.);self.assertTrue(z["adequate_at_1pct"])
        with self.assertRaises(ValueError):r.power(d,b,b,mask|(d["year"]==2020),n=100)
    def test_gate_synthetic(self):
        d=fixture();mask=np.isin(np.arange(len(d["R"])),d["archive"])
        y=np.nan_to_num(d["R"],nan=15)
        # artificial known improvement, not a market result
        base=y[:,None]+np.array([-8,-4,2,5,8]);good=y[:,None]+np.array([-6,-3,1,4,6])
        p={k:base.copy() for k in r.BRANCHES+("R17",)};p["M"]=good
        # avoid synthetic constant errors causing degenerate power test
        with patch.object(r,"NBOOT",300):
            q=r.analyze(d,p,mask,{"adequate_at_1pct":True})
        self.assertTrue(q["gates"]["point_ge_1pct"])
        self.assertTrue(q["gates"]["better_B0"])
        self.assertEqual(q["n_archive"],mask.sum())
        self.assertEqual(q["n_common"],mask.sum()-2)
        self.assertTrue(q["status"].startswith("EXPLORATORY"))
    def test_forbidden_execution(self):
        # CLI refuses fitting without the explicit additional argument before loading.
        import sys
        with tempfile.TemporaryDirectory() as t:
            with patch.object(sys,"argv",["r18_1.py","--execute","--prepared",t+"/missing","--out",t+"/out"]):
                with self.assertRaisesRegex(ValueError,"Ajuste bloqueado"):r.main()

if __name__=="__main__":unittest.main(verbosity=2)
