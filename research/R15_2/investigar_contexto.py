"""R15.2 — exploratory, 2016–24 only. No frozen-model edits."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import argparse,hashlib,time,sys
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
M=60_000_000_000
H=(5,15,30,60);MIN=(20,30)
PHASES=['TK','TK+LD','LD','LD+NY','NY']
MODELS=['HIST_TRAY','CONTROL','REG','MULTI']
ROOT=Path(__file__).resolve().parent
def check(p,expected):
    with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected,('SHA',p)
    return p
def geom(b,sign,atr):
    # Prefix only. Prices in ticks; all amplitudes normalized by prior ATR pips.
    o=b[0,0];v=(b-o)*sign/10;op,cl=v[:,0],v[:,3];hi=v[:,1 if sign==1 else 2];lo=v[:,2 if sign==1 else 1]
    inc=np.diff(np.r_[0,cl]);h=len(b);x=np.linspace(0,1,h);half=h//2
    body=cl-op;wick_hi=hi-np.maximum(op,cl);wick_lo=np.minimum(op,cl)-lo
    fav=hi.max();opp=-lo.min();s=cl[-1];travel=abs(inc).sum()
    geo=[(np.argmax(hi)+1)/h,(np.argmin(lo)+1)/h,
         np.dot(x-x.mean(),cl-cl.mean())/np.dot(x-x.mean(),x-x.mean())/atr,
         ((s-cl[half-1])/ (h-half)-cl[half-1]/half)*h/atr,
         np.mean(inc>0),(wick_lo-wick_hi).mean()/atr,max(0,body.max())/atr,
         abs(inc).max()/max(.1,travel),np.mean(cl[1:]*cl[:-1]<0),np.mean(cl>0)]
    return np.array([fav,opp,s,travel,inc[-5:].sum(),*geo])
def smoke():
    a=np.array([[1000,1004,998,1002],[1002,1008,1001,1006],[1006,1007,1003,1004],[1004,1012,1003,1009],[1009,1015,1006,1010]])
    b=-(a[:,[0,2,1,3]]-1000)+1000
    np.testing.assert_array_equal(geom(a,1,3),geom(b,-1,3))
    assert np.isfinite(geom(np.ones((5,4),int)*1000,1,3)).all()
    a2=np.vstack([a,[[1010,2000,10,1010]]])
    np.testing.assert_array_equal(geom(a,1,3),geom(a2[:5],1,3))
    print('Sintéticas reflexión, constancia, causalidad de prefijo PASS',flush=True)
def boot(g,cols,fn):
    rng=np.random.default_rng(137);tot=np.zeros((5000,len(cols)))
    for _,z in g.groupby('year'):
        w=((z.start.to_numpy()+3*1440*M)//(7*1440*M)).astype(int);w-=w.min();n=int(w.max()+1)
        a=np.zeros((n,len(cols)));np.add.at(a,w,z[cols].to_numpy(float))
        idx=(rng.integers(n,size=(5000,(n+3)//4,1))+np.arange(4))%n
        tot+=a[idx.reshape(5000,-1)[:,:n]].sum(1)
    vals=fn(tot);vals=vals[np.isfinite(vals)]
    return np.quantile(vals,[.025,.975,.05/64,1-.05/64]) if len(vals)==5000 else np.array([np.nan]*4)
def div(a,b):return np.divide(a,b,out=np.full_like(a,np.nan,dtype=float),where=b!=0)
def brier_compare(g,ref):
    z=g.assign(loss=(g.p_MULTI-g.y)**2-(g['p_'+ref]-g.y)**2,n=1)
    diff=z.loss.mean();rel=-diff/np.mean((g['p_'+ref]-g.y)**2);ci=boot(z,['loss','n'],lambda a:div(a[:,0],a[:,1]))
    yrs=int((z.groupby('year').loss.mean()<0).sum())
    sides=all(boot(v,['loss','n'],lambda a:div(a[:,0],a[:,1]))[0]<=0 for _,v in z.groupby('side'))
    poss=np.mean((g.p_MULTI-g.y_possible)**2-(g['p_'+ref]-g.y_possible)**2)
    return dict(reference=ref,n=len(g),delta=diff,relative=rel,lo95=ci[0],hi95=ci[1],lo_sim=ci[2],hi_sim=ci[3],years=yrs,sides=sides,possible_delta=poss,PASS=bool(ci[3]<0 and rel>=.01 and yrs>=3 and sides and poss<=0))
def choose(g,model):
    p='p_'+model
    v=g.sort_values(['row_id',p,'remaining','goal'],ascending=[True,False,False,True],kind='stable')
    top=v.drop_duplicates('row_id')
    ties=v.merge(top[['row_id',p,'remaining','goal']],on=['row_id',p,'remaining','goal'])
    bad=ties.loc[ties.row_id.duplicated(),'row_id'];top=top[~top.row_id.isin(bad)].sort_values('start').copy()
    top['threshold']=top.groupby('phase')[p].transform(lambda x:x.shift().rolling(252,min_periods=63).quantile(.8))
    top['selected']=top[p]>top.threshold
    return top
def selection(g):
    u=g.groupby('row_id').agg(year=('year','first'),start=('start','first')).reset_index()
    for name in MODELS:
        v=choose(g,name)[['row_id','selected','y','y_possible','remaining','goal']]
        u=u.merge(v.rename(columns={k:name+'_'+k for k in v.columns if k!='row_id'}),on='row_id',how='left',validate='one_to_one')
        selected=u[name+'_selected'].eq(True)
        u[name+'_num']=np.where(selected,u[name+'_y'],0);u[name+'_den']=selected.astype(int)
        u[name+'_poss']=np.where(selected,u[name+'_y_possible'],0)
    return u[u.year>=2022].copy()
def stats(u,name):
    s=u[name+'_den'].astype(bool);return dict(n=len(u),selected=int(s.sum()),coverage=s.mean(),precision=u.loc[s,name+'_y'].mean(),precision_possible=u.loc[s,name+'_y_possible'].mean(),remaining_P50=u.loc[s,name+'_remaining'].median())
def sel_compare(u,ref):
    a,b=stats(u,'MULTI'),stats(u,ref)
    d=a['precision']-b['precision'];cov=a['coverage']-b['coverage']
    ci=boot(u,['MULTI_num','MULTI_den',ref+'_num',ref+'_den'],lambda v:div(v[:,0],v[:,1])-div(v[:,2],v[:,3]))
    years=sum(stats(z,'MULTI')['precision']>stats(z,ref)['precision'] for _,z in u.groupby('year'))
    poss=a['precision_possible']-b['precision_possible']
    return dict(reference=ref,delta=d,delta_coverage=cov,lo95=ci[0],hi95=ci[1],lo_sim=ci[2],hi_sim=ci[3],years=years,possible_delta=poss,PASS=bool(ci[2]>0 and d>=.02 and abs(cov)<=.02 and years>=2 and poss>=0))
def lag_context(t,b,phases,md):
    # Every phase row is complete and nonoverlapping; no current phase joins.
    from contexto import summaries
    m=summaries(t,b,phases)
    assert len(m)==len(phases) and (m.end.to_numpy()[:-1]<=m.start.to_numpy()[1:]).all()
    assert np.array_equal(m.row_id,phases.row_id)
    m['ref']=m.groupby('phase').phase_norm_R.transform(lambda v:v.shift().rolling(252,min_periods=40).median())
    m['regime']=np.log(m.phase_norm_R.rolling(5).median()/m.phase_norm_R.rolling(20).median())
    ii=np.searchsorted(m.end,md.start,side='right')-1
    assert (ii>=3).all() and (m.end.to_numpy()[ii]<=md.start.to_numpy()).all()
    reg=[];direc=[];net=[]
    for k in range(3):
        q=m.iloc[ii-k].reset_index(drop=True)
        assert (q.end.to_numpy()<=md.start.to_numpy()).all()
        at=md.ATR_anchor.to_numpy()
        reg.extend([np.log1p(q.R.to_numpy()/at),np.log1p(q.phase_rv.to_numpy()/at),
                    np.log(q.phase_norm_R.to_numpy()/q.ref.to_numpy()),
                    np.log1p((md.start.to_numpy()-q.end.to_numpy())/(60*M))])
        n=(q.phase_net/np.maximum(.1,q.R)).to_numpy()
        net.append(n)
        direc.extend([n,((q.up-q.down)/np.maximum(.1,q.R)).to_numpy(),q.phase_eff.to_numpy()])
    reg.append(m.regime.to_numpy()[ii])
    direc.append(np.mean(np.sign(net),axis=0))
    R=np.column_stack(reg);D=np.column_stack(direc)
    assert np.isfinite(R).all() and np.isfinite(D).all()
    return R,D

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archivo',type=Path);ap.add_argument('--cache',type=Path);ap.add_argument('--tensores',type=Path,default=Path('../../R09/R09_1_tensores'));ap.add_argument('--predicciones',type=Path,default=ROOT.parent/'R15_1/predicciones_R14_4.csv.gz');ap.add_argument('--out',type=Path,default=Path('resultados_R15_2'));ap.add_argument('--smoke',action='store_true');a=ap.parse_args();smoke()
    if a.smoke:return
    assert (a.archivo is None)!=(a.cache is None)
    if a.archivo:
        check(ROOT.parent/'R15_1/prueba_ubuntu_r14.py','49ca099ce5dcd5eb73d57fec26cea259ba1b0959fcbb8f0ba07b182158608d03')
        sys.path.insert(0,str(ROOT.parent/'R15_1'))
        from prueba_ubuntu_r14 import load_historical
        t,b=load_historical(a.archivo)
    else:
        t=np.load(check(a.cache/'t.npy','9dd882f161d57119ec5c7db84a53c0fe9e4dbafa32f5de220980a5f65d1460dd'),mmap_mode='r')[:3367239]
        b=np.load(check(a.cache/'b.npy','1d30a917e3864821963cbbefc346f3666fbc34eb0323abdc1134ed29a9b480dd'),mmap_mode='r')[:3367239]
    assert len(t)==3367239 and t[-1]<pd.Timestamp('2025-01-01',tz='UTC').value
    md=pd.read_csv(check(a.tensores/'muestras.csv','c7e4b6c5b273b3e281c5ebfd07406c6c15764b14d418f7c36d5591e69aca70a1'),usecols=['row_id','year','phase','start','end','duration','ATR_anchor'],nrows=11237,float_precision='round_trip')
    md=md[md.year>=2020].copy();assert len(md)==6449 and md.year.max()==2024
    p=pd.read_csv(check(a.predicciones,'6377cd533f833996c4d8630055440803f45e865228861b3221620cb69ef8cb01'))
    assert p.year.min()==2020 and p.year.max()==2024 and not p.duplicated(['row_id','horizon','side','goal']).any()
    phases=pd.read_csv(check(a.tensores/'fases.csv','8067be042ae8f26fa9940c30a924296d2801887b8402b120449b624eedd83101'),nrows=11637)
    assert len(phases)==11637 and phases.year.max()==2024
    R,D=lag_context(t,b,phases,md)
    for j in (0,len(md)//2,len(md)-1):
        row=md.iloc[[j]]
        stop=int(row.start.iloc[0]);i=np.searchsorted(t,stop)
        r,d=lag_context(t[:i],b[:i],phases[phases.end<=stop],row)
        np.testing.assert_allclose(r,R[j:j+1],atol=1e-12,rtol=0)
        np.testing.assert_allclose(d,D[j:j+1],atol=1e-12,rtol=0)
    # Reflect all prices; activity remains invariant and signed terms reverse.
    i=np.searchsorted(t,md.start.iloc[0]); rr,dd=lag_context(t[:i],(200000-b[:i])[:,[0,2,1,3]],phases[phases.end<=md.start.iloc[0]],md.iloc[[0]])
    np.testing.assert_allclose(rr,R[:1],atol=1e-12,rtol=0)
    sign=np.array([-1,-1,1]*3+[-1])
    np.testing.assert_allclose(dd,D[:1]*sign,atol=1e-12,rtol=0)
    print('Contexto: 11637 fases completas; prefijo y reflexión PASS',flush=True)
    ctx=pd.DataFrame(np.c_[R,D],columns=[f'r{i}' for i in range(R.shape[1])]+[f'd{i}' for i in range(D.shape[1])]);ctx['row_id']=md.row_id.to_numpy()
    results=[];contrasts=[];selections=[];selc=[];annual=[];selannual=[];selgoals=[];goals=[]
    for h in H:
        tic=time.perf_counter();items=[];expected=[]
        for r in md.itertuples():
            if r.duration<=h:continue
            i=int(np.searchsorted(t,r.start));q=b[i:i+h];assert np.array_equal(t[i:i+h],r.start+np.arange(h)*M)
            for side,sgn in [('U',1),('D',-1)]:
                v=geom(q,sgn,r.ATR_anchor)
                for goal in (10,20,30,40):
                    if v[0]<goal-1e-9 and v[1]<=.2*goal+1e-9:expected.append((r.row_id,side,goal))
                items.append([r.row_id,side,r.duration,r.ATR_anchor,*v])
        cols=['row_id','side','duration','atr','fav','opp','close','travel','last5']+[f'g{i}' for i in range(10)]
        z=p[p.horizon==h].copy();assert set(map(tuple,z[['row_id','side','goal']].to_numpy()))==set(expected)
        z=z.merge(pd.DataFrame(items,columns=cols),on=['row_id','side'],validate='many_to_one')
        np.testing.assert_allclose(z.delta,z.close,atol=1e-9,rtol=0)
        z=z[z.remaining>=20-1e-9].copy().sort_values(['start','side','goal'])
        ph=pd.get_dummies(z.phase,dtype=float).reindex(columns=PHASES).to_numpy()
        prob=z.p_HIST_TRAY.clip(.0001,.9999);at=z.atr
        X=np.c_[np.log(prob/(1-prob)),ph,(z.duration-h)/60,z.goal/at,at,z.fav/at,z.opp/at,z.close/at,z.remaining/at,z.opp/z.goal,z.travel/at,z.last5/at]
        c=z[['row_id']].merge(ctx,on='row_id',how='left',validate='many_to_one')
        A=np.c_[X,c[[f'r{i}' for i in range(R.shape[1])]]]
        orientation=np.where(z.side=='U',1,-1)
        d=c[[f'd{i}' for i in range(D.shape[1])]].to_numpy(copy=True)
        d[:,[0,1,3,4,6,7,9]]*=orientation[:,None]
        G=np.c_[A,d]
        assert np.isfinite(G).all()
        for year in range(2021,2025):
            train=z.year<year;test=z.year==year
            for name,x in [('CONTROL',X),('REG',A),('MULTI',G)]:
                f=make_pipeline(StandardScaler(),LogisticRegression(C=.05,max_iter=400))
                f.fit(x[train],z.loc[train,'y']);z.loc[test,'p_'+name]=f.predict_proba(x[test])[:,1]
        z=z[z.year>=2021].copy();assert z[['p_'+k for k in MODELS]].notna().all().all()
        for m in MIN:
            v=z[z.remaining>=m-1e-9].copy();meta=dict(horizon=h,min_remaining=m)
            for name in MODELS:
                pp=v['p_'+name]
                results.append(meta|dict(model=name,n=len(v),observed=v.y.mean(),pmean=pp.mean(),brier=np.mean((pp-v.y)**2)))
                for yr,yy in v.groupby('year'):annual.append(meta|dict(model=name,year=yr,brier=np.mean((yy['p_'+name]-yy.y)**2),n=len(yy)))
                for goal,yy in v.groupby('goal'):goals.append(meta|dict(model=name,goal=goal,brier=np.mean((yy['p_'+name]-yy.y)**2),n=len(yy),observed=yy.y.mean()))
            u=selection(v)
            for name in MODELS:
                selections.append(meta|dict(model=name)|stats(u,name))
                for yr,uu in u.groupby('year'):selannual.append(meta|dict(model=name,year=yr)|stats(uu,name))
                for goal,uu in u[u[name+'_den'].astype(bool)].groupby(name+'_goal'):selgoals.append(meta|dict(model=name,goal=goal,selected=len(uu),precision=uu[name+'_y'].mean(),remaining_P50=uu[name+'_remaining'].median()))
            for ref in ('CONTROL','HIST_TRAY'):
                contrasts.append(meta|brier_compare(v,ref));selc.append(meta|sel_compare(u,ref))
        print(f'{h} min: paridad riesgo y prefijo PASS | {len(z)} candidatos | {time.perf_counter()-tic:.1f}s',flush=True)
    a.out.mkdir(parents=True,exist_ok=True)
    for name,rows in [('resumen',results),('contrastes_brier',contrasts),('seleccion',selections),('contrastes_seleccion',selc),('anual',annual),('seleccion_anual',selannual),('seleccion_objetivo',selgoals),('objetivos',goals)]:
        df=pd.DataFrame(rows);df.to_csv(a.out/(name+'.csv'),index=False)
        if name in ('resumen','contrastes_brier','seleccion','contrastes_seleccion'):print(name+'\n'+df.round(6).to_string(index=False),flush=True)
    for name,rows in [('Brier',contrasts),('selección',selc)]:
        f=pd.DataFrame(rows).groupby(['horizon','min_remaining']).PASS.all();print(name,'gates contra ambas referencias:',int(f.sum()),'/',len(f),flush=True)
    print('FIN R15.2. 2025–26 no evaluados; exploratorio.',flush=True)
if __name__=='__main__':main()
