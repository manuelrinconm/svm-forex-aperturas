"""R13.1. Exploración retrospectiva, nunca usa 2025–26 para estimar."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='2'
import argparse, hashlib, json
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
M=60_000_000_000
CUT=pd.Timestamp('2025-01-01',tz='UTC').value
N=11237
PHASES=['TK','TK+LD','LD','LD+NY','NY']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def boot(d,diffs):
    rng=np.random.default_rng(137);draw=np.zeros((5000,diffs.shape[1]+1))
    for year,ix in d.groupby('year').groups.items():
        w=(d.start.values[ix]+3*1440*M)//(7*1440*M);w-=w.min();n=w.max()+1
        sums=np.zeros((n,diffs.shape[1]+1));np.add.at(sums,w,np.c_[diffs[ix],np.ones(len(ix))])
        ind=(rng.integers(n,size=(5000,(n+3)//4,1))+np.arange(4))%n
        draw+=sums[ind.reshape(5000,-1)[:,:n]].sum(1)
    return np.quantile(draw[:,:-1]/draw[:,[-1]],[.025,.975],axis=0)
def describe(d):
    a=d.A.dropna();dominant=a[a!=0]
    return dict(n=len(d),zero_R=d.A.isna().sum(),ties=(a==0).sum(),A_mean=a.mean(),A_median=a.median(),A_sd=a.std(),A_P10=a.quantile(.1),A_P90=a.quantile(.9),
      up_dominant=(dominant>0).mean(),absA_P50=a.abs().median(),absA_ge_05=(a.abs()>=.5-1e-12).mean(),R_P50=d.R.median(),corr_A_R=a.corr(d.R),corr_absA_R=a.abs().corr(d.R))
def center(v,phase):
    return v-v.groupby(phase).transform('mean')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path('R13_1/resultados'));a=ap.parse_args()
    r=a.root;out=a.out;out.mkdir(parents=True,exist_ok=True)
    f=r/'R10_1/resultados/excursiones.csv';g=r/'R12_2/tmp/agenda.csv';md=r/'R09_1_tensores/muestras.csv';am=r/'R09_distribucion/resultados/predicciones.csv'
    full=pd.read_csv(f).sort_values('start').reset_index(drop=True)
    hist=pd.read_csv(g,nrows=11637)
    assert len(full)==len(hist)==11637 and full.year.between(2016,2024).all() and hist.year.between(2016,2024).all()
    for c in ['row_id','year','phase','start','end','duration','R','eligible']:assert np.array_equal(full[c],hist[c]),c
    assert np.allclose(full[['U','D']],hist[['up','down']],rtol=0,atol=1e-10)
    assert full.row_id.is_unique and (full.end.values[:-1]<=full.start.values[1:]).all() and full.end.max()<=CUT
    assert (full[['U','D']]>=0).all().all() and np.allclose(full.R,full.U+full.D)
    full['A']=(full.U-full.D)/full.R.where(full.R>0)
    assert full.A.between(-1,1).all()
    for name,groups in [('global',[]),('fase',['phase']),('anual',['year']),('fase_anual',['phase','year'])]:
        rows=[describe(full)] if not groups else [dict(zip(groups,k))|describe(z) for k,z in full.groupby(groups)]
        pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False)
    d=full[full.eligible].reset_index(drop=True)
    meta=pd.read_csv(md,nrows=N);assert len(d)==len(meta)==N
    for c in ['row_id','phase','start','end']:assert np.array_equal(d[c],meta[c])
    x=pd.DataFrame(index=full.index)
    for k in (1,2,3):
        # Requerir secuencia de fases programadas consecutivas (sin omitir fases incompletas).
        ok=full.row_id-full.row_id.shift(k)==k
        x[f'A_lag{k}']=full.A.shift(k).where(ok)
        x[f'net_lag{k}']=(full.net/full.R).shift(k).where(ok)
        assert (full.end.shift(k)[ok]<=full.start[ok]).all()
    x['A_same']=full.groupby('phase').A.shift()
    # Acceso mapeado a M1 certificado, truncado estrictamente antes del corte.
    ts=np.load(r/'R12_2/tmp/t.npy',mmap_mode='r')
    end=np.searchsorted(ts,CUT);t=ts[:end]
    b=np.load(r/'R12_2/tmp/b.npy',mmap_mode='r')[:end]
    ends=np.searchsorted(t,full.start.values)
    assert (t[ends-1]<full.start.values).all()
    for k in (15,30,60,120,240,480):
        starts=ends-k;ok=(starts>=0)&(t[np.maximum(starts,0)]==full.start.values-k*M)&(t[ends-1]==full.start.values-M)
        vals=np.full((len(full),2),np.nan)
        q=np.flatnonzero(ok);ix=starts[q,None]+np.arange(k)
        v=b[ix];H=v[:,:,1].max(1);L=v[:,:,2].min(1);C=v[:,-1,3];O=v[:,0,0];width=H-L
        assert (t[ix[:,-1]]+M<=full.start.values[q]).all() and (np.diff(t[ix],axis=1)==M).all()
        vals[q,0]=np.divide(C-O,width,out=np.zeros(len(q)),where=width>0)
        vals[q,1]=np.divide(2*C-H-L,width,out=np.zeros(len(q)),where=width>0)
        x[f'ret_range_{k}']=vals[:,0];x[f'close_pos_{k}']=vals[:,1]
    x=x.loc[full.eligible].reset_index(drop=True)
    yr=d.year.values;train=yr<=2019;test=yr>=2020
    rows=[]
    for col in x:
        row={'feature':col}
        for nm,mask in [('dev',train),('eval',test),*[(str(y),yr==y) for y in range(2016,2025)]]:
            f=x.loc[mask,col];z=d.loc[mask,'A'];ph=d.loc[mask,'phase']
            keep=f.notna()&z.notna();f=f[keep];z=z[keep];ph=ph[keep]
            row['n_'+nm]=len(f);row['r_'+nm]=center(f,ph).corr(center(z,ph))
        row['same_sign_2020_24']=sum(np.sign(row['r_'+str(y)])==np.sign(row['r_dev']) for y in range(2020,2025))
        rows.append(row)
    screen=pd.DataFrame(rows).sort_values('r_dev',key=abs,ascending=False);screen.to_csv(out/'correlaciones.csv',index=False)
    # Diferencia entre persistencia marginal y transición de signo.
    trans=[]
    for col in ['A_lag1','A_lag2','A_lag3','A_same']:
        k=x[col].notna()&(x[col]!=0)&(d.A!=0)
        for nm,mask in [('TOTAL',np.ones(len(d),bool)),('2016-19',train),('2020-24',test)]:
            q=k&mask;trans.append(dict(feature=col,scope=nm,n=q.sum(),same_sign=(np.sign(x.loc[q,col])==np.sign(d.loc[q,'A'])).mean()))
    pd.DataFrame(trans).to_csv(out/'persistencia.csv',index=False)
    # Piloto fijo: señales firmadas vs calendario y contracción. Sin búsquedas de hiperparámetros.
    cal=pd.get_dummies(d.phase,dtype=float).reindex(columns=PHASES).join(d.duration/60)
    xx=cal.join(x)
    r50=pd.read_csv(am).query('model=="HGB_C122"').set_index('row_id')
    assert set(r50.year)==set(range(2020,2025)) and r50.index.is_unique
    y=d.A.values;frames=[]
    for year in range(2020,2025):
        a0=yr<year;b0=yr==year;tr=d[a0];te=d.loc[b0].copy()
        assert tr.end.max()<=te.start.min()
        groups=tr.groupby(['phase','duration']).A.agg(['sum','count'])
        mu=np.array([groups.loc[(p,k),'sum']/(groups.loc[(p,k),'count']+50) if (p,k) in groups.index else 0 for p,k in zip(te.phase,te.duration)])
        preds={'SIMETRIA':np.zeros(len(te)),'MEDIA_FASE':mu}
        for name,design in [('RIDGE_CAL',cal),('RIDGE_DIR',xx)]:
            m=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=100))
            m.fit(design[a0],y[a0]);preds[name]=m.predict(design[b0]).clip(-1,1)
        rv=r50.loc[te.row_id,'P50'].to_numpy()
        for name,p in preds.items():
            h=te[['row_id','year','phase','start','U','D','A']].copy();h['model']=name;h['A_pred']=p;h['U_pred']=rv*(1+p)/2;h['D_pred']=rv*(1-p)/2;frames.append(h)
    allp=pd.concat(frames,ignore_index=True)
    def metrics(z):
        err=z.A_pred-z.A;both=np.abs(z[['U_pred','D_pred']].values-z[['U','D']].values)
        ok=z.A!=0;sg=np.where(z.A_pred[ok]==0,.5,np.sign(z.A_pred[ok])==np.sign(z.A[ok]))
        return dict(n=len(z),MSE_A=(err**2).mean(),MAE_A=abs(err).mean(),accuracy_sign=sg.mean(),MAE_joint=both.mean(),MAE_U=both[:,0].mean(),MAE_D=both[:,1].mean())
    for name,keys in [('piloto',['model']),('piloto_anual',['model','year']),('piloto_fase',['model','phase'])]:
        pd.DataFrame([dict(zip(keys,k))|metrics(z) for k,z in allp.groupby(keys)]).to_csv(out/(name+'.csv'),index=False)
    base=allp[allp.model=='SIMETRIA'].sort_values('start').reset_index(drop=True);assert len(base)==6449
    def losses(z):
        return np.column_stack([(z.A_pred-z.A)**2,abs(z.A_pred-z.A),abs(z.U_pred-z.U)/2+abs(z.D_pred-z.D)/2])
    comparisons=[]
    for name,ref in [('MEDIA_FASE','SIMETRIA'),('RIDGE_CAL','SIMETRIA'),('RIDGE_DIR','SIMETRIA'),('RIDGE_DIR','RIDGE_CAL'),('RIDGE_DIR','MEDIA_FASE')]:
        p=allp[allp.model==name].sort_values('start');q=allp[allp.model==ref].sort_values('start')
        assert np.array_equal(p.row_id,base.row_id) and np.array_equal(q.row_id,base.row_id)
        delta=losses(p)-losses(q);ci=boot(base,delta)
        for j,metric in enumerate(['MSE_A','MAE_A','MAE_joint']):comparisons.append(dict(model=name,reference=ref,metric=metric,delta=delta[:,j].mean(),low=ci[0,j],high=ci[1,j]))
    pd.DataFrame(comparisons).to_csv(out/'piloto_bootstrap.csv',index=False)
    (out/'config.json').write_text(json.dumps({'protocol':'R13.1','registered_commit':'1a44738ba20e1e204387f63391683c54a49c0316','source_sha256':{str(f.relative_to(r)):sha(f) for f in (r/'R10_1/resultados/excursiones.csv',am)},'n_complete':len(full),'n_eligible':len(d),'eval_n':len(base),'features':x.columns.tolist(),'cutoff':'2025-01-01 UTC','seed':137,'alpha':100,'bootstrap':5000},indent=2))
    print('FULL',describe(full));print('ELIGIBLE',describe(d));print(screen[['feature','n_eval','r_dev','r_eval','same_sign_2020_24']].round(4).to_string(index=False))
    for name in ['fase','persistencia','piloto','piloto_bootstrap']:
        print(name,pd.read_csv(out/(name+'.csv')).round(5).to_string(index=False),sep='\n')
    print('FIN R13.1. Solo 2016–2024. Diagnóstico exploratorio.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Ejecutar con comprobaciones activas')
    main()
