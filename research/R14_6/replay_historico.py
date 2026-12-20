"""R14.6-C0: replay técnico de 20 fases ya calentadas, sin métricas ni órdenes."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[k]='2'
import sys,hashlib,json,time,tempfile,collections
from pathlib import Path
import numpy as np,pandas as pd,joblib
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'R14_5'),str(ROOT/'R14_6/adaptador')]
from registro import Ledger,canonical,digest,sha
import motor_congelado as mc
M=mc.M
def filehash(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checked(p,h):
    assert filehash(p)==h,(p,'SHA mismatch')
    return p
def main():
    assert __debug__
    base=ROOT/'R14_5/resultados';tmp=ROOT/'R12_2/tmp';warm=ROOT/'R14_6/calentar/resultados'
    wsha='9ef1f7c6bed12597859e238be799a7018907e548a7ac9549753d1ab5d8c49009'
    ssha='1c558d2a58f3618219d5457ef2b66c9490780a082612ebfd950d214848048bbc'
    model=checked(base/'modelo_R50.joblib',wsha);seed=checked(base/'estado_2024.joblib',ssha)
    t=np.load(checked(tmp/'t.npy','9dd882f161d57119ec5c7db84a53c0fe9e4dbafa32f5de220980a5f65d1460dd'),mmap_mode='r')
    b=np.load(checked(tmp/'b.npy','1d30a917e3864821963cbbefc346f3666fbc34eb0323abdc1134ed29a9b480dd'),mmap_mode='r')
    rp=checked(warm/'registro_calentamiento.jsonl','eb14c2c9e03874f7a2c1048f7c03952900dae5597e9b0b4a793d94b3ee3ac7f3')
    with rp.open() as f: refs=[json.loads(next(f)) for _ in range(20)]
    src=checked(next((ROOT/'R12_1/raw').rglob('EURUSD_M1_2025.csv')),'a11f9108210e77d3f49dc947c6ade9c02a29ca2c9ef5665f020988297431aef5')
    state=joblib.load(seed);start=state['last_end'];first=int(np.searchsorted(t,start));limit=int(np.searchsorted(t,refs[-1]['end']))
    with src.open('rb') as f:
        header=f.readline();lines=[f.readline() for _ in range(limit-first)]
    assert all(lines) and header.strip()==b'Time (EET),Open,High,Low,Close,Volume'
    print('Custodia SHA: pesos, semilla, caché, fuente 2025 y registro A PASS',flush=True)
    assert first==3367239
    counts=collections.Counter();parity=0;exact=0;dur=[];n=first
    # A used ATR from the rounded CSV; verify exact A receipt independently,
    # then compare autonomous recalculation at the existing C122 tolerance.
    md=pd.read_csv(checked(ROOT/'R09_1_tensores/muestras.csv','c7e4b6c5b273b3e281c5ebfd07406c6c15764b14d418f7c36d5591e69aca70a1'),usecols=['row_id','ATR_anchor'],float_precision='round_trip')
    z=np.load(checked(ROOT/'R09_1_tensores/contexto.npz','e45778e6c70c51786344efb7f32080eafa725e27795fe846692623dce3b328e4'),allow_pickle=False)
    assert np.array_equal(z['row_id'],md.row_id)
    X=z['c122'];ix={int(v):i for i,v in enumerate(md.row_id)}
    wr=joblib.load(model);sr=joblib.load(seed);max_r50=0.;max_p=0.
    assert z['c122_features'].tolist()==wr['features122']
    with tempfile.TemporaryDirectory(prefix='r14-replay-') as d:
        db=Path(d)/'replay.sqlite';l=Ledger(db,model,wsha)
        l.init(seed,ssha,t[:n],b[:n],start,source_anchor=digest(t[:n],b[:n]))
        for i,r in enumerate(refs):
            for kind,now in (('EMIT',r['start']+5*M),('CLOSE',r['end'])):
                end=int(np.searchsorted(t,now));raw=header+b''.join(lines[n-first:end-first]);assert end>=n
                tic=time.perf_counter()
                ev,h=l.step_csv(t[:end],b[:end],now,raw=raw,expected_sha=sha(raw),clock='Europe/Helsinki/EET-start')
                elapsed=time.perf_counter()-tic;dur.append((kind,ev['status'],elapsed));n=end
                assert ev['kind']==kind and all(ev[k]==r[k] for k in ('row_id','phase','start','end'))
                if kind=='EMIT':
                    if r['status']=='NO_PREFIX': assert ev['status']=='NO_PREFIX'
                    else:
                        assert ev['status']=='EMITTED'
                        meta={k:ev[k] for k in ('row_id','phase','start','end','atr')}
                        actual=sha(canonical(dict(choices=ev['choices'],r50=ev['r50'],meta=meta)))
                        j=ix[r['row_id']];a=end-5
                        refmeta={k:r[k] for k in ('row_id','phase','start','end')};refmeta['atr']=float(md.iloc[j].ATR_anchor)
                        rr=mc.r50_from_features(wr,X[j],wr['features122'],r['start'],r['start'],refmeta['atr'])
                        er=mc.emit(sr,refmeta,t[a:end],b[a:end],rr,now)
                        assert sha(canonical(dict(choices=er['choices'],r50=rr,meta=refmeta)))==r['receipt_hash']
                        assert ev['first5_sha']==r['prefix_hash']==er['prefix_hash']
                        np.testing.assert_allclose([ev['atr'],ev['r50']],[refmeta['atr'],rr],rtol=1e-9,atol=1e-9)
                        max_r50=max(max_r50,abs(ev['r50']-rr))
                        for name,probs in er['p'].items():
                            np.testing.assert_allclose(ev['probabilities'][name],probs,rtol=1e-9,atol=1e-9)
                            max_p=max(max_p,float(np.max(abs(np.asarray(ev['probabilities'][name])-probs))))
                            ca,cr=ev['choices'][name],er['choices'][name]
                            if cr is None: assert ca is None
                            else:
                                assert ca is not None
                                for k in ('side','goal','selected'): assert ca[k]==cr[k]
                                for k in ('p','remaining','threshold'):
                                    if cr[k] is None: assert ca[k] is None
                                    else: np.testing.assert_allclose(ca[k],cr[k],rtol=1e-9,atol=1e-9)
                        np.testing.assert_allclose(ev['possible'],er['possible'],rtol=1e-9,atol=1e-9)
                        np.testing.assert_array_equal(ev['alive'],er['alive']);np.testing.assert_allclose(ev['remaining'],er['remaining'])
                        exact+=actual==r['receipt_hash'];parity+=1
                    # restart following every emission, including abstentions
                    l.close();l=Ledger(db,model,wsha);last,head=l.verify()
                    assert last==ev and head==h
                else:
                    expect='NO_EMISSION' if r['status']=='NO_PREFIX' else r['status']
                    assert ev['status']==expect and ev['bars']==r['bars'] and ev['complete']==r['complete']
                    if r['status']=='NO_PREFIX': sr['last_end']=r['end']
                    else:
                        assert r['complete']
                        a=int(np.searchsorted(t,r['start']))
                        mc.settle(sr,er,t[a:end],b[a:end],now)
                    counts[ev['status']]+=1
                    print(i+1, r['phase'], ev['status'], 'paridad PASS',flush=True)
        snap,last,head=l._verify()
        assert snap['state']['last_end']==refs[-1]['end'] and snap['pending'] is None and last['seq']==41
        assert n==limit and l.db.execute('SELECT COUNT(*) FROM events').fetchone()[0]==41
        l.close()
        l=Ledger(db,model,wsha);assert l.verify()[1]==head;l.close()
    assert filehash(model)==wsha and filehash(seed)==ssha and filehash(rp)=='eb14c2c9e03874f7a2c1048f7c03952900dae5597e9b0b4a793d94b3ee3ac7f3'
    result=dict(phases=len(refs),counts=dict(counts),numerically_matching_receipts=parity,byte_exact_adapter_receipts=exact,exact_reference_receipts=parity,max_r50_delta=max_r50,max_probability_delta=max_p,events=41,restarts=21,source_bars=limit-first,
                last_end=str(pd.Timestamp(refs[-1]['end'],tz='UTC')),emit_seconds=[round(x[2],3) for x in dur if x[0]=='EMIT' and x[1]=='EMITTED'],metrics=False)
    print(json.dumps(result,indent=2));print('FIN R14.6-C0 PASS. Replay técnico, no prospectivo.')
if __name__=='__main__':main()
