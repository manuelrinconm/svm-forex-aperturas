import unittest
import numpy as np
import pandas as pd
import r18_2 as r

def artificial(n=800):
    t=np.arange(n,dtype=np.int64)*100+1
    return {"R":np.full(n,30.),"atr":np.full(n,2.),"cut":t,"end":t+80,"phase":np.resize(np.array(r.PHASES),n)},np.tile([10.,20.,30.,40.,50.],(n,1))

class Tests(unittest.TestCase):
    def test_ecdf_equal_phase_weight(self):
        low=np.zeros((252,5));high=np.full((100,5),10.)
        q=r.empirical([low,high],[.5,.5])
        np.testing.assert_array_equal(q,[0,0,0,10,10])
    def test_local_weight_exact(self):
        p=np.arange(5.)[None,:]+np.arange(20.)[:,None]
        np.testing.assert_array_equal(r.empirical([p],[1]),[1,5,11,17,21])
    def test_warmup_fallback_and_prefix(self):
        d,b=artificial();d["R"][1:51:5]=np.nan
        p,m,n,l,c=r.correct(d,b)
        self.assertEqual(m[0],"RAW_WARMUP")
        self.assertTrue((m=="GLOBAL500").any())
        self.assertEqual(m[-1],"LOCAL_MIX")
        self.assertEqual(n[-1,0],500)
        self.assertTrue((l<=d["cut"]).all())
        for i in (0,502,599,799):
            z={k:v[:i+1].copy() for k,v in d.items()};z["R"][z["end"]>z["cut"][-1]]=np.nan
            q,*_=r.correct(z,b[:i+1])
            for k in r.NAMES:np.testing.assert_array_equal(q[k][-1],p[k][i])
    def test_unresolved_and_unobserved(self):
        d,b=artificial(650);d["R"][600]=np.nan
        p,*_=r.correct(d,b);d["R"][601:]=10000
        q,*_=r.correct(d,b)
        for k in r.NAMES:
            np.testing.assert_array_equal(p[k][:602],q[k][:602])
            self.assertTrue(np.isfinite(p[k][600]).all())
    def test_mixture_not_mean_of_quantiles(self):
        low=np.zeros((100,5));high=np.full((100,5),100.)
        q=r.empirical([low,high],[.5,.5])
        self.assertEqual(q[2],0)
    def test_corrections_nonnegative_ordered(self):
        d,b=artificial(600);d["R"][:]=0
        p,*_=r.correct(d,b)
        for q in p.values():self.assertTrue((q>=0).all() and (np.diff(q,axis=1)>=0).all())
    def test_inner_choice_excludes_future_and_embargo(self):
        dates=pd.to_datetime([f"{y}-06-01" for y in range(2017,2025)],utc=True)
        d={"year":np.arange(2017,2025),"end":dates.asi8,"R":np.full(8,30.),"ready":np.ones(8,bool),"observed":np.ones(8,bool)}
        a=np.tile([10.,20.,30.,40.,50.],(8,1));b=a.copy()
        choices={"MIX50":a,"MIX80":b}
        name,info=r.choose(d,choices,2020)
        self.assertEqual(name,"MIX50");self.assertEqual(info["n"],3)
        b[3:]=0
        self.assertEqual(r.choose(d,choices,2020)[0],"MIX50")
        b[:3]=np.tile([29.,29.,30.,31.,31.],(3,1))
        self.assertEqual(r.choose(d,choices,2020)[0],"MIX80")
    def test_integrated_synthetic(self):
        import tempfile,json
        from pathlib import Path
        rng=np.random.default_rng(67);n=650
        t=np.concatenate([pd.Timestamp(f"{y}-01-02",tz="UTC").value+np.arange(n,dtype=np.int64)*13*3600*10**9 for y in range(2016,2025)])
        year=np.repeat(np.arange(2016,2025),n);N=len(t)
        d={"start":t,"cut":t-60*10**9,"end":t+1800*10**9,"year":year,"phase":np.resize(np.array(r.PHASES),N),
           "duration":np.full(N,30),"R":rng.uniform(5,65,N),"atr":np.ones(N),"ready":np.ones(N,bool),"observed":np.ones(N,bool),
           "prefix_ids":np.arange(9)*n+100,"names":np.array(["ref_q80"]),"X":np.full((N,1),40.)}
        arch=year>=2020;d["archive"]=np.flatnonzero(arch)
        q=np.tile([10.,20.,30.,40.,50.],(N,1))
        f={k:q.copy() for k in ("B0","C11","CALENDAR","ATR_MOVIL","R17","B0_PRE2")}
        f["R17"][~arch]=np.nan
        with tempfile.TemporaryDirectory() as tmp:
            r.evaluate(d,f,arch,Path(tmp))
            result=json.loads((Path(tmp)/"informe_R18_2.json").read_text())
            self.assertEqual(result["model_refits"],0);self.assertEqual(len(result["choices"]),5)
            self.assertEqual(result["prefix_years"],list(range(2016,2025)))
            self.assertEqual(result["counts"]["archive"],5*n)
            self.assertFalse(result["holdout_accessed"])
    def test_authorization_literal(self):
        import subprocess,sys
        proc=subprocess.run([sys.executable,r.__file__,"--execute","--prepared","/missing","--r18-1","/missing","--out","/missing/out"],capture_output=True,text=True)
        self.assertNotEqual(proc.returncode,0);self.assertIn("Falta autorización",proc.stderr)
if __name__=="__main__":unittest.main(verbosity=2)
