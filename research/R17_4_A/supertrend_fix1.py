"""R17.4-A fixed preopening Supertrend, 10/3, retrospective only."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,csv,gzip,hashlib,json,unittest
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from scipy.signal import lfilter
import ampliar_C122 as src

M=60_000_000_000
YEARS=list(range(2020,2025))
TFS=[1,5,15]
GOALS=np.array([10,20,30,40])
PHASES=['TK','TK+LD','LD','LD+NY','NY']
B0_SHA='e134a158574892f4639e669bcafcb630b1d234c9baa457f781521bdab5361782'
OOF_SHA='638ed73e8cc978893a8134185ffea26d7e926ad2d037815efe3a4a18c837f279'
SRC_SHA='7209d005a55703de0be3f56d1d424bfadb0463f3c97102e35f3bcda4ad36314d'
EXPECTED_PINBALL=3.48682551224936
Q=np.array([.1,.25,.5,.75,.9])

def cutoff(y): return pd.Timestamp(f'{y}-01-01',tz='UTC').value

def archive_eval(d):
    return d['archived']&(d['year']>=2020)&(d['year']<=2024)

def verify_input(path,forecasts):
    src.expect(path,B0_SHA);src.expect(forecasts,OOF_SHA)
    with np.load(path,allow_pickle=False) as f:
        d={k:f[k] for k in ('Y','start','end','year','phase','duration','R','archived','goals','labels')}
    n=len(d['start'])
    if n!=24262 or d['Y'].shape!=(n,4) or not np.isin(d['Y'],[0,1,2,3]).all():raise ValueError('B0E shape or labels')
    if not np.array_equal(d['goals'],GOALS) or d['labels'].tolist()!=['NONE','UP','DOWN','AMBIGUOUS']:raise ValueError('B0E labels')
    if not np.isin(d['phase'],PHASES).all() or not np.isin(d['year'],range(2006,2025)).all() or np.any(np.diff(d['start'])<=0):raise ValueError('B0E phase or year')
    if np.any(d['end']<=d['start']) or np.any(d['end'][:-1]>d['start'][1:]) or not np.array_equal(d['end']-d['start'],d['duration']*M):raise ValueError('B0E intervals')
    if d['archived'].shape!=(n,) or d['archived'].dtype!=np.bool_:raise ValueError('B0E archive mask')
    e=archive_eval(d)
    if e.sum()!=6449 or d['archived'].sum()!=11237:raise ValueError('B0E archive')
    print('Fases 2020–24 totales:',int((d['year']>=2020).sum()),'archivadas:',int(e.sum()),'adicionales excluidas del test:',int(((d['year']>=2020)&~d['archived']).sum()),flush=True)
    ixs=np.flatnonzero(e);keys={(int(d['start'][i]),int(d['end'][i])):i for i in ixs}
    q=np.full((n,5),np.nan)
    with gzip.open(forecasts,'rt',newline='') as f:
        for row in csv.DictReader(f):
            if row['model']!='C122_2006':continue
            i=keys[(int(row['start']),int(row['end']))]
            z=np.array([float(row[x]) for x in ('P10','P25','P50','P75','P90')])
            if np.isfinite(q[i]).any() or int(row['year'])!=d['year'][i] or not np.isfinite(z).all() or (z<0).any() or (np.diff(z)<0).any():raise ValueError('C122 OOF')
            q[i]=z
    if not np.isfinite(q[e]).all():raise ValueError('C122 OOF missing')
    er=d['R'][e,None]-q[e]
    if not np.isclose(np.maximum(Q*er,(Q-1)*er).mean(),EXPECTED_PINBALL,rtol=0,atol=1e-9):raise ValueError('C122 pinball parity')
    return d,q[:,2]

def bars(t,b,tf):
    if tf==1:return t+M,b
    idx=np.flatnonzero(t%(tf*M)==0)
    idx=idx[idx+tf<=len(t)]
    idx=idx[t[idx+tf-1]-t[idx]==(tf-1)*M]
    # Input clock strictly increasing and integral minutes, so endpoints imply continuity.
    z=b[idx[:,None]+np.arange(tf)]
    return t[idx]+tf*M,np.column_stack([z[:,0,0],z[:,:,1].max(1),z[:,:,2].min(1),z[:,-1,3]])

def supertrend(end,b,tf,period=10,mult=3.):
    """Wilder seed SMA; reset on gap. State -1/+1; zero unavailable.
    First state down per convention; warmup 3*period complete consecutive bars.
    """
    n=len(end);state=np.zeros(n,np.int8);band=np.full(n,np.nan)
    if n==0:return state,band
    if len(b)!=n or np.any(np.diff(end)<=0):raise ValueError('bar clock')
    runs=np.r_[0,np.flatnonzero(np.diff(end)!=tf*M)+1,n]
    for a,z in zip(runs[:-1],runs[1:]):
        if z-a<3*period:continue
        _,h,l,c=b[a:z].astype(float).T
        prev=np.r_[c[0],c[:-1]]
        tr=np.maximum.reduce([h-l,np.abs(h-prev),np.abs(l-prev)])
        atr=np.empty(len(c));atr[:period-1]=np.nan
        seed=tr[:period].mean();atr[period-1]=seed
        if len(c)>period:atr[period:],_=lfilter([1/period],[1,-(1-1/period)],tr[period:],zi=[(1-1/period)*seed])
        bu=(h+l)*.5+mult*atr;bl=(h+l)*.5-mult*atr
        j=period-1;u=float(bu[j]);v=float(bl[j]);s=-1
        # At seed the direction is down; it is not emitted during warmup.
        for j in range(period,len(c)):
            pu,pv=u,v
            x=float(c[j]);old=float(c[j-1])
            u=float(bu[j]) if bu[j]<pu or old>pu else pu
            v=float(bl[j]) if bl[j]>pv or old<pv else pv
            s=(1 if x>u else -1) if s==-1 else (-1 if x<v else 1)
            if j>=3*period-1 and atr[j]>0:
                state[a+j]=s;band[a+j]=v if s==1 else u
    return state,band

def sample(end,state,starts,tf):
    # At t0, use latest complete bar no later than t0 minus 1 minute,
    # enforce expected exact boundary; avoid stale fallback.
    target=((starts-M)//(tf*M))*(tf*M)
    j=np.searchsorted(end,target);ok=j<len(end)
    q=np.minimum(j,max(0,len(end)-1))
    if not len(end):return np.zeros(len(starts),np.int8)
    ok &= end[q]==target
    ans=np.zeros(len(starts),np.int8);ans[ok]=state[q[ok]]
    return ans

def replay(t,b,d):
    for i,(s,e) in enumerate(zip(d['start'],d['end'])):
        j,k=np.searchsorted(t,[s,e]);n=int(d['duration'][i])
        if k-j!=n or t[j]!=s or t[k-1]!=e-M or np.any(np.diff(t[j:k])!=M):raise ValueError('phase continuity')
        if not np.isclose((b[j:k,1].max()-b[j:k,2].min())/10,d['R'][i],rtol=0,atol=1e-9):raise ValueError('phase range parity')
    print('Paridad de fases:',len(d['start']),flush=True)
    ss=[]
    for tf in TFS:
        e,v=bars(t,b,tf);s,_=supertrend(e,v,tf)
        ans=sample(e,s,d['start'],tf)
        ss.append(ans)
        print('M'+str(tf),'barras',len(e),'fases con señal',int((ans!=0).sum()),flush=True)
    return np.stack(ss,1)

def features(d):
    n=len(d['year'])
    p=np.stack([d['phase']==x for x in PHASES],1).astype(float)
    return np.concatenate([np.repeat(p[:,None,:],4,axis=1),np.broadcast_to(np.eye(4),(n,4,4))],axis=2)

def fit_predict(x,Y,tr,te):
    use=tr[:,None]&np.isin(Y,[1,2])
    weights=np.broadcast_to(1/np.maximum(1,use.sum(1))[:,None],Y.shape)
    z=(Y[use]==1).astype(int)
    if len(z)<100 or len(np.unique(z))!=2:raise ValueError('insufficient labels')
    model=LogisticRegression(C=1,solver='lbfgs',max_iter=500,tol=1e-8)
    model.fit(x[use],z,sample_weight=weights[use])
    if int(model.n_iter_[0])>=500:raise ValueError('logistic max_iter')
    return model.predict_proba(x[te].reshape(-1,x.shape[-1]))[:,1].reshape(-1,4)

def predict(d,s):
    x=features(d);Z=np.broadcast_to(s[:,None,None],(len(s),4,1)).astype(float)
    xx=np.concatenate([x,Z],axis=-1);Y=d['Y'];p0=np.full(Y.shape,np.nan);p1=p0.copy()
    for y in YEARS:
        tr=(d['year']<y)&(d['end']<=cutoff(y));te=archive_eval(d)&(d['year']==y)
        p0[te]=fit_predict(x,Y,tr,te);p1[te]=fit_predict(xx,Y,tr,te)
        # For phases with no signal, use exact baseline, not a stale indicator.
        missing=te&(s==0);p1[missing]=p0[missing]
        print('  año',y,'train',int(tr.sum()),'test',int(te.sum()),flush=True)
    return p0,p1

def phase_loss(p,Y,mask):
    use=mask&np.isin(Y,[1,2]);ok=use.any(1)
    error=np.where(use,(p-(Y==1))**2,0.)
    return error.sum(1)[ok]/use.sum(1)[ok],ok,use

def contrast(a,b,yr,start):
    if not (np.isfinite(a).all() and np.isfinite(b).all()) or not len(a) or b.mean()<=0:raise ValueError('losses')
    rng=np.random.default_rng(173);N=10000;num=np.zeros(N);den=num.copy()
    annual={}
    for y in YEARS:
        m=yr==y
        if m.sum()<100 or b[m].mean()<=0:raise ValueError('annual valid sample')
        annual[str(y)]=float(1-a[m].mean()/b[m].mean())
        w=((start[m]-cutoff(y))//(7*1440*M)).astype(int)
        nweek=int((cutoff(y+1)-cutoff(y)-1)//(7*1440*M)+1)
        if w.min()<0 or w.max()>=nweek:raise ValueError('weekly index')
        aa=np.bincount(w,weights=a[m],minlength=nweek)
        bb=np.bincount(w,weights=b[m],minlength=nweek)
        j=((rng.integers(0,nweek,size=(N,(nweek+3)//4,1))+np.arange(4))%nweek).reshape(N,-1)[:,:nweek]
        num+=aa[j].sum(1);den+=bb[j].sum(1)
    if np.any(den<=0):raise ValueError('bootstrap denom')
    return dict(reduction=float(1-a.mean()/b.mean()),ci95=np.quantile(1-num/den,[.025,.975]).tolist(),annual=annual)

def metrics(p0,p1,d,s,mask):
    Y=d['Y'];a,ok,use=phase_loss(p1,Y,mask);b,ok0,_=phase_loss(p0,Y,mask)
    if not np.array_equal(ok,ok0):raise ValueError('paired masks')
    n=len(a);counts={str(y):int((ok&(d['year']==y)).sum()) for y in YEARS}
    power=min(counts.values())>=100
    scores={}
    for name,p in [('BASE',p0),('ST',p1)]:
        z=p[use];y=(Y[use]==1).astype(int)
        scores[name]=dict(brier=float((b if name=='BASE' else a).mean()) if n else None,
                          accuracy=float(((z>=.5)==y).mean()) if len(y) else None,
                          log_loss=float(-np.mean(y*np.log(np.clip(z,1e-9,1))+(1-y)*np.log(np.clip(1-z,1e-9,1)))) if len(y) else None)
    # Traditional continuation/reversal only where state exists; descriptive.
    sig=use&(s[:,None]!=0);hit=(s[:,None]>0)==(Y==1)
    known=mask&(Y!=3);valid=use
    by_goal={}
    for j,g in enumerate(GOALS):
        k=int(known[:,j].sum());v=int(valid[:,j].sum());hits=int((valid[:,j]&((p1[:,j]>=.5)==(Y[:,j]==1))).sum())
        by_goal[str(g)]=dict(known=k,valid=v,hits=hits,chosen_hit_rate=hits/k if k else None)
    z=dict(valid_phases=n,valid_by_year=counts,valid_rows=int(use.sum()),scores=scores,
           raw_direction_accuracy=float(hit[sig].mean()) if sig.any() else None,
           raw_direction_rows=int(sig.sum()),chosen_hit_by_goal=by_goal)
    if power:
        z['vs_coin']=contrast(a,np.full(n,.25),d['year'][ok],d['start'][ok])
        z['vs_base']=contrast(a,b,d['year'][ok],d['start'][ok])
    return z

def evaluate(d,S,p50):
    e=archive_eval(d);mask=np.broadcast_to(e[:,None],d['Y'].shape)
    selected=mask&(p50[:,None]>=GOALS[None,:]);result={};archive=np.flatnonzero(e)
    preds={}
    for j,tf in enumerate(TFS):
        print('Modelo M'+str(tf),flush=True)
        s=S[:,j];p0,p1=predict(d,s)
        cov={str(y):float((s[e&(d['year']==y)]!=0).mean()) for y in YEARS}
        full=metrics(p0,p1,d,s,mask);gated=metrics(p0,p1,d,s,selected)
        gates={'coverage_each_year_ge_90pct':min(cov.values())>=.90,
               'valid_each_year_ge_100':min(full['valid_by_year'].values())>=100}
        for comp in ['coin','base']:
            v=full.get('vs_'+comp)
            gates[comp+'_reduction_ge_1pct']=bool(v and v['reduction']>=.01)
            gates[comp+'_ci_lower_positive']=bool(v and v['ci95'][0]>0)
            gates[comp+'_4_of_5_years']=bool(v and sum(q>0 for q in v['annual'].values())>=4)
        result['M'+str(tf)]=dict(coverage=cov,all=full,c122_gated=gated,gates=gates,
                                status='EXPLORATORY_PASS' if all(gates.values()) else 'NO_PASS' if gates['coverage_each_year_ge_90pct'] and gates['valid_each_year_ge_100'] else 'INCONCLUSIVE_COVERAGE',
                                role='PRIMARY' if tf==5 else 'DESCRIPTIVE')
        preds['M'+str(tf)+'_base']=p0[archive];preds['M'+str(tf)+'_st']=p1[archive]
        print('  Brier dirección',full['scores'],'gates',gates,flush=True)
    return result,preds

class Tests(unittest.TestCase):
    def test_bars_and_gap(self):
        t=np.arange(30)*M;b=np.tile([100,101,99,100],(30,1))
        e,v=bars(np.delete(t,7),np.delete(b,7,axis=0),5)
        self.assertEqual(e.tolist(),[5*M,15*M,20*M,25*M,30*M])
        self.assertTrue(np.all(v==b[0]))
    def test_direction_and_warmup(self):
        e=np.arange(1,101)*M;c=np.arange(100)*3+1000
        b=np.column_stack([c,c+1,c-1,c])
        s,band=supertrend(e,b,1)
        self.assertTrue(np.all(s[:29]==0));self.assertTrue(np.all(s[29:]==1));self.assertTrue(np.all(band[29:]<c[29:]))
        b=np.column_stack([-c,-c+1,-c-1,-c]);s,band=supertrend(e,b,1)
        self.assertTrue(np.all(s[29:]==-1));self.assertTrue(np.all(band[29:]>-c[29:]))
    def test_prefix_and_reset(self):
        e=np.arange(1,101)*M;c=1000+np.cumsum(np.random.default_rng(7).integers(-5,6,100))
        b=np.column_stack([c,c+2,c-2,c])
        a,z=supertrend(e,b,1);s,band=supertrend(e[:55],b[:55],1)
        np.testing.assert_array_equal(a[:55],s);np.testing.assert_allclose(z[:55],band,equal_nan=True)
        e[55:]+=M;s,_=supertrend(e,b,1);self.assertTrue((s[55:84]==0).all())
    def test_sampling_causal(self):
        end=np.arange(1,10)*5*M;s=np.array([1,-1,1,1,-1,1,-1,1,-1])
        np.testing.assert_array_equal(sample(end,s,np.array([10,11,12,20])*M,5),[1,-1,-1,1])
        np.testing.assert_array_equal(sample(np.delete(end,1),np.delete(s,1),np.array([11])*M,5),[0])
    def test_phase_and_bootstrap(self):
        y=np.array([[1,0,2,3],[0,0,0,0],[1,1,1,2]])
        a,ok,use=phase_loss(np.full(y.shape,.5),y,np.ones_like(y,bool))
        np.testing.assert_allclose(a,[.25,.25]);np.testing.assert_array_equal(ok,[1,0,1])
        yr=np.repeat(YEARS,120);t=np.concatenate([cutoff(v)+np.arange(120)*1440*M for v in YEARS])
        c=contrast(np.ones(len(yr))*.2,np.ones(len(yr))*.25,yr,t)
        self.assertAlmostEqual(c['reduction'],.2);np.testing.assert_allclose(c['ci95'],[.2,.2])
    def test_fit_pipeline(self):
        yr=np.repeat(np.arange(2017,2025),120);n=len(yr);s=np.tile([1,-1,0],n//3)
        t=np.concatenate([cutoff(v)+np.arange(120)*1440*M for v in range(2017,2025)])
        y=np.repeat(np.where(s==1,1,2)[:,None],4,axis=1)
        d=dict(year=yr,start=t,end=t+M,phase=np.resize(PHASES,n),Y=y,archived=np.ones(n,bool))
        b,p=predict(d,s)
        e=yr>=2020;self.assertTrue(np.isfinite(p[e]).all());self.assertTrue(np.isnan(p[~e]).all())
        self.assertTrue(np.array_equal(b[e&(s==0)],p[e&(s==0)]))
        self.assertLess(np.mean((p[e]-(y[e]==1))**2),np.mean((b[e]-(y[e]==1))**2))
    def test_evaluate_complete(self):
        yr=np.repeat(np.arange(2017,2025),120);n=len(yr);s=np.tile([1,-1],n//2)
        t=np.concatenate([cutoff(v)+np.arange(120)*1440*M for v in range(2017,2025)])
        Y=np.repeat(np.where(s==1,1,2)[:,None],4,axis=1)
        d=dict(year=yr,start=t,end=t+M,phase=np.resize(PHASES,n),Y=Y,archived=np.ones(n,bool))
        result,pred=evaluate(d,np.repeat(s[:,None],3,axis=1),np.full(n,30.))
        self.assertEqual(result['M5']['status'],'EXPLORATORY_PASS')
        self.assertEqual(result['M1']['role'],'DESCRIPTIVE')
        self.assertEqual(pred['M5_st'].shape,(600,4))
        self.assertEqual(result['M5']['c122_gated']['chosen_hit_by_goal']['40']['known'],0)
        json.dumps(result,allow_nan=False)
    def test_archive_extra_rows(self):
        yr=np.repeat(np.arange(2017,2025),121);n=len(yr)
        t=np.concatenate([cutoff(v)+np.arange(121)*1440*M for v in range(2017,2025)])
        a=np.ones(n,bool);a[120::121]=False
        s=np.resize([1,-1],n)
        Y=np.repeat(np.where(s==1,1,2)[:,None],4,axis=1)
        d=dict(year=yr,start=t,end=t+M,phase=np.resize(PHASES,n),Y=Y,archived=a)
        e=archive_eval(d);self.assertEqual(e.sum(),600)
        self.assertEqual(((yr>=2020)&~a).sum(),5)
        b,p=predict(d,s)
        self.assertTrue(np.isfinite(p[e]).all())
        self.assertTrue(np.isnan(b[~e]).all());self.assertTrue(np.isnan(p[~e]).all())
        r,pr=evaluate(d,np.repeat(s[:,None],3,axis=1),np.full(n,30.))
        self.assertEqual(pr['M5_st'].shape,(600,4))
        self.assertEqual(r['M5']['all']['valid_phases'],600)
        self.assertEqual(len(d['start'][e]),len(pr['M5_st']))
    def test_strict_tie(self):
        e=np.arange(1,101)*M;b=np.tile([100,101,99,100],(100,1))
        s,band=supertrend(e,b,1)
        self.assertTrue(np.all(s[29:]==-1));np.testing.assert_allclose(band[29:],106)

def main():
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--execute',action='store_true')
    for k in ('panel','labels','forecasts','out'):p.add_argument('--'+k,type=Path)
    a=p.parse_args();src.expect(Path(src.__file__),SRC_SHA)
    if a.self_test:unittest.main(argv=['supertrend.py'],verbosity=2);return
    if not a.execute or not all((a.panel,a.labels,a.forecasts,a.out)) or a.out.exists():p.error('explicit --execute, paths and new out')
    d,p50=verify_input(a.labels,a.forecasts);t,b=src.panel(a.panel)
    s=replay(t,b,d);del t,b
    r,preds=evaluate(d,s,p50)
    a.out.mkdir(parents=True)
    ev=archive_eval(d)
    np.savez_compressed(a.out/'predicciones_ST_OOF.npz',start=d['start'][ev],end=d['end'][ev],year=d['year'][ev],phase=d['phase'][ev],Y=d['Y'][ev],goals=GOALS,signals=s[ev],P50=p50[ev],**preds)
    np.savez_compressed(a.out/'estados_ST.npz',start=d['start'],end=d['end'],signals=s,tfs=TFS)
    out=dict(stage='R17.4-A',status=r['M5']['status'],primary='M5_ATR10_x3_PREOPEN',phases=len(d['start']),archive=int(ev.sum()),
             parameters=dict(period=10,multiplier=3,tf=TFS,warmup_bars=30,latency_minutes=1),holdout_accessed=False,results=r,
             inputs=dict(panel_report_sha256=src.PANEL_SHA,labels_sha256=B0_SHA,c122_oof_sha256=OOF_SHA,source_script_sha256=SRC_SHA,script_sha256=src.sha(Path(__file__))),
             output_sha256=src.sha(a.out/'predicciones_ST_OOF.npz'),states_sha256=src.sha(a.out/'estados_ST.npz'))
    (a.out/'informe_R17_4_A.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps(out,indent=2,allow_nan=False));print('Informe:',a.out/'informe_R17_4_A.json')
if __name__=='__main__':main()
