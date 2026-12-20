"""R14.2 coherent pending hit/clean labels and historical trajectory comparator."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import argparse,sys,json
from pathlib import Path
import numpy as np,pandas as pd,sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score,average_precision_score
M=60_000_000_000;CUT=pd.Timestamp('2025-01-01',tz='UTC').value
HORIZONS=(5,15,30,60);GOALS=np.array([10,20,30,40]);PARAM=dict(max_iter=80,max_leaf_nodes=15,learning_rate=.06,min_samples_leaf=45,l2_regularization=2,early_stopping=False,random_state=67)
def prefix(b,h):
    o=b[0,0];p=b[:h];c=p[-1,3]
    return np.array([(p[:,1].max()-o)/10,(o-p[:,2].min())/10,(c-o)/10,np.abs(np.diff(np.r_[o,p[:,3]])).sum()/10,(c-(o if h==5 else p[-6,3]))/10])
def paths(b,h):
    # Signed high, low and open in ticks relative to the prior observed close.
    v=b[h:]-b[h-1,3]
    return np.stack([np.stack([np.maximum.accumulate(v[:,1]),np.minimum.accumulate(v[:,2]),v[:,0],v[:,2]]),np.stack([np.maximum.accumulate(-v[:,2]),np.minimum.accumulate(-v[:,1]),-v[:,0],-v[:,1]])])
def sim(a,scales,delta,opp):
    # a: historical scenario x four arrays x time. scales maps ticks to current pips.
    # First historical bar hitting translated threshold. Binary search cumulative highs.
    n,_,L=a.shape;goal=(GOALS[None,:]-delta)/scales[:,None]
    hit=a[:,0,-1,None]>=goal-1e-9
    lo=np.zeros((n,4),int);hi=np.full((n,4),L,int);k=np.arange(n)[:,None]
    while (lo<hi).any():
        mid=(lo+hi)//2;v=a[k,0,np.minimum(mid,L-1)]
        ge=(v>=goal-1e-9)|(mid>=L)
        hi=np.where(ge,mid,hi);lo=np.where(ge,lo,np.minimum(mid+1,L))
    j=np.minimum(lo,L-1)
    past=np.where(j>0,a[k,1,np.maximum(j-1,0)],0)
    op=a[k,2,j];low=a[k,3,j]
    lower=np.maximum(opp,-delta-scales[:,None]*np.minimum(past,op))
    upper=np.where(op>=goal-1e-9,lower,np.maximum(lower,-delta-scales[:,None]*low))
    safe=hit&(upper<=.2*GOALS+1e-9);possible=hit&(lower<=.2*GOALS+1e-9)
    assert not (safe&~possible).any()
    return np.stack([hit.mean(0),safe.mean(0),possible.mean(0)],axis=1)
def selftest():
    b=np.array([[1000,1000,1000,1000]]*5+[[1000,1200,950,1100],[1100,1400,1090,1300]])
    a=paths(b,5);x=sim(a[0][None],np.array([.1]),0,0)
    assert np.array_equal(x[:,0],[1,1,1,1]) and x[0,1]==0 and x[0,2]==1 and x[3,1]==1
    p=prefix(b,5);b2=b.copy();b2[5:]+=123;assert np.array_equal(p,prefix(b2,5))
    ref=-b[:,[0,2,1,3]];np.testing.assert_array_equal(paths(ref,5)[1],a[0])
    # A gap opening beyond target makes low in hit bar irrelevant.
    bb=np.array([[1000,1000,1000,1000]]*5+[[1400,1410,800,1000]])
    z=sim(paths(bb,5)[0][None],np.array([.1]),0,0);assert z[3,1]==1
    assert sim(a[0][None],np.array([.1]),0,9)[3,2]==0
    print('Sintéticas: prefijo, simetría, orden y ambigüedad intravela PASS',flush=True)
def boot(g):
    # delta by row, resample weeks within years including all phases with risk.
    rng=np.random.default_rng(137);total=np.zeros((5000,2))
    for _,z in g.groupby('year'):
        w=(z.start.to_numpy()+3*1440*M)//(7*1440*M);w-=w.min();n=int(w.max()+1)
        a=np.zeros((n,2));np.add.at(a,w,np.c_[z.delta,np.ones(len(z))])
        idx=(rng.integers(n,size=(5000,(n+3)//4,1))+np.arange(4))%n
        total+=a[idx.reshape(5000,-1)[:,:n]].sum(1)
    return np.quantile(total[:,0]/total[:,1],[.025,.975,.05/32,1-.05/32])
def summarize(g):
    y=g.y.to_numpy();p=g.p.to_numpy()
    return dict(n=len(g),observed=y.mean(),pmean=p.mean(),brier=np.mean((p-y)**2),auc=roc_auc_score(y,p) if len(np.unique(y))==2 else np.nan,ap=average_precision_score(y,p) if y.sum()>0 else np.nan)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path('R14_2/resultados'));ap.add_argument('--smoke',action='store_true');a=ap.parse_args();selftest()
    if a.smoke:return
    r=a.root;out=a.out;out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(r/'R11_1'));from caracterizar_adversidad import bounds
    d=pd.read_csv(r/'R10_1/resultados/excursiones.csv').query('eligible').sort_values('start').reset_index(drop=True)
    N=len(d);assert N==11237 and d.end.max()<=CUT
    labels=pd.read_csv(r/'R11_1/resultados/objetivos.csv.gz').query('eligible').set_index(['row_id','side','target_pips']).sort_index()
    assert len(labels)==N*8
    ts=np.load(r/'R12_2/tmp/t.npy',mmap_mode='r');n=np.searchsorted(ts,CUT);t=ts[:n];b=np.load(r/'R12_2/tmp/b.npy',mmap_mode='r')[:n]
    st=np.searchsorted(t,d.start);en=np.searchsorted(t,d.end);atr=d.ATR_anchor.to_numpy();keys=list(zip(d.phase,d.duration))
    labels_np=np.empty((N,2,4,3),int)
    for i,(s,e) in enumerate(zip(st,en)):
        a0=b[s:e];assert len(a0)==d.duration[i] and t[s]==d.start[i] and t[e-1]+M==d.end[i] and (np.diff(t[s:e])==M).all()
        for si,side in enumerate(['U','D']):
            for j,goal in enumerate(GOALS):
                labels_np[i,si,j]=bounds((1 if si==0 else -1)*(a0-a0[0,0]),int(goal*10))
    ix=pd.MultiIndex.from_product([d.row_id,['U','D'],GOALS],names=['row_id','side','target_pips'])
    np.testing.assert_array_equal(labels_np.reshape(-1,3),labels.loc[ix,['hit_minute','A_pre_inf_tick','A_pre_sup_tick']].to_numpy())
    print('Paridad R11.1: 89896 etiquetas y cotas M1 PASS',flush=True)
    ref=pd.read_csv(r/'R09_distribucion/resultados/predicciones.csv').query('model=="HGB_C122"').set_index('row_id')
    # Expand phase -> two orientations -> four goals. All features causal, labels separate.
    res=[];counts=[];coverage=[];cross=0
    for h in HORIZONS:
        valid=d.duration.to_numpy()>h;ids=np.flatnonzero(valid)
        P=np.full((N,5),np.nan);A={}
        for i in ids:
            P[i]=prefix(b[st[i]:st[i]+h],h)
            if i%101==0:np.testing.assert_array_equal(P[i],prefix(b[st[i]:en[i]],h))
            A[i]=paths(b[st[i]:en[i]],h).astype(np.int32)
        pi=np.repeat(ids,8);si=np.tile(np.repeat(np.arange(2),4),len(ids));gi=np.tile(np.arange(4),len(ids)*2);goal=GOALS[gi]
        fav=P[pi,si];opp=P[pi,1-si];sign=1-2*si;delta=P[pi,2]*sign;at=atr[pi]
        y=labels_np[pi,si,gi];pending=fav<goal;alive=pending&(opp<=.2*goal+1e-9)
        assert np.array_equal(pending,(y[:,0]<0)|(y[:,0]>h))
        hit=(y[:,0]>h);clean=hit&(y[:,2]<=2*goal);possible=hit&(y[:,1]<=2*goal)
        assert not (clean&~alive).any() and not (possible&~alive).any()
        phase=pd.get_dummies(d.phase,dtype=float).reindex(columns=['TK','TK+LD','LD','LD+NY','NY']).to_numpy()[pi]
        X=np.c_[phase,(d.duration.to_numpy()[pi]-h)/60,goal/at,at,fav/at,opp/at,delta/at,(goal-delta)/at,opp/goal,P[pi,3]/at,P[pi,4]*sign/at]
        assert np.isfinite(X).all()
        for year in range(2020,2025):
            train= d.year.to_numpy()[pi]<year;test=d.year.to_numpy()[pi]==year;ti=np.flatnonzero(test);trainids=ids[d.year.to_numpy()[ids]<year];testids=ids[d.year.to_numpy()[ids]==year]
            assert d.end.iloc[trainids].max()<=d.start.iloc[testids].min()
            ph=np.full((len(ti),3),np.nan);hist={}
            for i in trainids:hist.setdefault(keys[i],[]).append(i)
            for k,i in enumerate(testids):
                jj=np.array(hist[keys[i]][-252:]);assert d.end.iloc[jj].max()<=d.start.iloc[i]
                scale=ref.loc[d.row_id[i],'P50']/np.median(d.R.to_numpy()[jj]/atr[jj])
                aa=np.stack([A[v] for v in jj]);sc=scale/(10*atr[jj])
                for s in range(2):ph[k*8+s*4:k*8+s*4+4]=sim(aa[:,s],sc,P[i,2]*(1-2*s),P[i,1-s])
                hist[keys[i]].append(i)
            assert np.isfinite(ph).all() and (ph[:,1]<=ph[:,2]+1e-12).all() and (ph[:,2]<=ph[:,0]+1e-12).all()
            pred={'HIST_TRAY':ph.copy()}
            for name in ['LOG','HGB']:
                pp=np.zeros((len(ti),3))
                for col,mask,lab in [(0,pending,hit),(1,alive,clean)]:
                    mod=make_pipeline(StandardScaler(),LogisticRegression(C=.01,max_iter=400)) if name=='LOG' else HistGradientBoostingClassifier(**PARAM)
                    mod.fit(X[train&mask],lab[train&mask]);pp[:,col]=mod.predict_proba(X[ti])[:,1]
                # Enforce monotonicity only among pending targets; earlier reached targets set 1.
                hh=pp[:,0].copy();hh[~pending[ti]]=1;hh=np.minimum.accumulate(hh.reshape(-1,4),axis=1).ravel();cross+=np.count_nonzero(abs(pp[:,0]-hh)>1e-12);pp[:,0]=hh
                pp[:,1]=np.where(alive[ti],np.minimum(pp[:,1],pp[:,0]),0);pp[:,2]=np.nan
                pred[name]=pp
            meta=pd.DataFrame({'row_id':d.row_id.to_numpy()[pi[ti]],'year':year,'phase':d.phase.to_numpy()[pi[ti]],'start':d.start.to_numpy()[pi[ti]],'horizon':h,'side':np.where(si[ti]==0,'U','D'),'goal':goal[ti]})
            co=meta.copy();co['pending']=pending[ti];co['alive']=alive[ti];co['hit']=hit[ti];co['clean']=clean[ti];co['possible']=possible[ti];coverage.append(co)
            for name,pp in pred.items():
                for col,task,mask,lab in [(0,'HIT',pending,hit),(1,'CLEAN',alive,clean)]:
                    k=mask[ti];g=meta[k].copy();g['task']=task;g['model']=name;g['y']=lab[ti][k];g['y_possible']=possible[ti][k] if task=='CLEAN' else lab[ti][k];g['p']=pp[k,col];g['p_possible']=pp[k,2] if task=='CLEAN' else pp[k,col];res.append(g)
            print(f'{h} min {year}: fases {len(testids)}, pendientes {pending[ti].sum()}, vivos {alive[ti].sum()}',flush=True)
        del A
    df=pd.concat(res,ignore_index=True);cov=pd.concat(coverage,ignore_index=True);assert not df.duplicated(['row_id','horizon','side','goal','task','model']).any()
    for nm,ks in [('resumen',['horizon','task','model']),('anual',['horizon','task','model','year']),('fases',['horizon','task','model','phase']),('objetivos',['horizon','task','model','goal']),('lados',['horizon','task','model','side'])]:
        pd.DataFrame([dict(zip(ks,k))|summarize(g) for k,g in df.groupby(ks)]).to_csv(out/(nm+'.csv'),index=False)
    cov.groupby(['horizon','goal']).agg(n=('pending','size'),pending=('pending','sum'),alive=('alive','sum'),hit=('hit',lambda x:x.sum()),clean=('clean','sum'),possible=('possible','sum')).reset_index().to_csv(out/'cobertura.csv',index=False)
    df['bin']=np.minimum(9,np.floor(df.p*10)).astype(int)
    df.groupby(['horizon','task','model','bin']).agg(n=('y','size'),pmean=('p','mean'),observed=('y','mean')).reset_index().to_csv(out/'calibracion.csv',index=False)
    contrasts=[];gates=[]
    for (h,task),g in df.groupby(['horizon','task']):
        join=['row_id','side','goal'];base=g[g.model=='HIST_TRAY'].set_index(join).sort_index()
        for name in ['LOG','HGB']:
            f=g[g.model==name].set_index(join).sort_index();assert f.index.equals(base.index) and np.array_equal(f.y,base.y)
            z=f[['year','start']].copy();z['delta']=(f.p-f.y)**2-(base.p-base.y)**2
            z=z.reset_index();ci=boot(z);rel=-z.delta.mean()/np.mean((base.p-base.y)**2);years=int((z.groupby('year').delta.mean()<0).sum())
            sideci=[boot(v) for _,v in z.groupby('side')];side=all(v[0]<=0 for v in sideci)
            sens=True;dposs=np.nan;dposs_ref=np.nan
            if task=='CLEAN':
                dposs=np.mean((f.p-f.y_possible)**2-(base.p-base.y_possible)**2)
                dposs_ref=np.mean((f.p-f.y_possible)**2-(base.p_possible-base.y_possible)**2)
                sens=dposs<=0 and dposs_ref<=0
            contrasts.append(dict(horizon=h,task=task,model=name,delta=z.delta.mean(),relative=rel,low95=ci[0],high95=ci[1],low99_6875=ci[2],high99_6875=ci[3],possible_delta=dposs,possible_vs_possible_hist=dposs_ref))
            gates.append(dict(horizon=h,task=task,model=name,IC=ci[3]<0,material=rel>=.01,years=years,lados=side,sensitivity=sens,ADOPTAR=bool(ci[3]<0 and rel>=.01 and years>=4 and side and sens)))
    co=pd.DataFrame(contrasts);ga=pd.DataFrame(gates);co.to_csv(out/'contrastes.csv',index=False);ga.to_csv(out/'gates.csv',index=False)
    # Selection uses earlier predictions only, never labels.
    selected=[]
    for (h,task,model),g in df.groupby(['horizon','task','model']):
        g=g.sort_values('start').copy();g['threshold']=g.groupby(['phase','side','goal']).p.transform(lambda p:p.shift().rolling(252,min_periods=63).quantile(.8))
        g=g[g.year>=2021];m=g.p>g.threshold;z=g[m]
        selected.append(dict(horizon=h,task=task,model=model,n=len(g),selected=len(z),coverage=m.mean(),base=g.y.mean(),precision=z.y.mean(),pmean=z.p.mean(),lift=z.y.mean()/g.y.mean(),recall=z.y.sum()/g.y.sum()))
    pd.DataFrame(selected).to_csv(out/'seleccion.csv',index=False)
    (out/'config.json').write_text(json.dumps(dict(protocol='c406a15e1ec6db6344257252d6744e9e2af92bda',numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,n=N,horizons=HORIZONS,goals=GOALS.tolist(),bootstrap=5000,seed=137,monotonic_adjustment_including_known=int(cross),PARAM=PARAM),indent=2))
    print(pd.read_csv(out/'resumen.csv').round(5).to_string(index=False));print(co.round(6).to_string(index=False));print(ga.to_string(index=False));print(pd.read_csv(out/'seleccion.csv').round(5).to_string(index=False));print('FIN R14.2 sin 2025–26',flush=True)
if __name__=='__main__':
    assert __debug__
    main()
