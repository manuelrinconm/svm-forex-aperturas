"""Historical replay and freeze; no prospective data access."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
from pathlib import Path
import argparse, json,hashlib
import numpy as np,pandas as pd,joblib,sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from motor_congelado import *
CUT=pd.Timestamp('2025-01-01',tz='UTC').value
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_sums(root):
    for l in (root/'SHA256SUMS').read_text().splitlines():
        h,f=l.split(maxsplit=1);assert sha(root/f)==h
def near(a,b,tol=1e-12):np.testing.assert_allclose(a,b,rtol=0,atol=tol)
def synthetic():
    p=np.array([[100000,100015,99990,100005]]*5,dtype=np.int64)
    b=np.r_[p,np.array([[100005,100300,99999,100200]],dtype=np.int64)]
    t=np.arange(6,dtype=np.int64)*M;meta=dict(phase='TK',start=0,end=6*M,atr=5.)
    st=new_state();st['pool'][key(meta)].append(entry(dict(meta,start=-6*M,end=0),t-6*M,b,0));st['last_end']=0
    x=emit(st,meta,t[:5],b[:5],25.,5*M)
    assert x['prefix_hash']==fingerprint(t[:5],b[:5])
    # Inference cannot consume future bars, even if passed.
    for tt,bb,now in [(t,b,6*M),(t[:4],b[:4],5*M),(t[:5],b[:5],4*M),(t[:5]+M,b[:5],5*M)]:
        try:emit(st,meta,tt,bb,25.,now)
        except AssertionError:pass
        else:raise AssertionError('accepted invalid prefix')
    p0=x['p']['HIST_TRAY'].copy();b2=b.copy();b2[-1]=[100005,100010,99500,99500]
    near(p0,emit(st,meta,t[:5],b2[:5],25.,5*M)['p']['HIST_TRAY'])
    # Equal scores/distances across sides abstain.
    assert policy(np.ones((2,4)),np.ones((2,4),bool),np.ones((2,4))*10) is None
    # Successful vs missing final coverage, duplicate settlement rejected.
    import copy
    a=copy.deepcopy(st);assert settle(a,x,None,None,6*M) is None and len(a['pool'][key(meta)])==1
    assert settle(st,x,t,b,6*M) is not None and len(st['pool'][key(meta)])==2
    try:settle(st,x,t,b,6*M)
    except AssertionError:pass
    else:raise AssertionError('duplicate settle')
    print('Sintéticas de entrada, causalidad, empate, ausencia y duplicidad PASS',flush=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path('R14_5/resultados'));a=ap.parse_args();r=a.root;out=a.out;out.mkdir(parents=True,exist_ok=True);synthetic()
    verify_sums(r/'R14_4');print('Custodia R14.4 PASS',flush=True)
    mr=r/'R12_0/resultados';man=json.loads((mr/'manifest.json').read_text());assert sha(mr/'modelos.joblib')==man['outputs']['modelos.joblib'];assert sha(mr/'estado.npz')==man['outputs']['estado.npz']
    oldmodel=joblib.load(mr/'modelos.joblib');frozen={k:oldmodel[k] for k in ['quantiles','features122','params']}
    assert man['training_years']==[2016,2024] and man['n']==11237
    d=pd.read_csv(r/'R10_1/resultados/excursiones.csv').query('eligible').sort_values('start').reset_index(drop=True)
    N=len(d);assert N==11237 and d.end.max()<=CUT and (d.end.to_numpy()[:-1]<=d.start.to_numpy()[1:]).all()
    md=pd.read_csv(r/'R09_1_tensores/muestras.csv',nrows=N);assert np.array_equal(md.row_id,d.row_id) and md.year.max()==2024
    with np.load(r/'R09_1_tensores/contexto.npz',allow_pickle=False) as z:
        assert np.array_equal(z['row_id'][:N],d.row_id);X=z['c122'][:N].copy();names=z['c122_features'].tolist()
    assert names==list(frozen['features122']) and X.shape==(N,122)
    X[~np.isfinite(X)]=np.nan
    ref=pd.read_csv(r/'R09_distribucion/resultados/predicciones.csv').query('model=="HGB_C122"').set_index('row_id')
    assert set(ref.year)==set(range(2020,2025))
    tr=d.year.to_numpy()<2024;te=d.year.to_numpy()==2024;atr=md.ATR_anchor.to_numpy();rr=md.R.to_numpy()
    regs=[HistGradientBoostingRegressor(loss='quantile',quantile=q,**frozen['params']).fit(X[tr],rr[tr]/atr[tr],sample_weight=atr[tr]/atr[tr].mean()) for q in [.1,.25,.5,.75,.9]]
    raw=np.sort(np.maximum(np.column_stack([z.predict(X[te]) for z in regs])*atr[te,None],0),axis=1)
    near(raw,ref.loc[d.row_id[te],['P10','P25','P50','P75','P90']].to_numpy(),1e-8)
    print('Paridad D1 2024 cinco cuantiles PASS',flush=True)
    ts=np.load(r/'R12_2/tmp/t.npy',mmap_mode='r');n=np.searchsorted(ts,CUT);t=ts[:n];b=np.load(r/'R12_2/tmp/b.npy',mmap_mode='r')[:n];st=np.searchsorted(t,d.start);en=np.searchsorted(t,d.end)
    truth=pd.read_csv(r/'R11_1/resultados/objetivos.csv.gz').query('eligible').set_index(['row_id','side','target_pips']).sort_index()
    old=pd.read_csv(r/'R14_4/resultados/predicciones.csv.gz').query('horizon==5').set_index(['row_id','side','goal']).sort_index()
    candidates=pd.read_csv(r/'R14_4/resultados/candidatos.csv.gz').query('horizon==5 and min_remaining==10').set_index('row_id')
    state=new_state();records=[];npred=0;maxerr=0;phase_seen=0;count=0;sumold=0
    for i,row in enumerate(d.itertuples(index=False)):
        tt=t[st[i]:en[i]];bb=b[st[i]:en[i]]
        meta=dict(row_id=int(row.row_id),phase=row.phase,start=int(row.start),end=int(row.end),atr=float(row.ATR_anchor))
        assert len(bb)==row.duration and np.array_equal(tt,meta['start']+np.arange(row.duration)*M)
        ee=entry(meta,tt,bb,row.end)
        if row.year>=2020:
            receipt=emit(state,meta,tt[:5],bb[:5],float(ref.loc[row.row_id,'P50']),row.start+5*M)
            hit,y,poss=actual(prefix(bb,5),bb);alive=receipt['alive'];rm=receipt['remaining']
            expect=old.loc[row.row_id] if row.row_id in old.index.get_level_values(0) else None
            assert int(alive.sum())==(0 if expect is None else len(expect))
            for s,j in zip(*np.where(alive)):
                side=['U','D'][s];g=int(GOALS[j]);v=expect.loc[(side,g)];assert y[s,j]==v.y and poss[s,j]==v.y_possible;near(rm[s,j],v.remaining,1e-10)
                for name in MODELS:
                    p=receipt['p'][name][s,j,1];near(p,v['p_'+name]);maxerr=max(maxerr,abs(p-v['p_'+name]))
                npred+=1
            has=bool((alive&(rm>=10-1e-10)).any());assert has==(row.row_id in candidates.index)
            if has:
                c0=candidates.loc[row.row_id];phase_seen+=1
                for name,c in receipt['choices'].items():
                    if c is None:assert pd.isna(c0[name+'_p_'+name]) and not c0[name+'_sel']
                    else:
                        side=c['side'];j=list(GOALS).index(c['goal']);s=['U','D'].index(side)
                        near(c['p'],c0[name+'_p_'+name]);near(c['remaining'],c0[name+'_remaining'],1e-10)
                        assert c['goal']==c0[name+'_goal'] and side==c0[name+'_side'] and c['selected']==bool(c0[name+'_sel'])
                        assert y[s,j]==c0[name+'_y'] and poss[s,j]==c0[name+'_y_possible']
                        records.append(dict(row_id=row.row_id,year=row.year,phase=row.phase,model=name,side=side,goal=c['goal'],p=c['p'],threshold=c['threshold'],selected=c['selected'],remaining=c['remaining'],y=int(y[s,j]),y_possible=int(poss[s,j])))
            for name,c in receipt['choices'].items():
                if c is not None:state['scores'][(row.phase,name)].append((row.end,c['p']))
            count+=1
        state['pool'][key(meta)].append(ee);state['last_end']=row.end
        if i==N-1 or d.year.iloc[i+1]!=row.year:print(f'{row.year}: fases replay {count}; probabilidades CLEAN {npred} PASS',flush=True)
    assert npred==len(old) and count==6449 and phase_seen==len(candidates)
    m=pd.DataFrame(records);m.to_csv(out/'replay.csv',index=False)
    stats=[]
    for typ,keys in [('anual',['year','model']),('fase',['phase','model']),('lado',['side','model'])]:
        for k,z in m[m.year>=2021].groupby(keys):
            v=z[z.selected];stats.append(dict(scope=typ,group=k[0],model=k[1],emitted=len(z),selected=len(v),hits=int(v.y.sum()),precision=v.y.mean(),coverage=len(v)/len(z)))
    pd.DataFrame(stats).to_csv(out/'estabilidad.csv',index=False)
    for name,num,hit in [('HIST_TRAY',937,360),('SCALE64',925,314)]:
        z=m[(m.year>=2021)&(m.model==name)&m.selected];assert len(z)==num and z.y.sum()==hit
    # Freeze R12 quantiles, not historical annual replay weights. Plain dict/tuple state serialization.
    fp=out/'modelo_R50.joblib';sp=out/'estado_2024.joblib';joblib.dump(frozen,fp,compress=3);joblib.dump(state,sp,compress=3)
    loaded=joblib.load(fp);s2=joblib.load(sp)
    assert s2['last_end']==state['last_end'] and set(s2['pool'])==set(state['pool']) and set(s2['scores'])==set(state['scores'])
    for k,v in state['pool'].items():
        for a,b0 in zip(v,s2['pool'][k]):
            assert a['start']==b0['start'] and a['end']==b0['end'] and a['atr']==b0['atr'] and a['R']==b0['R']
            for col in ['path','features','pending','alive','hit','clean']:np.testing.assert_array_equal(a[col],b0[col])
    for k,v in state['scores'].items():assert list(v)==list(s2['scores'][k])
    for i in np.flatnonzero(te)[::131]:near(r50_from_features(frozen,X[i],names,int(d.start[i]),int(d.start[i]),atr[i]),r50_from_features(loaded,X[i],names,int(d.start[i]),int(d.start[i]),atr[i]))
    manifest=dict(protocol='R14.5',cutoff_ns=int(CUT),n=N,replay_phases=count,replay_clean_events=npred,max_prob_error=maxerr,eligible_phase_count=phase_seen,history_rows=sum(map(len,state['pool'].values())),history_keys={str(k):len(v) for k,v in state['pool'].items()},score_rows=sum(map(len,state['scores'].values())),score_keys={str(k):len(v) for k,v in state['scores'].items()},numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,joblib=joblib.__version__,inputs={'R14.4_predictions':sha(r/'R14_4/resultados/predicciones.csv.gz'),'R14.4_candidates':sha(r/'R14_4/resultados/candidatos.csv.gz'),'R12.0_weights':sha(mr/'modelos.joblib'),'R09_D1':sha(r/'R09_distribucion/resultados/predicciones.csv'),'historical_eligible_metadata':sha(r/'R10_1/resultados/excursiones.csv'),'historical_labels':sha(r/'R11_1/resultados/objetivos.csv.gz'),'C122_training_slice':hashlib.sha256(X.tobytes()).hexdigest()},outputs={p.name:sha(p) for p in [fp,sp]},prospective='BLOCKED: gap warmup authorization, certified data adapter, ledger and new observations pending')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    print('Paridad completa y serialización PASS',manifest,flush=True)
    print('FIN R14.5. Sin evaluación 2025–26. Prospectivo bloqueado.',flush=True)
if __name__=='__main__':main()
