"""R15.3 exploratory event timing; no frozen model edits."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import argparse,sys
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'R15_1'))
from investigar_geometria import check,M,PHASES,div
from motor_congelado import bounds,prefix
FIX=(5,15,30,60)
EVENTS=('RUPTURA','EXPANSION','REANUDACION')
NAMES=[f'FIJO{x}' for x in FIX]+[f'HIST{x}' for x in FIX]+list(EVENTS)
GOALS=(10,20,30,40)

def events(b,atr,duration):
    # Only bars <= current trigger, never the remainder; time is count of CLOSED bars.
    n=min(60,duration-1,len(b))
    if n<6:return {}
    x=(b[:n]-b[0,0])/10
    high=x[:5,1].max();low=x[:5,2].min()
    out={};ext=np.zeros(2);pull=np.zeros(2,dtype=bool)
    for i in range(n):
        c=x[i,3];h=i+1
        if h>=6 and (c>high or c<low):out.setdefault('RUPTURA',h)
        if h>=10:
            r=x[h-5:h,1].max()-x[h-5:h,2].min()
            prev=x[h-10:h-5,1].max()-x[h-10:h-5,2].min()
            if r>=atr and prev<atr:out.setdefault('EXPANSION',h)
        for s,sg in enumerate((1,-1)):
            v=sg*c
            if v>ext[s]:
                if h>=6 and ext[s]>=atr and pull[s]:out.setdefault('REANUDACION',h)
                ext[s]=v;pull[s]=False
            elif ext[s]-v>=.5*atr:pull[s]=True
    return out

def smoke():
    # ticks: early uptrend, pullback, resumption and expansion.
    c=np.array([1000,1003,1007,1010,1011,1005,1006,1013,1014,1018,1020,1021])
    a=np.column_stack([np.r_[1000,c[:-1]],np.maximum(np.r_[1000,c[:-1]],c),np.minimum(np.r_[1000,c[:-1]],c),c])
    x=events(a,1,20);assert x['RUPTURA']==8 and x['REANUDACION']==8
    assert x==events(2000-a[:,[0,2,1,3]],1,20)
    for h in range(1,len(a)+1):assert events(a[:h],1,20)=={k:v for k,v in x.items() if v<=h}
    assert not events(np.ones((60,4),int)*1000,1,60)
    # Adverse excursion relative to original opening, not internal drawdown.
    q=np.array([[0,100,0,80],[80,90,30,40],[40,200,40,180]])
    assert bounds(q,200)==(3,0,0)
    print('Sintéticas eventos, reflexión, prefijo y adversidad PASS',flush=True)

def boot(z,a,b):
    rng=np.random.default_rng(137);tot=np.zeros((5000,4))
    for _,g in z.groupby('year'):
        w=(g.start.to_numpy()+3*1440*M)//(7*1440*M);w-=w.min();n=int(w.max()+1)
        v=np.zeros((n,4));np.add.at(v,w,g[[a+'_num',a+'_den',b+'_num',b+'_den']].to_numpy(float))
        idx=(rng.integers(n,size=(5000,(n+3)//4,1))+np.arange(4))%n
        tot+=v[idx.reshape(5000,-1)[:,:n]].sum(1)
    vals=div(tot[:,0],tot[:,1])-div(tot[:,2],tot[:,3])
    return np.quantile(vals,[.025,.975,.05/96,1-.05/96]) if np.isfinite(vals).all() else np.full(4,np.nan)

def choose(g):
    v=g.sort_values(['row_id','p','remaining','goal'],ascending=[True,False,False,True],kind='stable')
    a=v.drop_duplicates('row_id')
    ties=v.merge(a[['row_id','p','remaining','goal']],on=['row_id','p','remaining','goal'])
    a=a[~a.row_id.isin(ties.loc[ties.row_id.duplicated(),'row_id'])].sort_values('start').copy()
    a['threshold']=a.groupby('phase').p.transform(lambda x:x.shift().rolling(252,min_periods=63).quantile(.8))
    a['selected']=a.p>a.threshold
    return a

def stats(u,k):
    v=u[u[k+'_den']==1]
    return dict(n=len(u),selected=len(v),true_selected=int(v[k+'_num'].sum()),coverage=len(v)/len(u),precision=v[k+'_num'].mean(),possible=v[k+'_possible'].mean(),yield100=100*v[k+'_num'].sum()/len(u),minute_P50=v[k+'_horizon'].median(),remaining_P50=v[k+'_remaining'].median())

def main():
    p=argparse.ArgumentParser();p.add_argument('--archivo',type=Path);p.add_argument('--cache',type=Path);p.add_argument('--tensores',type=Path,default=Path('../../R09/R09_1_tensores'));p.add_argument('--out',type=Path,default=ROOT/'resultados');p.add_argument('--smoke',action='store_true');a=p.parse_args();smoke()
    if a.smoke:return
    assert (a.archivo is None)!=(a.cache is None)
    if a.archivo:
        check(ROOT.parent/'R15_1/prueba_ubuntu_r14.py','49ca099ce5dcd5eb73d57fec26cea259ba1b0959fcbb8f0ba07b182158608d03')
        from prueba_ubuntu_r14 import load_historical
        t,b=load_historical(a.archivo)
    else:
        t=np.load(check(a.cache/'t.npy','9dd882f161d57119ec5c7db84a53c0fe9e4dbafa32f5de220980a5f65d1460dd'),mmap_mode='r')[:3367239]
        b=np.load(check(a.cache/'b.npy','1d30a917e3864821963cbbefc346f3666fbc34eb0323abdc1134ed29a9b480dd'),mmap_mode='r')[:3367239]
    assert len(t)==3367239 and t[-1]<pd.Timestamp('2025-01-01',tz='UTC').value
    md=pd.read_csv(check(a.tensores/'muestras.csv','c7e4b6c5b273b3e281c5ebfd07406c6c15764b14d418f7c36d5591e69aca70a1'),usecols=['row_id','year','phase','start','end','duration','ATR_anchor'],nrows=11237,float_precision='round_trip').query('year>=2020').copy()
    assert len(md)==6449 and md.year.max()==2024
    old=pd.read_csv(check(ROOT.parent/'R15_1/predicciones_R14_4.csv.gz','6377cd533f833996c4d8630055440803f45e865228861b3221620cb69ef8cb01'))
    assert old.year.min()==2020 and old.year.max()==2024
    rows=[];times=[]
    for r in md.itertuples():
        i,j=np.searchsorted(t,[r.start,r.end]);q=b[i:j];assert len(q)==r.duration and np.array_equal(t[i:j],r.start+np.arange(r.duration)*M)
        atr=r.ATR_anchor;ev=events(q,atr,r.duration)
        if r.row_id%101==0:
            assert ev==events(300000-q[:,[0,2,1,3]],atr,r.duration)
            for h in range(5,min(60,r.duration-1)+1):assert events(q[:h],atr,r.duration)=={k:v for k,v in ev.items() if v<=h}
        pol={f'FIJO{h}':h for h in FIX if r.duration>h}|ev
        labels={(s,g):bounds(s*(q-q[0,0]),g*10) for s in (1,-1) for g in GOALS}
        for k,h in pol.items():
            times.append((r.row_id,r.year,r.phase,k,h))
            v=prefix(q,h)
            for s,side in [(1,'U'),(-1,'D')]:
                fav,opp=v[:2] if s==1 else v[1::-1];delta=s*v[2]
                for g in GOALS:
                    hit,lo,hi=labels[s,g];pending=fav<g;alive=pending and opp<=.2*g+1e-9
                    assert pending==(hit<0 or hit>h)
                    y=int(hit>h and hi<=2*g);yp=int(hit>h and lo<=2*g);assert y<=yp and (not yp or alive)
                    if alive:
                        rows.append((r.row_id,r.year,r.phase,r.start,k,h,side,g,g-delta,y,yp,delta,atr,r.duration,fav,opp,v[3],s*v[4]))
    z=pd.DataFrame(rows,columns='row_id year phase start policy horizon side goal remaining y y_possible delta atr duration fav opp travel last5'.split())
    keys=['row_id','horizon','side','goal']
    f=z[z.policy.str.startswith('FIJO')]
    chk=f.merge(old,on=keys,how='outer',indicator=True,suffixes=('','_old'),validate='one_to_one')
    assert (chk._merge=='both').all() and (chk.y==chk.y_old).all() and (chk.y_possible==chk.y_possible_old).all()
    np.testing.assert_allclose(chk.remaining,chk.remaining_old,atol=1e-9,rtol=0)
    print('Paridad fija R14.4 candidatos, etiquetas, pendientes PASS',flush=True)
    z=z[z.remaining>=20-1e-9].copy()
    unique=z.drop_duplicates(keys).copy()
    def design(v):
        at=v.atr
        return np.c_[pd.get_dummies(v.phase,dtype=float).reindex(columns=PHASES,fill_value=0),v.horizon/60,(v.duration-v.horizon)/60,at,v.goal/at,v.fav/at,v.opp/at,v.delta/at,v.remaining/at,v.opp/v.goal,v.travel/at,v.last5/at]
    X=design(unique);assert np.isfinite(X).all()
    for yr in range(2021,2025):
        tr=unique.year<yr;te=unique.year==yr
        model=make_pipeline(StandardScaler(),LogisticRegression(C=.05,max_iter=400))
        model.fit(X[tr],unique.loc[tr,'y']);unique.loc[te,'p']=model.predict_proba(X[te])[:,1]
        print(f'{yr} ajuste={tr.sum()} evaluación={te.sum()}',flush=True)
    z=z[z.year>=2021].merge(unique[keys+['p']],on=keys,validate='many_to_one')
    v=z[z.policy.str.startswith('FIJO')].drop(columns='p').merge(old[keys+['p_HIST_TRAY']],on=keys,validate='one_to_one')
    v['p']=v.p_HIST_TRAY;v['policy']=v.policy.str.replace('FIJO','HIST',regex=False);z=pd.concat([z,v],ignore_index=True)
    assert z.p.notna().all()
    reports=[];contr=[];annual=[];bygoal=[];prob=[];timing=[]
    ts=pd.DataFrame(times,columns=['row_id','year','phase','policy','horizon'])
    for k,g in ts[ts.year>=2022].groupby('policy'):
        timing.append(dict(policy=k,triggered=len(g),coverage=len(g)/len(md.query('year>=2022')),minute_P50=g.horizon.median()))
    for m in (20,30):
        u=md[md.year>=2021][['row_id','year','start']].copy()
        for k in NAMES:
            g=z[(z.policy==k)&(z.remaining>=m-1e-9)]
            prob.append(dict(min_remaining=m,policy=k,n=len(g),base=g.y.mean(),pmean=g.p.mean(),brier=np.mean((g.p-g.y)**2)))
            c=choose(g)[['row_id','selected','y','y_possible','goal','horizon','remaining']]
            u=u.merge(c.rename(columns={col:k+'_'+col for col in c if col!='row_id'}),on='row_id',how='left',validate='one_to_one')
            selected=u[k+'_selected'].eq(True);u[k+'_den']=selected.astype(int);u[k+'_num']=np.where(selected,u[k+'_y'],0);u[k+'_possible']=np.where(selected,u[k+'_y_possible'],0)
        u=u[u.year>=2022].copy()
        for k in NAMES:
            reports.append(dict(min_remaining=m,policy=k)|stats(u,k))
            for yr,g in u.groupby('year'):annual.append(dict(min_remaining=m,policy=k,year=yr)|stats(g,k))
            for goal,g in u[u[k+'_den']==1].groupby(k+'_goal'):bygoal.append(dict(min_remaining=m,policy=k,goal=goal,selected=len(g),precision=g[k+'_num'].mean()))
        for k in EVENTS:
            for ref in NAMES[:8]:
                x,y=stats(u,k),stats(u,ref);ci=boot(u,k,ref)
                dd=x['precision']-y['precision'];cov=x['coverage']-y['coverage'];yield_delta=x['yield100']-y['yield100']
                yrs=sum(stats(g,k)['precision']>stats(g,ref)['precision'] for _,g in u.groupby('year'))
                poss=x['possible']-y['possible']
                contr.append(dict(min_remaining=m,policy=k,reference=ref,delta=dd,cov_delta=cov,yield_delta=yield_delta,lo95=ci[0],hi95=ci[1],lo_sim=ci[2],hi_sim=ci[3],years=yrs,possible_delta=poss,PASS=bool(ci[2]>0 and dd>=.02 and abs(cov)<=.02 and yield_delta>=0 and yrs>=2 and poss>=0)))
    a.out.mkdir(parents=True,exist_ok=True)
    for name,rr in [('tiempos',timing),('resumen',reports),('contrastes',contr),('anual',annual),('objetivos',bygoal),('brier_descriptivo',prob)]:
        d=pd.DataFrame(rr);d.to_csv(a.out/(name+'.csv'),index=False)
        if name in ('tiempos','resumen','contrastes'):print(name+'\n'+d.round(6).to_string(index=False))
    gate=pd.DataFrame(contr).groupby(['policy','min_remaining']).PASS.all()
    print('Gates contra ocho referencias:',int(gate.sum()),'/',len(gate));print('FIN R15.3. Exploratorio, 2025–26 no evaluados.')
if __name__=='__main__':main()
