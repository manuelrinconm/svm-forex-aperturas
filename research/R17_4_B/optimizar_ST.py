"""R17.4-B: nested chronological parameter selection, preopen, no shortlist from A."""
import supertrend as a
import argparse,json,unittest
from pathlib import Path
import numpy as np

A_SHA='dc4fa475c75cb127f9f4603a6e72bd2fe09ff98831a00f9520d6ddc42de74c31'
STATES_SHA='6ce57fa48a5041b11e365af77b855a7f0959e9e7de977657f054cbcba4796018'
PRED_SHA='145414d030e5a1c8aa1018e5193d5fa0422c0461fb39326466d934a9ffe66c94'
FIXED=(5,10,3.)
GRID=[FIXED]+[(tf,w,k) for tf in (1,5,15) for w in (5,10,20) for k in (1.5,2.,3.) if (tf,w,k)!=FIXED]

def prior_data(path,d,p50):
    e=a.archive_eval(d)
    a.src.expect(path/'estados_ST.npz',STATES_SHA)
    a.src.expect(path/'predicciones_ST_OOF.npz',PRED_SHA)
    with np.load(path/'estados_ST.npz',allow_pickle=False) as f:
        if any(not np.array_equal(f[k],d[k]) for k in ('start','end')) or f['tfs'].tolist()!=a.TFS:raise ValueError('A states keys')
        s=f['signals']
    if s.shape!=(len(e),3) or not np.isin(s,[-1,0,1]).all():raise ValueError('A states')
    with np.load(path/'predicciones_ST_OOF.npz',allow_pickle=False) as f:
        for k in ('start','end','year','phase','Y'):
            if not np.array_equal(f[k],d[k][e]):raise ValueError('A OOF '+k)
        if not np.array_equal(f['P50'],p50[e]) or not np.array_equal(f['goals'],a.GOALS) or not np.array_equal(f['signals'],s[e]):raise ValueError('A OOF parity')
        b=f['M5_base'];p=f['M5_st']
    if b.shape!=(e.sum(),4) or p.shape!=b.shape or not np.isfinite(b).all() or not np.isfinite(p).all() or not ((b>=0)&(b<=1)&(p>=0)&(p<=1)).all():raise ValueError('A OOF probability')
    return s,b,p

def extract(t,b,d,fixed):
    S=np.zeros((len(d['start']),len(GRID)),np.int8)
    for tf in a.TFS:
        e,v=a.bars(t,b,tf)
        for j,(f,w,k) in enumerate(GRID):
            if f!=tf:continue
            if w==10 and k==3.:
                # Replay fixed states to verify same panel and implementation, not only SHA.
                s,_=a.supertrend(e,v,tf,w,k);z=a.sample(e,s,d['start'],tf)
                if not np.array_equal(z,fixed[:,a.TFS.index(tf)]):raise ValueError('A state parity')
            else:
                s,_=a.supertrend(e,v,tf,w,k);z=a.sample(e,s,d['start'],tf)
            S[:,j]=z
            print('M',tf,'ATR',w,'x',k,'fases con señal',int((z!=0).sum()),flush=True)
        del e,v
    return S

def year_parts(d,y):
    tr=(d['year']<y)&(d['end']<=a.cutoff(y))
    te=d['archived']&(d['year']==y)
    if not te.any() or not tr.any() or (d['year'][tr]>=y).any():raise ValueError('fold')
    return tr,te

def year_base(d,x,y):
    tr,te=year_parts(d,y)
    return tr,te,a.fit_predict(x,d['Y'],tr,te)

def year_candidate(d,x,s,tr,te,b):
    xx=np.concatenate([x,np.broadcast_to(s[:,None,None],(len(s),4,1))],axis=-1)
    p=a.fit_predict(xx,d['Y'],tr,te)
    p[s[te]==0]=b[s[te]==0]
    return p

def candidate_stat(p,Y,s):
    loss,ok,_=a.phase_loss(p,Y,np.ones(Y.shape,bool))
    return dict(sum=float(loss.sum()),n=int(ok.sum()),coverage=float((s!=0).mean()))

def select(scores,year,grid=GRID):
    # Only three chronological, archived validation years preceding the outer test.
    inner=list(range(year-3,year))
    eligible=[]
    for i in range(len(grid)):
        r=[scores[y][i] for y in inner]
        if any(z['coverage']<.90 or z['n']<100 for z in r):continue
        loss=sum(z['sum'] for z in r)/sum(z['n'] for z in r)
        eligible.append((loss,i))
    if not eligible:raise ValueError('no eligible nested configuration')
    best=min(z[0] for z in eligible)
    # Stable preference: fixed M5 first, then grid order, only for negligible ties.
    i=min(i for loss,i in eligible if loss<=best+1e-12)
    return i,dict(inner_years=inner,n_eligible=len(eligible),chosen_brier=float(next(z[0] for z in eligible if z[1]==i)),config=list(grid[i]))

def nested(d,S,p50,A_base,A_st,outer=a.YEARS,grid=GRID):
    n=len(d['year'])
    if S.shape!=(n,len(grid)) or not np.isin(S,[-1,0,1]).all():raise ValueError('grid states')
    x=a.features(d);Y=d['Y'];p0=np.full(Y.shape,np.nan);p1=p0.copy();signal=np.zeros(n,np.int8);chosen=np.full(n,-1,np.int16)
    stats={};audit={}
    for y in outer:
        # Calculate inner OOF scores only after the respective validation year has ended.
        for v in range(y-3,y):
            if v in stats:continue
            tr,te,b=year_base(d,x,v)
            stats[v]=[]
            for j in range(len(grid)):
                p=year_candidate(d,x,S[:,j],tr,te,b)
                stats[v].append(candidate_stat(p,Y[te],S[te,j]))
            print('Validación interna',v,'configuraciones',len(grid),flush=True)
        j,receipt=select(stats,y,grid)
        tr,te,b=year_base(d,x,y)
        p0[te]=b;p1[te]=year_candidate(d,x,S[:,j],tr,te,b)
        chosen[te]=j;signal[te]=S[te,j];audit[str(y)]=receipt
        print('Test',y,'selección causal',receipt,flush=True)
    e=d['archived']&np.isin(d['year'],outer)
    if not np.isfinite(p0[e]).all() or not np.isfinite(p1[e]).all() or np.isfinite(p1[~e]).any():raise ValueError('OOF coverage')
    if not np.allclose(p0[e],A_base,rtol=0,atol=1e-9):raise ValueError('baseline A parity')
    same=chosen[e]==0
    if not np.allclose(p1[e][same],A_st[same],rtol=0,atol=1e-9):raise ValueError('fixed A parity')
    return p0,p1,signal,chosen,audit

def report(d,p0,p1,signal,chosen,audit,p50,A_st):
    e=a.archive_eval(d);mask=np.broadcast_to(e[:,None],d['Y'].shape)
    full=a.metrics(p0,p1,d,signal,mask);gated=a.metrics(p0,p1,d,signal,mask&(p50[:,None]>=a.GOALS[None,:]))
    a_full=np.full(d['Y'].shape,np.nan);a_full[e]=A_st
    loss,ok,_=a.phase_loss(p1,d['Y'],mask)
    fixed,ok2,_=a.phase_loss(a_full,d['Y'],mask)
    if not np.array_equal(ok,ok2):raise ValueError('fixed masks')
    v=a.contrast(loss,fixed,d['year'][ok],d['start'][ok])
    cov={str(y):float((signal[e&(d['year']==y)]!=0).mean()) for y in a.YEARS}
    gates={'coverage_each_year_ge_90pct':min(cov.values())>=.90,'valid_each_year_ge_100':min(full['valid_by_year'].values())>=100}
    for nm,z in [('coin',full.get('vs_coin')),('base',full.get('vs_base')),('fixed_A_M5',v)]:
        gates[nm+'_reduction_ge_1pct']=bool(z and z['reduction']>=.01)
        gates[nm+'_ci_lower_positive']=bool(z and z['ci95'][0]>0)
        gates[nm+'_4_of_5_years']=bool(z and sum(q>0 for q in z['annual'].values())>=4)
    return dict(stage='R17.4-B',status='EXPLORATORY_PASS' if all(gates.values()) else 'NO_PASS' if gates['coverage_each_year_ge_90pct'] and gates['valid_each_year_ge_100'] else 'INCONCLUSIVE_COVERAGE',
                primary='nested_preopen_27_grid',configuration_count=len(GRID),selected_by_year=audit,coverage=cov,all=full,c122_gated=gated,vs_fixed_A_M5=v,gates=gates,archive=int(e.sum()),holdout_accessed=False)

class Tests(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(len(GRID),27);self.assertEqual(len(set(GRID)),27);self.assertEqual(GRID[0],FIXED)
    def test_past_only(self):
        r={y:[dict(sum=100.,n=200,coverage=.99),dict(sum=50.,n=200,coverage=.95)] for y in range(2017,2021)}
        i,z=select(r,2020,GRID[:2]);self.assertEqual(i,1);self.assertEqual(z['inner_years'],[2017,2018,2019])
        r[2020][0]['sum']=0;r[2020][1]['sum']=1000
        self.assertEqual(select(r,2020,GRID[:2])[0],1)
    def test_coverage_tie(self):
        r={y:[dict(sum=50.,n=200,coverage=.99),dict(sum=50.,n=200,coverage=.95)] for y in range(2017,2020)}
        self.assertEqual(select(r,2020,GRID[:2])[0],0)
        r[2018][0]['coverage']=.899
        self.assertEqual(select(r,2020,GRID[:2])[0],1)
    def test_stat(self):
        Y=np.array([[1,2,0,3],[2,0,0,0]])
        r=candidate_stat(np.full(Y.shape,.5),Y,np.array([1,0]))
        self.assertEqual(r,dict(sum=.5,n=2,coverage=.5))
    def test_nested_e2e(self):
        yr=np.repeat(np.arange(2014,2025),121);n=len(yr)
        t=np.concatenate([a.cutoff(v)+np.arange(121)*1440*a.M for v in range(2014,2025)])
        ac=np.ones(n,bool);ac[120::121]=False
        s=np.resize([1,-1],n);Y=np.repeat(np.where(s==1,1,2)[:,None],4,axis=1)
        d=dict(year=yr,start=t,end=t+a.M,phase=np.resize(a.PHASES,n),Y=Y,archived=ac)
        e=a.archive_eval(d);b,p=a.predict(d,np.zeros(n,np.int8))
        S=np.column_stack([np.zeros(n,np.int8),s])
        p0,p1,st,ch,au=nested(d,S,np.full(n,30.),b[e],p[e],grid=GRID[:2])
        self.assertTrue((ch[e]==1).all());self.assertTrue(np.isnan(p1[~e]).all())
        z=report(d,p0,p1,st,ch,au,np.full(n,30.),p[e]);self.assertEqual(z['status'],'EXPLORATORY_PASS')
        json.dumps(z,allow_nan=False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--execute',action='store_true')
    for k in ('panel','labels','forecasts','prior','out'):p.add_argument('--'+k,type=Path)
    u=p.parse_args()
    a.src.expect(Path(a.__file__),A_SHA);a.src.expect(Path(a.src.__file__),a.SRC_SHA)
    if u.self_test:unittest.main(argv=['optimizar_ST.py'],verbosity=2);return
    if not u.execute or not all((u.panel,u.labels,u.forecasts,u.prior,u.out)) or u.out.exists():p.error('explicit --execute, paths, new out')
    d,p50=a.verify_input(u.labels,u.forecasts);s,b0,b1=prior_data(u.prior,d,p50)
    t,b=a.src.panel(u.panel);S=extract(t,b,d,s);del t,b
    p0,p1,signal,chosen,audit=nested(d,S,p50,b0,b1)
    z=report(d,p0,p1,signal,chosen,audit,p50,b1);u.out.mkdir(parents=True)
    e=a.archive_eval(d)
    np.savez_compressed(u.out/'predicciones_ST_opt_OOF.npz',start=d['start'][e],end=d['end'][e],year=d['year'][e],phase=d['phase'][e],Y=d['Y'][e],goals=a.GOALS,P50=p50[e],BASE=p0[e],ST=p1[e],A_M5=b1,signal=signal[e],chosen=chosen[e],grid=np.array(GRID))
    np.savez_compressed(u.out/'estados_ST_grid.npz',start=d['start'],end=d['end'],signals=S,grid=np.array(GRID))
    z.update(inputs=dict(panel_report_sha256=a.src.PANEL_SHA,labels_sha256=a.B0_SHA,c122_oof_sha256=a.OOF_SHA,prior_states_sha256=STATES_SHA,prior_oof_sha256=PRED_SHA,source_A_sha256=A_SHA,script_sha256=a.src.sha(Path(__file__))),
             output_sha256=a.src.sha(u.out/'predicciones_ST_opt_OOF.npz'),states_sha256=a.src.sha(u.out/'estados_ST_grid.npz'))
    (u.out/'informe_R17_4_B.json').write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
    print(json.dumps(z,indent=2,allow_nan=False));print('Informe:',u.out/'informe_R17_4_B.json')
if __name__=='__main__':main()
