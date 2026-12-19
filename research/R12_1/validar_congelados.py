"""R12.1: evaluación temporal sin reentrenar. Protocolo e423f17bbc6ceb3a9b78a681699ba6dc6965c5e8."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[key]='2'
import argparse, hashlib, io, itertools, json, zipfile, gzip
from pathlib import Path
from collections import defaultdict, deque
import numpy as np
import pandas as pd
import sklearn, joblib

Q=np.array([.1,.25,.5,.75,.9]); T=np.array([10,20,30,40]); K=np.array([0,5,10,20])
META=['row_id','year','phase','start','end','duration']
MIN=60_000_000_000
CUT=1735689600000000000
ALPHA=.05/6
MODELS=['HIST','FACT_SIM','HGB_C11']
HASHES={'2025':('a11f9108210e77d3f49dc947c6ade9c02a29ca2c9ef5665f020988297431aef5',373558),
        '2026':('86f40d65f563231163cdcb89633b4446381463f699cabaac712cc5e7cec77deb',348600)}
DATA_HASH={'muestras.csv':'c7e4b6c5b273b3e281c5ebfd07406c6c15764b14d418f7c36d5591e69aca70a1',
           'contexto.npz':'e45778e6c70c51786344efb7f32080eafa725e27795fe846692623dce3b328e4',
           'fuentes_recibos.json':'1f8a1ca423cb4cd54f300bb519ef124b10025abf76cfae40eb00ad111158285f'}
def sha(raw): return hashlib.sha256(raw).hexdigest()
def filehash(p): return sha(p.read_bytes())
def bounds(b,goal):
    hit=np.flatnonzero(b.max(1)>=goal)
    if not len(hit): return -1,-1,-1
    i=int(hit[0]); lo=max(0,int(-b[:i].min(initial=0)),int(-b[i,0]))
    hi=lo if b[i,0]>=goal else max(lo,int(-b[i].min()))
    return i+1,lo,hi
def synthetic():
    def path(p):
        p=np.asarray(p)*10
        return np.column_stack([p[:-1],np.maximum(p[:-1],p[1:]),np.minimum(p[:-1],p[1:]),p[1:]])
    for p,a in [([0,30,1,40,2],0),([0,-4,30,1,40,2],40),([0,30,1,40,-8,3],0),([0,-8,30,40],80)]:
        b=path(p); assert bounds(b,400)[1:]==(a,a)
        assert bounds(-(-b[:,[0,2,1,3]]),400)[1:]==(a,a)
    assert bounds(np.array([[0,400,-91,200]]),400)==(1,0,91)
    assert bounds(np.array([[0,50,-20,20],[400,420,-100,0]]),400)==(2,20,20)
    assert bounds(path([0,10,-3,20]),400)==(-1,-1,-1)
def m1(path,d):
    synthetic(); ts=[]; vs=[]; receipt=[]
    with path.open('rb') as f:
        head=f.readline(); assert head.strip()==b'Time (EET),Open,High,Low,Close,Volume'
        for y,lines in itertools.groupby(f,key=lambda line:line[:4]):
            key=y.decode()
            if key not in HASHES: continue
            raw=head+b''.join(lines); digest,n=HASHES[key]
            assert sha(raw)==digest,f'SHA original {key} no coincide'
            b=pd.read_csv(io.BytesIO(raw),header=None,skiprows=[0],dtype=str,usecols=list(range(9)),keep_default_na=False)
            dt=pd.DatetimeIndex(pd.to_datetime(b[0],format='%Y.%m.%d %H:%M:%S')).tz_localize('Europe/Helsinki',ambiguous='raise',nonexistent='raise').tz_convert('UTC').as_unit('ns').asi8
            v=np.column_stack([b[i].astype('int64')*100000+b[i+1].str.ljust(5,'0').astype('int64') for i in (1,3,5,7)])
            o,h,l,c=v.T
            assert len(v)==n and (l>0).all() and (np.minimum(o,c)>=l).all() and (np.maximum(o,c)<=h).all()
            assert (np.diff(dt)>0).all() and (dt%MIN==0).all()
            ts.append(dt);vs.append(v);receipt.append(dict(year=key,sha256=digest,rows=n))
            print(f'{key}: {n} M1 certificadas SHA PASS',flush=True)
    assert [r['year'] for r in receipt]==['2025','2026']
    ts=np.concatenate(ts);v=np.concatenate(vs);assert (np.diff(ts)>0).all()
    first=ts.searchsorted(d.start);last=ts.searchsorted(d.end)
    assert np.array_equal(last-first,d.duration) and np.array_equal(ts[first],d.start) and np.array_equal(ts[last-1],d.end-MIN)
    ext=[];hit=[];truth=[]
    for i,(a,b) in enumerate(zip(first,last)):
        assert (np.diff(ts[a:b])==MIN).all()
        bars=v[a:b]-v[a,0]
        ext.append([bars[:,1].max()/10,-bars[:,2].min()/10])
        z=np.array([[bounds(s*bars,10*t) for t in T] for s in (1,-1)])
        h=z[...,0]>0
        y=np.stack([h[...,None]&(100*z[...,j,None]<=10*T[None,:,None]*K) for j in (2,1)])
        hit.append(h);truth.append(y)
    return np.array(ext),np.array(hit),np.array(truth),receipt
def r08(path,d):
    with zipfile.ZipFile(path) as z:
        root='R08_validacion/'
        expected={name:dig for dig,name in (s.split(maxsplit=1) for s in z.read(root+'SHA256SUMS').decode().splitlines())}
        data=z.read(root+'datos_prueba.csv.gz');assert sha(data)==expected['datos_prueba.csv.gz']
        m=pd.read_csv(io.BytesIO(data),compression='gzip',usecols=META+['up','down','R','ATR_anchor','eligible'])
    m=m[m.eligible].sort_values('start').reset_index(drop=True)
    pd.testing.assert_frame_equal(d[META],m[META])
    assert np.allclose(m.R,d.R,rtol=0,atol=1e-8) and np.allclose(m.ATR_anchor,d.ATR_anchor,rtol=0,atol=1e-8)
    ext=m[['up','down']].to_numpy()
    return ext,ext[:,:,None]>=T,None,[dict(source='R08 extremos',sha256=sha(data))]
def key(i):return int.from_bytes(hashlib.sha256(str(int(i)).encode()).digest()[:8],'big')
def construct(d,ext,hit,y,raw,cf,state,stop=None):
    hist=defaultdict(lambda:deque(maxlen=252)); residual=defaultdict(lambda:deque(maxlen=252));glob=deque(maxlen=500);rank=defaultdict(lambda:deque(maxlen=252))
    for i in range(len(state['row_id'])):
        hist[(state['phase'][i],state['duration'][i])].append((state['end'][i],state['ext'][i]/state['atr'][i],state['hit'][i],state['truth'][i]))
    for ph,e,r in zip(state['residual_phase'],state['residual_end'],state['residual']):
        residual[ph].append((e,r));glob.append((e,r))
    assert state['score_models'].tolist()==['HIST','FACT_SIM','HGB_C11','HGB_C122']
    for row,ph,e,p in zip(state['score_row_id'],state['score_phase'],state['score_end'],state['score_prob']):
        rank[ph].append((e,key(row),p[:3].sum(axis=1)[:,:,-1]))
    rq=[];bq=[];phit=[];cond=[];prob=[];selected=[]
    for i,r in enumerate(d.itertuples(index=False)):
        if stop is not None and i>=stop: break
        g=(r.phase,r.duration); h=hist[g]; re=residual[r.phase] if len(residual[r.phase])>=100 else glob
        assert h and re and h[-1][0]<=r.start and re[-1][0]<=r.start
        pairs=np.stack([v[1] for v in h])*r.ATR_anchor; sym=np.concatenate([pairs,pairs[:,::-1]])
        med=np.median(sym.sum(1));assert med>0 and raw[i,2]>0
        sim=sym*raw[i,2]/med
        adj=np.array([np.quantile(np.stack([v[1] for v in re])[:,j],q) for j,q in enumerate(Q)])*r.ATR_anchor
        rq.append([np.quantile(pairs.sum(1),Q),np.sort(np.maximum(raw[i]+adj,0))])
        bq.append([np.quantile(p,Q,axis=0).T for p in (pairs,sim)])
        p=np.array([(p[:,:,None]>=T).mean(0) for p in (pairs,sim)])
        phit.append(p)
        if y is not None:
            hh=np.stack([v[2] for v in h]).sum((0,1));cc=np.stack([v[3][0] for v in h]).sum((0,1))
            ch=(cc+.5)/(hh[:,None]+1); hp=(cc+.5)/(2*len(h)+1)
            c=np.stack([np.broadcast_to(ch,(2,4,4)),cf[i]])
            pp=np.stack([np.broadcast_to(hp,(2,4,4)),p[1,...,None]*c[0],p[1,...,None]*c[1]])
            assert (pp[1:]<=p[1,...,None]+1e-12).all() and (pp.sum(1)<=1+1e-12).all()
            cond.append(c);prob.append(pp)
            cur=pp.sum(axis=1)[:,:,-1]; past=rank[r.phase]; assert len(past)>=100 and past[-1][0]<=r.start
            old=np.stack([v[2] for v in past]);tie=np.array([v[1]<key(r.row_id) for v in past])[:,None,None]
            selected.append(((old<cur)|((old==cur)&tie)).mean(0)>=.8)
            rank[r.phase].append((r.end,key(r.row_id),cur))
        # Solo después de emitir se incorpora la fase, que ya estará cerrada al emitir la siguiente.
        hist[g].append((r.end,ext[i]/r.ATR_anchor,hit[i],y[i] if y is not None else None))
        record=(r.end,(ext[i].sum()-raw[i])/r.ATR_anchor);residual[r.phase].append(record);glob.append(record)
    out=dict(rq=np.array(rq),bq=np.array(bq),phit=np.array(phit))
    if y is not None:out.update(cond=np.array(cond),prob=np.array(prob),selected=np.array(selected))
    return out
def pin(y,p):
    e=y[...,None]-p;return np.maximum(Q*e,(Q-1)*e)
def qm(y,p):
    a=dict(pinball=pin(y,p).mean(),mae_P50=np.abs(y-p[...,2]).mean(),bias_P50=(p[...,2]-y).mean())
    for l,u,z,alpha in [(0,4,'80',.2),(1,3,'50',.5)]:
        lo,hi=p[...,l],p[...,u]
        a.update({f'coverage_{z}':((y>=lo)&(y<=hi)).mean(),f'width_{z}':(hi-lo).mean(),f'IS_{z}':(hi-lo+2/alpha*(np.maximum(lo-y,0)+np.maximum(y-hi,0))).mean()})
    return a
def bootstrap_weights(d):
    rng=np.random.default_rng(676); groups=[]; day=86400*10**9
    w=(d.start.to_numpy()+3*day)//(7*day)
    for yr in sorted(d.year.unique()):
        ix=np.flatnonzero(d.year.to_numpy()==yr);ww=w[ix]-w[ix].min();n=int(ww.max()+1)
        sample=(rng.integers(0,n,(5000,int(np.ceil(n/4)),1))+np.arange(4))%n
        sample=sample.reshape(5000,-1)[:,:n]
        counts=np.stack([np.bincount(s,minlength=n) for s in sample])
        groups.append((ix,ww,counts))
    def total(a):
        a=np.asarray(a,float); a=a.reshape(len(d),-1); out=np.zeros((5000,a.shape[1]))
        for ix,ww,c in groups:
            z=np.zeros((c.shape[1],a.shape[1]));np.add.at(z,ww,a[ix]);out+=c@z
        return out
    return total
def evaluate(d,ext,hit,y,o,out):
    rows=[];contr=[];selrows=[];events=[]
    r=ext.sum(1); n=len(r); ones=np.ones(n);total=bootstrap_weights(d);cnt=total(ones)[:,0]
    def ci(name,a,b,den=None):
        den=ones if den is None else den
        dv=np.asarray(a)-np.asarray(b);z=total(dv)[:,0]/total(den)[:,0]
        lo,hi=np.quantile(z,[ALPHA/2,1-ALPHA/2])
        contr.append(dict(family=name,delta=dv.sum()/den.sum(),IC_low=lo,IC_high=hi,PASS=bool(hi<0)))
    ci('1_amplitud',pin(r,o['rq'][:,1]).mean(1),pin(r,o['rq'][:,0]).mean(1))
    ci('2_bilateral',pin(ext,o['bq'][:,1]).mean((1,2)),pin(ext,o['bq'][:,0]).mean((1,2)))
    ci('3_hit',((o['phit'][:,1]-hit)**2).mean((1,2)),((o['phit'][:,0]-hit)**2).mean((1,2)))
    if y is not None:
        safe=y[:,0]; h=np.broadcast_to(hit[...,None],safe.shape)
        loss=(o['cond']-safe[:,None])**2
        ci('4_condicional',(loss[:,1]*h).sum((1,2,3)),(loss[:,0]*h).sum((1,2,3)),h.sum((1,2,3)))
        loss=(o['prob']-safe[:,None])**2
        for k,j in [('FACT_SIM',1),('HIST',0)]:
            ci('5_limpio_vs_'+k,loss[:,2].mean((1,2,3)),loss[:,j].mean((1,2,3)))
        a=safe.any(1)[:,:,-1];s=o['selected'][:,1]
        gain=(total(a&s)/total(s)-total(a)/cnt[:,None]).mean(1)
        lo,hi=np.quantile(gain,[ALPHA/2,1-ALPHA/2])
        contr.append(dict(family='6_seleccion',delta=((a&s).sum(0)/s.sum(0)-a.mean(0)).mean(),IC_low=lo,IC_high=hi,PASS=bool(lo>0)))
    scopes=[('TOTAL',np.ones(n,bool))]+[(str(k),d.year.to_numpy()==k) for k in sorted(d.year.unique())]+[(k,d.phase.to_numpy()==k) for k in sorted(d.phase.unique())]
    for scope,ix in scopes:
        for j,k in enumerate(['ATR_MOVIL','HGB_C122_Q_FASE252']):
            rows.append(dict(scope=scope,model=k,task='R',n=ix.sum())|qm(r[ix],o['rq'][ix,j]))
        for j,k in enumerate(['ATR_MOVIL','SIM_R50']):
            b=(o['phit'][ix,j]-hit[ix])**2
            rows.append(dict(scope=scope,model=k,task='UD',n=ix.sum(),pinball_U=pin(ext[ix,0],o['bq'][ix,j,0]).mean(),pinball_D=pin(ext[ix,1],o['bq'][ix,j,1]).mean(),brier=b.mean(),brier_U=b[:,0].mean(),brier_D=b[:,1].mean())|qm(ext[ix],o['bq'][ix,j]))
            for side in range(2):
                for ti,t in enumerate(T):
                    p=o['phit'][ix,j,side,ti];z=hit[ix,side,ti]
                    events.append(dict(scope=scope,task='hit',model=k,side='UD'[side],target=t,pmean=p.mean(),observed=z.mean(),brier=((p-z)**2).mean()))
        if y is not None:
            for j,k in enumerate(MODELS):
                for ci_,convention in enumerate(['SEGURO','POSIBLE']):
                    z=y[ix,ci_];p=o['prob'][ix,j];b=(p-z)**2;hh=np.broadcast_to(hit[ix,...,None],z.shape)
                    bc=np.mean((o['cond'][ix,j-1][hh]-z[hh])**2) if j else np.nan
                    rows.append(dict(scope=scope,model=k,task='clean_'+convention,n=ix.sum(),brier=b.mean(),brier_U=b[:,0].mean(),brier_D=b[:,1].mean(),brier_cond=bc,pmean=p.mean(),observed=z.mean()))
                    for side in range(2):
                        for ti,t in enumerate(T):
                            for ki,tol in enumerate(K):
                                pp=p[:,side,ti,ki];zz=z[:,side,ti,ki];events.append(dict(scope=scope,task='clean_'+convention,model=k,side='UD'[side],target=t,tolerance=tol,pmean=pp.mean(),observed=zz.mean(),brier=((pp-zz)**2).mean()))
                yy=y[ix,0].any(1)[:,:,-1];ss=o['selected'][ix,j]
                for ti,t in enumerate(T):
                    z=yy[:,ti];s=ss[:,ti];nt=int(s.sum());tp=int((s&z).sum());nh=int(z.sum())
                    selrows.append(dict(scope=scope,model=k,target=t,n=len(z),selected=nt,true_selected=tp,base=z.mean(),coverage=s.mean(),precision=tp/nt if nt else np.nan,recall=tp/nh if nh else np.nan))
    df=pd.DataFrame(rows);ct=pd.DataFrame(contr)
    df.to_csv(out/'metricas.csv',index=False);ct.to_csv(out/'contrastes.csv',index=False);pd.DataFrame(events).to_csv(out/'eventos.csv',index=False)
    if selrows:pd.DataFrame(selrows).to_csv(out/'seleccion.csv',index=False)
    print(df[df.scope.isin(['TOTAL','2025','2026'])].round(6).to_string(index=False))
    print('Contrastes preespecificados, IC simultáneos 99.1667%:');print(ct.round(7).to_string(index=False))
    if selrows:print(pd.DataFrame(selrows).query("scope=='TOTAL'").round(5).to_string(index=False))
    else: print('PENDIENTES familias 4–6: falta M1 original, no inferir adversidad.')
def main():
    p=argparse.ArgumentParser();p.add_argument('--datos',type=Path,default=Path('.'));p.add_argument('--freeze',type=Path,default=Path('resultados_R12_0'));p.add_argument('--out',type=Path,default=Path('resultados_R12_1'))
    g=p.add_mutually_exclusive_group(required=True);g.add_argument('--archivo',type=Path);g.add_argument('--r08',type=Path)
    a=p.parse_args()
    if a.out.exists() and any(a.out.iterdir()):raise SystemExit('No sobrescribir evaluación existente; usar --out nuevo.')
    for f,h in DATA_HASH.items():assert filehash(a.datos/f)==h,f'Hash R09.1 {f}'
    m=json.loads((a.freeze/'manifest.json').read_text())
    assert m['protocol']=='R12.0' and m['training_years']==[2016,2024] and m['n']==11237 and m['cutoff_ns']==CUT
    assert m['sklearn']==sklearn.__version__, 'Ejecutar en el mismo entorno que congeló R12.0'
    for f,h in m['outputs'].items():assert filehash(a.freeze/f)==h,f'Peso/estado alterado: {f}'
    reg=joblib.load(a.freeze/'modelos.joblib')
    with np.load(a.freeze/'estado.npz',allow_pickle=False) as z:state={k:z[k] for k in z.files}
    d0=pd.read_csv(a.datos/'muestras.csv');ix=np.flatnonzero(d0.year.to_numpy()>=2025);d=d0.iloc[ix].reset_index(drop=True)
    assert len(d)==2504 and set(d.year)=={2025,2026} and d.row_id.is_unique and d.start.min()>=CUT and (d.end.to_numpy()[:-1]<=d.start.to_numpy()[1:]).all()
    assert (d.end-d.start==d.duration*MIN).all()
    for k in ('end','residual_end','score_end'):assert state[k].max()<=CUT and (np.diff(state[k])>=0).all()
    with np.load(a.datos/'contexto.npz',allow_pickle=False) as z:
        assert np.array_equal(z['row_id'],d0.row_id) and z['features'].tolist()==reg['features11']==m['features11'] and z['c122_features'].tolist()==reg['features122']==m['features122']
        x=z['x'][ix].copy();xx=z['c122'][ix].copy()
    for b in (x,xx):b[~np.isfinite(b)]=np.nan
    atr=d.ATR_anchor.to_numpy();assert (atr>0).all() and np.isfinite(atr).all()
    raw=np.sort(np.maximum(np.column_stack([model.predict(xx) for model in reg['quantiles']])*atr[:,None],0),axis=1)
    ii,ss,tt,kk=np.indices((len(d),2,4,4));ii,ss,tt,kk=[v.ravel() for v in (ii,ss,tt,kk)]
    des=np.column_stack([x[ii],ss,T[tt],T[tt]/atr[ii],K[kk]]).astype(np.float32);des[~np.isfinite(des)]=np.nan
    cf=np.sort(reg['adversidad'].predict_proba(des)[:,1].reshape(-1,2,4,4),axis=-1)
    ext,hit,y,receipt=m1(a.archivo,d) if a.archivo else r08(a.r08,d)
    assert np.isfinite(ext).all() and (ext>=0).all() and np.allclose(ext.sum(1),d.R,rtol=0,atol=1e-8) and np.array_equal(hit,ext[:,:,None]>=T)
    if y is not None:assert (y[:,0]<=y[:,1]).all() and (y<=hit[:,None,:,:,None]).all() and not y[:,0].all(axis=1).any()
    o=construct(d,ext,hit,y,raw,cf,state)
    cut=int(np.flatnonzero(d.year.to_numpy()==2026)[0]); ext2=ext.copy();ext2[cut:]*=7;h2=ext2[:,:,None]>=T;y2=None if y is None else y.copy()
    if y2 is not None:y2[cut:]=False
    chk=construct(d,ext2,h2,y2,raw,cf,state,cut+1)
    for k in chk:assert np.array_equal(chk[k],o[k][:cut+1]),f'Prefijo causal {k}'
    print(f'R12.1 | {len(d)} fases | {d.groupby("year").size().to_dict()} | hashes y prefijo causal PASS | modo '+('M1 COMPLETO' if y is not None else 'R08 PARCIAL'),flush=True)
    a.out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(a.out/'predicciones.npz',row_id=d.row_id.to_numpy(),ext=ext,hit=hit,raw=raw,**o,**({'truth':y} if y is not None else {}))
    d[META+['R','ATR_anchor']].to_csv(a.out/'meta.csv',index=False)
    evaluate(d,ext,hit,y,o,a.out)
    (a.out/'recibo.json').write_text(json.dumps(dict(protocol='R12.1',preregistered='e423f17bbc6ceb3a9b78a681699ba6dc6965c5e8',mode='M1' if y is not None else 'R08_partial',frozen=m['outputs'],source=receipt,phase_counts=d.groupby('year').size().to_dict(),seed=676,bootstrap=5000,alpha=ALPHA,sklearn=sklearn.__version__,script_sha256=filehash(Path(__file__))),indent=2))
    print('FIN R12.1 — sin reentrenamiento, sin ajuste sobre 2025–26.')
if __name__=='__main__':main()
