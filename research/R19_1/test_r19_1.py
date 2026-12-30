import unittest,tempfile,json,copy
from pathlib import Path
from unittest.mock import patch
from argparse import Namespace
import numpy as np
import pandas as pd
import r19_1 as r

def sample():
    z=r.pre.schedule(2015,2019)
    z=pd.concat([z[z.year==y].iloc[:160] for y in range(2015,2020)],ignore_index=True)
    n=len(z);rng=np.random.default_rng(67);names=np.array(r.pre.canonical_names())
    d={k:z[k].to_numpy() for k in r.KEYS}
    d["phase"]=d["phase"].astype("U8")
    x=rng.normal(size=(n,122));x[::9,3]=np.nan
    x[:,list(names).index("ref_n")]=100
    x[:,list(names).index("ATR_anchor")]=3.0
    x[:,list(names).index("ATR_anchor_age")]=15.
    d.update(names=names,X=x,X2=x.copy(),atr=np.full(n,3.),atr2=np.full(n,3.),
      ready=np.ones(n,bool),ready2=np.ones(n,bool),reference_ready=np.ones(n,bool),reference_ready2=np.ones(n,bool),
      observed=np.ones(n,bool),R=np.rint((20+3*x[:,5])*10)/10,n_minutes=d["duration"].copy(),
      window60=np.ones(n,bool))
    for s,delay in (("",1),("2",2)):
        d["cut"+s]=d["start"]-delay*r.M
        for k in ("prior_end","last_bar_end"):d[k+s]=d["cut"+s]-r.M
    ix=np.flatnonzero(d["year"]==2016)[2];d["observed"][ix]=False;d["R"][ix]=np.nan;d["n_minutes"][ix]-=1
    return z,d

class Tests(unittest.TestCase):
    def test_matrix_schema_missing(self):
        z,d=sample();r.validate(d,z,d["names"])
        self.assertTrue(np.any(r.emissions(d,2016)&~d["observed"]))
    def test_future_rejected(self):
        z,d=sample();d["last_bar_end"][2]=d["cut"][2]+r.M
        with self.assertRaisesRegex(ValueError,"Fuente futura"):r.validate(d,z,d["names"])
    def test_bad_label_rejected(self):
        z,d=sample();d["R"][0]=np.nan
        with self.assertRaisesRegex(ValueError,"Etiqueta completa"):r.validate(d,z,d["names"])
    def test_embargo(self):
        _,d=sample(); y=2016
        self.assertEqual(pd.Timestamp(r.embargo(y),unit="ns",tz="UTC"),pd.Timestamp("2015-12-31",tz="UTC"))
        d["end"][0]=r.embargo(y)
        self.assertFalse(r.train_mask(d,y)[0])
        self.assertFalse(np.any(r.train_mask(d,y)&(d["year"]>=y)))
        self.assertFalse(np.any(r.train_mask(d,2017)&~d["observed"]))
        with self.assertRaises(ValueError):r.train_mask(d,2020)
    def test_unauthorized(self):
        with patch.object(r,"authenticate") as a:
            with self.assertRaises(ValueError):r.run(Namespace(execute=True,authorization="NO"))
            a.assert_not_called()
    def test_no_fit_verify(self):
        with patch.object(r,"authenticate",return_value=({},None,{})),patch.object(r,"fit_fold") as f:
            r.run(Namespace(execute=False,authorization=None,audit=None,r18_0=None,r18_1=None));f.assert_not_called()
    def test_sha(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"a";p.write_bytes(b"synthetic");h=r.sha(p);r.check(p,h);p.write_bytes(b"altered")
            with self.assertRaises(ValueError):r.check(p,h)
    def test_real_synthetic_fold_future_invariance(self):
        _,d=sample();vals,rep=r.fold(d,2016)
        d2=copy.deepcopy(d);future=d2["year"]>=2016;d2["R"][future]=10000.
        d2["X"][d2["year"]>2016]=999.;d2["X2"][d2["year"]>2016]=999.
        v2,_=r.fold(d2,2016)
        for s in ("","2"):
            self.assertTrue(r.eq(vals[s][2],v2[s][2]))
            self.assertTrue((np.diff(vals[s][2],axis=1)>=0).all())
            self.assertEqual(rep["PRE"+str(2 if s else 1)]["prefix_inference"],"PASS")
        self.assertEqual(len(vals[""][0]),160)
    def test_external_year_block(self):
        _,d=sample();d["year"][-1]=2020
        with self.assertRaises(ValueError):r.fold(d,2016)
    def test_authenticated_synthetic_inventory(self):
        z,d=sample()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); reports={}
            for pair in r.PAIRS:
                f=root/f"PRE_{pair}.npz";np.savez_compressed(f,**d)
                reports[pair]={"matrix_sha256":r.sha(f),"prefix_PRE1":[{"status":"PASS"}]*8,"prefix_PRE2":{"status":"PASS"},**{k:int(d[k].sum()) for k in ("ready","ready2","observed","window60")}}
                reports[pair]["windows60"]=reports[pair].pop("window60")
            led=pd.concat([pd.DataFrame({k:v for k,v in d.items() if v.ndim==1 and k!="names"}).assign(pair=p,forecast_emitted=False) for p in r.PAIRS],ignore_index=True)
            lp=root/"agenda_R19_0.csv.gz";led.to_csv(lp,index=False,compression="gzip")
            rpt={"status":"AUDIT_PASS_PROVISIONAL","protocol_sha256":r.PROTOCOL_SHA,"script_sha256":r.AUDIT_SHA,"source_years":[2006,2024],"training":False,"holdout_accessed":False,"predictions_generated":False,"outer":{"pass_gates":True},"outer_PRE2_sensitivity":{"pass_gates":True},"pairs":reports,"ledger_sha256":r.sha(lp)}
            fp=root/"informe_R19_0.json";fp.write_text(json.dumps(rpt))
            b=np.full((len(z),5),np.nan);b[d["year"]>=2016]=[1,2,3,4,5]
            ref={**d,"B0":b};original=r.read
            def refs(p,h):
                if p.name=="PRE_1min.npz":return d
                if p.name=="predicciones_OOF.npz":return ref
                return original(p,h)
            with patch.object(r,"REPORT_SHA",r.sha(fp)),patch.object(r.pre,"schedule",return_value=z),patch.object(r,"read",side_effect=refs):
                data,b,counts=r.authenticate(root,root,root)
                self.assertEqual(set(data),set(r.PAIRS))
                self.assertEqual(counts["USDJPY"]["2016"]["train"],160)
                self.assertEqual(counts["USDJPY"]["2016"]["observed_emissions"],159)
                (root/"PRE_USDJPY.npz").write_bytes(b"tampered")
                with self.assertRaisesRegex(ValueError,"SHA-256"):r.authenticate(root,root,root)
    def test_all_pairs_routing(self):
        _,d=sample();data={p:d for p in r.PAIRS}
        b=np.full((len(d["year"]),5),np.nan);b[d["year"]>=2016]=[1,2,3,4,5]
        calls=[]
        def fake(d,y):
            calls.append(y);ix=np.flatnonzero(r.emissions(d,y));v=np.tile([1.,2,3,4,5],(len(ix),1))
            return {"":(ix,v,v),"2":(ix,v,v)},{"synthetic":True}
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);out=root/"out"
            args=Namespace(execute=True,authorization=r.AUTH,audit=root/"audit",r18_0=root/"r180",r18_1=root/"r181",out=out)
            with patch.object(r,"authenticate",return_value=(data,b,{})),patch.object(r,"fold",side_effect=fake):
                r.run(args)
            rep=json.loads((out/"informe_R19_1.json").read_text());self.assertEqual(rep["fits"],120);self.assertEqual(calls,list(r.YEARS)*6)
            df=pd.read_csv(out/"emisiones_OOF.csv.gz");l=pd.read_csv(out/"desenlaces_OOF.csv.gz")
            self.assertEqual(len(df),640*7);self.assertEqual(len(l),len(df))
            self.assertFalse("R" in df);self.assertFalse("observed" in df)
            self.assertTrue(df[df.pair=="EURUSD"].PRE2_P50.isna().all())
            self.assertEqual(df[df.pair=="EURUSD"].P50.unique().tolist(),[3.])
            self.assertTrue((df.year.between(2016,2019)).all())
if __name__=="__main__":unittest.main(verbosity=2)
