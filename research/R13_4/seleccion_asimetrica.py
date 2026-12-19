"""R13.4. Emit only LOG in selected phases, SIM otherwise, without future labels."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[k]='2'
import argparse,sys,json
from pathlib import Path
from collections import defaultdict,deque
import numpy as np,pandas as pd,sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
POL=['CONF','INCR','IMP']
def select(scores,phase,atr):
    history=defaultdict(lambda:deque(maxlen=252));selected=np.zeros_like(scores,dtype=bool);threshold=np.full_like(scores,np.nan);regime=np.full(len(scores),'SIN_HISTORIA',object)
    for i,(s,key,a) in enumerate(zip(scores,phase,atr)):
        h=history[key]
        if len(h)>=63:
            v=np.array(h);threshold[i]=np.quantile(v[:,:3],.8,axis=0)
            selected[i]=s>threshold[i]
            lo,hi=np.quantile(v[:,3],[1/3,2/3])
            regime[i]='BAJO' if a<=lo else 'ALTO' if a>hi else 'MEDIO'
        h.append(np.r_[s,a])
    return selected,threshold,regime
def selftest():
    p=np.ones((100,3));p[63]=2;p[64]=1.5
    a=np.ones(100);ph=np.repeat('TK',100)
    s,t,g=select(p,ph,a)
    assert not s[:63].any() and s[63].all() and s[64].all() and np.all(t[63]==1)
    q=p.copy();q[80:]=99
    ss,tt,gg=select(q,ph,a)
    np.testing.assert_array_equal(s[:80],ss[:80]);np.testing.assert_allclose(t[:80],tt[:80]);np.testing.assert_array_equal(g[:80],gg[:80])
    print('Selección sintética, abstención y prefijo PASS',flush=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path('R13_4/resultados'));ap.add_argument('--smoke',action='store_true');a=ap.parse_args();selftest()
    if a.smoke:return
    r=a.root;out=a.out;out.mkdir(parents=True,exist_ok=True)
    sys.path[:0]=[str(r/'R13_3'),str(r/'R13_2')]
    from distribucion_asimetrica import pairs,score,boot,MET,selftest as pairtest
    from estudiar_direccion import previous,CUT
    pairtest()
    full=pd.read_csv(r/'R10_1/resultados/excursiones.csv').sort_values('start').reset_index(drop=True);full['A']=(full.U-full.D)/full.R
    assert len(full)==11637 and full.end.max()<=CUT and full.A.between(-1,1).all() and (full.end.values[:-1]<=full.start.values[1:]).all()
    d=full[full.eligible].reset_index(drop=True);N=len(d);assert N==11237
    ts=np.load(r/'R12_2/tmp/t.npy',mmap_mode='r');n=np.searchsorted(ts,CUT);t=ts[:n];b=np.load(r/'R12_2/tmp/b.npy',mmap_mode='r')[:n]
    prev=previous(t,b,full).loc[full.eligible].reset_index(drop=True)
    fp=full[full.year<=2019].copy();nt=np.searchsorted(t,fp.end.max());check=previous(t[:nt],b[:nt],fp).loc[fp.eligible].reset_index(drop=True)
    pd.testing.assert_frame_equal(check,prev.iloc[:len(check)].reset_index(drop=True))
    cal=pd.get_dummies(d.phase,dtype=float).reindex(columns=['TK','TK+LD','LD','LD+NY','NY']).join(d.duration/60)
    x=cal.join(prev).to_numpy();atr=d.ATR_anchor.values;y=d[['U','D']].values;aa=d.A.values;sg=aa>0
    with np.load(r/'R09_1_tensores/contexto.npz',allow_pickle=False) as zz:
        assert np.array_equal(zz['row_id'][:N],d.row_id)
        cols=zz['c122_features'].tolist();compression=zz['c122'][:N,cols.index('v15_ratio_5_28')]
    ref=pd.read_csv(r/'R09_distribucion/resultados/predicciones.csv').query('model=="HGB_C122"').set_index('row_id');assert ref.index.is_unique and len(ref)==6449
    keys=list(zip(d.phase,d.duration));z=y/atr[:,None];rows=[];features=[]
    for year in range(2020,2025):
        train=np.flatnonzero(d.year<year);test=np.flatnonzero(d.year==year);assert d.end.iloc[train].max()<=d.start.iloc[test].min()
        tr=train[aa[train]!=0];model=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),LogisticRegression(C=.01,max_iter=500));model.fit(x[tr],sg[tr])
        logp=model.predict_proba(x[test])[:,1];hist={};fixed={}
        for i in train:
            hist.setdefault(keys[i],[]).append(i)
            if aa[i]!=0:fixed.setdefault(keys[i],[]).append(i)
        for j,i in enumerate(test):
            ix=np.array(hist[keys[i]][-252:]);assert d.end.iloc[ix].max()<=d.start.iloc[i]
            p=z[ix]*atr[i];rv=ref.loc[d.row_id[i],'P50'];p*=rv/np.median(p.sum(1))
            fi=fixed[keys[i]];pc=(sg[fi].sum()+25)/(len(fi)+50);pl=logp[j]
            features.append(dict(row_id=d.row_id[i],year=year,phase=d.phase[i],start=d.start[i],end=d.end[i],A=aa[i],ATR=atr[i],R50=rv,CONF=abs(pl-.5),INCR=abs(pl-pc),IMP=rv*abs(pl-.5),compression=compression[i],trend=abs(prev.net_lag1.iloc[i]),position=abs(prev.close_pos_30.iloc[i])))
            for name,prob in [('SIM',.5),('CAL',pc),('LOG',pl)]:
                v,w=pairs(p,prob);s,qs=score(v,w,y[i])
                rows.append(dict(row_id=d.row_id[i],year=year,phase=d.phase[i],start=d.start[i],model=name,A=aa[i],P50_gap=qs[0,2]-qs[1,2],**dict(zip(MET,s))))
            hist[keys[i]].append(i)
        print(year,'ajuste',len(train),'emisión',len(test),flush=True)
    df=pd.DataFrame(rows);f=pd.DataFrame(features);assert len(f)==6449 and f.start.is_monotonic_increasing and (f.end.values[:-1]<=f.start.values[1:]).all()
    old=pd.read_csv(r/'R13_3/resultados/resumen.csv').set_index('model');parity=0
    for name in ['SIM','CAL','LOG']:
        g=df[df.model==name].reset_index(drop=True);assert np.array_equal(g.row_id,f.row_id)
        parity=max(parity,np.max(abs(g[MET].mean().values-old.loc[name,MET].to_numpy(float))))
    assert parity<1e-10;print('Paridad R13.3 (12 métricas, SIM/CAL/LOG) PASS',parity,flush=True)
    sel,thr,regime=select(f[POL].to_numpy(),f.phase.to_numpy(),f.ATR.to_numpy())
    # Real prefix check of emitted scores and selection; current labels are not an input.
    pre=f.year<=2022;s2,t2,r2=select(f.loc[pre,POL].to_numpy(),f.loc[pre,'phase'].to_numpy(),f.loc[pre,'ATR'].to_numpy())
    np.testing.assert_array_equal(s2,sel[pre]);np.testing.assert_allclose(t2,thr[pre],equal_nan=True);np.testing.assert_array_equal(r2,regime[pre])
    print('Prefijo selección real PASS',flush=True)
    f['regime']=regime
    for col,cut,lab in [('compression',1,('COMPRESION','EXPANSION')),('trend',.5,('BAJA','ALTA')),('position',.5,('CENTRO','EXTREMO'))]:
        f[col+'_group']=np.where(~np.isfinite(f[col]),'FALTANTE',np.where(f[col]<cut,lab[0],lab[1]))
    keep=f.year>=2021;f=f.loc[keep].reset_index(drop=True);sel=sel[keep];assert len(f)==5150
    pred={name:df[(df.model==name)&(df.year>=2021)].reset_index(drop=True) for name in ['SIM','CAL','LOG']}
    for g in pred.values():assert np.array_equal(g.row_id,f.row_id)
    mets=['pinball','pinball_U','pinball_D','brier_hit','brier_U','brier_D','CRPS','MAE','brier_sign']
    def summarize(g):
        ok=g.A!=0; p=g.p_up[ok];y0=g.A[ok]>0
        return dict(n=len(g),**g[MET].mean().to_dict(),accuracy=np.where(p==.5,.5,(p>.5)==y0).mean() if len(p) else np.nan,AUC=roc_auc_score(y0,p) if y0.nunique()==2 else np.nan,gap_abs=abs(g.P50_gap).mean())
    overall=[];groups=[];comps=[];gates=[]
    for j,pol in enumerate(POL):
        mask=sel[:,j];nsel=mask.sum()
        assert nsel>0
        for name,g in pred.items():
            overall.append(dict(policy=pol,scope='SELECTED',model=name,coverage=nsel/len(f),**summarize(g[mask])))
            mixed=pred['SIM'].copy();mixed.loc[mask,:]=g.loc[mask,:]
            overall.append(dict(policy=pol,scope='MIXED',model=name,coverage=nsel/len(f),**summarize(mixed)))
            if name=='LOG':assert mixed.loc[~mask,MET].equals(pred['SIM'].loc[~mask,MET])
        for group in ['year','phase','regime','compression_group','trend_group','position_group']:
            for val,ii in f.groupby(group).groups.items():
                use=np.zeros(len(f),bool);use[ii]=True;use &=mask
                for name,g in pred.items():groups.append(dict(policy=pol,group=group,value=val,model=name,n_universe=len(ii),coverage=use.sum()/len(ii),**summarize(g[use])))
        passes=[];years=[]
        for name in ['SIM','CAL']:
            z=pred['LOG'][mets].to_numpy()-pred[name][mets].to_numpy();z[~mask]=np.nan;ci=boot(f,z)
            relative=-(np.nanmean(z[:,0]))/pred[name].pinball[mask].mean()
            for k,met in enumerate(mets):
                comps.append(dict(policy=pol,reference=name,metric=met,n=nsel,delta=np.nanmean(z[:,k]),low95=ci[0,k],high95=ci[1,k],low99_1667=ci[2,k],high99_1667=ci[3,k],relative_improvement=relative if k==0 else np.nan))
            by=pd.Series(z[:,0]).groupby(f.year).mean();years.append(by)
            side=all(ci[0,mets.index(m)]<=0 for m in ['pinball_U','pinball_D','brier_U','brier_D'])
            passes.append(dict(IC=bool(ci[3,0]<0),material=bool(relative>=.01),side=bool(side)))
        annual=int(((years[0]<0)&(years[1]<0)).sum());coverage=nsel/len(f);ic=all(v['IC'] for v in passes);mat=all(v['material'] for v in passes);side=all(v['side'] for v in passes)
        gates.append(dict(policy=pol,n_selected=nsel,coverage=coverage,IC_pass=ic,material_pass=mat,lados_pass=side,years_better_both=annual,ADOPTAR=bool(ic and mat and side and annual>=3 and .10<=coverage<=.35)))
    su=pd.DataFrame(overall);co=pd.DataFrame(comps);ga=pd.DataFrame(gates);pg=pd.DataFrame(groups)
    su.to_csv(out/'resumen.csv',index=False);co.to_csv(out/'contrastes.csv',index=False);ga.to_csv(out/'gates.csv',index=False);pg.to_csv(out/'estratos.csv',index=False)
    # Diagnostics by all phases, not a post-hoc policy.
    diagnostic=[]
    for group in ['year','phase','regime','compression_group','trend_group','position_group']:
        for val,ii in f.groupby(group).groups.items():
            for name,g in pred.items():diagnostic.append(dict(group=group,value=val,model=name,**summarize(g.loc[ii])))
    pd.DataFrame(diagnostic).to_csv(out/'diagnostico_sin_seleccion.csv',index=False)
    (out/'config.json').write_text(json.dumps(dict(protocol_commit='5ba044040ba8633eb3e59e934470098aa96d1169',numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,n_train_eligible=N,n_emit=6449,n_eval=5150,parity=parity,seed=137,history=252,min_history=63,quantile=.8),indent=2))
    print(su[['policy','scope','model','n','coverage','pinball','MAE','accuracy','AUC','brier_sign','gap_abs']].round(6).to_string(index=False))
    print(co[co.metric=='pinball'].round(6).to_string(index=False));print(ga.to_string(index=False))
    print('FIN R13.4. 2025–26 no evaluados.',flush=True)
if __name__=='__main__':
    assert __debug__
    main()
