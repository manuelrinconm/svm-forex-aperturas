"""R14.5 frozen research kernel: no broker or market-data access."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import numpy as np
if not __debug__:raise RuntimeError("Run without -O: safety assertions required")
from collections import defaultdict,deque
import hashlib,json
M=60_000_000_000
GOALS=np.array([10,20,30,40])
MODELS=('HIST_TRAY','SCALE64','SIMPLE64')
PHASES=('TK','TK+LD','LD','LD+NY','NY')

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

def estimate(features,y,mask,x,k=64):
    z=np.flatnonzero(mask)
    if not len(z):return .5
    z=z[np.argsort(np.sum((features[z]-x)**2,axis=1),kind='stable')[:k]]
    return (y[z].sum()+.5)/(len(z)+1)

def bounds(b,goal):
    """b = signed OHLC displacement in ticks (0.1 pip), entry always zero."""
    hit=np.flatnonzero(b.max(1)>=goal)
    if not len(hit):return -1,-1,-1
    i=int(hit[0]);lo=max(0,int(-b[:i].min(initial=0)),int(-b[i,0]))
    hi=lo if b[i,0]>=goal else max(lo,int(-b[i].min()))
    return i+1,lo,hi

def check_input(meta,t,b,n,now):
    assert meta['phase'] in PHASES
    assert isinstance(meta['start'],(int,np.integer)) and isinstance(meta['end'],(int,np.integer))
    assert meta['start']%M==0 and meta['end']-meta['start']>5*M and (meta['end']-meta['start'])%M==0
    assert np.isfinite(meta['atr']) and meta['atr']>0
    assert t.shape==(n,) and b.shape==(n,4) and np.issubdtype(t.dtype,np.integer) and np.issubdtype(b.dtype,np.integer)
    assert np.array_equal(t,meta['start']+np.arange(n)*M) and t[-1]+M<=now
    assert (b>0).all() and (b[:,1]>=np.maximum(b[:,0],b[:,3])).all() and (b[:,2]<=np.minimum(b[:,0],b[:,3])).all()
    assert (b[:,1]>=b[:,2]).all()

def fingerprint(t,b):
    return hashlib.sha256(np.asarray(t,dtype='<i8').tobytes()+np.asarray(b,dtype='<i8').tobytes()).hexdigest()

def risk(p):
    fav=p[:2,None];opp=p[[1,0],None];delta=p[2]*np.array([1,-1])[:,None]
    pending=fav<GOALS;alive=pending&(opp<=.2*GOALS+1e-9)
    return pending,alive,GOALS-delta

def feature(p,scale):
    _,_,remaining=risk(p);opp=p[[1,0],None];delta=p[2]*np.array([1,-1])[:,None]
    return np.stack([np.log1p(np.maximum(0,remaining/scale)),np.log1p(np.maximum(0,(.2*GOALS+delta)/scale)),opp/GOALS],axis=-1)

def actual(p,b):
    assert len(b)>5
    L=np.empty((2,4,3),int)
    for s in range(2):
        for j,g in enumerate(GOALS):L[s,j]=bounds((1-2*s)*(b-b[0,0]),int(g*10))
    pending,alive,_=risk(p);hit=L[:,:,0]>5;clean=hit&(L[:,:,2]<=2*GOALS);possible=hit&(L[:,:,1]<=2*GOALS)
    assert np.array_equal(pending,(L[:,:,0]<0)|(L[:,:,0]>5)) and not (clean&~alive).any() and not (possible&~alive).any()
    return hit,clean,possible

def entry(meta,t,b,now):
    n=(meta['end']-meta['start'])//M;check_input(meta,t,b,n,now)
    p=prefix(b,5);hit,clean,possible=actual(p,b);pending,alive,_=risk(p)
    return dict(start=int(meta['start']),end=int(meta['end']),atr=float(meta['atr']),R=float((b[:,1].max()-b[:,2].min())/10),path=paths(b,5).astype(np.int32),features=feature(p,meta['atr']),pending=pending,alive=alive,hit=hit,clean=clean)

def policy(p,mask,remaining):
    idx=[(s,j) for s in range(2) for j in range(4) if mask[s,j]]
    if not idx:return None
    def key(x):
        s,j=x;return (p[s,j],remaining[s,j],-GOALS[j])
    best=max(idx,key=key)
    if sum(key(x)==key(best) for x in idx)>1:return None
    s,j=best;return dict(side=['U','D'][s],goal=int(GOALS[j]),p=float(p[s,j]),remaining=float(remaining[s,j]))

def queue252():return deque(maxlen=252)

def new_state():
    return dict(pool=defaultdict(queue252),scores=defaultdict(queue252),last_end=0)

def key(meta):return (meta['phase'],(meta['end']-meta['start'])//M)

def emit(state,meta,t,b,r50,now):
    check_input(meta,t,b,5,now)
    assert now==meta['start']+5*M and state['last_end']<=meta['start']
    assert np.isfinite(r50) and r50>0
    hist=state['pool'].get(key(meta),())
    assert hist and all(x['end']<=meta['start'] for x in hist)
    p=prefix(b,5);pending,alive,remaining=risk(p);F=feature(p,meta['atr'])
    scale=r50/np.median([x['R']/x['atr'] for x in hist]);assert scale>0
    aa=np.stack([x['path'] for x in hist]);sc=scale/(10*np.array([x['atr'] for x in hist]))
    rev=list(hist)[::-1];Fs=np.stack([x['features'] for x in rev])
    ps={k:np.zeros((2,4,2)) for k in MODELS};ph=np.empty((2,4,3))
    for s in range(2):
        ph[s]=sim(aa[:,s],sc,p[2]*(1-2*s),p[1-s])
        for j,g in enumerate(GOALS):
            fs=Fs[:,:,j].reshape(-1,3)
            for name,x in [('SCALE64',F[s,j].copy()),('SIMPLE64',F[s,j].copy())]:
                if name=='SCALE64':x[:2]=np.log1p(np.expm1(x[:2])*meta['atr']/scale)
                for k,mask,label in [(0,'pending','hit'),(1,'alive','clean')]:
                    mm=np.stack([z[mask][:,j] for z in rev]).ravel();yy=np.stack([z[label][:,j] for z in rev]).ravel()
                    if k==0:ps[name][s,j,k]=estimate(fs[:,:1],yy,mm,x[:1]) if pending[s,j] else 1
                    else:ps[name][s,j,k]=estimate(fs,yy,mm,x) if alive[s,j] else 0
    ps['HIST_TRAY']=ph[:,:,:2]
    for name in ['SCALE64','SIMPLE64']:
        a=ps[name];a[:,:,0]=np.minimum.accumulate(a[:,:,0],axis=1);a[:,:,1]=np.minimum(a[:,:,1],a[:,:,0])
    allowed=alive&(remaining>=10-1e-10);choices={}
    for name in MODELS:
        c=policy(ps[name][:,:,1],allowed,remaining)
        if c is not None:
            h=state['scores'].get((meta['phase'],name),())
            assert all(e<=meta['start'] for e,_ in h)
            q=float(np.quantile([v for _,v in h],.8)) if len(h)>=63 else None
            c.update(threshold=q,selected=bool(q is not None and c['p']>q))
        choices[name]=c
    return dict(meta=dict(meta),now=int(now),prefix_hash=fingerprint(t,b),r50=float(r50),scale=float(scale),choices=choices,p=ps,possible=ph[:,:,2],alive=alive,remaining=remaining)

def settle(state,receipt,t,b,now):
    meta=receipt['meta'];assert state['last_end']<=meta['start'] and now>=meta['end']
    # Recompute receipt against the pre-close state to reject stale/tampered emission.
    # For an unadjudicable phase t,b must be None; receipt still logged externally and scored in worst-case audit.
    if t is not None and b is not None:
        check_input(meta,t,b,(meta['end']-meta['start'])//M,now)
        assert fingerprint(t[:5],b[:5])==receipt['prefix_hash']
        again=emit(state,meta,t[:5],b[:5],receipt['r50'],receipt['now'])
        assert again['choices']==receipt['choices']
        hit,clean,poss=actual(prefix(b,5),b)
        e=entry(meta,t,b,now);state['pool'][key(meta)].append(e)
    else:
        assert t is None and b is None;clean=poss=None
    for name,c in receipt['choices'].items():
        if c is not None:state['scores'][(meta['phase'],name)].append((meta['end'],c['p']))
    state['last_end']=meta['end']
    if clean is None:return None
    return {n:None if c is None else (bool(clean[['U','D'].index(c['side']),list(GOALS).index(c['goal'])]),bool(poss[['U','D'].index(c['side']),list(GOALS).index(c['goal'])])) for n,c in receipt['choices'].items()}

def r50_from_features(model,x,names,asof,start,atr):
    assert asof<=start and list(names)==list(model['features122'])
    x=np.asarray(x,dtype=np.float32);assert x.shape==(122,) and np.isfinite(atr) and atr>0
    x=x.copy();x[~np.isfinite(x)]=np.nan
    a=np.array([r.predict(x[None,:])[0]*atr for r in model['quantiles']])
    assert np.isfinite(a).all()
    return float(np.sort(np.maximum(a,0))[2])
