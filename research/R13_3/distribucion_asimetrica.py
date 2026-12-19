"""R13.3 — orientación probabilística con parejas intactas; intensidad separada."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import argparse,sys,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd,sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor,HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
Q=np.array([.1,.25,.5,.75,.9]);TARGET=np.array([10,20,30,40])
PARAM=dict(max_iter=80,max_leaf_nodes=15,learning_rate=.06,min_samples_leaf=45,l2_regularization=2,early_stopping=False,random_state=67)
MODELS=['SIM','CAL','LOG','COND']
MET=['pinball','pinball_U','pinball_D','brier_hit','brier_U','brier_D','CRPS','MAE','coverage80','width80','p_up','brier_sign']
def quant(s,w):
    j=np.lexsort((w,s));s=s[j];w=w[j];w=w/w.sum()
    c=np.cumsum(w)-w/2
    return np.interp(Q,(c-c[0])/(c[-1]-c[0]),s) if len(s)>1 else np.repeat(s[0],5)
def crps(s,w,y):
    j=np.argsort(s);s=s[j];w=w[j]/w.sum()
    return np.dot(w,abs(s-y))-np.dot(w,s*(2*np.cumsum(w)-w-1))
def pairs(p,prob):
    hi=p.max(1);lo=p.min(1);prob=np.broadcast_to(prob,len(p))
    v=np.vstack([np.c_[hi,lo],np.c_[lo,hi]])
    w=np.r_[prob,1-prob]/len(p)
    assert np.allclose(w[:len(p)]+w[len(p):],1/len(p))
    assert np.allclose(v[:len(p)].sum(1),p.sum(1)) and np.array_equal(v[:len(p)],v[len(p):,::-1])
    return v,w
def score(v,w,y):
    qs=np.array([quant(v[:,j],w) for j in range(2)])
    e=y[:,None]-qs;l=np.maximum(Q*e,(Q-1)*e).mean(1)
    ph=(w[:,None,None]*(v[:,:,None]>=TARGET)).sum(0)
    h=((ph-(y[:,None]>=TARGET))**2).mean(1)
    untied=v[:,0]!=v[:,1];pup=w[v[:,0]>v[:,1]].sum()/w[untied].sum() if untied.any() else .5
    if abs(pup-.5)<1e-12:pup=.5
    return np.array([l.mean(),*l,h.mean(),*h,np.mean([crps(v[:,j],w,y[j]) for j in range(2)]),abs(y-qs[:,2]).mean(),((y>=qs[:,0])&(y<=qs[:,4])).mean(),(qs[:,4]-qs[:,0]).mean(),pup,(pup-(y[0]>y[1]))**2 if y[0]!=y[1] else np.nan]),qs
def boot(d,z):
    rng=np.random.default_rng(137);draw=np.zeros((5000,z.shape[1],2))
    for _,ix in d.groupby('year').groups.items():
        w=(d.start.values[ix]+3*86400*10**9)//(7*86400*10**9);w-=w.min();n=int(w.max()+1)
        sums=np.zeros((n,z.shape[1],2));np.add.at(sums[:,:,0],w,np.nan_to_num(z[ix],nan=0));np.add.at(sums[:,:,1],w,np.isfinite(z[ix]))
        ind=(rng.integers(n,size=(5000,(n+3)//4,1))+np.arange(4))%n
        draw+=sums[ind.reshape(5000,-1)[:,:n]].sum(1)
    return np.quantile(draw[:,:,0]/draw[:,:,1],[.025,.975,.05/12,1-.05/12],axis=0)
def selftest():
    p=np.array([[4.,2.],[0.,8.],[5.,5.],[10.,2.]])
    v,w=pairs(p,.5);y=np.array([3.,4.])
    np.testing.assert_allclose(np.array([quant(v[:,i],w) for i in range(2)]),np.quantile(v,Q,axis=0).T)
    a,qa=score(*pairs(p,np.array([.2,.3,.4,.8])),y);b,qb=score(*pairs(p,1-np.array([.2,.3,.4,.8])),y[::-1])
    np.testing.assert_allclose(qa,qb[::-1]);np.testing.assert_allclose(a[[0,1,2,3,4,5,6,7,8,9,11]],b[[0,2,1,3,5,4,6,7,8,9,11]])
    s=v[:,0];c=np.dot(w,abs(s-3))-.5*np.sum(w[:,None]*w[None,:]*abs(s[:,None]-s[None,:]));assert abs(c-crps(s,w,3))<1e-12
    # Orientation cannot alter either marginal of R or |A|, including ties.
    for prob in [.01,.5,.99,np.array([.1,.2,.3,.4])]:
        v,w=pairs(p,prob);assert np.allclose(w[:len(p)]+w[len(p):],1/len(p));assert np.allclose(abs(v[:,0]-v[:,1])/v.sum(1),np.tile(abs(p[:,0]-p[:,1])/p.sum(1),2))
    print('Pruebas sintéticas: simetría, reflexión, masa R/|A|, CRPS PASS',flush=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path('R13_3/resultados'));ap.add_argument('--smoke',action='store_true');a=ap.parse_args();selftest()
    if a.smoke:return
    r=a.root;out=a.out;out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(r/'R13_2'));from estudiar_direccion import previous,CUT
    full=pd.read_csv(r/'R10_1/resultados/excursiones.csv').sort_values('start').reset_index(drop=True);full['A']=(full.U-full.D)/full.R
    assert len(full)==11637 and full.end.max()<=CUT and full.A.between(-1,1).all() and (full.end.values[:-1]<=full.start.values[1:]).all()
    d=full[full.eligible].reset_index(drop=True);N=len(d);assert N==11237
    ts=np.load(r/'R12_2/tmp/t.npy',mmap_mode='r');n=np.searchsorted(ts,CUT);t=ts[:n];b=np.load(r/'R12_2/tmp/b.npy',mmap_mode='r')[:n]
    prev=previous(t,b,full).loc[full.eligible].reset_index(drop=True)
    # Prefix check on an earlier calendar cut (no subsequent labels/quotes).
    prefix=full.year<=2019;fp=full[prefix].copy();nt=np.searchsorted(t,fp.end.max());check=previous(t[:nt],b[:nt],fp).loc[fp.eligible].reset_index(drop=True)
    pd.testing.assert_frame_equal(check,prev.iloc[:len(check)].reset_index(drop=True))
    print('Prefijo causal R13.1 PASS',flush=True)
    cal=pd.get_dummies(d.phase,dtype=float).reindex(columns=['TK','TK+LD','LD','LD+NY','NY']).join(d.duration/60)
    x=cal.join(prev).to_numpy();atr=d.ATR_anchor.values;y=d[['U','D']].values;aa=d.A.values;mag=abs(aa);sg=aa>0
    with np.load(r/'R09_1_tensores/contexto.npz',allow_pickle=False) as zz:
        assert np.array_equal(zz['row_id'][:N],d.row_id);c11=zz['x'][:N]
    xm=np.column_stack([cal,c11,np.log(atr),abs(prev)]);xm[~np.isfinite(xm)]=np.nan
    xc=np.c_[x,mag,np.log1p(d.R.values/atr)]
    ref=pd.read_csv(r/'R09_distribucion/resultados/predicciones.csv').query('model=="HGB_C122"').set_index('row_id');assert ref.index.is_unique and len(ref)==6449
    sym=pd.read_csv(r/'R10_5/resultados/predicciones.csv').query('model=="SIM_R50"').set_index('row_id')
    symr=pd.read_csv(r/'R10_5/resultados/predicciones_R.csv').query('model=="SIM_R50"').set_index('row_id')
    cols=[f'{s}_P{p}' for s in ('U','D') for p in (10,25,50,75,90)]
    hist={};res=[];ints=[];parity=0;rp=0;keys=list(zip(d.phase,d.duration));z=y/atr[:,None]
    for year in range(2020,2025):
        train=np.flatnonzero(d.year<year);test=np.flatnonzero(d.year==year);assert d.end.iloc[train].max()<=d.start.iloc[test].min()
        tr=train[aa[train]!=0];models=[]
        for X in (x,xc):
            model=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),LogisticRegression(C=.01,max_iter=500));model.fit(X[tr],sg[tr]);models.append(model)
        logp=models[0].predict_proba(x[test])[:,1]
        hm=HistGradientBoostingRegressor(**PARAM).fit(xm[train],mag[train]).predict(xm[test]).clip(0,1)
        hp=HistGradientBoostingClassifier(**PARAM).fit(xm[train],mag[train]>=.5-1e-12).predict_proba(xm[test])[:,1]
        hist={};fixed={}
        for i in train:
            hist.setdefault(keys[i],[]).append(i)
            if aa[i]!=0:fixed.setdefault(keys[i],[]).append(i)
        for j,i in enumerate(test):
            ix=np.array(hist[keys[i]][-252:]);assert d.end.iloc[ix].max()<=d.start.iloc[i]
            p=z[ix]*atr[i];p*=ref.loc[d.row_id[i],'P50']/np.median(p.sum(1));m=abs(p[:,0]-p[:,1])/p.sum(1)
            xc_scenario=np.column_stack([np.tile(x[i],(len(p),1)),m,np.log1p(p.sum(1)/atr[i])])
            cond=models[1].predict_proba(xc_scenario)[:,1]
            fi=fixed[keys[i]];pc=(sg[fi].sum()+25)/(len(fi)+50)
            for name,prob in zip(MODELS,[.5,pc,logp[j],cond]):
                v,w=pairs(p,prob);s,qs=score(v,w,y[i]);res.append(dict(row_id=d.row_id[i],year=year,phase=d.phase[i],start=d.start[i],model=name,**dict(zip(MET,s)),A=aa[i],P50_gap=qs[0,2]-qs[1,2]))
                if name=='SIM':
                    parity=max(parity,np.max(abs(qs.ravel()-sym.loc[d.row_id[i],cols].to_numpy(float))))
                    rp=max(rp,np.max(abs(np.quantile(v.sum(1),Q)-symr.loc[d.row_id[i],[f'R_P{q}' for q in (10,25,50,75,90)]].to_numpy(float))))
            for name,mu,pr in [('HIST',mag[ix].mean(),(mag[ix]>=.5-1e-12).mean()),('HGB',hm[j],hp[j])]:
                ints.append(dict(row_id=d.row_id[i],year=year,phase=d.phase[i],start=d.start[i],model=name,mag=mag[i],mu=mu,prob=pr,mse=(mu-mag[i])**2,brier=(pr-(mag[i]>=.5-1e-12))**2))
            hist[keys[i]].append(i)
        print(year,'ajuste',len(train),'eval',len(test),'paridad',parity,rp,flush=True)
    assert parity<1e-8 and rp<1e-8;print('Paridad SIM_R50 U/D/R PASS',parity,rp,flush=True)
    df=pd.DataFrame(res);di=pd.DataFrame(ints);base=df[df.model=='SIM'].reset_index(drop=True);assert len(base)==6449
    def summarize(g):
        ok=g.A!=0
        return dict(n=len(g),**g[MET].mean().to_dict(),AUC=roc_auc_score(g.A[ok]>0,g.p_up[ok]),accuracy=np.where(g.p_up[ok]==.5,.5,(g.p_up[ok]>.5)==(g.A[ok]>0)).mean(),gap_abs=abs(g.P50_gap).mean())
    for nm,cols in [('resumen',['model']),('anual',['model','year']),('fase',['model','phase'])]:
        pd.DataFrame([dict(zip(cols,k if isinstance(k,tuple) else (k,)))|summarize(g) for k,g in df.groupby(cols)]).to_csv(out/(nm+'.csv'),index=False)
    for nm,cols in [('intensidad',['model']),('intensidad_anual',['model','year']),('intensidad_fase',['model','phase'])]:
        di.groupby(cols)[['mse','brier','mu','prob','mag']].mean().reset_index().to_csv(out/(nm+'.csv'),index=False)
    comparisons=[]
    for name,refname in [('CAL','SIM'),('LOG','SIM'),('COND','SIM'),('LOG','CAL'),('COND','CAL')]:
        g=df[df.model==name].reset_index(drop=True);h=df[df.model==refname].reset_index(drop=True);assert np.array_equal(g.row_id,base.row_id) and np.array_equal(h.row_id,base.row_id)
        mets=MET[:8]+['brier_sign'];z=g[mets].values-h[mets].values;ci=boot(base,z)
        for j,k in enumerate(mets):comparisons.append(dict(model=name,reference=refname,metric=k,delta=np.nanmean(z[:,j]),low95=ci[0,j],high95=ci[1,j],low99_1667=ci[2,j],high99_1667=ci[3,j]))
    g=di[di.model=='HGB'].reset_index(drop=True);h=di[di.model=='HIST'].reset_index(drop=True);assert np.array_equal(g.row_id,base.row_id) and np.array_equal(h.row_id,base.row_id)
    z=g[['mse','brier']].values-h[['mse','brier']].values;ci=boot(base,z)
    for j,k in enumerate(['mse_int','brier_int']):comparisons.append(dict(model='HGB_INT',reference='HIST',metric=k,delta=z[:,j].mean(),low95=ci[0,j],high95=ci[1,j],low99_1667=ci[2,j],high99_1667=ci[3,j]))
    co=pd.DataFrame(comparisons);co.to_csv(out/'contrastes.csv',index=False)
    gates=[]
    for name in MODELS[1:]:
        g=co[(co.model==name)&(co.metric=='pinball')];s=co[(co.model==name)&(co.reference=='SIM')&co.metric.isin(['pinball_U','pinball_D','brier_U','brier_D'])]
        a0=df[df.model==name].groupby('year').pinball.mean();b0=base.groupby('year').pinball.mean()
        gates.append(dict(model=name,IC_pass=bool((g.high99_1667<0).all()),lados_pass=bool((s.low95<=0).all()),years_better=int((a0<b0).sum()),adopt=bool((g.high99_1667<0).all() and (s.low95<=0).all() and (a0<b0).sum()>=4)))
    pd.DataFrame(gates).to_csv(out/'gates.csv',index=False)
    cfg=dict(protocol_commit='0680df04928631530347fce90201d372084a5a22',numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,n=N,eval_n=len(base),last_year=2024,parity_UD=parity,parity_R=rp,seed=137,features=prev.columns.tolist(),parameters=PARAM)
    (out/'config.json').write_text(json.dumps(cfg,indent=2))
    for n in ['resumen','anual','intensidad','gates']:
        print(n,pd.read_csv(out/(n+'.csv')).round(6).to_string(index=False),sep='\n')
    print(co[co.metric.isin(['pinball','mse_int','brier_int','brier_sign'])].round(7).to_string(index=False))
    print('FIN R13.3, no evaluación 2025–26',flush=True)
if __name__=='__main__':
    assert __debug__
    main()
