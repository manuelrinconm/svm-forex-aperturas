"""R17.4-E: one nested test of opening-specific Supertrend for two new targets."""
import inteligente_ST as c
import supertrend as a
import argparse,json,unittest
from pathlib import Path
import numpy as np

C_SHA='b4e94d6a58e67dd3ab47eda7a86178dc9ecfc3abb4476914504bcd631dfb47c0'
TASKS=('CLOSE','DOMINANT')
MODELS=('PHASE_PRIOR','POOLED','PHASE_SHARED','SPECIALIZED')
REFS=('COIN','PHASE_PRIOR','POOLED','PHASE_SHARED')
ALPHA=.05/(len(TASKS)*len(REFS))
MIN_PER_PHASE=100
MIN_COVER=.90

def phase_codes(d):
    code=np.full(len(d['year']),-1,dtype=int)
    for j,k in enumerate(a.PHASES):code[d['phase']==k]=j
    if (code<0).any():raise ValueError('unknown phase')
    return code

def labels(t,b,d):
    """Targets independent of ST. Tie=0, up=1, down=-1. Exact BID ticks."""
    T=np.zeros((len(d['start']),2),np.int8)
    for i,(s,e) in enumerate(zip(d['start'],d['end'])):
        j,k=np.searchsorted(t,[s,e]);n=int(d['duration'][i])
        if k-j!=n or n<=0 or t[j]!=s or t[k-1]!=e-a.M or np.any(np.diff(t[j:k])!=a.M):
            raise ValueError('phase continuity')
        z=b[j:k];o=int(z[0,0]);h=int(z[:,1].max());l=int(z[:,2].min());close=int(z[-1,3])
        if not np.isclose((h-l)/10,d['R'][i],rtol=0,atol=1e-9):raise ValueError('range parity')
        T[i]=[np.sign(close-o),np.sign((h-o)-(o-l))]
    return T

def logit_counts(x,counts):
    """Identical L2 logit likelihood using sufficient grouped counts."""
    keep=counts.ravel()>0
    y=np.tile([0,1],len(counts))
    if len(np.unique(y[keep]))!=2:raise ValueError('one class in training')
    model=a.LogisticRegression(C=1,solver='lbfgs',max_iter=500,tol=1e-8)
    model.fit(np.repeat(x,2,axis=0)[keep],y[keep],sample_weight=counts.ravel()[keep])
    if int(model.n_iter_[0])>=500:raise ValueError('logit iterations')
    return model.predict_proba(x)[:,1]

def candidate_predictions(y,phase,S,tr,te,G=5):
    """For each fixed configuration: pooled and same model calibrated by phase.
    Ties excluded from fit and scoring, but predictions emitted for every test phase.
    """
    if S.shape[0]!=len(y) or not np.isin(S,[-1,0,1]).all():raise ValueError('state shape')
    train=tr&(y!=0);p=phase[train];py=(y[train]==1).astype(int)
    if (np.bincount(p,minlength=G)<MIN_PER_PHASE).any():raise ValueError('too few train outcomes by phase')
    total=np.bincount(p,minlength=G);up=np.bincount(p,weights=py,minlength=G)
    prior=(up+.5)/(total+1.)
    ptest=phase[te];g=len(S[0]);pooled=np.empty((te.sum(),g));local=pooled.copy()
    # Three possible sign states per phase, predictable even when a group is absent.
    X=np.column_stack([np.repeat(np.eye(G),3,axis=0),np.tile([-1.,0,1.],G)])
    for j in range(g):
        st=S[train,j].astype(int)+1;counts=np.bincount((3*p+st)*2+py,minlength=G*6).reshape(G*3,2)
        z=logit_counts(X,counts).reshape(G,3)
        zz=np.stack([logit_counts(np.array([[-1.],[0.],[1.]]),counts[3*k:3*k+3]) for k in range(G)])
        # Missing indicators: exact phase-prior fallback for every model.
        z[:,1]=prior;zz[:,1]=prior
        st=S[te,j].astype(int)+1
        pooled[:,j]=z[ptest,st];local[:,j]=zz[ptest,st]
    return prior[ptest],pooled,local

def summarize(y,phase,S,pool,local,G=5):
    """Three validation years per outer fold. No current test labels in selection."""
    n=np.empty(G,int);total=np.empty(G,int)
    L=np.zeros((G,S.shape[1]));P=L.copy();coverage=L.copy()
    for k in range(G):
        all_=phase==k;ok=all_&(y!=0);n[k]=ok.sum();total[k]=all_.sum()
        if not total[k]:raise ValueError('missing phase')
        L[k]=np.square(local[ok]-(y[ok,None]==1)).sum(0)
        P[k]=np.square(pool[ok]-(y[ok,None]==1)).sum(0)
        coverage[k]=(S[all_]!=0).mean(0)
    return dict(n=n,total=total,local=L,pool=P,coverage=coverage)

def select(stats,year,grid):
    v=[stats[k] for k in range(year-3,year)]
    n=np.stack([r['n'] for r in v])
    if (n<MIN_PER_PHASE).any():raise ValueError('inner insufficient per-phase sample')
    valid=np.stack([r['coverage']>=MIN_COVER for r in v]).all(0)
    local=sum(r['local'] for r in v);pool=sum(r['pool'] for r in v)
    def pick(loss,ok):
        ix=np.flatnonzero(ok)
        if not len(ix):raise ValueError('no eligible configuration')
        best=loss[ix].min()
        return int(ix[np.flatnonzero(loss[ix]<=best+1e-12)[0]])
    eligible_global=valid.all(0)
    pg=pick(pool.sum(0)/n.sum(),eligible_global)
    sg=pick(local.sum(0)/n.sum(),eligible_global)
    # Same calibrated architecture as PHASE_SHARED; only choice differs.
    sp=[pick(local[k]/n[:,k].sum(),valid[k]) for k in range(len(valid))]
    return pg,sg,sp,dict(inner_years=list(range(year-3,year)),global_eligible=int(eligible_global.sum()),
       phase_eligible={name:int(valid[k].sum()) for k,name in enumerate(a.PHASES)},
       pooled=list(grid[pg]),phase_shared=list(grid[sg]),
       specialized={name:list(grid[sp[k]]) for k,name in enumerate(a.PHASES)})

def folds(d,y,S,grid=c.GRID,outer=a.YEARS):
    phase=phase_codes(d);n=len(phase);scores={};audit={}
    pred={m:np.full(n,np.nan) for m in MODELS}
    signal=np.zeros(n,np.int8);chosen=np.full(n,-1,np.int16)
    for year in outer:
        for v in range(year-3,year):
            if v in scores:continue
            tr=(d['year']<v)&(d['end']<=a.cutoff(v));te=d['archived']&(d['year']==v)
            prior,pooled,local=candidate_predictions(y,phase,S,tr,te)
            scores[v]=summarize(y[te],phase[te],S[te],pooled,local)
        pg,sg,sp,receipt=select(scores,year,grid)
        tr=(d['year']<year)&(d['end']<=a.cutoff(year));te=d['archived']&(d['year']==year)
        # Only held-out features, not its labels, enter prediction.
        prior,pooled,local=candidate_predictions(y,phase,S,tr,te)
        ix=np.asarray(sp)[phase[te]]
        pred['PHASE_PRIOR'][te]=prior;pred['POOLED'][te]=pooled[:,pg]
        pred['PHASE_SHARED'][te]=local[:,sg];pred['SPECIALIZED'][te]=local[np.arange(len(ix)),ix]
        chosen[te]=ix;signal[te]=S[te][np.arange(len(ix)),ix]
        audit[str(year)]=receipt
        print('Test',year,receipt,flush=True)
    e=d['archived']&np.isin(d['year'],outer)
    if any(not np.isfinite(v[e]).all() or not np.isnan(v[~e]).all() for v in pred.values()):raise ValueError('OOF coverage')
    if not np.array_equal(pred['SPECIALIZED'][e&(signal==0)],pred['PHASE_PRIOR'][e&(signal==0)]):raise ValueError('fallback')
    return pred,signal,chosen,audit

def contrast(loss,ref,year,start):
    """Paired bootstrap circular four-week blocks stratified by year. Family 8."""
    rng=np.random.default_rng(174);N=20000;num=np.zeros(N);den=num.copy();annual={}
    for y in a.YEARS:
        m=year==y
        if m.sum()<100 or ref[m].mean()<=0:raise ValueError('annual score')
        annual[str(y)]=float(1-loss[m].mean()/ref[m].mean())
        w=((start[m]-a.cutoff(y))//(7*1440*a.M)).astype(int)
        nw=int((a.cutoff(y+1)-a.cutoff(y)-1)//(7*1440*a.M)+1)
        if w.min()<0 or w.max()>=nw:raise ValueError('weekly index')
        x=np.bincount(w,weights=loss[m],minlength=nw);z=np.bincount(w,weights=ref[m],minlength=nw)
        j=((rng.integers(0,nw,size=(N,(nw+3)//4,1))+np.arange(4))%nw).reshape(N,-1)[:,:nw]
        num+=x[j].sum(1);den+=z[j].sum(1)
    if np.any(den<=0):raise ValueError('bootstrap denom')
    return dict(reduction=float(1-loss.mean()/ref.mean()),ci_family95=np.quantile(1-num/den,[ALPHA/2,1-ALPHA/2]).tolist(),annual=annual)

def score(y,p,mask,coin=False):
    ok=mask&(y!=0);z=p[ok];u=(y[ok]==1)
    return dict(n=int(ok.sum()),ties=int((mask&(y==0)).sum()),up=int(u.sum()),
                brier=float(np.mean((z-u)**2)) if len(z) else None,
                accuracy=(.5 if coin else float(np.mean((z>=.5)==u))) if len(z) else None,
                log_loss=float(-np.mean(u*np.log(np.clip(z,1e-12,1))+(~u)*np.log(np.clip(1-z,1e-12,1)))) if len(z) else None)

def clean_diagnostic(d,p,p50):
    """Direction chosen from new target, evaluated against original CLEAN labels.
    No selection by future label; known denominators include NONE, not just UP/DOWN.
    """
    e=a.archive_eval(d);res={}
    for j,g in enumerate(a.GOALS):
        sel=e&(p50>=g);Y=d['Y'][:,j];known=sel&(Y!=3);valid=sel&np.isin(Y,[1,2])
        hits=valid&((p>=.5)==(Y==1));den=int(known.sum());vn=int(valid.sum())
        res[str(g)]=dict(selected=int(sel.sum()),known=den,valid=vn,hits=int(hits.sum()),chosen_hit_rate=float(hits.sum()/den) if den else None,
                         direction_accuracy=float(hits.sum()/vn) if vn else None)
    return res

def report(d,y,pred,signal,audit,p50):
    e=a.archive_eval(d);ok=e&(y!=0);phase=phase_codes(d)
    coverage={str(v):{name:float((signal[e&(d['year']==v)&(phase==j)]!=0).mean())
                   for j,name in enumerate(a.PHASES)} for v in a.YEARS}
    counts={str(v):{name:int((ok&(d['year']==v)&(phase==j)).sum())
                   for j,name in enumerate(a.PHASES)} for v in a.YEARS}
    gates={'coverage_each_phase_year_ge_90pct':min(min(z.values()) for z in coverage.values())>=MIN_COVER,
           'n_each_phase_year_ge_100':min(min(z.values()) for z in counts.values())>=MIN_PER_PHASE}
    refs=dict(COIN=np.full(len(y),.5),**pred);loss=(pred['SPECIALIZED'][ok]-(y[ok]==1))**2
    comps={}
    for k in REFS:
        z=(refs[k][ok]-(y[ok]==1))**2
        q=contrast(loss,z,d['year'][ok],d['start'][ok]) if gates['n_each_phase_year_ge_100'] else None
        comps[k]=q
        gates[k+'_reduction_ge_1pct']=bool(q and q['reduction']>=.01)
        gates[k+'_adjusted_ci_lower_positive']=bool(q and q['ci_family95'][0]>0)
        gates[k+'_4_of_5_years']=bool(q and sum(v>0 for v in q['annual'].values())>=4)
    return dict(status='EXPLORATORY_PASS' if all(gates.values()) else 'NO_PASS' if all(list(gates.values())[:2]) else 'INCONCLUSIVE_COVERAGE',
                scores={k:score(y,v,e,coin=(k=='COIN')) for k,v in refs.items()},
                by_phase={name:{k:score(y,v,e&(phase==j),coin=(k=='COIN')) for k,v in refs.items()} for j,name in enumerate(a.PHASES)},
                coverage=coverage,counts=counts,selection=audit,contrasts=comps,gates=gates,
                c122_clean_descriptive={k:clean_diagnostic(d,v,p50) for k,v in pred.items()})

class Tests(unittest.TestCase):
    def synthetic(self):
        yr=np.repeat(np.arange(2015,2025),5*120);n=len(yr)
        phase=np.tile(np.repeat(a.PHASES,120),10)
        t=np.concatenate([a.cutoff(v)+np.arange(600)*120*a.M for v in range(2015,2025)])
        u=np.resize([1,-1],n).astype(np.int8)
        # One correct config for first two and another for last three phases.
        pc=np.tile(np.repeat(np.arange(5),120),10)
        s=np.column_stack([np.where(pc<2,u,-u),np.where(pc>=2,u,-u),u.copy()])
        # First two configs each perfectly reversible in all phases, but pooled differs.
        s[::71,2]=0
        d=dict(year=yr,phase=phase,start=t,end=t+a.M,archived=np.ones(n,bool),Y=np.repeat(np.where(u==1,1,2)[:,None],4,axis=1))
        return d,u,s
    def test_targets(self):
        b=np.array([[100,112,99,101],[101,103,97,98],[100,104,90,102],[102,103,99,100]])
        t=np.arange(4)*a.M;d=dict(start=t[[0,2]],end=t[[1,3]]+a.M,duration=[2,2],R=[1.5,1.4])
        np.testing.assert_array_equal(labels(t,b,d),[[-1,1],[0,-1]])
        with self.assertRaises(ValueError):labels(np.delete(t,1),np.delete(b,1,0),d)
    def test_ties_and_missing(self):
        d,y,s=self.synthetic();phase=phase_codes(d)
        tr=d['year']<2020;te=d['year']==2020;y[::99]=0
        b,p,l=candidate_predictions(y,phase,s,tr,te)
        np.testing.assert_array_equal(p[:,2][s[te,2]==0],b[s[te,2]==0])
        np.testing.assert_array_equal(l[:,2][s[te,2]==0],b[s[te,2]==0])
    def test_select_only_past(self):
        stats={v:dict(n=np.ones((5,),int)*200,total=np.ones(5,int)*200,coverage=np.ones((5,2)),local=np.tile([30.,20.],(5,1)),pool=np.tile([20.,30.],(5,1))) for v in range(2017,2021)}
        stats[2017]['local'][0]=[0,50]
        g=c.GRID[:2];x=select(stats,2020,g);self.assertEqual(x[0],0);self.assertEqual(x[1],1);self.assertEqual(x[2][0],0)
        stats[2020]['local'][:]=0
        self.assertEqual(select(stats,2020,g),x)
    def test_grouped_logit(self):
        X=np.array([[-1.],[0.],[1.]])
        count=np.array([[7,3],[3,7],[2,8]])
        xx=np.repeat(np.repeat(X,2,axis=0),count.ravel(),axis=0)
        yy=np.repeat(np.tile([0,1],3),count.ravel())
        mod=a.LogisticRegression(C=1,solver='lbfgs',max_iter=500,tol=1e-8).fit(xx,yy)
        np.testing.assert_allclose(logit_counts(X,count),mod.predict_proba(X)[:,1],atol=1e-9,rtol=0)
    def test_no_future(self):
        d,y,s=self.synthetic();grid=c.GRID[:3];e=d['year']==2020
        p,signal,ch,_=folds(d,y,s,grid=grid,outer=[2020])
        y[e]*=-1
        q,ss,cc,_=folds(d,y,s,grid=grid,outer=[2020])
        for m in MODELS:np.testing.assert_array_equal(p[m][e],q[m][e])
        np.testing.assert_array_equal(ch[e],cc[e])
    def test_report(self):
        d,y,s=self.synthetic();p,signal,ch,au=folds(d,y,s,grid=c.GRID[:3])
        z=report(d,y,p,signal,au,np.full(len(y),30.))
        self.assertEqual(z['scores']['SPECIALIZED']['n'],3000)
        self.assertEqual(z['scores']['COIN']['accuracy'],.5)
        self.assertTrue(z['gates']['coverage_each_phase_year_ge_90pct'])
        self.assertTrue(z['gates']['n_each_phase_year_ge_100'])
        json.dumps(z,allow_nan=False)
    def test_ci(self):
        yy=np.repeat(a.YEARS,120);start=np.concatenate([a.cutoff(y)+np.arange(120)*1440*a.M for y in a.YEARS])
        z=contrast(np.full(len(yy),.2),np.full(len(yy),.25),yy,start)
        self.assertAlmostEqual(z['reduction'],.2);np.testing.assert_allclose(z['ci_family95'],[.2,.2])

def main():
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--execute',action='store_true')
    for k in ('panel','labels','forecasts','prior-b','out'):p.add_argument('--'+k,type=Path)
    u=p.parse_args()
    a.src.expect(Path(c.__file__),C_SHA);a.src.expect(Path(a.__file__),c.A_SHA);a.src.expect(Path(a.src.__file__),a.SRC_SHA)
    if u.self_test:unittest.main(argv=['especializar_ST.py'],verbosity=2);return
    if not u.execute or not all((u.panel,u.labels,u.forecasts,u.prior_b,u.out)) or u.out.exists():p.error('explicit --execute, paths and new out')
    d,p50=a.verify_input(u.labels,u.forecasts);S,_,_,_=c.load_prior(u.prior_b,d,p50)
    t,b=a.src.panel(u.panel);T=labels(t,b,d);del t,b
    print('Paridad rangos y continuidad:',len(T),'nuevas etiquetas CLOSE y DOMINANT',flush=True)
    e=a.archive_eval(d);res={};outputs={}
    for j,task in enumerate(TASKS):
        print('Objetivo',task,flush=True)
        pred,signal,choice,audit=folds(d,T[:,j],S)
        res[task]=report(d,T[:,j],pred,signal,audit,p50)
        for k,v in pred.items():outputs[task+'_'+k]=v[e]
        outputs[task+'_choice']=choice[e];outputs[task+'_signal']=signal[e]
    u.out.mkdir(parents=True)
    np.savez_compressed(u.out/'predicciones_fases_OOF.npz',start=d['start'][e],end=d['end'][e],year=d['year'][e],phase=d['phase'][e],targets=T[e],task_names=np.array(TASKS),P50=p50[e],Y_clean=d['Y'][e],goals=a.GOALS,grid=np.array(c.GRID),**outputs)
    z=dict(stage='R17.4-E',status='EXPLORATORY_PASS' if any(r['status']=='EXPLORATORY_PASS' for r in res.values()) else 'INCONCLUSIVE_COVERAGE' if any(r['status']=='INCONCLUSIVE_COVERAGE' for r in res.values()) else 'NO_PASS',
           archive=int(e.sum()),label_counts={task:dict(up=int((T[e,j]==1).sum()),down=int((T[e,j]==-1).sum()),tie=int((T[e,j]==0).sum())) for j,task in enumerate(TASKS)},
           family_contrasts=8,interval_level=1-ALPHA,results=res,holdout_accessed=False,
           inputs=dict(panel_report_sha256=a.src.PANEL_SHA,labels_sha256=a.B0_SHA,c122_oof_sha256=a.OOF_SHA,B_states_sha256=c.B_STATES_SHA,B_oof_sha256=c.B_PRED_SHA,script_sha256=a.src.sha(Path(__file__))),output_sha256=a.src.sha(u.out/'predicciones_fases_OOF.npz'))
    (u.out/'informe_R17_4_E.json').write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
    print(json.dumps(z,indent=2,allow_nan=False));print('Informe:',u.out/'informe_R17_4_E.json')
if __name__=='__main__':main()
