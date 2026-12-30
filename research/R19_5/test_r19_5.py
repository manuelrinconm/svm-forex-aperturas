import unittest,tempfile,json
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import r19_5 as r
import numpy as np
import pandas as pd

def sample():
    m=r.base.pre.schedule(2020,2024);m['cut']=m.start-r.base.M;n=len(m)
    rng=np.random.default_rng(67)
    ps={k:np.sort(rng.random((n,7,4)),axis=2)[:,:,::-1] for k in r.METHODS}
    y=rng.random((n,7))*70;y[::13,2]=np.nan
    f=[dict(year=a,phase=b,pair='GBPUSD') for a in r.YEARS for b in r.sel.PH]
    pw={'4':{'H1_H4':{'marginal':[[1]*4]*3,'joint_H2_H4':[1]*3},'H5':{'power_at_2pp':[1]*3}}}
    return m,ps,rng.random((n,7)),y,f,pw

def pair():
    z=r.base.pre.schedule(2016,2024);n=len(z)
    d={k:z[k].to_numpy() for k in ('start','end','year','phase','duration')}
    rng=np.random.default_rng(67)
    d.update(cut=d['start']-r.base.M,ready=np.ones(n,bool),observed=np.ones(n,bool),R=rng.uniform(1,60,n),
             atr=np.full(n,10.))
    q=np.tile([5.,10.,20.,30.,40.],(n,1))
    return d,q

class Tests(unittest.TestCase):
    def test_scope(self):
        with self.assertRaises(ValueError):r.base.embargo(2025)
        m=r.base.pre.schedule(2019,2020)
        d={k:m[k].to_numpy() for k in ('start','end','year')};d['ready']=d['observed']=np.ones(len(m),bool)
        z=r.base.train_mask(d,2020)
        self.assertTrue((d['end'][z]<r.base.embargo(2020)).all())
    def test_internal_support_L(self):
        d,q=pair();f=r.laws(d,'','L',q)
        old={k:v[d['year']<=2019] for k,v in d.items()};old['median']=q[d['year']<=2019,2]
        old,_=r.dist.build('EURUSD',old,'')
        r.parity(f,old)
        f.loc[f.n>0,'p40']=1.
        with self.assertRaises(ValueError):r.parity(f,old)
    def test_internal_support_G(self):
        d,q=pair();f=r.laws(d,'','G',q)
        old={k:v[d['year']<=2019] for k,v in d.items()}
        a=q[d['year']<=2019];old=r.oldg.distributions(old,'','EURUSD',a,a).assign(method='G')
        r.parity(f,old)
    def test_joint_identity(self):
        m,p,a,y,f,pw=sample();p['G']=p['L'].copy()
        rep,df,o=r.evaluate(m,p,a,y,f,pw,n=32)
        self.assertEqual(len(df),6525)
        np.testing.assert_allclose(rep['inference']['point'][:,4],0)
        self.assertAlmostEqual(rep['inference']['point'][0,7],1)
        self.assertFalse(rep['gates']['H5']['pass_gate'])
    def test_full_inference(self):
        m,p,a,y,f,pw=sample();rep,df,o=r.evaluate(m,p,a,y,f,pw,n=128)
        rep2,_,_=r.evaluate(m,p,a,y,f,pw,n=128)
        np.testing.assert_equal(rep['inference']['block']['4']['percentiles'],rep2['inference']['block']['4']['percentiles'])
        self.assertTrue(np.all(rep['inference']['point'][1,:5]<=rep['inference']['point'][2,:5]))
        json.dumps(r.sel.clean(rep),allow_nan=False)
    def test_missing_controls(self):
        m,p,a,y,f,pw=sample();p['G'][0,0,0]=np.nan
        with self.assertRaises(ValueError):r.evaluate(m,p,a,y,f,pw,n=8)
    def test_power_guard(self):
        m,p,a,y,f,pw=sample();pw['4']['H1_H4']['joint_H2_H4'][0]=.48
        rep,_,_=r.evaluate(m,p,a,y,f,pw,n=8)
        self.assertFalse(rep['dictamen']['L_eligible'])
        self.assertFalse(rep['dictamen']['G_eligible'])
    def test_no_permission(self):
        with self.assertRaises(ValueError):r.run(SimpleNamespace(execute=True,authorization=None))
    def test_verify(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);a=SimpleNamespace(execute=False,out=p/'o',audit=p/'a',run=p/'b',source=p/'c',r19_3=p/'d',r19_4=p/'g',r18_0=p/'e',r18_1=p/'f')
            with patch.object(r,'inputs',return_value=(None,None,{},None,None,None,{})),patch.object(r,'initialize'),patch.object(r,'expand') as fit:
                r.run(a);fit.assert_not_called()
    def test_selection_independent(self):
        m,p,a,y,f,pw=sample();_,df,_=r.evaluate(m,p,a,y,f,pw,n=8);_,df2,_=r.evaluate(m,p,a,70-y,f,pw,n=8)
        self.assertTrue(df.equals(df2))
    def test_frozen_parameters(self):
        self.assertEqual(r.base.PARAM,r.sel.prev.base.PARAM)
        self.assertEqual(r.base.Q,r.sel.prev.base.Q)
        self.assertEqual(r.base.PAIRS,r.sel.PAIRS)
if __name__=='__main__':unittest.main(verbosity=2)
