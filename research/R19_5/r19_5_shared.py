"""R19.4 shared fit unchanged, annual scope extended through 2024."""
import numpy as np
import r19_5_base as base
req=base.require
PAIRS=base.PAIRS
def pooled(data,year):
    req(set(data)==set(PAIRS),'Universo G')
    x=[];target=[];atr=[];counts={}
    for p in PAIRS:
        d=data[p];req((d['year']<=2024).all(),'Datos exteriores')
        m=base.train_mask(d,year);a=d['atr'][m];n=len(a)
        req(n>=100 and np.isfinite(a).all() and (a>0).all() and np.isfinite(d['R'][m]).all(),'Ajuste '+p)
        x.append(d['X'][m]);target.append(d['R'][m]/a);atr.append(a)
        counts[p]=dict(n=n,max_end=int(d['end'][m].max()))
    N0=sum(map(len,atr));weights=[N0*a/(7*a.sum()) for a in atr]
    req(all(np.isclose(w.sum(),N0/7,rtol=1e-12) for w in weights),'Peso por par')
    return np.concatenate(x),np.concatenate(target),np.concatenate(weights),counts

def fold(data,year):
    x,y,w,counts=pooled(data,year);models=[]
    for q in base.Q:
        m=base.HistGradientBoostingRegressor(quantile=q,**base.PARAM)
        m.fit(x,y,sample_weight=w);models.append(m)
    result={};report={'train_by_pair':counts,'total_train':len(y),'embargo':int(base.embargo(year)),'fits':5,'pairs':{}}
    for p,d in data.items():
        result[p]={};report['pairs'][p]={}
        for s,delay in (('',1),('2',2)):
            ix=np.flatnonzero(base.emissions(d,year,delay));req(len(ix)>0,'Emisiones')
            raw,q=base.predict(models,d['X'+s][ix],d['atr'+s][ix])
            for j in sorted(set((0,len(ix)//2,len(ix)-1))):
                k=ix[j];u,v=base.predict(models,d['X'+s][k:k+1],d['atr'+s][k:k+1])
                req(base.eq(u[0],raw[j]) and base.eq(v[0],q[j]),'Prefijo G')
            result[p][s]=(ix,raw,q)
            report['pairs'][p]['PRE'+str(delay)]=dict(n=len(ix),crossings=int((np.diff(raw,axis=1)<0).any(1).sum()),negative=int((raw<0).any(1).sum()),prefix='PASS')
    return result,report

