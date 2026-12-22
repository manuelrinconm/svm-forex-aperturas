"""R17.4-D: one fixed incremental multitemporal preopening contrast."""
import inteligente_ST as c
import supertrend as a
import argparse,json,unittest
from pathlib import Path
import numpy as np

C_SHA='b4e94d6a58e67dd3ab47eda7a86178dc9ecfc3abb4476914504bcd631dfb47c0'
C_FEATURES_SHA='d461218877ce134e398fec611776eb34f58b8f64655951cbde82e8820074097c'
C_PRED_SHA='d8738133c6dad658866e5ce439ab5c92b5167ce9b3f4e44843d4cb0f9ca9fae1'
FRAMES=(5,15)
NAMES=['M5_sign','M5_distance_atr','M5_agreement','M15_sign','M15_distance_atr','M15_agreement']

def load_c(path,d,p50,selected,Bbase,Bpred,S):
    """Exact upstream artifact hashes, keys and cached C inputs. Refit C below."""
    e=a.archive_eval(d)
    a.src.expect(path/'features_ST_int.npz',C_FEATURES_SHA)
    a.src.expect(path/'predicciones_ST_int_OOF.npz',C_PRED_SHA)
    with np.load(path/'features_ST_int.npz',allow_pickle=False) as f:
        if any(not np.array_equal(f[k],d[k]) for k in ('start','end')) or f['feature_names'].tolist()!=c.NAMES:
            raise ValueError('C feature keys')
        wanted=set(selected.values())
        if set(f.files)!={'start','end','feature_names'}|{'grid_'+str(j) for j in wanted}:
            raise ValueError('C feature inventory')
        F={j:f['grid_'+str(j)] for j in wanted}
    for j,x in F.items():
        if x.shape!=(len(e),len(c.NAMES)) or np.isinf(x).any() or not np.array_equal(np.isfinite(x).all(1),np.isfinite(x).any(1)):
            raise ValueError('C feature shape')
        if (np.isfinite(x).all(1)&(S[:,j]==0)).any():raise ValueError('C features without state')
    with np.load(path/'predicciones_ST_int_OOF.npz',allow_pickle=False) as f:
        if any(not np.array_equal(f[k],d[k][e]) for k in ('start','end','year','phase','Y')):
            raise ValueError('C OOF keys')
        if not np.array_equal(f['goals'],a.GOALS) or not np.array_equal(f['P50'],p50[e]):
            raise ValueError('C OOF goals or C122 parity')
        if not np.allclose(f['BASE'],Bbase,rtol=0,atol=1e-9) or not np.array_equal(f['B_ST'],Bpred):
            raise ValueError('C/B OOF parity')
        p,sign,ok=f['C_ST'],f['signal'],f['available']
    if p.shape!=Bpred.shape or not np.isfinite(p).all() or ((p<0)|(p>1)).any() or ok.dtype!=np.bool_:
        raise ValueError('C OOF probabilities')
    expected_sign=np.zeros(len(e),np.int8);available=np.zeros(len(e),bool)
    for y,j in selected.items():
        k=e&(d['year']==y);expected_sign[k]=S[k,j];available[k]=np.isfinite(F[j][k]).all(1)
    if not np.array_equal(sign,expected_sign[e]) or not np.array_equal(ok,available[e]) or not np.array_equal(p[~ok],Bpred[~ok]):
        raise ValueError('C sampled sign, availability or fallback')
    return F,p

def sampled_distance(end,b,state,band,starts,tf,period=10):
    """Distance (close minus band)/Wilder ATR at last exact closed boundary.
    ATR and ST reset after a gap; state=0 or missing boundary => NaN.
    """
    result=np.full(len(starts),np.nan)
    if not len(end):return result
    if len(b)!=len(end) or len(state)!=len(end) or len(band)!=len(end) or np.any(np.diff(end)<=0):
        raise ValueError('bar shape or clock')
    target=((starts-a.M)//(tf*a.M))*(tf*a.M)
    ix=np.searchsorted(end,target);j=np.minimum(ix,len(end)-1)
    eligible=np.flatnonzero((ix<len(end))&(end[j]==target)&(state[j]!=0))
    if not len(eligible):return result
    if np.any(np.diff(ix[eligible])<0):raise ValueError('unsorted openings')
    ii=ix[eligible];runs=np.r_[0,np.flatnonzero(np.diff(end)!=tf*a.M)+1,len(end)]
    for lo,hi in zip(runs[:-1],runs[1:]):
        l,r=np.searchsorted(ii,[lo,hi])
        if l==r:continue
        p=eligible[l:r];j=ix[p]-lo
        _,h,low,close=b[lo:hi].astype(float).T
        prev=np.r_[close[0],close[:-1]]
        tr=np.maximum.reduce([h-low,np.abs(h-prev),np.abs(low-prev)])
        atr=a.src.rma(tr,period)[j]
        if (j<3*period-1).any() or not (np.isfinite(atr)&(atr>0)&np.isfinite(band[ix[p]])).all():
            raise ValueError('invalid emitted state')
        result[p]=(close[j]-band[ix[p]])/atr
    if np.isinf(result).any():raise ValueError('nonfinite distance')
    return result

def extract(t,b,d,S):
    R={}
    for tf in FRAMES:
        j=c.GRID.index((tf,10,3.))
        end,v=a.bars(t,b,tf);state,band=a.supertrend(end,v,tf,10,3.)
        sign=a.sample(end,state,d['start'],tf)
        if not np.array_equal(sign,S[:,j]):raise ValueError('B grid sign parity M'+str(tf))
        distance=sampled_distance(end,v,state,band,d['start'],tf)
        if not np.array_equal(np.isfinite(distance),sign!=0):raise ValueError('distance/state parity')
        R[tf]=(sign,distance)
        print('M'+str(tf),'ATR10 x 3','paridad',len(sign),'disponibles',int((sign!=0).sum()),flush=True)
        del end,v,state,band
    return R

def extra_features(R,sign,C_available):
    z=np.column_stack([v for tf in FRAMES for v in (R[tf][0],R[tf][1],sign*R[tf][0])]).astype(float)
    ok=C_available&(sign!=0)
    for tf in FRAMES:ok &= (R[tf][0]!=0)&np.isfinite(R[tf][1])
    z[~ok]=np.nan
    if np.isinf(z).any():raise ValueError('nonfinite extra')
    return z,ok

def fit_d(d,S,F,sel,R,Pc,sign_ref,av_ref,outer=a.YEARS):
    """C replay verified before entering. D refits same logit on nested inputs.
    D-only absent rows: standardized extras zero in train, exact C in test.
    """
    x=a.features(d);Y=d['Y'];e=d['archived']&np.isin(d['year'],outer)
    pd=np.full(Y.shape,np.nan);availability=np.zeros(len(e),bool);details={}
    for y in outer:
        tr=(d['year']<y)&(d['end']<=a.cutoff(y));te=e&(d['year']==y)
        j=sel[y];s=S[:,j];f,c_ok=c.scale_train(F[j],tr)
        if not np.array_equal(s[te],sign_ref[te]) or not np.array_equal(c_ok[te],av_ref[te]):
            raise ValueError('C replay mask')
        extra,ok=extra_features(R,s,c_ok);f2,ok2=c.scale_train(extra,tr)
        if not np.array_equal(ok,ok2):raise ValueError('D availability')
        xx=np.concatenate([x,np.broadcast_to(s[:,None,None],(len(s),4,1)),
                           np.broadcast_to(f[:,None,:],(len(s),4,len(c.NAMES))),
                           np.broadcast_to(f2[:,None,:],(len(s),4,len(NAMES)))],axis=-1)
        v=a.fit_predict(xx,Y,tr,te)
        v[~ok[te]]=Pc[te][~ok[te]]
        pd[te]=v;availability[te]=ok[te]
        details[str(y)]=dict(config_B=list(c.GRID[j]),train=int(tr.sum()),train_complete=int((tr&ok).sum()),
                             test=int(te.sum()),test_complete=int((te&ok).sum()))
        print('Año',y,details[str(y)],flush=True)
    if not np.isfinite(pd[e]).all() or not np.isnan(pd[~e]).all() or not np.array_equal(pd[e&~availability],Pc[e&~availability]):
        raise ValueError('D OOF or fallback')
    return pd,availability,details

def compare(d,base,prior,p,sign,available,details,p50):
    e=a.archive_eval(d);mask=np.broadcast_to(e[:,None],d['Y'].shape)
    def scope(m):
        z=a.metrics(base,p,d,sign,m);old=a.metrics(base,prior,d,sign,m)
        z['scores']['D']=z['scores'].pop('ST');z['scores']['C']=old['scores']['ST']
        ld,v,_=a.phase_loss(p,d['Y'],m);lc,v2,_=a.phase_loss(prior,d['Y'],m)
        if not np.array_equal(v,v2):raise ValueError('paired C/D mask')
        if min(z['valid_by_year'].values())>=100:
            z['vs_C']=a.contrast(ld,lc,d['year'][v],d['start'][v])
        return z
    full=scope(mask);gated=scope(mask&(p50[:,None]>=a.GOALS[None,:]))
    cov={str(y):float(available[e&(d['year']==y)].mean()) for y in a.YEARS}
    gates={'coverage_each_year_ge_90pct':min(cov.values())>=.90,
           'valid_each_year_ge_100':min(full['valid_by_year'].values())>=100}
    for nm in ('coin','base','C'):
        q=full.get('vs_'+nm)
        gates[nm+'_reduction_ge_1pct']=bool(q and q['reduction']>=.01)
        gates[nm+'_ci_lower_positive']=bool(q and q['ci95'][0]>0)
        gates[nm+'_4_of_5_years']=bool(q and sum(v>0 for v in q['annual'].values())>=4)
    return dict(stage='R17.4-D',status='EXPLORATORY_PASS' if all(gates.values()) else 'NO_PASS' if gates['coverage_each_year_ge_90pct'] and gates['valid_each_year_ge_100'] else 'INCONCLUSIVE_COVERAGE',
                primary='C_plus_fixed_M5_M15_preopen',features_added=NAMES,details=details,coverage=cov,all=full,c122_gated=gated,gates=gates,archive=int(e.sum()),holdout_accessed=False)

class Tests(unittest.TestCase):
    def test_distance_manual(self):
        tf=5;end=np.arange(1,81)*tf*a.M
        b=np.tile([100,101,99,100],(len(end),1));s,band=a.supertrend(end,b,tf)
        r=sampled_distance(end,b,s,band,end+a.M,tf)
        self.assertTrue(np.isnan(r[:29]).all());np.testing.assert_allclose(r[29:],-3)
    def test_clock_prefix_and_gap(self):
        tf=15;end=np.arange(1,141)*tf*a.M
        close=1000+np.cumsum(np.random.default_rng(9).integers(-8,9,len(end)))
        b=np.column_stack([close,close+2,close-2,close])
        end[70:]+=tf*a.M
        s,band=a.supertrend(end,b,tf)
        starts=end+a.M;f=sampled_distance(end,b,s,band,starts,tf)
        st,bb=a.supertrend(end[:111],b[:111],tf)
        np.testing.assert_allclose(f[:111],sampled_distance(end[:111],b[:111],st,bb,starts[:111],tf),equal_nan=True)
        self.assertTrue(np.isnan(f[70:99]).all())
        self.assertTrue(np.isfinite(f[99:]).all())
        self.assertTrue(np.isnan(sampled_distance(end,b,s,band,np.array([end[69]+tf*a.M+a.M]),tf)).all())
        # At exact end without the one-minute reserve, prior bar must be sampled.
        np.testing.assert_allclose(sampled_distance(end,b,s,band,end[40:60],tf),f[39:59])
    def test_agreement_and_absence(self):
        s=np.array([1,-1,1,1]);R={5:(np.array([1,-1,0,1]),np.array([2.,-2,np.nan,2.])),
        15:(np.array([-1,1,1,1]),np.array([-4.,4,4,4]))}
        z,ok=extra_features(R,s,np.array([1,1,1,0],bool))
        np.testing.assert_array_equal(ok,[1,1,0,0])
        np.testing.assert_allclose(z[:2],[[1,2,1,-1,-4,-1],[-1,-2,1,1,4,-1]])
        self.assertTrue(np.isnan(z[2:]).all())
    def test_train_scaling(self):
        z=np.tile(np.arange(160.)[:,None],(1,6));tr=np.arange(160)<120
        u,_=c.scale_train(z,tr);z[~tr]=1e9;v,_=c.scale_train(z,tr)
        np.testing.assert_array_equal(u[tr],v[tr])
    def test_pipeline(self):
        yr=np.repeat(np.arange(2017,2025),121);n=len(yr)
        t=np.concatenate([a.cutoff(v)+np.arange(121)*1440*a.M for v in range(2017,2025)])
        ac=np.ones(n,bool);ac[120::121]=False
        u=np.resize([1,-1],n);Y=np.repeat(np.where(u==1,1,2)[:,None],4,axis=1)
        d=dict(year=yr,start=t,end=t+a.M,phase=np.resize(a.PHASES,n),Y=Y,archived=ac)
        e=a.archive_eval(d);s=np.ones(n,np.int8);b,p=a.predict(d,s)
        j=c.GRID.index((1,10,2.));S=np.zeros((n,len(c.GRID)),np.int8);S[:,j]=s
        F=np.zeros((n,len(c.NAMES)));F[3::120]=np.nan;sel={y:j for y in a.YEARS}
        p0,pb,pc,sign,av,_=c.fit(d,S,{j:F},sel,b[e],p[e])
        R={tf:(u.copy(),u.astype(float)) for tf in FRAMES};R[5][0][5::111]=0;R[5][1][5::111]=np.nan
        pd,ok,info=fit_d(d,S,{j:F},sel,R,pc,sign,av)
        z=compare(d,p0,pc,pd,sign,ok,info,np.full(n,30.))
        self.assertEqual(z['status'],'EXPLORATORY_PASS')
        np.testing.assert_array_equal(pd[e&~ok],pc[e&~ok])
        self.assertTrue(np.isnan(pd[~e]).all())
        self.assertEqual(z['archive'],600);json.dumps(z,allow_nan=False)
    def test_no_future_training(self):
        # A synthetic held-out change in Y may affect scoring but not predictions of same fold.
        yr=np.repeat([2019,2020],150);n=len(yr);u=np.resize([1,-1],n)
        t=np.concatenate([a.cutoff(v)+np.arange(150)*a.M*1440 for v in (2019,2020)])
        d=dict(year=yr,start=t,end=t+a.M,phase=np.resize(a.PHASES,n),Y=np.repeat(np.where(u==1,1,2)[:,None],4,axis=1),archived=np.ones(n,bool))
        j=c.GRID.index((1,10,2.));S=np.ones((n,len(c.GRID)),np.int8);F={j:np.zeros((n,len(c.NAMES)))}
        R={tf:(u,np.asarray(u,float)) for tf in FRAMES};e=yr==2020
        s=np.ones(n,np.int8);av=np.ones(n,bool);pc=np.full((n,4),.5)
        v,_,_=fit_d(d,S,F,{2020:j},R,pc,s,av,outer=[2020])
        d['Y'][e]=3-d['Y'][e]
        w,_,_=fit_d(d,S,F,{2020:j},R,pc,s,av,outer=[2020])
        np.testing.assert_allclose(v,w,equal_nan=True,atol=0,rtol=0)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--self-test',action='store_true');p.add_argument('--execute',action='store_true')
    for k in ('panel','labels','forecasts','prior-b','prior-c','out'):p.add_argument('--'+k,type=Path)
    u=p.parse_args()
    a.src.expect(Path(c.__file__),C_SHA);a.src.expect(Path(a.__file__),c.A_SHA);a.src.expect(Path(a.src.__file__),a.SRC_SHA)
    if u.self_test:unittest.main(argv=['multitemporal_ST.py'],verbosity=2);return
    if not u.execute or not all((u.panel,u.labels,u.forecasts,u.prior_b,u.prior_c,u.out)) or u.out.exists():p.error('explicit --execute, paths, new out')
    d,p50=a.verify_input(u.labels,u.forecasts)
    S,Bbase,Bpred,sel=c.load_prior(u.prior_b,d,p50)
    F,Cpred=load_c(u.prior_c,d,p50,sel,Bbase,Bpred,S)
    p0,pb,pc,sign,c_av,_=c.fit(d,S,F,sel,Bbase,Bpred)
    e=a.archive_eval(d)
    err=float(np.max(np.abs(pc[e]-Cpred)))
    if err>1e-9:raise ValueError('C OOF replay parity')
    print('Paridad C OOF',int(e.sum()),'máximo error',err,flush=True)
    # Preserve the exact historical reference/fallback, not an approximately equal replay.
    pc[e]=Cpred;p0[e]=Bbase
    t,b=a.src.panel(u.panel);R=extract(t,b,d,S);del t,b
    pd,available,details=fit_d(d,S,F,sel,R,pc,sign,c_av)
    z=compare(d,p0,pc,pd,sign,available,details,p50);u.out.mkdir(parents=True)
    np.savez_compressed(u.out/'predicciones_ST_multi_OOF.npz',start=d['start'][e],end=d['end'][e],year=d['year'][e],phase=d['phase'][e],Y=d['Y'][e],goals=a.GOALS,P50=p50[e],BASE=p0[e],C_ST=pc[e],D_ST=pd[e],signal=sign[e],available=available[e])
    np.savez_compressed(u.out/'features_ST_multi.npz',start=d['start'],end=d['end'],**{f'M{tf}_{name}':v for tf in FRAMES for name,v in zip(('sign','distance_atr'),R[tf])},feature_names=np.array(NAMES))
    z.update(C_replay_max_error=err,inputs=dict(panel_report_sha256=a.src.PANEL_SHA,labels_sha256=a.B0_SHA,c122_oof_sha256=a.OOF_SHA,B_states_sha256=c.B_STATES_SHA,B_oof_sha256=c.B_PRED_SHA,C_features_sha256=C_FEATURES_SHA,C_oof_sha256=C_PRED_SHA,source_C_sha256=C_SHA,script_sha256=a.src.sha(Path(__file__))),
             output_sha256=a.src.sha(u.out/'predicciones_ST_multi_OOF.npz'),features_sha256=a.src.sha(u.out/'features_ST_multi.npz'))
    (u.out/'informe_R17_4_D.json').write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
    print(json.dumps(z,indent=2,allow_nan=False));print('Informe:',u.out/'informe_R17_4_D.json')
if __name__=='__main__':main()
