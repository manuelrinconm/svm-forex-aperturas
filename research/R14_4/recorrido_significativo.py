"""R14.4: matched-scale control, known remaining-distance filter, one choice per phase."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import sys, argparse, hashlib
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'R14_3'))
from seleccion_objetivos import estimate, ratio, M,CUT,HORIZONS,GOALS,prefix,summarize
MODELS=['HIST_TRAY','SCALE64','SIMPLE64'];MINIMA=(10,20,30)
def boot(z,cols,fun):
    rng=np.random.default_rng(137);tot=np.zeros((5000,len(cols)))
    for _,g in z.groupby('year'):
        w=(g.start.to_numpy()+3*1440*M)//(7*1440*M);w-=w.min();n=int(w.max()+1)
        a=np.zeros((n,len(cols)));np.add.at(a,w,g[cols].to_numpy(float))
        idx=(rng.integers(n,size=(5000,(n+3)//4,1))+np.arange(4))%n
        tot+=a[idx.reshape(5000,-1)[:,:n]].sum(1)
    v=fun(tot);v=v[np.isfinite(v)]
    return np.quantile(v,[.025,.975,.05/48,1-.05/48]) if len(v) else np.full(4,np.nan)
def compare(z):
    z=z.copy();z['delta_loss']=(z.p_HIST_TRAY-z.y)**2-(z.p_SCALE64-z.y)**2;z['count']=1
    ci=boot(z,['delta_loss','count'],lambda a:ratio(a[:,0],a[:,1]))
    delta=z.delta_loss.mean();rel=-delta/np.mean((z.p_SCALE64-z.y)**2)
    years=int((z.groupby('year').delta_loss.mean()<0).sum())
    sides=all(boot(v,['delta_loss','count'],lambda a:ratio(a[:,0],a[:,1]))[0]<=0 for _,v in z.groupby('side'))
    poss=((z.p_HIST_TRAY-z.y_possible)**2-(z.p_SCALE64-z.y_possible)**2).mean()
    return dict(n=len(z),delta=delta,relative=rel,lo95=ci[0],hi95=ci[1],lo_sim=ci[2],hi_sim=ci[3],years=years,sides=sides,possible_delta=poss,PASS=bool(ci[3]<0 and rel>=.01 and years>=4 and sides and poss<=0))
def choose(z,name):
    # Deterministic tie-break uses only observable inputs. Equal final keys across sides abstain.
    col='p_'+name
    v=z.sort_values(['row_id',col,'remaining','goal'],ascending=[True,False,False,True],kind='stable')
    top=v.drop_duplicates('row_id',keep='first')
    pairs=v.merge(top[['row_id',col,'remaining','goal']],on=['row_id',col,'remaining','goal'],how='inner')
    ties=pairs.row_id[pairs.row_id.duplicated()].unique()
    return top[~top.row_id.isin(ties)].copy()
def select(z):
    u=z.groupby('row_id').agg(year=('year','first'),phase=('phase','first'),start=('start','first'),any_y=('y','max')).reset_index().sort_values('start')
    for name in MODELS:
        v=choose(z,name).sort_values('start');p='p_'+name
        v['threshold']=v.groupby('phase')[p].transform(lambda x:x.shift().rolling(252,min_periods=63).quantile(.8))
        v['sel']=v[p]>v.threshold
        v=v[['row_id',p,'goal','side','remaining','y','y_possible','sel']].rename(columns={k:name+'_'+k for k in [p,'goal','side','remaining','y','y_possible','sel']})
        u=u.merge(v,on='row_id',how='left',validate='one_to_one')
        u[name+'_sel']=u[name+'_sel'].eq(True)
    return u
def sel_report(u,n_all):
    g=u[u.year>=2021].copy();rows=[];annual=[];bygoal=[];byphase=[]
    for name in MODELS:
        k=g[name+'_sel'];y=g[name+'_y'];yp=g[name+'_y_possible'];q=g[k]
        g[name+'_num']=np.where(k,y,0);g[name+'_den']=k.astype(int)
        rows.append(dict(model=name,n=len(g),all_n=n_all,emissions=int(y.notna().sum()),base=y.mean(),any_base=g.any_y.mean(),selected=int(k.sum()),true_selected=int(y[k].sum()),coverage=k.mean(),coverage_all=k.sum()/n_all,precision=y[k].mean(),precision_possible=yp[k].mean(),pmean=q[name+'_p_'+name].mean(),recall=y[k].sum()/g.any_y.sum(),remaining_P50=q[name+'_remaining'].median(),remaining_P25=q[name+'_remaining'].quantile(.25),remaining_P75=q[name+'_remaining'].quantile(.75)))
        for yr,v in g.groupby('year'):
            a=v[name+'_sel'];annual.append(dict(model=name,year=yr,n=len(v),selected=int(a.sum()),precision=v.loc[a,name+'_y'].mean(),coverage=a.mean()))
        for grp,dest in [(name+'_goal',bygoal),('phase',byphase)]:
            for key,v in q.groupby(grp):
                dest.append(dict(model=name,group=key,selected=len(v),precision=v[name+'_y'].mean(),remaining_P50=v[name+'_remaining'].median()))
    a,b=rows[:2];delta=a['precision']-b['precision'];cv=a['coverage']-b['coverage']
    ci=boot(g,['HIST_TRAY_num','HIST_TRAY_den','SCALE64_num','SCALE64_den'],lambda a:ratio(a[:,0],a[:,1])-ratio(a[:,2],a[:,3]))
    years=0
    for _,v in g.groupby('year'):
        n1=v.HIST_TRAY_den.sum();n2=v.SCALE64_den.sum()
        if n1 and n2 and v.HIST_TRAY_num.sum()/n1>v.SCALE64_num.sum()/n2:years+=1
    poss=a['precision_possible']-b['precision_possible']
    return rows,annual,bygoal,byphase,dict(delta=delta,lo95=ci[0],hi95=ci[1],lo_sim=ci[2],hi_sim=ci[3],delta_coverage=cv,years=years,possible_delta=poss,PASS=bool(ci[2]>0 and delta>=.02 and abs(cv)<=.02 and years>=3 and poss>=0))

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path('.'));p.add_argument('--out',type=Path,default=Path('R14_4/resultados'));a=p.parse_args();r=a.root;out=a.out;out.mkdir(parents=True,exist_ok=True)
    sr=r/'R14_3';oldfile=sr/'resultados/predicciones.csv.gz'
    entry=[x for x in (sr/'SHA256SUMS').read_text().splitlines() if x.endswith('resultados/predicciones.csv.gz')][0].split()[0]
    assert hashlib.sha256(oldfile.read_bytes()).hexdigest()==entry
    old=pd.read_csv(oldfile);assert old.year.max()==2024 and old.year.min()==2020
    key=['row_id','horizon','side','goal','task'];assert not old.duplicated(key).any()
    d=pd.read_csv(r/'R10_1/resultados/excursiones.csv').query('eligible').sort_values('start').reset_index(drop=True)
    N=len(d);assert N==11237 and d.end.max()<=CUT
    labels=pd.read_csv(r/'R11_1/resultados/objetivos.csv.gz').query('eligible').set_index(['row_id','side','target_pips']).sort_index()
    ix=pd.MultiIndex.from_product([d.row_id,['U','D'],GOALS],names=['row_id','side','target_pips'])
    L=labels.loc[ix,['hit_minute','A_pre_inf_tick','A_pre_sup_tick']].to_numpy().reshape(N,2,4,3);assert len(labels)==N*8
    ts=np.load(r/'R12_2/tmp/t.npy',mmap_mode='r');n=np.searchsorted(ts,CUT);t=ts[:n];b=np.load(r/'R12_2/tmp/b.npy',mmap_mode='r')[:n]
    st=np.searchsorted(t,d.start);en=np.searchsorted(t,d.end);atr=d.ATR_anchor.to_numpy();keys=list(zip(d.phase,d.duration))
    ref=pd.read_csv(r/'R09_distribucion/resultados/predicciones.csv').query('model=="HGB_C122"').set_index('row_id')
    assert (ref.year<=2024).all()
    allpred=[];res={k:[] for k in ['resumen','contrastes_brier','seleccion','contrastes_seleccion','anual','calibracion','seleccion_anual','seleccion_objetivo','seleccion_fase']};selected=[]
    for h in HORIZONS:
        ids=np.flatnonzero(d.duration.to_numpy()>h);P=np.full((N,5),np.nan)
        for i in ids:
            assert t[st[i]]==d.start[i] and t[en[i]-1]+M==d.end[i] and en[i]-st[i]==d.duration[i]
            P[i]=prefix(b[st[i]:st[i]+h],h)
            if i%101==0:np.testing.assert_array_equal(P[i],prefix(b[st[i]:en[i]],h))
        fav=P[:,:2,None];opp=P[:,[1,0],None];delta=P[:,2,None,None]*np.array([1,-1])[None,:,None];goal=GOALS[None,None,:];at=atr[:,None,None]
        pending=fav<goal;alive=pending&(opp<=.2*goal+1e-9);hit=L[:,:,:,0]>h;clean=hit&(L[:,:,:,2]<=2*goal);possible=hit&(L[:,:,:,1]<=2*goal)
        assert np.array_equal(pending[ids],((L[:,:,:,0]<0)|(L[:,:,:,0]>h))[ids])
        F=np.stack([np.log1p(np.maximum(0,(goal-delta)/at)),np.log1p(np.maximum(0,(.2*goal+delta)/at)),np.broadcast_to(opp/goal,(N,2,4))],axis=-1)
        records=[];sample=[]
        for yr in range(2020,2025):
            train=ids[d.year.to_numpy()[ids]<yr];test=ids[d.year.to_numpy()[ids]==yr];hist={}
            for i in train:hist.setdefault(keys[i],[]).append(i)
            for i in test:
                jj=np.array(hist[keys[i]][-252:]);assert d.end.iloc[jj].max()<=d.start.iloc[i]
                rr=jj[::-1];scale=ref.loc[d.row_id[i],'P50']/np.median(d.R.to_numpy()[jj]/atr[jj]);assert scale>0
                ss=np.zeros((2,4,2));check=i%101==0;cs=np.zeros_like(ss)
                for s in range(2):
                    for j,g in enumerate(GOALS):
                        x=F[i,s,j].copy();x[:2]=np.log1p(np.expm1(x[:2])*atr[i]/scale);fs=F[rr,:,j].reshape(-1,3)
                        for ar,xx in [(ss,x)]+([(cs,F[i,s,j])] if check else []):
                            ar[s,j,0]=estimate(fs[:,:1],hit[rr,:,j].ravel(),pending[rr,:,j].ravel(),xx[:1]) if pending[i,s,j] else 1
                            ar[s,j,1]=estimate(fs,clean[rr,:,j].ravel(),alive[rr,:,j].ravel(),xx) if alive[i,s,j] else 0
                for ar in [ss,cs]:
                    ar[:,:,0]=np.minimum.accumulate(ar[:,:,0],axis=1);ar[:,:,1]=np.minimum(ar[:,:,1],ar[:,:,0])
                for s in range(2):
                    for j,g in enumerate(GOALS):
                        meta=dict(row_id=int(d.row_id[i]),horizon=h,side=['U','D'][s],goal=int(g),delta_check=float(delta[i,s,0]))
                        for task,mask,lab,plab,col in [('HIT',pending,hit,hit,0),('CLEAN',alive,clean,possible,1)]:
                            if mask[i,s,j]:
                                rec=meta|dict(task=task,y_check=int(lab[i,s,j]),possible_check=int(plab[i,s,j]),p_SCALE64=ss[s,j,col],p_check=cs[s,j,col] if check else np.nan)
                                records.append(rec)
                hist[keys[i]].append(i)
            print(f'{h} min {yr}: {len(test)} fases',flush=True)
        q=pd.DataFrame(records);prev=old[old.horizon==h].merge(q,on=key,how='outer',validate='one_to_one',indicator=True)
        assert (prev._merge=='both').all() and (prev.y==prev.y_check).all() and (prev.y_possible==prev.possible_check).all()
        np.testing.assert_allclose(prev.delta,prev.delta_check,atol=1e-10,rtol=0)
        chk=prev.p_check.notna();np.testing.assert_allclose(prev.loc[chk,'p_check'],prev.loc[chk,'p_SIMPLE64'],atol=1e-12,rtol=0)
        print(f'{h} min paridad R14.3 {len(prev)} filas y SIMPLE64 muestra {chk.sum()} PASS',flush=True)
        df=prev[prev.task=='CLEAN'].drop(columns=['_merge','y_check','possible_check','delta_check','p_check']).copy();df['remaining']=df.goal-df.delta;assert (df.remaining>0).all()
        allpred.append(df)
        for m in MINIMA:
            z=df[df.remaining>=m-1e-10].copy();meta=dict(horizon=h,min_remaining=m)
            for name in MODELS:
                v=z.assign(p=z['p_'+name])
                res['resumen'].append(meta|dict(model=name)|summarize(v))
                for yr,g in v.groupby('year'):res['anual'].append(meta|dict(model=name,year=yr)|summarize(g))
                for bn,g in v.groupby(np.minimum(9,(v.p*10).astype(int))):res['calibracion'].append(meta|dict(model=name,bin=bn,n=len(g),pmean=g.p.mean(),observed=g.y.mean()))
            res['contrastes_brier'].append(meta|compare(z))
            u=select(z);u['horizon']=h;u['min_remaining']=m;selected.append(u)
            s,an,bg,bp,c=sel_report(u,int((d.year.iloc[ids]>=2021).sum()))
            for nm,items in [('seleccion',s),('seleccion_anual',an),('seleccion_objetivo',bg),('seleccion_fase',bp),('contrastes_seleccion',[c])]:res[nm].extend(meta|v for v in items)
    for nm,rows in res.items():
        z=pd.DataFrame(rows);z.to_csv(out/(nm+'.csv'),index=False)
        if nm in ['resumen','contrastes_brier','seleccion','contrastes_seleccion']:print(nm+'\n'+z.round(6).to_string(index=False),flush=True)
    pd.concat(allpred,ignore_index=True).to_csv(out/'predicciones.csv.gz',index=False,compression='gzip')
    pd.concat(selected,ignore_index=True).to_csv(out/'candidatos.csv.gz',index=False,compression='gzip')
    print('FIN R14.4. 2025–26 no evaluados.',flush=True)
if __name__=='__main__':main()
