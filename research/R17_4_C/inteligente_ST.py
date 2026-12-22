"""R17.4-C: fixed continuous Supertrend features, B's frozen causal yearly choices."""
import supertrend as a
import argparse,json,unittest
from pathlib import Path
import numpy as np
from scipy.signal import lfilter

A_SHA='dc4fa475c75cb127f9f4603a6e72bd2fe09ff98831a00f9520d6ddc42de74c31'
B_STATES_SHA='5ae557fd31be1b7573401fde342e2247deb12f148ecef3a7c3c45b829c1056f0'
B_PRED_SHA='bbb071ba3f4b875e2e2775f15848975b343d5a96e2e3da96191d7ce21f0d02c2'
FIXED=(5,10,3.)
GRID=[FIXED]+[(tf,w,k) for tf in (1,5,15) for w in (5,10,20) for k in (1.5,2.,3.) if (tf,w,k)!=FIXED]
NAMES=['signed_distance_atr','band_slope_atr','log_age','signed_log_age','flip_fraction_20','signed_flip_fraction_20','log_atr_pips']

def load_prior(path,d,p50):
    e=a.archive_eval(d)
    a.src.expect(path/'estados_ST_grid.npz',B_STATES_SHA)
    a.src.expect(path/'predicciones_ST_opt_OOF.npz',B_PRED_SHA)
    with np.load(path/'estados_ST_grid.npz',allow_pickle=False) as f:
        if any(not np.array_equal(f[k],d[k]) for k in ('start','end')) or not np.array_equal(f['grid'],np.array(GRID)):raise ValueError('B state keys/grid')
        s=f['signals']
    if s.shape!=(len(e),len(GRID)) or not np.isin(s,[-1,0,1]).all():raise ValueError('B states')
    with np.load(path/'predicciones_ST_opt_OOF.npz',allow_pickle=False) as f:
        for k in ('start','end','year','phase','Y'):
            if not np.array_equal(f[k],d[k][e]):raise ValueError('B OOF '+k)
        if not np.array_equal(f['P50'],p50[e]) or not np.array_equal(f['goals'],a.GOALS) or not np.array_equal(f['grid'],np.array(GRID)):raise ValueError('B OOF parity')
        base,p,chosen,sign=f['BASE'],f['ST'],f['chosen'],f['signal']
    if base.shape!=(e.sum(),4) or p.shape!=base.shape or not np.isfinite(base).all() or not np.isfinite(p).all() or not ((base>=0)&(base<=1)&(p>=0)&(p<=1)).all():raise ValueError('B probs')
    if chosen.shape!=(e.sum(),) or not np.isin(chosen,np.arange(len(GRID))).all() or not np.array_equal(s[e][np.arange(e.sum()),chosen],sign):raise ValueError('B selected states')
    sel={}
    for y in a.YEARS:
        j=np.unique(chosen[d['year'][e]==y])
        if len(j)!=1:raise ValueError('one B config per year')
        sel[y]=int(j[0])
    return s,base,p,sel

def sample_features(end,b,st,band,starts,tf,period):
    """At phase opening reserve one minute. All calculations within consecutive run.
    Age measured since first available emitted state or last change. Require 21
    consecutive emitted states for 20-transition flip window. Slope zero on flip.
    """
    X=np.full((len(starts),len(NAMES)),np.nan)
    if not len(end):return X
    if len(st)!=len(end) or len(b)!=len(end) or np.any(np.diff(end)<=0):raise ValueError('clock')
    target=((starts-a.M)//(tf*a.M))*(tf*a.M)
    ix=np.searchsorted(end,target);ix0=np.minimum(ix,len(end)-1)
    eligible=np.flatnonzero((ix<len(end))&(end[ix0]==target)&(st[ix0]!=0))
    if not len(eligible):return X
    gap=np.r_[0,np.flatnonzero(np.diff(end)!=tf*a.M)+1,len(end)]
    ii=ix[eligible]
    # starts are sorted (verified B0E); search ranges by complete-bar index.
    if np.any(np.diff(ii)<0):raise ValueError('unsorted starts')
    for lo,hi in zip(gap[:-1],gap[1:]):
        p,q=np.searchsorted(ii,[lo,hi])
        if p==q:continue
        g=eligible[p:q];j=ix[g]-lo
        _,h,l,c=b[lo:hi].astype(float).T;w=st[lo:hi];bb=band[lo:hi]
        # At all chosen times, latest 21 states must be available.
        z=np.arange(len(w));start_age=np.maximum.accumulate(np.where(np.r_[True,w[1:]!=w[:-1]],z,0))
        age=z-start_age+1
        flips=np.r_[False,(w[1:]!=w[:-1])&(w[1:]!=0)&(w[:-1]!=0)]
        cflip=np.cumsum(flips)
        missing=np.cumsum(w==0)
        ready=j>=20
        g=g[ready];j=j[ready]
        if not len(j):continue
        miss=missing[j]-np.where(j>=21,missing[np.maximum(j-21,0)],0)
        ready=miss==0;g=g[ready];j=j[ready]
        if not len(j):continue
        prev=np.r_[c[0],c[:-1]]
        tr=np.maximum.reduce([h-l,np.abs(h-prev),np.abs(l-prev)])
        atr=np.empty(len(c));atr[:period-1]=np.nan
        seed=tr[:period].mean();atr[period-1]=seed
        if len(c)>period:atr[period:],_=lfilter([1/period],[1,-(1-1/period)],tr[period:],zi=[(1-1/period)*seed])
        ar=atr[j]
        if not np.isfinite(ar).all() or (ar<=0).any() or not np.isfinite(bb[j]).all():raise ValueError('ATR/band')
        ds=(c[j]-bb[j])/ar
        slope=np.where(w[j]==w[j-1],(bb[j]-bb[j-1])/ar,0.)
        ag=np.log1p(age[j]);fl=(cflip[j]-cflip[j-20])/20.
        X[g]=np.column_stack([ds,slope,ag,w[j]*ag,fl,w[j]*fl,np.log(ar/10.)])
    if np.isinf(X).any():raise ValueError('nonfinite features')
    return X

def extract(t,b,d,S,selected):
    result={}
    for tf in a.TFS:
        js=[j for j in sorted(set(selected.values())) if GRID[j][0]==tf]
        if not js:continue
        e,v=a.bars(t,b,tf)
        for j in js:
            f,w,k=GRID[j];s,band=a.supertrend(e,v,tf,w,k)
            z=a.sample(e,s,d['start'],tf)
            if not np.array_equal(z,S[:,j]):raise ValueError('B sign replay parity')
            x=sample_features(e,v,s,band,d['start'],tf,w)
            if not np.array_equal(np.isfinite(x).all(1),np.isfinite(x).any(1)):raise ValueError('partial features')
            result[j]=x
            print('Configuración B',GRID[j],'paridad',len(z),'features completas',int(np.isfinite(x).all(1).sum()),flush=True)
        del e,v
    return result

def scale_train(F,tr):
    ok=np.isfinite(F).all(1)
    k=tr&ok
    if k.sum()<100:raise ValueError('insufficient train features')
    mu=F[k].mean(0);sd=F[k].std(0);sd=np.where(sd>1e-12,sd,1.)
    out=np.zeros_like(F)
    out[ok]=np.clip((F[ok]-mu)/sd,-8,8)
    return out,ok

def fit(d,S,F,sel,Bbase,Bpred,outer=a.YEARS):
    x=a.features(d);Y=d['Y'];p0=np.full(Y.shape,np.nan);p1=p0.copy();pb=p0.copy();sign=np.zeros(len(d['year']),np.int8);available=np.zeros(len(sign),bool)
    e=d['archived']&np.isin(d['year'],outer);pb[e]=Bpred;ref=np.full(Y.shape,np.nan);ref[e]=Bbase
    details={}
    for y in outer:
        tr=(d['year']<y)&(d['end']<=a.cutoff(y));te=e&(d['year']==y)
        j=sel[y];s=S[:,j];f,ok=scale_train(F[j],tr)
        sign[te]=s[te];available[te]=ok[te]
        base=a.fit_predict(x,Y,tr,te)
        if not np.allclose(base,ref[te],rtol=0,atol=1e-9):raise ValueError('B BASE replay')
        xx=np.concatenate([x,np.broadcast_to(s[:,None,None],(len(s),4,1))],axis=-1)
        p=a.fit_predict(xx,Y,tr,te);p[s[te]==0]=base[s[te]==0]
        if not np.allclose(p,pb[te],rtol=0,atol=1e-9):raise ValueError('B sign model replay')
        xxx=np.concatenate([xx,np.broadcast_to(f[:,None,:],(len(s),4,len(NAMES)))],axis=-1)
        v=a.fit_predict(xxx,Y,tr,te)
        v[~ok[te]]=p[~ok[te]]
        p0[te]=base;p1[te]=v
        details[str(y)]=dict(config=list(GRID[j]),train=int(tr.sum()),train_complete=int((tr&ok).sum()),test=int(te.sum()),test_complete=int((te&ok).sum()))
        print('Año',y,details[str(y)],flush=True)
    if not np.isfinite(p1[e]).all() or np.isfinite(p1[~e]).any():raise ValueError('OOF')
    return p0,pb,p1,sign,available,details

def report(d,p0,pb,p1,sign,available,details,p50):
    e=a.archive_eval(d);mask=np.broadcast_to(e[:,None],d['Y'].shape)
    full=a.metrics(p0,p1,d,sign,mask);gated=a.metrics(p0,p1,d,sign,mask&(p50[:,None]>=a.GOALS[None,:]))
    loss,ok,_=a.phase_loss(p1,d['Y'],mask);prior,ok2,_=a.phase_loss(pb,d['Y'],mask)
    if not np.array_equal(ok,ok2):raise ValueError('B paired')
    v=a.contrast(loss,prior,d['year'][ok],d['start'][ok])
    cov={str(y):float(available[e&(d['year']==y)].mean()) for y in a.YEARS}
    gates={'coverage_each_year_ge_90pct':min(cov.values())>=.90,'valid_each_year_ge_100':min(full['valid_by_year'].values())>=100}
    for nm,z in [('coin',full.get('vs_coin')),('base',full.get('vs_base')),('B_sign',v)]:
        gates[nm+'_reduction_ge_1pct']=bool(z and z['reduction']>=.01)
        gates[nm+'_ci_lower_positive']=bool(z and z['ci95'][0]>0)
        gates[nm+'_4_of_5_years']=bool(z and sum(q>0 for q in z['annual'].values())>=4)
    return dict(stage='R17.4-C',status='EXPLORATORY_PASS' if all(gates.values()) else 'NO_PASS' if gates['coverage_each_year_ge_90pct'] and gates['valid_each_year_ge_100'] else 'INCONCLUSIVE_COVERAGE',
                primary='B_frozen_config_plus_7_continuous_features_preopen',features=NAMES,details=details,coverage=cov,all=full,c122_gated=gated,vs_B_sign=v,gates=gates,archive=int(e.sum()),holdout_accessed=False)

class Tests(unittest.TestCase):
    def test_feature_prefix(self):
        e=np.arange(1,201)*a.M;c=1000+np.cumsum(np.random.default_rng(22).integers(-8,9,len(e)));b=np.column_stack([c,c+3,c-3,c])
        s,band=a.supertrend(e,b,1);x=sample_features(e,b,s,band,e,1,10)
        s0,bb=a.supertrend(e[:140],b[:140],1);y=sample_features(e[:140],b[:140],s0,bb,e[:140],1,10)
        np.testing.assert_allclose(x[:140],y,equal_nan=True)
        self.assertTrue(np.isfinite(x[-1]).all())
    def test_gap_and_lag(self):
        e=np.arange(1,141)*a.M;c=np.arange(len(e))*3+1000;b=np.column_stack([c,c+1,c-1,c]);e[70:]+=a.M
        s,band=a.supertrend(e,b,1);x=sample_features(e,b,s,band,e,1,10)
        self.assertTrue(np.isnan(x[70:120]).all())
        self.assertTrue(np.isfinite(x[121:]).all())
        self.assertTrue(np.isnan(x[:50]).all())
        self.assertTrue((x[51:70,0]>0).all())
    def test_flip_age_window(self):
        end=np.arange(1,101)*a.M;c=np.ones(100)*1000.;b=np.column_stack([c,c+1,c-1,c])
        st=np.ones(100,np.int8);st[50:]=-1;band=np.where(st==1,990.,1010.)
        x=sample_features(end,b,st,band,end,1,10)
        self.assertAlmostEqual(x[51,4],.05);self.assertAlmostEqual(x[51,2],np.log1p(1));self.assertEqual(x[51,1],0)
        self.assertEqual(x[71,4],0.)
    def test_scaling_past(self):
        F=np.tile(np.arange(150)[:,None],(1,len(NAMES))).astype(float);tr=np.arange(len(F))<120
        v,ok=scale_train(F,tr);F[~tr]+=10000;z,_=scale_train(F,tr)
        np.testing.assert_allclose(v[tr],z[tr]);self.assertTrue((abs(z)<=8).all())
    def test_e2e(self):
        yr=np.repeat(np.arange(2017,2025),121);n=len(yr);t=np.concatenate([a.cutoff(v)+np.arange(121)*1440*a.M for v in range(2017,2025)])
        ac=np.ones(n,bool);ac[120::121]=False
        u=np.resize([1,-1],n);Y=np.repeat(np.where(u==1,1,2)[:,None],4,axis=1)
        d=dict(year=yr,start=t,end=t+a.M,phase=np.resize(a.PHASES,n),Y=Y,archived=ac)
        e=a.archive_eval(d);s=np.ones(n,np.int8);b,p=a.predict(d,s)
        F=np.zeros((n,len(NAMES)));F[:,0]=u;F[5::100]=np.nan
        p0,pb,p1,sign,avail,details=fit(d,s[:,None],{0:F},{y:0 for y in a.YEARS},b[e],p[e])
        z=report(d,p0,pb,p1,sign,avail,details,np.full(n,30.))
        self.assertEqual(z['status'],'EXPLORATORY_PASS')
        self.assertTrue(np.array_equal(p1[e&~avail],pb[e&~avail]))
        self.assertTrue(np.isnan(p1[~e]).all());json.dumps(z,allow_nan=False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--execute',action='store_true')
    for k in ('panel','labels','forecasts','prior','out'):p.add_argument('--'+k,type=Path)
    u=p.parse_args()
    a.src.expect(Path(a.__file__),A_SHA);a.src.expect(Path(a.src.__file__),a.SRC_SHA)
    if u.self_test:unittest.main(argv=['inteligente_ST.py'],verbosity=2);return
    if not u.execute or not all((u.panel,u.labels,u.forecasts,u.prior,u.out)) or u.out.exists():p.error('explicit --execute, paths, new out')
    d,p50=a.verify_input(u.labels,u.forecasts);s,b0,b1,sel=load_prior(u.prior,d,p50)
    t,b=a.src.panel(u.panel);f=extract(t,b,d,s,sel);del t,b
    p0,pb,p1,sign,av,details=fit(d,s,f,sel,b0,b1)
    z=report(d,p0,pb,p1,sign,av,details,p50);u.out.mkdir(parents=True)
    e=a.archive_eval(d)
    np.savez_compressed(u.out/'predicciones_ST_int_OOF.npz',start=d['start'][e],end=d['end'][e],year=d['year'][e],phase=d['phase'][e],Y=d['Y'][e],goals=a.GOALS,P50=p50[e],BASE=p0[e],B_ST=pb[e],C_ST=p1[e],signal=sign[e],available=av[e])
    np.savez_compressed(u.out/'features_ST_int.npz',start=d['start'],end=d['end'],feature_names=np.array(NAMES),**{'grid_'+str(j):v for j,v in f.items()})
    z.update(inputs=dict(panel_report_sha256=a.src.PANEL_SHA,labels_sha256=a.B0_SHA,c122_oof_sha256=a.OOF_SHA,prior_states_sha256=B_STATES_SHA,prior_oof_sha256=B_PRED_SHA,source_A_sha256=A_SHA,script_sha256=a.src.sha(Path(__file__))),
             output_sha256=a.src.sha(u.out/'predicciones_ST_int_OOF.npz'),features_sha256=a.src.sha(u.out/'features_ST_int.npz'))
    (u.out/'informe_R17_4_C.json').write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
    print(json.dumps(z,indent=2,allow_nan=False));print('Informe:',u.out/'informe_R17_4_C.json')
if __name__=='__main__':main()
