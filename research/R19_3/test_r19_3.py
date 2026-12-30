import unittest,tempfile,json
from unittest.mock import patch
from types import SimpleNamespace
import r19_3 as r
import numpy as np
import pandas as pd
from pathlib import Path

def sample():
    meta=r.prev.base.pre.schedule(2017,2019)
    meta['cut']=meta.start-r.prev.base.M
    rng=np.random.default_rng(67);n=len(meta)
    p={k:np.sort(rng.random((n,7,4)),axis=2)[:,:,::-1] for k in r.METHODS}
    y=rng.random((n,7))*70;y[::13,2]=np.nan
    return meta,p,rng.random((n,7)),y,{(a,b):'GBPUSD' for a in r.YEARS for b in r.PH}

class Tests(unittest.TestCase):
    def test_same_missing(self):
        y=np.array([[np.nan,1],[np.nan,np.nan],[1,np.nan],[np.nan,0]])
        v=r.bounds(y,np.array([0,0,0,0]),np.array([0,1,1,1]))
        np.testing.assert_equal(v,[[0,0,0],[np.nan,-1,1],[np.nan,0,1],[np.nan,0,1]])
    def test_brier_bounds(self):
        v=r.losses(np.array([[.8]]),np.array([[np.nan]]))
        np.testing.assert_allclose(v[0,1:,0],[.04,.64])
    def test_tie(self):
        t=r.tie_order([pd.Timestamp('2018-01-01',tz='UTC').value])
        key=lambda j:r.hashlib.sha256(f'67|2018-01-01T00:00:00Z|{r.PAIRS[j]}'.encode()).hexdigest()
        self.assertEqual(r.ranking(np.ones((1,7)),t).tolist()[0],sorted(range(7),key=key))
        a=np.zeros((1,7));a[0,2]=.70000000001;a[0,1]=.70
        self.assertEqual(r.ranking(a,t)[0,0],2)
    def test_selection_ignores_outcome(self):
        m,p,a,y,f=sample();df,w=r.choose(m,p,a,f)
        y[:]=np.nan
        df2,_=r.choose(m,p,a,f)
        self.assertTrue(df.equals(df2))
        self.assertTrue((w['second']!=w['L']).all())
    def test_empty_weeks(self):
        m,*_=sample();m=m.iloc[:1];t=r.weeks(m,np.ones((1,60)))
        self.assertEqual([len(x) for x in t],[53,53,53])
        self.assertEqual(t[0][0,0],0);self.assertEqual(t[0][:,0].sum(),1)
    def test_bootstrap(self):
        m,p,a,y,f=sample();_,w=r.choose(m,p,a,f)
        x,_=r.components(np.where(np.isfinite(y),y>=40,np.nan),p,w)
        t=r.weeks(m,x)
        np.testing.assert_allclose(r.statistic(sum(z.sum(0) for z in t)),r.statistic(x.sum(0)),atol=1e-12)
        for b in (2,4,8):
            np.testing.assert_equal(r.simulate(t,b,True,32),r.simulate(t,b,True,32))
    def test_zero_control(self):
        self.assertTrue(np.isnan(r.statistic(np.zeros(60))).all())
    def test_power(self):
        z=r.power(np.zeros((100,3,5)),np.zeros((3,5)))
        self.assertTrue((z['joint_H2_H4']==1).all())
        self.assertTrue((z['MDE80']==0).all())
    def test_calibration(self):
        c=r.calibration(np.array([.1,.7,1.]),np.array([0.,np.nan,1.]))
        self.assertAlmostEqual(c['ECE'],.05)
        self.assertEqual([x[0] for x in c['bands']],[1,9])
    def test_alert(self):
        c=r.alert(np.array([.7,.8,.699]),np.array([1.,np.nan,1.]))
        self.assertEqual(c['alerts'],2);self.assertEqual(c['precision_bounds'],[.5,1.])
    def test_no_permission(self):
        with self.assertRaises(ValueError):r.run(SimpleNamespace(execute=True,authorization=None))
    def test_verify_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);args=SimpleNamespace(source=p/'s',run=p/'s',audit=p/'s',r18_0=p/'s',r18_1=p/'s',out=p/'o',execute=False)
            with patch.object(r,'inputs',return_value=({'files':{}},None,[],None,None,np.array([]))),patch.object(r,'choose') as choose,patch('builtins.print'):
                r.run(args);choose.assert_not_called()
    def test_corrupt(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/'informe_R19_2.json').write_text('{}')
            with self.assertRaises(ValueError):r.receipt(p)
    def test_verify_tables(self):
        z=r.prev.base.pre.schedule(2016,2019);n=len(z)
        d={k:z[k].to_numpy() for k in ('start','year','phase','duration')}
        d['cut']=d['start']-r.prev.base.M;d['observed']=np.ones(n,bool)
        pairs={p:d for p in r.PAIRS}
        f=z[['start','year','phase','duration']].copy()
        f['row']=np.arange(n);f['cut']=d['cut'];f['last_end']=f.cut-r.prev.base.M
        f['n']=100;f['support_sha256']='f'*64
        for g in r.G:f['p'+str(g)]=1-g/100
        for g in r.prev.LEVELS:f['q'+str(g)]=g
        df=pd.concat([f.assign(pair=p,method=k) for p in r.PAIRS for k in r.METHODS],ignore_index=True)
        loss=df[['start','pair','method']].copy();loss['crps']=1.
        report={p:dict(prefix_checks=8,methods={k:dict(n2017_19=3910,observed=3910) for k in r.METHODS}) for p in r.PAIRS}
        self.assertEqual(len(r.validate_csv(df,loss,pairs,'',report)),21)
        df.loc[0,'p40']=.99
        with self.assertRaises(ValueError):r.validate_csv(df,loss,pairs,'',report)
    def test_integrated(self):
        rep,sel,d=r.analyse(*sample(),n=64)
        self.assertEqual(len(sel),3910)
        self.assertEqual(len(rep['dependence']['NY']),21)
        self.assertTrue(np.all(rep['inference']['point'][1,:4]<=rep['inference']['point'][2,:4]))
        json.dumps(r.clean(rep),allow_nan=False)
if __name__=='__main__':unittest.main(verbosity=2)
