import unittest, tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import pandas as pd
import r19_4 as g
import r19_3 as s
import r19_1 as b

def sample():
    meta=b.pre.schedule(2017,2019)
    meta['cut']=meta.start-b.M
    rng=np.random.default_rng(67);n=len(meta)
    p=np.sort(rng.random((n,7,4)),axis=2)[:,:,::-1]
    l=np.sort(rng.random((n,7,4)),axis=2)[:,:,::-1]
    y=rng.random((n,7))*70;y[::13,2]=np.nan
    w=s.ranking(l[:,:,3],s.tie_order(meta.start.to_numpy()))[:,0]
    return meta,p,l,y,w

def pool_data():
    rng=np.random.default_rng(12);out={}
    for i,p in enumerate(b.PAIRS):
        n=120+i
        yrs=np.r_[np.full(n,2015),np.full(12,2016)]
        starts=np.r_[pd.date_range('2015-01-01',periods=n,freq='D',tz='UTC').asi8,
                     pd.date_range('2016-01-04',periods=12,freq='D',tz='UTC').asi8]
        d=dict(year=yrs,start=starts,end=starts+b.M,ready=np.ones(n+12,bool),
               ready2=np.ones(n+12,bool),observed=np.ones(n+12,bool),
               X=rng.random((n+12,122)),X2=rng.random((n+12,122)),atr=rng.uniform(1,10,n+12),
               atr2=rng.uniform(1,10,n+12),R=rng.uniform(1,30,n+12))
        out[p]=d
    return out

class Tests(unittest.TestCase):
    def test_weights(self):
        d=pool_data();x,y,w,c=g.pooled(d,2016)
        self.assertEqual(x.shape[1],122)
        self.assertEqual(len(y),sum(v['n'] for v in c.values()))
        j=0
        for p in b.PAIRS:
            n=c[p]['n'];self.assertAlmostEqual(w[j:j+n].sum(),len(w)/7)
            np.testing.assert_allclose(y[j:j+n],d[p]['R'][:n]/d[p]['atr'][:n]);j+=n
        d['USDJPY']['year'][0]=2020
        with self.assertRaises(ValueError):g.pooled(d,2016)
    def test_embargo(self):
        d=pool_data();d['USDJPY']['end'][0]=b.embargo(2016)
        _,_,_,c=g.pooled(d,2016)
        self.assertEqual(c['USDJPY']['n'],121)
    def test_real_synthetic_fit(self):
        d=pool_data();vals,rep=g.fold(d,2016)
        self.assertEqual(rep['fits'],5)
        for p in b.PAIRS:
            for s0 in ('','2'):
                ix,raw,q=vals[p][s0];self.assertEqual(q.shape,(12,5))
                self.assertTrue((np.diff(q,axis=1)>=0).all())
    def test_missing_and_no_filter(self):
        m,p,l,y,w=sample();p[0,0,0]=np.nan
        with self.assertRaises(ValueError):g.comparison(m,p,l,y,w,n=8)
    def test_identity(self):
        m,p,l,y,w=sample();r,df,t=g.comparison(m,l,l,y,w,n=32)
        self.assertEqual(r['discordance']['same'],len(m))
        np.testing.assert_allclose(r['inference']['point'][:,0],0)
        self.assertAlmostEqual(r['inference']['point'][0,2],1)
    def test_bootstrap(self):
        m,p,l,y,w=sample();r,df,t=g.comparison(m,p,l,y,w,n=128)
        self.assertTrue(r['inference']['point'][1,0]<=r['inference']['point'][0,0]<=r['inference']['point'][2,0])
        self.assertEqual(len(df),3910)
        r2,_,_=g.comparison(m,p,l,y,w,n=128)
        np.testing.assert_equal(r['inference']['block']['4']['percentiles'],r2['inference']['block']['4']['percentiles'])
    def test_selection_causal(self):
        m,p,l,y,w=sample();_,df,_=g.comparison(m,p,l,y,w,n=8)
        _,df2,_=g.comparison(m,p,l,70-y,w,n=8)
        self.assertTrue(df.equals(df2))
    def test_permission(self):
        with self.assertRaises(ValueError):g.run(SimpleNamespace(execute=True,authorization=None))
    def test_verify_no_fit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);a=SimpleNamespace(execute=False,out=p/'o',audit=p/'a',run=p/'b',source=p/'c',r19_3=p/'d',r18_0=p/'e',r18_1=p/'f')
            with patch.object(g,'inputs',return_value=(None,None,None,None,None,None,{})),patch.object(g,'fold') as fit:
                g.run(a);fit.assert_not_called()
    def test_distributions(self):
        z=b.pre.schedule(2016,2019);n=len(z)
        d={k:z[k].to_numpy() for k in ('start','end','year','phase','duration')}
        d.update(cut=d['start']-b.M,ready=np.ones(n,bool),observed=np.ones(n,bool),R=np.full(n,40.))
        q=np.tile([5.,10.,20.,30.,40.],(n,1));f=g.distributions(d,'','EURUSD',q,q)
        inner=f[f.year>=2017];self.assertTrue((inner.p40==1).all())
        self.assertTrue((inner.last_end<=inner.cut).all())
        v=g.metric_summary(f,d);self.assertEqual(v['n'],3910);self.assertEqual(v['CRPS'],0.)
if __name__=='__main__':unittest.main(verbosity=2)
