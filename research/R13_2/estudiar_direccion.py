"""R13.2. Indicadores de apertura y ablación causal, sin leer precios 2025–26."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import argparse,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd,sklearn
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
M=60_000_000_000;CUT=pd.Timestamp('2025-01-01',tz='UTC').value
TFS=(5,15,30,60,240)
FAMILIES=['mom','trend','pos','shape','vol']
def div(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float)
    return np.divide(a,b,out=np.full(np.broadcast(a,b).shape,np.nan),where=np.isfinite(b)&(abs(b)>1e-12))
def roll(a,n,method='mean'):
    return getattr(pd.Series(a).rolling(n),method)().to_numpy()
def ema(a,n,alpha=None):
    a=np.asarray(a,float);i=np.flatnonzero(np.isfinite(a));out=np.full(len(a),np.nan)
    if len(i)<n:return out
    # Exact seeded recursion; only leading undefined values or rare flat denominator.
    k=i[0]+n-1
    if k>=len(a):return out
    if not np.isfinite(a[i[0]:k+1]).all():
        # Undefined early ratios are omitted, without imputing a price.
        return pd.Series(a).ewm(alpha=alpha or 2/(n+1),adjust=False,min_periods=n).mean().to_numpy()
    out[k:]=pd.Series(np.r_[a[i[0]:k+1].mean(),a[k+1:]]).ewm(alpha=alpha or 2/(n+1),adjust=False,ignore_na=True).mean().to_numpy()
    return out
def shift(a,k):return np.r_[np.full(k,np.nan),a[:-k]]
def tf_bars(t,b,k):
    a=np.flatnonzero(t%(k*M)==0);a=a[a+k<=len(t)];a=a[t[a+k-1]-t[a]==(k-1)*M]
    o=b[a,0].astype(float);c=b[a+k-1,3].astype(float);h=np.empty(len(a));l=h.copy()
    # Keep memory bounded.
    for i in range(0,len(a),20000):
        ix=a[i:i+20000,None]+np.arange(k)
        h[i:i+len(ix)]=b[ix,1].max(1);l[i:i+len(ix)]=b[ix,2].min(1)
    e=t[a]+k*M
    assert (e<=CUT).all() and np.diff(e).min()>=k*M
    return e,o,h,l,c
def indicators(e,o,h,l,c,k):
    gap=np.r_[True,np.diff(e)!=k*M];previous=np.where(gap,o,shift(c,1))
    delta=c-previous
    tr=np.maximum(h,previous)-np.minimum(l,previous)
    atr=ema(tr,14,1/14);slow=ema(tr,56,1/56)
    # Price in ticks; normalized signed measures dimensionless.
    up=ema(np.maximum(delta,0),14,1/14);dn=ema(np.maximum(-delta,0),14,1/14)
    rsi=div(up-dn,up+dn)
    m12=ema(c,12);m26=ema(c,26);mac=m12-m26;sig=ema(mac,9)
    f={'mom_rsi14':rsi,'mom_macd':div(mac,atr),'mom_macd_hist':div(mac-sig,atr)}
    # Compound the observed one-bar returns, without artificial inter-gap jump.
    for n in (3,6,12):f[f'mom_roc{n}']=div(roll(delta,n,'sum'),atr*np.sqrt(n))
    ph=shift(h,1);pl=shift(l,1);dh=h-ph;dl=pl-l
    plus=np.where((dh>dl)&(dh>0)&~gap,dh,0);minus=np.where((dl>dh)&(dl>0)&~gap,dl,0)
    di1=div(ema(plus,14,1/14),atr);di2=div(ema(minus,14,1/14),atr)
    dx=div(abs(di1-di2),di1+di2)
    f.update(trend_plusDI=di1,trend_minusDI=di2,trend_DIbalance=di1-di2,trend_ADX=ema(dx,14,1/14))
    for n in (10,20,50):
        ma=ema(c,n)
        f[f'trend_slope{n}']=div(ma-shift(ma,3),atr)
        f[f'trend_distEMA{n}']=div(c-ma,atr)
    std=pd.Series(c).rolling(20).std(ddof=0).to_numpy()
    f['pos_bb20']=div(c-roll(c,20),2*std)
    for n in (10,20,50):
        hi=roll(h,n,'max');lo=roll(l,n,'min')
        f[f'pos_don{n}']=div(2*c-hi-lo,hi-lo)
        f[f'pos_distH{n}']=div(hi-c,atr)
        f[f'pos_distL{n}']=div(c-lo,atr)
        f[f'pos_break{n}']=np.where(np.isfinite(shift(hi,1)),(c>shift(hi,1)).astype(float)-(c<shift(lo,1)),np.nan)
    for n in (5,14):
        f[f'pos_hilo{n}']=roll(np.where(gap,np.nan,((h>ph).astype(float)-(l<pl))),n)
        body=c-o;wick=(np.minimum(c,o)-l)-(h-np.maximum(c,o))
        f[f'shape_body{n}']=div(roll(body,n,'sum'),roll(h-l,n,'sum'))
        f[f'shape_wick{n}']=div(roll(wick,n,'sum'),roll(h-l,n,'sum'))
        f[f'shape_up{n}']=roll(np.sign(body),n)
        f[f'shape_eff{n}']=div(roll(delta,n,'sum'),roll(abs(delta),n,'sum'))
        f[f'shape_alt{n}']=roll(np.where(gap,np.nan,np.sign(delta)!=np.sign(shift(delta,1))),n)
    f.update(vol_atr14=atr/10,vol_atr56=slow/10,vol_ratio=div(atr,slow),vol_BBwidth=4*std/10,
       vol_compress=div(roll(h,5,'max')-roll(l,5,'min'),roll(h,20,'max')-roll(l,20,'min')),
       vol_gap20=roll(gap.astype(float),20),vol_span20=div(e-shift(e,19),19*k*M))
    return f
def previous(t,b,full):
    x=pd.DataFrame(index=full.index)
    for lag in (1,2,3):
        ok=full.row_id-full.row_id.shift(lag)==lag
        assert (full.end.shift(lag)[ok]<=full.start[ok]).all()
        x[f'A_lag{lag}']=full.A.shift(lag).where(ok)
        x[f'net_lag{lag}']=(full.net/full.R).shift(lag).where(ok)
    x['A_same']=full.groupby('phase').A.shift()
    ends=np.searchsorted(t,full.start)
    for k in (15,30,60,120,240,480):
        st=ends-k;ok=(st>=0)&(t[np.maximum(st,0)]==full.start.values-k*M)&(t[ends-1]==full.start.values-M)
        vals=np.full((len(full),2),np.nan)
        for q in np.array_split(np.flatnonzero(ok),20):
            ix=st[q,None]+np.arange(k);v=b[ix];assert (np.diff(t[ix],axis=1)==M).all()
            h=v[:,:,1].max(1);l=v[:,:,2].min(1);c=v[:,-1,3];o=v[:,0,0];w=h-l
            vals[q,0]=np.divide(c-o,w,out=np.zeros(len(q)),where=w>0);vals[q,1]=np.divide(2*c-h-l,w,out=np.zeros(len(q)),where=w>0)
        x[f'ret_range_{k}']=vals[:,0];x[f'close_pos_{k}']=vals[:,1]
    return x
def summarize(g):
    h=g.A!=0;pred=g.A_pred.to_numpy();truth=g.A.to_numpy();err=pred-truth
    acc=np.where(pred[h]==0,.5,np.sign(pred[h])==np.sign(truth[h])).mean()
    u=abs(g.U_pred-g.U);d=abs(g.D_pred-g.D)
    return dict(n=len(g),MSE_A=np.mean(err**2),MAE_A=np.mean(abs(err)),accuracy=acc,AUC=roc_auc_score(truth[h]>0,pred[h]),MAE_joint=(u+d).mean()/2,MAE_U=u.mean(),MAE_D=d.mean())
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path('R13_2/resultados'));args=ap.parse_args()
    root=args.root;out=args.out;out.mkdir(parents=True,exist_ok=True)
    full=pd.read_csv(root/'R10_1/resultados/excursiones.csv').sort_values('start').reset_index(drop=True)
    full['A']=(full.U-full.D)/full.R
    assert len(full)==11637 and full.year.between(2016,2024).all() and full.end.max()<=CUT and full.A.between(-1,1).all()
    assert (full.end.values[:-1]<=full.start.values[1:]).all()
    d=full[full.eligible].reset_index(drop=True);n=len(d);assert n==11237
    t0=np.load(root/'R12_2/tmp/t.npy',mmap_mode='r');n0=np.searchsorted(t0,CUT);t=t0[:n0];b=np.load(root/'R12_2/tmp/b.npy',mmap_mode='r')[:n0]
    base=previous(t,b,full).loc[full.eligible].reset_index(drop=True)
    # Preserve exact calendar order as R13.1.
    cal=pd.get_dummies(d.phase,dtype=float).reindex(columns=['TK','TK+LD','LD','LD+NY','NY']).join(d.duration/60)
    prior=cal.join(base)
    new={};cov=[]
    for k in TFS:
        e,o,h,l,c=tf_bars(t,b,k)
        f=indicators(e,o,h,l,c,k);f['vol_age']=np.zeros(len(e))
        j=np.searchsorted(e,d.start,'right')-1;ok=j>=0
        assert (e[j[ok]]<=d.start.values[ok]).all()
        for name,v in f.items():
            z=np.full(n,np.nan);z[ok]=v[j[ok]]
            if name=='vol_age':z[ok]=(d.start.values[ok]-e[j[ok]])/M
            new[f'M{k}_{name}']=z
            cov.append(dict(feature=f'M{k}_{name}',tf=k,family=name.split('_')[0],available=np.isfinite(z).mean()))
        print('TF',k,'barras',len(e),'edad max min',np.nanmax(new[f'M{k}_vol_age']),flush=True)
    new=pd.DataFrame(new);new.replace([np.inf,-np.inf],np.nan,inplace=True)
    pd.DataFrame(cov).to_csv(out/'cobertura.csv',index=False)
    with np.load(root/'R09_1_tensores/contexto.npz',allow_pickle=False) as x:
        assert np.array_equal(x['row_id'][:n],d.row_id)
        c122=pd.DataFrame(x['c122'][:n],columns=['C122_'+f for f in x['c122_features']])
    c122.replace([np.inf,-np.inf],np.nan,inplace=True)
    rx=prior.join(c122);families={k:[f for f in new if '_'+k+'_' in f] for k in FAMILIES}
    ctrl=rx.join(new[families['vol']]);signed=[f for f in new if f not in families['vol']]
    complete=ctrl.join(new[signed])
    # Correlation per phase and period (demean only on valid paired records).
    stats=[];yr=d.year.to_numpy();y=d.A.to_numpy()
    for name in new:
        r={'feature':name}
        for label,mask in [('dev',yr<=2019),('eval',yr>=2020)]+[(str(a),yr==a) for a in range(2020,2025)]:
            z=pd.DataFrame({'x':new[name],'y':d.A,'phase':d.phase})[mask].dropna()
            zz=z[['x','y']]-z.groupby('phase')[['x','y']].transform('mean')
            r['r_'+label]=zz.x.corr(zz.y);r['n_'+label]=len(z)
        r['sign_years']=sum(np.sign(r['r_dev'])==np.sign(r['r_'+str(a)]) for a in range(2020,2025));stats.append(r)
    pd.DataFrame(stats).sort_values('r_dev',key=abs,ascending=False).to_csv(out/'correlaciones.csv',index=False)
    sets={'RIDGE_CAL':cal,'RIDGE_R131':prior,'RIDGE_C122':rx,'RIDGE_CTRL':ctrl,'RIDGE_FULL':complete,'HGB_CTRL':ctrl,'HGB_FULL':complete}
    for fam in FAMILIES[:-1]:
        sets['ADD_'+fam]=ctrl.join(new[families[fam]])
        sets['NO_'+fam]=complete.drop(columns=families[fam])
    for k in TFS:sets[f'NO_M{k}']=complete.drop(columns=[f for f in signed if f.startswith(f'M{k}_')])
    for k in TFS:sets[f'ONLY_M{k}']=ctrl.join(new[[f for f in signed if f.startswith(f'M{k}_')]])
    r50=pd.read_csv(root/'R09_distribucion/resultados/predicciones.csv').query('model=="HGB_C122"').set_index('row_id')
    outp=[];params=dict(max_iter=80,max_leaf_nodes=15,learning_rate=.06,min_samples_leaf=45,l2_regularization=2.,early_stopping=False,random_state=67)
    for year in range(2020,2025):
        tr=yr<year;te=yr==year;g=d.loc[te,['row_id','year','phase','start','A','U','D']].copy()
        assert d.end[tr].max()<=g.start.min()
        preds={'SIMETRIA':np.zeros(te.sum())}
        for name,X in sets.items():
            if name.startswith('HGB'):
                model=HistGradientBoostingRegressor(**params)
            else:model=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),Ridge(alpha=100))
            # Suppress features that have no variance or no observations (imputer preserves dimensions).
            model.fit(X.loc[tr],y[tr]);p=model.predict(X.loc[te]).clip(-1,1)
            assert np.isfinite(p).all();preds[name]=p
        for name,p in preds.items():
            z=g.copy();z['model']=name;z['A_pred']=p;R=r50.loc[z.row_id,'P50'].values;z['U_pred']=R*(1+p)/2;z['D_pred']=R*(1-p)/2;outp.append(z)
        print('Fold',year,'train',tr.sum(),'test',te.sum(),flush=True)
    p=pd.concat(outp,ignore_index=True)
    for name,by in [('modelos',['model']),('anual',['model','year']),('fase',['model','phase'])]:
        s=pd.DataFrame([dict(zip(by,key))|summarize(g) for key,g in p.groupby(by)])
        s.to_csv(out/(name+'.csv'),index=False)
    s=pd.read_csv(out/'modelos.csv')
    # R13.1 replay before interpreting any changes.
    prev=pd.read_csv(root/'R13_1/resultados/piloto.csv').set_index('model')
    replay=s.set_index('model').loc['RIDGE_R131']
    for key in ('MSE_A','MAE_A','MAE_joint','MAE_U','MAE_D'):
        assert abs(replay[key]-prev.loc['RIDGE_DIR',key])<1e-10,(key,replay[key],prev.loc['RIDGE_DIR',key])
    print('Paridad R13.1 PASS',flush=True)
    reference=p[p.model=='SIMETRIA'].sort_values('start').reset_index(drop=True);assert len(reference)==6449
    L={}
    for name,g in p.groupby('model'):
        g=g.sort_values('start');assert np.array_equal(g.row_id,reference.row_id)
        e=g.A_pred-g.A;L[name]=np.c_[e**2,abs(e),(abs(g.U_pred-g.U)+abs(g.D_pred-g.D))/2,abs(g.U_pred-g.U),abs(g.D_pred-g.D)]
    prim=[('RIDGE_R131','SIMETRIA'),('RIDGE_FULL','RIDGE_R131'),('RIDGE_FULL','RIDGE_CTRL'),('HGB_FULL','HGB_CTRL'),('RIDGE_FULL','SIMETRIA')]
    pairs=prim+[(a,'RIDGE_CTRL') for a in sets if a.startswith(('ADD_','ONLY_'))]+[('RIDGE_FULL',a) for a in sets if a.startswith('NO_')]+[('RIDGE_CTRL','RIDGE_R131'),('HGB_FULL','SIMETRIA'),('RIDGE_CAL','SIMETRIA')]
    diff=np.concatenate([L[a]-L[b] for a,b in pairs],axis=1)
    rng=np.random.default_rng(137);draw=np.zeros((5000,diff.shape[1]+1))
    for year,ix in reference.groupby('year').groups.items():
        w=(reference.start.values[ix]+3*1440*M)//(7*1440*M);w-=w.min();nw=w.max()+1
        z=np.zeros((nw,diff.shape[1]+1));np.add.at(z,w,np.c_[diff[ix],np.ones(len(ix))])
        ind=(rng.integers(nw,size=(5000,(nw+3)//4,1))+np.arange(4))%nw;ind=ind.reshape(5000,-1)[:,:nw]
        for i in range(0,5000,250):draw[i:i+250]+=z[ind[i:i+250]].sum(1)
    sim=draw[:,:-1]/draw[:,[-1]];ci=np.quantile(sim,[.025,.975],axis=0);sim99=np.quantile(sim,[.005,.995],axis=0)
    contrasts=[]
    for j,(a,b) in enumerate(pairs):
        for k,m in enumerate(['MSE_A','MAE_A','MAE_joint','MAE_U','MAE_D']):
            col=j*5+k;contrasts.append(dict(model=a,reference=b,metric=m,delta=diff[:,col].mean(),low95=ci[0,col],high95=ci[1,col],low99=sim99[0,col],high99=sim99[1,col],primary=j<len(prim) and k==0))
    pd.DataFrame(contrasts).to_csv(out/'contrastes.csv',index=False)
    (out/'config.json').write_text(json.dumps(dict(protocol='R13.2',commit='9daefe816fb6dc8053506482f1bfaf0fb153729d',n=n,eval_n=len(reference),tf=TFS,features={k:list(v.columns) for k,v in sets.items()},params=params,sklearn=sklearn.__version__,numpy=np.__version__,pandas=pd.__version__,source={str(f):hashlib.sha256((root/f).read_bytes()).hexdigest() for f in ['R10_1/resultados/excursiones.csv','R09_distribucion/resultados/predicciones.csv','R09_1_tensores/contexto.npz']},cutoff='2025-01-01 UTC'),indent=2))
    print(s.sort_values('MSE_A').round(6).to_string(index=False))
    print(pd.DataFrame(contrasts).query('primary').round(6).to_string(index=False))
    print('FIN R13.2',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('No ejecutar con -O')
    main()
