import unittest,tempfile,copy,hashlib
from unittest.mock import patch
from types import SimpleNamespace
from pathlib import Path
import r19_2 as r
import numpy as np
import pandas as pd

def sample():
    n=1800;yr=np.repeat([2014,2015,2016,2017,2018,2019],300)
    t=np.array([pd.Timestamp(f'{y}-01-01',tz='UTC').value for y in yr])+np.tile(np.arange(300),6)*60*r.base.M
    a=np.ones(n)*4;m=np.where(yr>=2016,30.,np.nan)
    return dict(start=t,end=t+60*r.base.M,cut=t-r.base.M,cut2=t-2*r.base.M,year=yr,
        phase=np.resize(r.PHASES,n),duration=np.full(n,60),ready=np.ones(n,bool),ready2=np.ones(n,bool),
        observed=np.ones(n,bool),R=np.arange(n)%71,median=m,median2=m.copy(),atr=a,atr2=a.copy())

class Tests(unittest.TestCase):
    def test_threshold_ties(self):
        x,p,q=r.empirical([40,10,40,20])
        np.testing.assert_array_equal(p,[1,.75,.5,.5])
        np.testing.assert_array_equal(q,[10,10,20,40,40])
    def test_invalid(self):
        for x in ([],[-1],[np.nan],[np.inf]):
            with self.assertRaises(ValueError):r.empirical(x)
    def test_crps(self):
        x=np.array([1.,1.,4.,8.])
        self.assertAlmostEqual(r.crps(x,3),np.abs(x-3).mean()-np.abs(x[:,None]-x).mean()/2)
    def test_history(self):
        d=sample();it=list(r.history(d,''))
        self.assertEqual(it[0][-1],'NO_EMISSION_WARMUP')
        self.assertEqual(it[-1][-1],'LOCAL252')
        for i,b,h,m in it:
            self.assertTrue((d['end'][h]<=d['cut'][i]).all())
            self.assertTrue((d['phase'][h]==d['phase'][i]).all())
            self.assertTrue((d['year'][b]>=2016).all())
            self.assertLessEqual(len(h),252)
    def test_global(self):
        d=sample();d['observed'][d['phase']=='TK']=False
        i,b,h,m=list(r.history(d,''))[-1]
        self.assertEqual((m,len(b)),('GLOBAL500',500))
        self.assertTrue(d['observed'][b].all())
    def test_prefix_and_future(self):
        for s in ('','2'):
            d=sample();i=1581
            def call(v):
                _,b,h,_=next(x for x in r.history(v,s) if x[0]==i)
                return [x.tobytes() for _,_,(x,p,q) in r.forecast(v,s,i,b,h)]
            original=call(d)
            self.assertEqual(call({k:v[:i+1] for k,v in d.items()}),original)
            d['R'][d['end']>d['cut'+s][i]]=999
            d['median'+s][i+1:]=0
            self.assertEqual(call(d),original)
    def test_fixed_tie_and_minimum(self):
        d=sample();data={p:d for p in r.PAIRS}
        f=r.fixed(data,2017,'TK')
        self.assertEqual(f['pair'],min(r.PAIRS,key=lambda p:hashlib.sha256(f'67|2017|TK|{p}'.encode()).hexdigest()))
        d['observed'][:600]=False
        self.assertIsNone(r.fixed(data,2017,'TK')['pair'])
    def test_cutoff_strict(self):
        d=sample();d['end'][895]=r.base.embargo(2017)
        f=r.fixed({p:d for p in r.PAIRS},2017,'TK')
        self.assertEqual(f['n'],179)
    def test_missing(self):
        d=sample();d['observed'][1500]=False;d['R']=d['R'].astype(float);d['R'][1500]=np.nan
        df,s=r.build('USDJPY',d,'')
        self.assertEqual(len(df),3600)
        self.assertTrue(df[df.row==1500].crps.isna().all())
        self.assertTrue(df[df.row==1500].p40.notna().all())
        self.assertTrue((df[df.n>0].p10>=df[df.n>0].p40).all())
    def test_no_execution(self):
        with patch.object(r,'load_inputs') as load:
            with self.assertRaises(ValueError):r.run(SimpleNamespace(execute=True,authorization=None))
            load.assert_not_called()
    def test_verify_no_forecasts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=root/'source'
            with patch.object(r,'load_inputs',return_value={}),patch.object(r,'execute') as ex,patch('builtins.print'):
                r.run(SimpleNamespace(execute=False,out=root/'out',run=p,audit=p,r18_0=p,r18_1=p))
                ex.assert_not_called()
    def test_reconcile_csv(self):
        d=sample();u=d['year']>=2016
        for k in ('prior_end','last_bar_end','prior_end2','last_bar_end2'):d[k]=d['start']-60*r.base.M
        d['n_minutes']=d['duration'];q=np.tile([10.,20.,30.,40.,50.],(len(u),1))
        e=pd.DataFrame({k:v[u] for k,v in d.items()});e['pair']='EURUSD'
        e['emitted']=True;e['emitted_PRE2']=False;e['source']='B0_FROZEN'
        l=e.copy();l['resolved_at']=l.end
        for j,k in enumerate(r.LEVELS):
            for s in ('','raw_','PRE2_','PRE2_raw_'):e[s+'P'+str(k)]=np.nan if s else q[u,j]
        r.reconcile('EURUSD',d,q,e,l)
        e.loc[0,'P50']=31.
        with self.assertRaises(ValueError):r.reconcile('EURUSD',d,q,e,l)
    def test_prefix_full(self):
        d=sample();df,stats=r.build('USDJPY',d,'')
        self.assertEqual(r.verify_prefix(d,'',df),8)
        df.loc[df.n>0,'support_sha256']='invalid'
        with self.assertRaises(ValueError):r.verify_prefix(d,'',df)
    def test_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);k=next(iter(r.FILES));(p/k).write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'SHA-256'):r.table(p,k)
if __name__=='__main__': unittest.main(verbosity=2)
