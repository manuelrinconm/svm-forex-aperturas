"""R14.6-A. Warm-up only, never evaluate or fit."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
from pathlib import Path
import sys,json,hashlib
import numpy as np,pandas as pd,joblib
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent/'resultados'
OUT.mkdir(exist_ok=True)
sys.path[:0]=[str(ROOT/'R14_5'),str(ROOT/'R12_2')]
import motor_congelado as mc
import auditar_contexto as ac
ac.OUT=OUT
M=mc.M
CUT=pd.Timestamp('2025-01-01',tz='UTC').value
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def verify_source(t,b):
    src=ROOT/'R09_1_tensores/fuentes_recibos.json'
    assert sha(src)=='1f8a1ca423cb4cd54f300bb519ef124b10025abf76cfae40eb00ad111158285f'
    for rec in json.loads(src.read_text()):
        yr=rec['year']
        if yr<2025:continue
        path=next((ROOT/'R12_1/raw').rglob(f'EURUSD_M1_{yr}.csv'))
        raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==rec['raw_sha256']
        lines=raw.splitlines();assert lines[0].strip()==b'Time (EET),Open,High,Low,Close,Volume'
        assert len(lines)-1==rec['rows']==rec['valid'] and rec['quarantine']==0
        ns=hashlib.sha256();prices=[];times=[]
        for line in lines[1:]:
            stamp,*c=line.split(b',')
            assert len(c) in (9,10) and all(v.isdigit() for v in c) and all(len(c[k])<=5 for k in (1,3,5,7))
            q=tuple(int(c[k]+c[k+1].ljust(5,b'0')) for k in range(0,8,2))
            o,h,l,cl=q;assert 0<l<=min(o,cl)<=max(o,cl)<=h
            ns.update(stamp+b';'+b';'.join(str(v).encode() for v in q)+b'\n')
            times.append(stamp.decode());prices.append(q)
        assert ns.hexdigest()==rec['normalized_ticks_sha256']
        ts=pd.to_datetime(times,format='%Y.%m.%d %H:%M:%S').tz_localize('Europe/Helsinki').tz_convert('UTC').as_unit('ns').asi8
        a,c=np.searchsorted(t,[ts[0],ts[-1]+M])
        assert np.array_equal(t[a:c],ts) and np.array_equal(b[a:c],prices)
        print(yr,len(ts),'raw + normalized + cached M1 PASS',flush=True)
def schedule(t):
    days=pd.bdate_range('2016-01-01',pd.Timestamp(t[-1],tz='UTC').date())
    def edge(z,h):return (days+pd.Timedelta(hours=h)).tz_localize(z).tz_convert('UTC').as_unit('ns').asi8
    e=np.stack([edge('Asia/Tokyo',9),edge('Europe/London',8),edge('Asia/Tokyo',18),edge('America/New_York',8),edge('Europe/London',17),edge('America/New_York',17)],axis=1)
    s=e[:,:-1].ravel();f=e[:,1:].ravel();dur=(f-s)//M
    a,c=np.searchsorted(t,s),np.searchsorted(t,f)
    assert (f[:-1]<=s[1:]).all() and (dur>5).all()
    m=pd.DataFrame(dict(row_id=np.arange(len(s)),year=np.repeat(days.year,5),phase=np.tile(mc.PHASES,len(days)),start=s,end=f,duration=dur,n=c-a))
    m['complete']=m.n==m.duration
    return m[(m.start>=CUT)&(m.end<=int(t[-1])+M)].copy()
def fresh_context(t,b,meta,full):
    # Use only rows closed before the opening; append current row with no OHLC summaries.
    q=full[full.end<=meta['start']].copy()
    assert len(q) and q.end.max()<=meta['start']
    dummy={k:np.nan for k in q.columns};dummy.update({k:meta[k] for k in ('row_id','year','phase','start','end','duration')})
    z=pd.concat([q,pd.DataFrame([dummy])],ignore_index=True)
    # All input M1 bars close at or before this opening.
    n=np.searchsorted(t,meta['start'])
    assert t[n-1]+M<=meta['start']
    x={};ac.price_variables(t[:n],b[:n],z.start.to_numpy(dtype=np.int64),x);ac.past_phases(z,x)
    return pd.DataFrame(x).iloc[-1]
def main():
    assert __debug__
    frozen=ROOT/'R14_5/resultados';man=json.loads((frozen/'manifest.json').read_text())
    assert man['cutoff_ns']==CUT
    for f,h in man['outputs'].items():assert sha(frozen/f)==h
    w=joblib.load(frozen/'modelo_R50.joblib');st=joblib.load(frozen/'estado_2024.joblib')
    weights_sha=sha(frozen/'modelo_R50.joblib');names=list(w['features122'])
    t=np.load(ROOT/'R12_2/tmp/t.npy',mmap_mode='r');b=np.load(ROOT/'R12_2/tmp/b.npy',mmap_mode='r')
    assert np.all(np.diff(t)>0) and t.shape==(len(b),) and b.shape[1]==4
    verify_source(t,b)
    sched=schedule(t)
    full=pd.read_csv(ROOT/'R12_2/tmp/agenda.csv',float_precision='round_trip')
    md=pd.read_csv(ROOT/'R09_1_tensores/muestras.csv',usecols=['row_id','year','phase','start','end','duration','ATR_anchor'],float_precision='round_trip')
    # No future target/amplitude columns are read from sample metadata.
    cp=ROOT/'R09_1_tensores/contexto.npz';assert sha(cp)=='e45778e6c70c51786344efb7f32080eafa725e27795fe846692623dce3b328e4'
    with np.load(cp,allow_pickle=False) as c:
        assert c['c122_features'].tolist()==names and np.array_equal(c['row_id'],md.row_id)
        X=c['c122']
    ix={int(v):i for i,v in enumerate(md.row_id)}
    assert np.array_equal(sched.loc[sched.complete,'row_id'],md.loc[md.year>=2025,'row_id'])
    # Verify independent phase/context reconstruction throughout complete 2025–26.
    # Past phases implementation shifts all outcomes by one; bar variables index only closed bars.
    x={};ac.price_variables(t,b,full.start.to_numpy(),x);ac.past_phases(full,x)
    df=pd.DataFrame(x)
    assert set(df.columns)==set(names)
    q=full.eligible.to_numpy()
    assert np.array_equal(full.loc[q,'row_id'],md.row_id)
    np.testing.assert_allclose(df.loc[q,names].to_numpy(),X,rtol=1e-9,atol=1e-9,equal_nan=True)
    print('C122 independent reconstruction parity PASS',flush=True)
    # Additional prefix-only parity at two complete phases, both years.
    for y in (2025,2026):
        r=sched[(sched.year==y)&sched.complete].iloc[100].to_dict()
        v=fresh_context(t,b,r,full)
        np.testing.assert_allclose(v[names].to_numpy(dtype=float),X[ix[r['row_id']]],rtol=1e-9,atol=1e-9,equal_nan=True)
    print('C122 prefix truncation PASS',flush=True)
    stats={};ledger=[];prev='0'*64
    for row in sched.to_dict('records'):
        meta={k:(str(row[k]) if k=='phase' else int(row[k])) for k in ('row_id','phase','start','end')}
        a,c=np.searchsorted(t,[meta['start'],meta['end']])
        tt,bb=t[a:c],b[a:c]
        valid=len(tt)>=5 and np.array_equal(tt[:5],meta['start']+np.arange(5)*M)
        assert st['last_end']<=meta['start']
        rec=dict(row_id=meta['row_id'],phase=meta['phase'],start=meta['start'],end=meta['end'],bars=int(len(tt)),complete=bool(row['complete']),prev=prev)
        if not valid:
            rec.update(status='NO_PREFIX');st['last_end']=meta['end']
        else:
            if row['complete']:
                i=ix[meta['row_id']];assert md.iloc[i].start==meta['start'] and md.iloc[i].end==meta['end']
                vec=X[i];atr=float(md.iloc[i].ATR_anchor)
            else:
                v=fresh_context(t,b,row,full);vec=v[names].to_numpy(dtype=float);atr=float(v.ATR_anchor)
            meta['atr']=atr
            assert np.isfinite(atr) and atr>0 and st['pool'].get(mc.key(meta))
            r50=mc.r50_from_features(w,vec,names,meta['start'],meta['start'],atr)
            receipt=mc.emit(st,meta,tt[:5],bb[:5],r50,meta['start']+5*M)
            # Internal state includes closed path labels by design. Never retain or score outcome return.
            mc.settle(st,receipt,tt if row['complete'] else None,bb if row['complete'] else None,meta['end'])
            rec.update(status='COMPLETE_UPDATE' if row['complete'] else 'SCORES_ONLY',prefix_hash=receipt['prefix_hash'],receipt_hash=hashlib.sha256(canonical(dict(choices=receipt['choices'],r50=r50,meta=meta))).hexdigest())
        rec['hash']=hashlib.sha256(canonical(rec)).hexdigest();prev=rec['hash'];ledger.append(rec)
        k=(row['year'],rec['status']);stats[k]=stats.get(k,0)+1
        if len(ledger)%300==0:print('processed',len(ledger),'scheduled phases',flush=True)
    assert sha(frozen/'modelo_R50.joblib')==weights_sha
    dest=OUT/'estado_2026_12_07.joblib';joblib.dump(st,dest,compress=3)
    re=joblib.load(dest)
    assert re['last_end']==st['last_end'] and all(len(h)<=252 for h in list(re['pool'].values())+list(re['scores'].values()))
    for k,h in st['pool'].items():
        for a,c in zip(h,re['pool'][k]):
            for z in a:np.testing.assert_array_equal(a[z],c[z])
    for k,h in st['scores'].items():assert list(h)==list(re['scores'][k])
    assert all(z['end']<=re['last_end'] for h in re['pool'].values() for z in h)
    assert all(e<=re['last_end'] for h in re['scores'].values() for e,v in h)
    previous='0'*64
    for item in ledger:
        r=item.copy();h=r.pop('hash');assert r['prev']==previous and hashlib.sha256(canonical(r)).hexdigest()==h;previous=h
    (OUT/'registro_calentamiento.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in ledger))
    result=dict(protocol='R14.6-A',authorization='2026-12-19 user: Autorizo',mode='WARMUP_ONLY',metrics_computed=False,refit=False,
        source_last_bar_close=str(pd.Timestamp(int(t[-1])+M,tz='UTC')),last_phase_end=str(pd.Timestamp(st['last_end'],tz='UTC')),
        phases=len(ledger),counts={str(k):v for k,v in stats.items()},weights_sha=weights_sha,seed_sha=man['outputs']['estado_2024.joblib'],
        state_sha=sha(dest),history_rows=sum(map(len,st['pool'].values())),score_rows=sum(map(len,st['scores'].values())),ledger_head=prev,
        ledger_sha=sha(OUT/'registro_calentamiento.jsonl'),remaining_gap='After certified cutoff until actual start; missing source; no prospective evaluation')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
