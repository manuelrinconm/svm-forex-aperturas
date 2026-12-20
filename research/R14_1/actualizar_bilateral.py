"""R14.1: update entire phase extremes, isolate remaining excursions."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import argparse,json,sys
from pathlib import Path
import numpy as np,pandas as pd,sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import roc_auc_score
M=60_000_000_000;CUT=pd.Timestamp('2025-01-01',tz='UTC').value
Q=np.array([.1,.25,.5,.75,.9]);TARGET=np.array([10,20,30,40])
PARAM=dict(max_iter=80,max_leaf_nodes=15,learning_rate=.06,min_samples_leaf=45,l2_regularization=2,early_stopping=False,random_state=67)
HORIZONS=(5,15,30)
def prefix(b,n):
    b=b[:n];o=b[0,0];c=b[-1,3];u=b[:,1].max()-o;d=o-b[:,2].min();delta=c-o
    path=np.abs(np.diff(np.r_[o,b[:,3]])).sum()
    last=c-(o if n==5 else b[-6,3])
    return np.array([u,d,delta,path,last],float)/10
def observe(b,n):
    p=prefix(b,n);c=b[n-1,3];future=b[n:]
    y=np.array([max(0,future[:,1].max()-c),max(0,c-future[:,2].min())])/10
    total=np.array([b[:,1].max()-b[0,0],b[0,0]-b[:,2].min()])/10
    np.testing.assert_allclose(project(y,p),total,atol=1e-10,rtol=0)
    return p,y,total
def project(y,p):
    return np.maximum(y+np.array([p[2],-p[2]]),p[:2])
def project_q(q,p):
    return np.maximum(q+np.array([p[2],-p[2]])[:,None],p[:2,None])
def selftest():
    b=np.array([[100,108,99,105],[105,107,97,98],[98,110,96,109],[109,115,106,114],[114,120,112,118],[118,123,105,111],[111,115,100,104]])
    p,y,total=observe(b,5);assert np.allclose(y,[.5,1.8]);assert np.allclose(total,[2.3,.4])
    reflected=-b[:,[0,2,1,3]];pr,yr,tr=observe(reflected,5)
    np.testing.assert_allclose(yr,y[::-1]);np.testing.assert_allclose(tr,total[::-1]);np.testing.assert_allclose(pr[:2],p[:2][::-1]);assert pr[2]==-p[2]
    b2=b.copy();b2[5:]+=100;assert np.array_equal(prefix(b,5),prefix(b2,5))
    qq=np.array([[1,2,3,4,5],[2,4,6,8,10]],float);assert np.all(np.diff(project_q(qq,p),axis=1)>=0)
    print('Pruebas sintéticas: prefijo, reconstrucción, reflexión, cuantiles PASS',flush=True)
def score(q,y,pairs=None):
    e=y[:,None]-q;pin=np.maximum(Q*e,(Q-1)*e).mean(axis=1)
    out=dict(pinball=pin.mean(),pinball_U=pin[0],pinball_D=pin[1],mae=np.abs(e[:,2]).mean(),coverage80=np.mean((y>=q[:,0])&(y<=q[:,4])),width80=np.mean(q[:,4]-q[:,0]),gap_abs=abs(q[0,2]-q[1,2]),p_up=np.nan,brier_hit=np.nan,brier_U=np.nan,brier_D=np.nan,brier_sign=np.nan,accuracy=np.nan)
    if pairs is not None:
        h=((pairs[:,:,None]>=TARGET).mean(0)-(y[:,None]>=TARGET))**2
        s=pairs[:,0]-pairs[:,1];nn=(abs(s)>1e-10);p=(s[nn]>0).mean() if nn.any() else .5
        tie=abs(y[0]-y[1])<1e-10
        out.update(p_up=p,brier_hit=h.mean(),brier_U=h[0].mean(),brier_D=h[1].mean(),brier_sign=np.nan if tie else (p-(y[0]>y[1]))**2,accuracy=np.nan if tie else .5 if p==.5 else float((p>.5)==(y[0]>y[1])))
    return out
def boot(d,z):
    rng=np.random.default_rng(137);draw=np.zeros((5000,z.shape[1]+1))
    for _,ix in d.groupby('year').groups.items():
        w=(d.start.values[ix]+3*1440*M)//(7*1440*M);w-=w.min();n=int(w.max()+1)
        sums=np.zeros((n,z.shape[1]+1));np.add.at(sums,w,np.c_[z[ix],np.ones(len(ix))])
        ind=(rng.integers(n,size=(5000,(n+3)//4,1))+np.arange(4))%n
        draw+=sums[ind.reshape(5000,-1)[:,:n]].sum(1)
    return np.quantile(draw[:,:-1]/draw[:,[-1]],[.025,.975,.05/18,1-.05/18],axis=0)
def summarize(g):
    cols=['pinball','pinball_U','pinball_D','mae','coverage80','width80','gap_abs','p_up','brier_hit','brier_U','brier_D','brier_sign','accuracy']
    k=g.p_up.notna()&(abs(g.yU-g.yD)>1e-10)
    return dict(n=len(g),**g[cols].mean().to_dict(),AUC=roc_auc_score(g.yU[k]>g.yD[k],g.p_up[k]) if k.any() and (g.yU[k]>g.yD[k]).nunique()==2 else np.nan)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path('R14_1/resultados'));ap.add_argument('--smoke',action='store_true');a=ap.parse_args();selftest()
    if a.smoke:return
    r=a.root;out=a.out;out.mkdir(parents=True,exist_ok=True)
    d=pd.read_csv(r/'R10_1/resultados/excursiones.csv').query('eligible').sort_values('start').reset_index(drop=True)
    N=len(d);assert N==11237 and d.end.max()<=CUT and (d.end.values[:-1]<=d.start.values[1:]).all()
    ts=np.load(r/'R12_2/tmp/t.npy',mmap_mode='r');n=np.searchsorted(ts,CUT);t=ts[:n];b=np.load(r/'R12_2/tmp/b.npy',mmap_mode='r')[:n]
    start=np.searchsorted(t,d.start);end=np.searchsorted(t,d.end);atr=d.ATR_anchor.values;yz=d[['U','D']].values
    P=np.empty((3,N,5));Y=np.empty((3,N,2));maxerr=0
    for i,(s,e) in enumerate(zip(start,end)):
        assert len(b[s:e])==d.duration[i] and t[s]==d.start[i] and t[e-1]+M==d.end[i] and (np.diff(t[s:e])==M).all()
        for j,h in enumerate(HORIZONS):
            p,y,total=observe(b[s:e],h);P[j,i]=p;Y[j,i]=y;maxerr=max(maxerr,np.max(abs(total-yz[i])))
    assert maxerr<1e-9;print('Paridad R10.1 M1 U/D y continuidad PASS',maxerr,flush=True)
    # Prefix only re-extraction, including the byte-level cutoff before all future candles.
    for i in np.linspace(0,N-1,100,dtype=int):
        for j,h in enumerate(HORIZONS):
            np.testing.assert_array_equal(P[j,i],prefix(b[start[i]:start[i]+h],h))
    print('Prefijo causal real PASS (100 fases x 3 ventanas)',flush=True)
    with np.load(r/'R09_1_tensores/contexto.npz',allow_pickle=False) as zz:
        assert np.array_equal(zz['row_id'][:N],d.row_id);X=zz['c122'][:N].astype(float)
    X[~np.isfinite(X)]=np.nan
    ref=pd.read_csv(r/'R09_distribucion/resultados/predicciones.csv').query('model=="HGB_C122"').set_index('row_id');assert len(ref)==6449 and ref.index.is_unique
    sym=pd.read_csv(r/'R10_5/resultados/predicciones.csv').query('model=="SIM_R50"').set_index('row_id');cols=[f'{s}_P{p}' for s in ('U','D') for p in (10,25,50,75,90)]
    keys=list(zip(d.phase,d.duration));res=[];observed=[]
    for j,h in enumerate(HORIZONS):
        p=P[j];y=Y[j];x=np.c_[p/atr[:,None],np.log(atr)];yatr=y/atr[:,None]
        for year in range(2020,2025):
            tr=np.flatnonzero(d.year<year);te=np.flatnonzero(d.year==year);assert d.end.iloc[tr].max()<=d.start.iloc[te].min()
            preds={}
            for name,xx in [('HGB_CTRL',X),('HGB_PREFIX',np.c_[X,x])]:
                q=np.empty((len(te),2,5))
                for side in range(2):
                    for k,level in enumerate(Q):
                        model=HistGradientBoostingRegressor(loss='quantile',quantile=level,**PARAM).fit(xx[tr],yatr[tr,side],sample_weight=atr[tr]/atr[tr].mean())
                        q[:,side,k]=model.predict(xx[te])*atr[te]
                preds[name]=np.sort(q.clip(0),axis=2)
            hist={}
            for i in tr:hist.setdefault(keys[i],[]).append(i)
            for k,i in enumerate(te):
                ix=np.array(hist[keys[i]][-252:]);assert d.end.iloc[ix].max()<=d.start.iloc[i]
                rv=ref.loc[d.row_id[i],'P50'];scale=rv/np.median(d.R.values[ix]/atr[ix])
                base=yatr[ix];dist=((x[ix]-x[i])/np.where(x[ix].std(0)>1e-12,x[ix].std(0),1))**2
                nn=np.argsort(dist.sum(1),kind='stable')[:64]
                cand={'HIST_ATR':base*atr[i],'HIST_R50':base*scale,'KNN64':base[nn]*scale}
                metadata=dict(row_id=d.row_id[i],year=year,phase=d.phase[i],start=d.start[i],horizon=h)
                tie=abs(y[i,0]-y[i,1])<1e-10;sg=np.sign(p[i,2])
                observed.append(metadata|dict(ext_U=abs(p[i,0]-yz[i,0])<1e-9,ext_D=abs(p[i,1]-yz[i,1])<1e-9,future_U=y[i,0],future_D=y[i,1],future_R=y[i].sum(),R=yz[i].sum(),known_R=p[i,:2].sum(),persist_accuracy=np.nan if tie else .5 if sg==0 else float((sg>0)==(y[i,0]>y[i,1]))))
                def add(name,which,q,yy,v=None):
                    res.append(metadata|dict(model=name,target=which,yU=yy[0],yD=yy[1])|score(q,yy,v))
                for name,v in cand.items():
                    add(name,'FUTURE',np.quantile(v,Q,axis=0).T,y[i],v)
                    vt=project(v,p[i]);add(name,'TOTAL',np.quantile(vt,Q,axis=0).T,yz[i],vt)
                for name,q in preds.items():
                    add(name,'FUTURE',q[k],y[i]);add(name,'TOTAL',project_q(q[k],p[i]),yz[i])
                add('PRE_SIM','TOTAL',sym.loc[d.row_id[i],cols].to_numpy(float).reshape(2,5),yz[i])
                hist[keys[i]].append(i)
            print(f'{h} min {year} ajuste={len(tr)} evaluación={len(te)}',flush=True)
    df=pd.DataFrame(res);obs=pd.DataFrame(observed)
    assert (df.groupby(['horizon','model','target']).size()==6449).all() and len(obs)==3*6449
    for name,groups in [('resumen',['horizon','target','model']),('anual',['horizon','target','model','year']),('fase',['horizon','target','model','phase'])]:
        pd.DataFrame([dict(zip(groups,k))|summarize(g) for k,g in df.groupby(groups)]).to_csv(out/(name+'.csv'),index=False)
    obs.groupby('horizon')[['ext_U','ext_D','future_U','future_D','future_R','R','known_R','persist_accuracy']].mean().to_csv(out/'observado.csv')
    comps=[];gates=[];metrics=['pinball','pinball_U','pinball_D','mae']
    for h in HORIZONS:
        data=df[(df.horizon==h)&(df.target=='FUTURE')]
        pred={name:g.reset_index(drop=True) for name,g in data.groupby('model')}
        for name,refs in [('KNN64',['HIST_R50']),('HGB_PREFIX',['HGB_CTRL','HIST_R50'])]:
            checks=[];annual=[]
            for refname in refs:
                g=pred[name];f=pred[refname];assert np.array_equal(g.row_id,f.row_id)
                z=g[metrics].values-f[metrics].values;ci=boot(f,z);relative=-z[:,0].mean()/f.pinball.mean()
                for m,met in enumerate(metrics):comps.append(dict(horizon=h,model=name,reference=refname,metric=met,delta=z[:,m].mean(),low95=ci[0,m],high95=ci[1,m],low99_4444=ci[2,m],high99_4444=ci[3,m],relative_improvement=relative if m==0 else np.nan))
                checks.append([ci[3,0]<0,relative>=.01,(ci[0,1:3]<=0).all()]);annual.append(pd.Series(z[:,0]).groupby(f.year).mean()<0)
            ic,material,side=np.all(checks,axis=0);years=int(np.all(annual,axis=0).sum())
            gates.append(dict(horizon=h,model=name,IC_pass=ic,material_pass=material,lados_pass=side,years_better=years,ADOPTAR=bool(ic and material and side and years>=4)))
    co=pd.DataFrame(comps);ga=pd.DataFrame(gates);co.to_csv(out/'contrastes.csv',index=False);ga.to_csv(out/'gates.csv',index=False)
    (out/'config.json').write_text(json.dumps(dict(protocol_commit='3a205c9456c1e781a101df3398fe2ee41e916edb',numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,n=N,eval=6449,horizons=HORIZONS,parity=maxerr,PARAM=PARAM,bootstrap=5000,seed=137),indent=2))
    su=pd.read_csv(out/'resumen.csv')
    print(su[['horizon','target','model','n','pinball','mae','coverage80','accuracy','AUC','brier_sign']].round(5).to_string(index=False))
    print(co[co.metric=='pinball'].round(6).to_string(index=False));print(ga.to_string(index=False));print(pd.read_csv(out/'observado.csv').round(5).to_string(index=False));print('FIN R14.1. Sin 2025–26.',flush=True)
if __name__=='__main__':
    assert __debug__
    main()
