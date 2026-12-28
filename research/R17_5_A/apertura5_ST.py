"""R17.5-A — causal M1 Supertrend transitions at opening+5m; no 2025/26."""
import inteligente_ST as c
import supertrend as a
import argparse,json,unittest
from collections import defaultdict,deque
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression

M=a.M;G=a.GOALS
SIGN=np.array([1,-1])
# Source and cohort frozen; selection inherited from B, not optimized here.
DEPS={'ampliar_C122.py':a.SRC_SHA,'supertrend.py':c.A_SHA,
      'inteligente_ST.py':'b4e94d6a58e67dd3ab47eda7a86178dc9ecfc3abb4476914504bcd631dfb47c0'}
BASE_NAMES=['log_remaining_atr','log_adverse_remaining_atr','adverse_used_goal',
            'log_atr','signed_close_atr','favorable_atr','adverse_atr',
            'path_length_atr','prefix_range_atr','prefix_efficiency',
            'last_signed_return_atr','side']+[f'phase_{p}' for p in a.PHASES]+[f'goal_{g}' for g in G]
ST_NAMES=['signed_current_state','signed_state_change','signed_band_change_atr',
          'signed_current_distance_atr','flip_count_open5']

def bounds(x,g):
    hits=np.flatnonzero(x.max(1)>=g)
    if not len(hits):return -1,-1,-1
    i=int(hits[0]);lo=max(0,int(-x[:i].min(initial=0)),int(-x[i,0]))
    hi=lo if x[i,0]>=g else max(lo,int(-x[i].min()))
    return i+1,lo,hi

def prefix(b):
    x=b[:5]-b[0,0];z=x[-1,3]
    # Price displacement in pips; all fields use only first 5 completed bars.
    return np.array([x.max()/10,-x.min()/10,z/10,
        np.abs(np.diff(np.r_[0,x[:,3]])).sum()/10,(z-x[-2,3])/10])

def geometry(p,scale):
    fav=p[:2,None];opp=p[[1,0],None];delta=p[2]*SIGN[:,None]
    pending=fav<G;alive=pending&(opp<=.2*G+1e-9)
    rem=G-delta
    f=np.stack([np.log1p(np.maximum(0,rem/scale)),
                np.log1p(np.maximum(0,(.2*G+delta)/scale)),opp/G],axis=-1)
    return pending,alive,rem,f

def outcome(b):
    x=b-b[0,0]
    B=np.array([[bounds(s*x,int(g*10)) for g in G] for s in SIGN])
    hit=B[:,:,0]>0
    secure=hit&(B[:,:,2]<=2*G)
    possible=hit&(B[:,:,1]<=2*G)
    if np.any(secure.all(0)):raise ValueError('both secure')
    lab=np.full(4,3,dtype=np.int8)
    lab[secure[0]&~possible[1]]=1;lab[secure[1]&~possible[0]]=2
    lab[~possible.any(0)]=0
    late=B[:,:,0]>5
    return lab,late,secure&late,possible&late

def base_features(p,atr,phase):
    _,_,_,f=geometry(p,atr)
    fav=p[:2]/atr;opp=p[[1,0]]/atr
    ex=np.column_stack([np.full(2,np.log(atr)),SIGN*p[2]/atr,fav,opp,
        np.full(2,p[3]/atr),np.full(2,(p[0]+p[1])/atr),
        SIGN*p[2]/max(p[3],1e-9),SIGN*p[4]/atr,SIGN])
    return np.concatenate([f,np.broadcast_to(ex[:,None,:],(2,4,9)),
        np.broadcast_to(np.array([phase==i for i in a.PHASES]),(2,4,5)),
        np.broadcast_to(np.eye(4),(2,4,4))],axis=2)

def extract(t,b,d):
    n=len(d['start']);P=np.empty((n,5));X=np.empty((n,2,4,len(BASE_NAMES)))
    pending=np.zeros((n,2,4),bool);alive=pending.copy();hit=pending.copy();clean=pending.copy();poss=pending.copy()
    remaining=np.empty((n,2,4));F=np.empty((n,2,4,3));early=np.zeros((n,2,4),np.int8)
    for i,(s,e) in enumerate(zip(d['start'],d['end'])):
        j,k=np.searchsorted(t,[s,e]);bar=b[j:k]
        if k-j!=d['duration'][i] or k-j<=5 or not np.array_equal(t[j:k],s+np.arange(k-j)*M):raise ValueError('phase continuity')
        if not np.isclose((bar[:,1].max()-bar[:,2].min())/10,d['R'][i],rtol=0,atol=1e-9):raise ValueError('R parity')
        p=prefix(bar);P[i]=p;atr=d['atr'][i]
        pending[i],alive[i],remaining[i],F[i]=geometry(p,atr)
        label,hit[i],clean[i],poss[i]=outcome(bar)
        # Resolved first hits classified using prefix only: 1 secure, 2 ambiguous, 3 failed.
        for side,sgn in enumerate(SIGN):
            for q,g in enumerate(G):
                if pending[i,side,q]:continue
                _,lo,hi=bounds(sgn*(bar[:5]-bar[0,0]),int(g*10))
                early[i,side,q]=1 if hi<=2*g else 2 if lo<=2*g else 3
        if not np.array_equal(label,d['Y'][i]):raise ValueError(f'label parity phase {i}')
        if np.any(poss[i]&~alive[i]) or np.any(clean[i]&~poss[i]) or np.any(hit[i]&~pending[i]):raise ValueError('risk parity')
        X[i]=base_features(p,atr,d['phase'][i])
    print('Paridad B0E (etiquetas y amplitud):',n,flush=True)
    return dict(P=P,X=X,F=F,pending=pending,alive=alive,remaining=remaining,hit=hit,clean=clean,possible=poss,early=early)

def transitions(t,b,d,S,sel):
    end=t+M;n=len(d['start']);out={}
    for j in sorted(set(sel.values())):
        tf,w,k=c.GRID[j]
        if tf!=1:raise ValueError('unexpected prior B config')
        st,band=a.supertrend(end,b,1,w,k)
        if not np.array_equal(a.sample(end,st,d['start'],1),S[:,j]):raise ValueError('B state parity')
        # Preopening exact boundary (one-minute reserve), t0..t0+5 closes.
        before=np.searchsorted(end,d['start']-M);after=np.searchsorted(end,d['start']+5*M)
        x=np.full((n,2,4,len(ST_NAMES)),np.nan)
        for i,(u,v) in enumerate(zip(before,after)):
            if v>=len(end) or u>=len(end) or end[u]!=d['start'][i]-M or end[v]!=d['start'][i]+5*M or v-u!=6:continue
            if not np.array_equal(end[u:v+1],d['start'][i]+np.arange(-1,6)*M) or np.any(st[u:v+1]==0):continue
            ar=d['atr'][i]*10
            # Flips count only five opening bars (boundary t0 to t0+5).
            flips=int(np.sum(st[u+2:v+1]!=st[u+1:v]))
            f=np.column_stack([SIGN*st[v],SIGN*(int(st[v])-int(st[u])),
                SIGN*(band[v]-band[u])/ar,SIGN*(b[v,3]-band[v])/ar,np.full(2,flips)])
            x[i]=np.broadcast_to(f[:,None,:],(2,4,5))
        out[j]=x
        print('ST B',c.GRID[j],'paridad completa; disponibles',int(np.isfinite(x).all((1,2,3)).sum()),flush=True)
    return out

def estimate(f,y,mask,x):
    ix=np.flatnonzero(mask)
    if not len(ix):return .5
    ix=ix[np.argsort(np.sum((f[ix]-x)**2,axis=1),kind='stable')[:64]]
    return (y[ix].sum()+.5)/(len(ix)+1)

def scale64(d,z,p50):
    """R14.5 SCALE64 rule, expanded cohort and C122_2006 R50; not old parity."""
    pool=defaultdict(lambda:deque(maxlen=252))
    n=len(d['start']);p=np.full((n,2,4),np.nan);history=np.zeros(n,int);arc=a.archive_eval(d)
    for i in range(n):
        key=(d['phase'][i],d['duration'][i]);h=pool[key];history[i]=len(h)
        if arc[i] and len(h)>=63 and p50[i]>0:
            ii=np.array(list(h)[::-1]);assert np.all(d['end'][ii]<=d['start'][i])
            scale=p50[i]/np.median(d['R'][ii]/d['atr'][ii])
            if not np.isfinite(scale) or scale<=0:raise ValueError('scale')
            f=geometry(z['P'][i],scale)[3];hist=z['F'][ii]
            hp=np.zeros((2,4));cp=hp.copy()
            for s in range(2):
                for j in range(4):
                    fs=hist[:,:,j].reshape(-1,3)
                    hp[s,j]=estimate(fs[:,:1],z['hit'][ii,:,j].ravel(),z['pending'][ii,:,j].ravel(),f[s,j,:1]) if z['pending'][i,s,j] else 1.
                    cp[s,j]=estimate(fs,z['clean'][ii,:,j].ravel(),z['alive'][ii,:,j].ravel(),f[s,j]) if z['alive'][i,s,j] else 0.
            p[i]=np.minimum(cp,np.minimum.accumulate(hp,axis=1))
        h.append(i)  # subsequent phases only, intervals verified nonoverlapping
    return p,history

def model(x,Y,tr,te):
    xx=x[tr];yy=Y[tr].astype(int)
    if len(yy)<100 or len(np.unique(yy))!=2:raise ValueError('insufficient train')
    # Fit the standardizer with training samples only. Equal weight per phase.
    w=np.broadcast_to(1/np.maximum(1,tr.sum((1,2)))[:,None,None],tr.shape)[tr]
    mu=np.average(xx,axis=0,weights=w);sd=np.sqrt(np.average((xx-mu)**2,axis=0,weights=w));sd[sd<1e-12]=1.
    clf=LogisticRegression(C=1,max_iter=500,tol=1e-8)
    clf.fit(np.clip((xx-mu)/sd,-8,8),yy,sample_weight=w)
    if clf.n_iter_[0]>=500:raise ValueError('max_iter')
    return clf.predict_proba(np.clip((x[te]-mu)/sd,-8,8))[:,1]

def fit(d,z,F,sel,p_scale):
    Y=z['clean'];p0=np.full(Y.shape,np.nan);p1=p0.copy();p_possible0=p0.copy();p_possible1=p0.copy()
    available=np.zeros(len(Y),bool);details={}
    for y in a.YEARS:
        f=F[sel[y]];ready=np.isfinite(f).all((1,2,3));prior=(d['year']<y)&(d['end']<=a.cutoff(y))
        test=a.archive_eval(d)&(d['year']==y);scale_ok=np.isfinite(p_scale).all((1,2))
        tr=z['alive']&(prior&ready)[:,None,None];te=z['alive']&(test&ready&scale_ok)[:,None,None]
        xx=np.concatenate([z['X'],f],axis=-1)
        p0[te]=model(z['X'],Y,tr,te);p1[te]=model(xx,Y,tr,te)
        # Upper-bound sensitivity fitted independently, not used for adoption.
        p_possible0[te]=model(z['X'],z['possible'],tr,te);p_possible1[te]=model(xx,z['possible'],tr,te)
        available[test]=ready[test]&scale_ok[test]
        eligible=test&z['alive'].any((1,2))
        details[str(y)]=dict(config=list(c.GRID[sel[y]]),train_phases=int(tr.any((1,2)).sum()),test_phases=int(te.any((1,2)).sum()),
            eligible_phases=int(eligible.sum()),coverage=float((eligible&available).sum()/max(1,eligible.sum())),train_rows=int(tr.sum()),test_rows=int(te.sum()))
        print('Año',y,details[str(y)],flush=True)
    return dict(GEO=p0,GEO_ST=p1,SCALE64_R17=p_scale,possible_GEO=p_possible0,possible_GEO_ST=p_possible1),details

def losses(p,Y,mask):
    ok=mask.any((1,2));return np.where(mask,(p-Y)**2,0).sum((1,2))[ok]/mask.sum((1,2))[ok],ok

def contrast(x,b,d,ok):
    # Paired, phase-weighted; circular blocks of 4 calendar weeks within each year.
    rng=np.random.default_rng(175);num=np.zeros(10000);den=num.copy();annual={}
    for y in a.YEARS:
        m=d['year'][ok]==y
        annual[str(y)]=float(1-x[m].mean()/b[m].mean())
        w=((d['start'][ok][m]-a.cutoff(y))//(7*1440*M)).astype(int)
        n=int((a.cutoff(y+1)-a.cutoff(y)-1)//(7*1440*M)+1)
        aa=np.bincount(w,weights=x[m],minlength=n);bb=np.bincount(w,weights=b[m],minlength=n)
        j=((rng.integers(0,n,size=(len(num),(n+3)//4,1))+np.arange(4))%n).reshape(len(num),-1)[:,:n]
        num+=aa[j].sum(1);den+=bb[j].sum(1)
    if np.any(den<=0):raise ValueError('bootstrap denom')
    return dict(reduction=float(1-x.mean()/b.mean()),ci97_5=np.quantile(1-num/den,[.0125,.9875]).tolist(),annual=annual)

def describe(d,z,p,mask,p50):
    # One assigned direction per goal, among live sides only. Exact ties abstain.
    by={}
    for j,g in enumerate(G):
        by[str(g)]={}
        for group,gm in [('all',np.ones(len(p),bool)),('C122_gate',p50>=g)]:
            m=mask[:,:,j]&gm[:,None];v=p[:,:,j];y=z['clean'][:,:,j]
            k=m.any(1);both=m.all(1);unique=both&(y.sum(1)==1)
            tie=both&(v[:,0]==v[:,1]);pick=np.argmax(np.where(m,v,-1),axis=1)
            take=k&~tie;hits=y[np.arange(len(y)),pick]&take
            by[str(g)][group]=dict(eligible_phases=int(k.sum()),choices=int(take.sum()),hits=int(hits.sum()),
                hit_rate=float(hits.sum()/k.sum()) if k.any() else None,
                both_alive_unique_clean=int(unique.sum()),direction_accuracy=float(hits[unique].mean()) if unique.any() else None,
                direction_abstentions=int((unique&tie).sum()))
    return by

def evaluate(d,z,p,details,p50):
    mask=z['alive']&np.isfinite(p['GEO'])&np.isfinite(p['GEO_ST'])&np.isfinite(p['SCALE64_R17'])
    Y=z['clean'];ll={};scores={}
    for name in ('GEO','GEO_ST','SCALE64_R17'):
        ll[name],ok=losses(p[name],Y,mask);scores[name]=float(ll[name].mean()) if len(ll[name]) else None
    gates={'coverage_each_year_ge90':all(v['coverage']>=.9 for v in details.values()),
        'at_least_100_phases_each_year':all(v['test_phases']>=100 for v in details.values())}
    contrasts={}
    if gates['at_least_100_phases_each_year'] and all(x is not None and x>0 for x in scores.values()):
        for name in ('GEO','SCALE64_R17'):
            q=contrast(ll['GEO_ST'],ll[name],d,ok);contrasts[name]=q
            gates[name+'_reduction_ge1pct']=q['reduction']>=.01;gates[name+'_CI_positive']=q['ci97_5'][0]>0;gates[name+'_4of5']=sum(v>0 for v in q['annual'].values())>=4
    else:gates['paired_contrasts_estimable']=False
    # Possible label bound sensitivity, on same matched rows.
    sensitivity={name:float(losses(p[name],z['possible'],mask)[0].mean()) if mask.any() else None for name in ('possible_GEO','possible_GEO_ST')}
    counts={}
    arc=a.archive_eval(d)
    for y in a.YEARS:
        t=arc&(d['year']==y);counts[str(y)]={'phase_goal_side_total':int(t.sum()*8),'already_hit':int((~z['pending'][t]).sum()),
          'resolved_secure':int((z['early'][t]==1).sum()),'resolved_ambiguous':int((z['early'][t]==2).sum()),
          'resolved_failed':int((z['early'][t]==3).sum()),'invalid_adverse':int((z['pending'][t]&~z['alive'][t]).sum()),'alive':int(z['alive'][t].sum()),'matched':int(mask[t].sum()),
          'clean':int((mask[t]&Y[t]).sum()),'ambiguous_late':int((mask[t]&z['possible'][t]&~Y[t]).sum())}
    result=dict(stage='R17.5-A',status='EXPLORATORY_PASS' if all(gates.values()) else ('NO_PASS' if gates['at_least_100_phases_each_year'] and gates['coverage_each_year_ge90'] else 'INCONCLUSIVE_COVERAGE'),
       decision_minutes=5,training='expanding 2006–prior year',test='archived 2020–2024; matched alive candidates',target='secure clean first hit from original opening; adverse <=20% of goal',phase_weighted_brier=scores,
       contrasts=contrasts,gates=gates,folds=details,counts=counts,sensitivity_possible_brier=sensitivity,
       phase_descriptive={phase:{name:float(losses(p[name],Y,mask&(d['phase']==phase)[:,None,None])[0].mean()) if (mask&(d['phase']==phase)[:,None,None]).any() else None for name in ('GEO','GEO_ST','SCALE64_R17')} for phase in a.PHASES},
       direction_diagnostic={name:describe(d,z,p[name],mask,p50) for name in ('GEO','GEO_ST','SCALE64_R17')},holdout_accessed=False)
    return result,mask

class Tests(unittest.TestCase):
    def test_prefix_causal_and_bound(self):
        b=np.array([[1000,1010,980,1000]]*5+[[1000,1100,980,1080]])
        p=prefix(b);self.assertTrue(geometry(p,10)[1][0,0])
        self.assertTrue(outcome(b)[2][0,0])
        b[-1,2]=979
        self.assertTrue(np.array_equal(p,prefix(b)));self.assertFalse(outcome(b)[2][0,0]);self.assertTrue(outcome(b)[3][0,0])
    def test_resolved_invalid(self):
        b=np.array([[1000,1100,970,1000]]*5+[[1000,1110,950,1000]])
        pending,alive,_,_=geometry(prefix(b),10)
        self.assertFalse(pending[0,0]);self.assertFalse(alive[0,0]);self.assertFalse(alive[1,0])
        self.assertFalse(outcome(b)[2][0,0])
    def test_label_open_hit(self):
        b=np.array([[1000,1010,990,1000]]*5+[[1100,1120,970,1000]])
        self.assertEqual(outcome(b)[0][0],1);self.assertTrue(outcome(b)[2][0,0])
    def test_symmetry(self):
        b=np.array([[1000,1010,990,1000]]*5+[[1000,1100,980,1080]])
        self.assertTrue(np.array_equal(outcome(b)[2],outcome(-b)[2][::-1]))
        self.assertTrue(np.allclose(geometry(prefix(b),10)[3],geometry(prefix(-b),10)[3][::-1]))
    def test_nearest(self):
        self.assertAlmostEqual(estimate(np.arange(80.)[:,None],np.r_[np.ones(64,bool),np.zeros(16,bool)],np.ones(80,bool),np.array([0.])),64.5/65)
    def test_features(self):
        f=base_features(np.array([3.,2.,1.,5.,.3]),4,'TK')
        self.assertEqual(f.shape,(2,4,len(BASE_NAMES)));self.assertTrue(np.isfinite(f).all())
    def test_model_causal(self):
        rng=np.random.default_rng(1);x=rng.normal(size=(140,2,4,3));y=x[...,0]>0
        tr=np.broadcast_to((np.arange(140)<100)[:,None,None],y.shape);te=~tr
        p=model(x,y,tr,te);y[100:]=~y[100:];self.assertTrue(np.array_equal(p,model(x,y,tr,te)))
    def test_transition_prefix(self):
        t=np.arange(110)*M;price=1000+np.arange(110)
        b=np.column_stack([price,price+2,price-2,price+1]);start=np.array([80*M])
        d={'start':start,'atr':np.array([2.])};j=c.GRID.index((1,10,2.))
        st,_=a.supertrend(t+M,b,1,10,2.);S=np.zeros((1,len(c.GRID)),np.int8);S[:,j]=a.sample(t+M,st,start,1)
        f=transitions(t,b,d,S,{2020:j})[j];b[85:]+=10000
        self.assertTrue(np.array_equal(f,transitions(t,b,d,S,{2020:j})[j]))
    def test_integrated_folds(self):
        rng=np.random.default_rng(52);years=np.repeat(np.arange(2018,2025),160);n=len(years)
        starts=np.concatenate([a.cutoff(y)+np.arange(160)*1440*M for y in range(2018,2025)])
        P=np.column_stack([rng.uniform(0,7,n),rng.uniform(0,7,n),np.zeros(n),np.full(n,12.),np.zeros(n)])
        gs=[geometry(row,5.) for row in P]
        pending,alive,remaining,F=map(np.array,zip(*gs))
        Y=alive&(rng.random(alive.shape)<.25);poss=Y|(alive&(rng.random(alive.shape)<.03))
        d=dict(start=starts,end=starts+60*M,year=years,phase=np.repeat('TK',n),duration=np.repeat(60,n),R=np.full(n,30.),atr=np.full(n,5.),archived=np.ones(n,bool))
        z=dict(P=P,X=np.stack([base_features(row,5.,'TK') for row in P]),F=F,pending=pending,alive=alive,
               remaining=remaining,hit=Y,clean=Y,possible=poss,early=np.zeros(Y.shape,np.int8))
        p50=np.full(n,25.);sc,h=scale64(d,z,p50);self.assertTrue(np.isfinite(sc[a.archive_eval(d)]).all())
        f=rng.normal(size=(n,2,4,5));sel={y:0 for y in a.YEARS}
        p,det=fit(d,z,{0:f},sel,sc);r,m=evaluate(d,z,p,det,p50)
        self.assertTrue(m.any());json.dumps(r,allow_nan=False)
        self.assertTrue(all(x['coverage']==1 for x in det.values()))
    def test_paired_losses(self):
        m=np.array([[[True,False]],[[True,True]]]);y=np.array([[[True,False]],[[False,True]]])
        p=np.array([[[.5,np.nan]],[[0.,1.]]]);self.assertTrue(np.allclose(losses(p,y,m)[0],[.25,0.]))

def main():
    q=argparse.ArgumentParser();q.add_argument('--self-test',action='store_true')
    for k in ('panel','labels','forecasts','prior-b','out'):q.add_argument('--'+k,type=Path)
    q.add_argument('--execute',action='store_true');args=q.parse_args()
    if args.self_test:unittest.main(argv=['apertura5_ST.py'],verbosity=2);return
    if not args.execute or not all((args.panel,args.labels,args.forecasts,args.prior_b,args.out)) or args.out.exists():q.error('require --execute, valid paths, new output directory')
    for name,sha in DEPS.items():a.src.expect(Path(__file__).parent/name,sha)
    d,P50=a.verify_input(args.labels,args.forecasts)
    with np.load(args.labels,allow_pickle=False) as f:d['atr']=f['atr']
    if d['atr'].shape!=d['R'].shape or not np.isfinite(d['atr']).all() or np.any(d['atr']<=0):raise ValueError('ATR')
    S,_,_,sel=c.load_prior(args.prior_b,d,P50)
    t,b=a.src.panel(args.panel);z=extract(t,b,d);F=transitions(t,b,d,S,sel)
    p_scale,history=scale64(d,z,P50);p,details=fit(d,z,F,sel,p_scale)
    report,mask=evaluate(d,z,p,details,P50);arc=a.archive_eval(d)
    report['base_features']=BASE_NAMES;report['st_features']=ST_NAMES
    report['label_phase_parity']=len(d['start']);report['script_sha256']=a.src.sha(Path(__file__))
    report['inputs']={'panel_report':a.src.PANEL_SHA,'labels':a.B0_SHA,'forecasts':a.OOF_SHA,'B_states':c.B_STATES_SHA,'B_predictions':c.B_PRED_SHA}
    args.out.mkdir(parents=True)
    np.savez_compressed(args.out/'predicciones_apertura5_OOF.npz',**{k:d[k][arc] for k in ('start','end','year','phase','Y')},
       goals=G,side=SIGN,p50=P50[arc],matched=mask[arc],history=history[arc],**{k:z[k][arc] for k in ('alive','pending','remaining','clean','possible','hit','early')},**{k:v[arc] for k,v in p.items()})
    report['output_sha256']=a.src.sha(args.out/'predicciones_apertura5_OOF.npz')
    (args.out/'informe_R17_5_A.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps(report,indent=2,allow_nan=False),flush=True);print('Informe:',args.out/'informe_R17_5_A.json')
if __name__=='__main__':main()
