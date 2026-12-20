"""R14.3: fixed empirical nearest-neighbour reference and phase-level selection."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import argparse,sys,json
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'R14_2'))
from alcance_pendiente import M,CUT,HORIZONS,GOALS,prefix,paths,sim,selftest,summarize

def estimate(features,y,mask,x,k=64):
    z=np.flatnonzero(mask)
    if not len(z):return .5
    z=z[np.argsort(np.sum((features[z]-x)**2,axis=1),kind='stable')[:k]]
    return (y[z].sum()+.5)/(len(z)+1)

def boot(z,columns,fun):
    rng=np.random.default_rng(137);tot=np.zeros((5000,len(columns)))
    for _,g in z.groupby('year'):
        w=(g.start.to_numpy()+3*1440*M)//(7*1440*M);w-=w.min();n=int(w.max()+1)
        a=np.zeros((n,len(columns)));np.add.at(a,w,g[columns].to_numpy(float))
        idx=(rng.integers(n,size=(5000,(n+3)//4,1))+np.arange(4))%n
        tot+=a[idx.reshape(5000,-1)[:,:n]].sum(1)
    val=fun(tot);val=val[np.isfinite(val)]
    return np.quantile(val,[.025,.975,.00125,.99875]) if len(val) else [np.nan]*4

def ratio(a,b):
    return np.divide(a,b,out=np.full_like(a,np.nan,dtype=float),where=b!=0)

def compare(d):
    z=d.copy();z['delta']=(z.p_HIST_TRAY-z.y)**2-(z.p_SIMPLE64-z.y)**2;z['count']=1
    ci=boot(z,['delta','count'],lambda x:ratio(x[:,0],x[:,1]))
    sens=(((z.p_HIST_TRAY-z.y_possible)**2-(z.p_SIMPLE64-z.y_possible)**2).mean())
    delta=z.delta.mean();rel=-delta/np.mean((z.p_SIMPLE64-z.y)**2)
    years=int((z.groupby('year').delta.mean()<0).sum())
    sides=all(boot(v,['delta','count'],lambda x:ratio(x[:,0],x[:,1]))[0]<=0 for _,v in z.groupby('side'))
    return dict(n=len(z),delta=delta,relative=rel,lo95=ci[0],hi95=ci[1],lo99_75=ci[2],hi99_75=ci[3],years=years,sides=sides,possible_delta=sens,PASS=bool(ci[3]<0 and rel>=.01 and years>=4 and sides and sens<=0))

def selection(g):
    # group contains only CLEAN risk events, one or both orientations per phase.
    ix=['row_id','year','phase','start'];p=g.pivot(index=ix,columns='side',values=['p_HIST_TRAY','p_SIMPLE64','y','y_possible','delta']).reindex(columns=pd.MultiIndex.from_product([['p_HIST_TRAY','p_SIMPLE64','y','y_possible','delta'],['U','D']]))
    out=p.index.to_frame(index=False).reset_index(drop=True)
    y=p['y'].to_numpy(float);yp=p['y_possible'].to_numpy(float);di=p['delta'].to_numpy(float)
    out['any_y']=np.nan_to_num(y).max(1);out['both_discordant']=np.isfinite(y).all(1)&(np.nansum(y,axis=1)==1)
    for name in ['HIST_TRAY','SIMPLE64','DIST']:
        pp=p['p_'+name].to_numpy(float) if name!='DIST' else di
        v=np.where(np.isfinite(pp),pp,-np.inf);choose=(v[:,1]>v[:,0]).astype(int);same=v[:,1]==v[:,0]
        choose[same]=(di[same,1]>di[same,0]).astype(int)
        valid=~(same&(di[:,0]==di[:,1]))
        score=v[np.arange(len(v)),choose];score=np.where(valid,score,np.nan)
        out[name+'_score']=score;out[name+'_y']=np.where(valid,y[np.arange(len(v)),choose],np.nan)
        out[name+'_yp']=np.where(valid,yp[np.arange(len(v)),choose],np.nan)
        out[name+'_side']=np.where(valid,choose,-1)
    out=out.sort_values('start').reset_index(drop=True)
    for name in ['HIST_TRAY','SIMPLE64']:
        # Rolling windows count only actual eligible emissions (drop abstentions).
        threshold=pd.Series(np.nan,index=out.index)
        for _,v in out[out[name+'_score'].notna()].groupby('phase'):
            threshold.loc[v.index]=v[name+'_score'].shift().rolling(252,min_periods=63).quantile(.8)
        out[name+'_sel']=out[name+'_score']>threshold
    return out

def report_selection(g,all_n):
    g=g[g.year>=2021].copy();stats=[];direction=[]
    for name in ['HIST_TRAY','SIMPLE64','DIST']:
        v=g[g.both_discordant];a=v[name+'_y'].notna()
        direction.append(dict(model=name,n=len(v),emitted=int(a.sum()),accuracy=v.loc[a,name+'_y'].mean()))
        if name=='DIST':continue
        s=g[name+'_sel'];y=g[name+'_y'];yp=g[name+'_yp']
        stats.append(dict(model=name,n=len(g),all_n=all_n,emissions=int(y.notna().sum()),base=y.mean(),selected=int(s.sum()),true_selected=int(y[s].sum()),coverage=s.mean(),coverage_all=s.sum()/all_n,precision=y[s].mean(),precision_possible=yp[s].mean(),pmean=g.loc[s,name+'_score'].mean(),recall=y[s].sum()/g.any_y.sum()))
        g[name+'_num']=np.where(s,y,0);g[name+'_den']=s.astype(int)
    ci=boot(g,['HIST_TRAY_num','HIST_TRAY_den','SIMPLE64_num','SIMPLE64_den'],lambda a:ratio(a[:,0],a[:,1])-ratio(a[:,2],a[:,3]))
    a,b=stats;delta=a['precision']-b['precision'];cov=a['coverage']-b['coverage']
    years=0
    for _,v in g.groupby('year'):
        if v.HIST_TRAY_num.sum()/max(1,v.HIST_TRAY_den.sum())>v.SIMPLE64_num.sum()/max(1,v.SIMPLE64_den.sum()):years+=1
    poss=a['precision_possible']-b['precision_possible']
    return stats,direction,dict(delta=delta,lo95=ci[0],hi95=ci[1],lo99_75=ci[2],hi99_75=ci[3],delta_coverage=cov,years=years,possible_delta=poss,PASS=bool(ci[2]>0 and delta>=.02 and abs(cov)<=.02 and years>=3 and poss>=0))

def main():
    pa=argparse.ArgumentParser();pa.add_argument('--root',type=Path,default=Path('.'));pa.add_argument('--out',type=Path,default=Path('R14_3/resultados'));a=pa.parse_args();r=a.root;out=a.out;out.mkdir(parents=True,exist_ok=True)
    selftest()
    assert estimate(np.array([[0.],[1.]]),np.array([1,0]),np.array([1,1],bool),np.array([0.]),1)==.75
    sys.path.insert(0,str(r/'R11_1'));from caracterizar_adversidad import bounds
    d=pd.read_csv(r/'R10_1/resultados/excursiones.csv').query('eligible').sort_values('start').reset_index(drop=True)
    N=len(d);assert N==11237 and d.end.max()<=CUT
    labels=pd.read_csv(r/'R11_1/resultados/objetivos.csv.gz').query('eligible').set_index(['row_id','side','target_pips']).sort_index()
    ts=np.load(r/'R12_2/tmp/t.npy',mmap_mode='r');n=np.searchsorted(ts,CUT);t=ts[:n];b=np.load(r/'R12_2/tmp/b.npy',mmap_mode='r')[:n]
    st=np.searchsorted(t,d.start);en=np.searchsorted(t,d.end);atr=d.ATR_anchor.to_numpy();keys=list(zip(d.phase,d.duration))
    L=np.empty((N,2,4,3),int)
    for i,(s,e) in enumerate(zip(st,en)):
        z=b[s:e];assert len(z)==d.duration[i] and t[s]==d.start[i] and t[e-1]+M==d.end[i] and (np.diff(t[s:e])==M).all()
        for si in range(2):
            for j,goal in enumerate(GOALS):L[i,si,j]=bounds((1-2*si)*(z-z[0,0]),int(goal*10))
    ix=pd.MultiIndex.from_product([d.row_id,['U','D'],GOALS],names=['row_id','side','target_pips'])
    np.testing.assert_array_equal(L.reshape(-1,3),labels.loc[ix,['hit_minute','A_pre_inf_tick','A_pre_sup_tick']].to_numpy())
    print('Etiquetas 89896 PASS',flush=True)
    ref=pd.read_csv(r/'R09_distribucion/resultados/predicciones.csv').query('model=="HGB_C122"').set_index('row_id')
    old=pd.read_csv(r/'R14_2/resultados/resumen.csv').query('model=="HIST_TRAY"').set_index(['horizon','task'])
    allpred=[];summary=[];comp=[];sel=[];direction=[];selco=[];cal=[];detail=[];annual=[]
    for h in HORIZONS:
        ids=np.flatnonzero(d.duration.to_numpy()>h);P=np.full((N,5),np.nan);A={}
        for i in ids:
            P[i]=prefix(b[st[i]:st[i]+h],h);A[i]=paths(b[st[i]:en[i]],h).astype(np.int32)
            if i%101==0:np.testing.assert_array_equal(P[i],prefix(b[st[i]:en[i]],h))
        fav=P[:,:2,None];opp=P[:,[1,0],None];delta=P[:,2,None,None]*np.array([1,-1])[None,:,None];goal=GOALS[None,None,:];at=atr[:,None,None]
        pending=fav<goal;alive=pending&(opp<=.2*goal+1e-9);hit=L[:,:,:,0]>h;clean=hit&(L[:,:,:,2]<=2*goal);possible=hit&(L[:,:,:,1]<=2*goal)
        assert np.array_equal(pending[ids],((L[:,:,:,0]<0)|(L[:,:,:,0]>h))[ids])
        # Nonnegative distances in risk universe, clipping only for already resolved cases.
        F=np.stack([np.log1p(np.maximum(0,(goal-delta)/at)),np.log1p(np.maximum(0,(.2*goal+delta)/at)),np.broadcast_to(opp/goal,(N,2,4))],axis=-1)
        records=[]
        for yr in range(2020,2025):
            train=ids[d.year.to_numpy()[ids]<yr];test=ids[d.year.to_numpy()[ids]==yr];hist={}
            for i in train:hist.setdefault(keys[i],[]).append(i)
            for i in test:
                jj=np.array(hist[keys[i]][-252:]);assert d.end.iloc[jj].max()<=d.start.iloc[i]
                scale=ref.loc[d.row_id[i],'P50']/np.median(d.R.to_numpy()[jj]/atr[jj]);aa=np.stack([A[v] for v in jj]);sc=scale/(10*atr[jj])
                pp=np.zeros((2,4,3));ss=np.zeros((2,4,2));rr=jj[::-1]
                for s in range(2):
                    pp[s]=sim(aa[:,s],sc,P[i,2]*(1-2*s),P[i,1-s])
                    for j in range(4):
                        x=F[i,s,j];fs=F[rr,:,j].reshape(-1,3)
                        ss[s,j,0]=estimate(fs[:,:1],hit[rr,:,j].ravel(),pending[rr,:,j].ravel(),x[:1]) if pending[i,s,j] else 1
                        ss[s,j,1]=estimate(fs,clean[rr,:,j].ravel(),alive[rr,:,j].ravel(),x) if alive[i,s,j] else 0
                ss[:,:,0]=np.minimum.accumulate(ss[:,:,0],axis=1);ss[:,:,1]=np.minimum(ss[:,:,1],ss[:,:,0])
                for s in range(2):
                    for j,g in enumerate(GOALS):
                        meta=dict(row_id=int(d.row_id[i]),year=yr,phase=d.phase[i],start=int(d.start[i]),horizon=h,side=['U','D'][s],goal=int(g),delta=float(delta[i,s,0]))
                        if pending[i,s,j]:records.append(meta|dict(task='HIT',y=int(hit[i,s,j]),y_possible=int(hit[i,s,j]),p_HIST_TRAY=pp[s,j,0],p_SIMPLE64=ss[s,j,0]))
                        if alive[i,s,j]:records.append(meta|dict(task='CLEAN',y=int(clean[i,s,j]),y_possible=int(possible[i,s,j]),p_HIST_TRAY=pp[s,j,1],p_SIMPLE64=ss[s,j,1]))
                hist[keys[i]].append(i)
            print(f'{h} min {yr}: {len(test)} fases',flush=True)
        df=pd.DataFrame(records);allpred.append(df)
        for task,z in df.groupby('task'):
            bv=np.mean((z.p_HIST_TRAY-z.y)**2);assert len(z)==old.loc[(h,task),'n'] and abs(bv-old.loc[(h,task),'brier'])<1e-12
            for name in ['HIST_TRAY','SIMPLE64']:
                v=z.assign(p=z['p_'+name]);summary.append(dict(horizon=h,task=task,model=name)|summarize(v))
                for j,g in v.groupby('goal'):detail.append(dict(horizon=h,task=task,model=name,goal=j)|summarize(g))
                for yr,g in v.groupby('year'):annual.append(dict(horizon=h,task=task,model=name,year=yr)|summarize(g))
                for k,g in v.groupby(np.minimum(9,(v.p*10).astype(int))):cal.append(dict(horizon=h,task=task,model=name,bin=k,n=len(g),pmean=g.p.mean(),observed=g.y.mean()))
            if task=='CLEAN':comp.append(dict(horizon=h)|compare(z))
        for j,z in df[df.task=='CLEAN'].groupby('goal'):
            p=selection(z);a1,b1,c1=report_selection(p,int((d.year.iloc[ids]>=2021).sum()))
            sel.extend(dict(horizon=h,goal=j)|s for s in a1);direction.extend(dict(horizon=h,goal=j)|s for s in b1);selco.append(dict(horizon=h,goal=j)|c1)
        print(f'{h} min: paridad HIST_TRAY PASS',flush=True)
        del A
    for name,rows in [('resumen',summary),('contrastes_brier',comp),('seleccion',sel),('contrastes_seleccion',selco),('direccion',direction),('calibracion',cal),('objetivos',detail),('anual',annual)]:
        v=pd.DataFrame(rows);v.to_csv(out/(name+'.csv'),index=False)
        if name in ['resumen','contrastes_brier','seleccion','contrastes_seleccion','direccion']:print(name+'\n'+v.round(6).to_string(index=False),flush=True)
    pd.concat(allpred,ignore_index=True).to_csv(out/'predicciones.csv.gz',index=False,compression='gzip')
    print('FIN R14.3, 2025–26 no evaluados',flush=True)
if __name__=='__main__':main()
