"""R14.6-B technical tests: synthetic ledger and 2016–24 feature parity only."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
from pathlib import Path
import copy,tempfile,sqlite3,json,hashlib,sys
import numpy as np,pandas as pd,joblib
import motor_congelado as mc
from contexto import agenda,build,summaries,price_variables,past_phases
from fuente import decode,sha
from registro import Ledger,digest,next_phase
M=mc.M;ROOT=Path(__file__).resolve().parents[2]
W=ROOT/'R14_5/resultados/modelo_R50.joblib';WS=sha(W.read_bytes())
names=joblib.load(W)['features122']
checks=[]
def ok(name):checks.append(name);print('PASS',name,flush=True)
def reject(name,fn):
    try:fn()
    except (ValueError,AssertionError,sqlite3.Error):ok(name)
    else:raise AssertionError('accepted: '+name)
def raw_segment(t,b):
    stamps=pd.to_datetime(t,utc=True,unit='ns').tz_convert('Europe/Helsinki').strftime('%Y.%m.%d %H:%M:%S')
    l=['Time (EET),Open,High,Low,Close,Volume']
    for st,row in zip(stamps,b):l.append(st+','+','.join(f'{x//100000},{x%100000:05d}' for x in row)+',0')
    return ('\n'.join(l)+'\n').encode()
def source_tests():
    T=pd.Timestamp('2024-07-01T00:00Z').value
    t=T+np.arange(3,dtype=np.int64)*M;b=np.tile([100001,100012,99990,100003],(3,1)).astype(np.int64)
    raw=raw_segment(t,b);clock='Europe/Helsinki/EET-start'
    p,q,r=decode(raw,sha(raw),T+3*M,clock=clock);np.testing.assert_array_equal(p,t);np.testing.assert_array_equal(q,b);ok('C03 roundtrip')
    reject('source SHA mismatch',lambda:decode(raw,'0'*64,T+3*M,clock=clock))
    reject('source clock unapproved',lambda:decode(raw,sha(raw),T+3*M,clock='UTC'))
    reject('source future bar',lambda:decode(raw,sha(raw),T+2*M,clock=clock))
    r=raw_segment(t[::-1],b);reject('source reversed times',lambda:decode(r,sha(r),T+3*M,clock=clock))
    r=raw_segment(np.array([T,T]),b[:2]);reject('source duplicate bar',lambda:decode(r,sha(r),T+3*M,clock=clock))
    r=raw_segment(t,b.copy()[:,[0,2,1,3]]);reject('source invalid OHLC',lambda:decode(r,sha(r),T+3*M,clock=clock))
def historical():
    cut=pd.Timestamp('2025-01-01',tz='UTC').value
    t0=np.load(ROOT/'R12_2/tmp/t.npy',mmap_mode='r');n=np.searchsorted(t0,cut)
    t=t0[:n];b=np.load(ROOT/'R12_2/tmp/b.npy',mmap_mode='r')[:n]
    a=agenda(t[-1]);a=a[a.end<=cut]
    full=summaries(t,b,a)
    ref=pd.read_csv(ROOT/'R12_2/tmp/agenda.csv',nrows=len(full))
    assert ref.year.max()<=2024 and np.array_equal(full.row_id,ref.row_id)
    assert np.array_equal(full.start,ref.start) and np.array_equal(full.end,ref.end)
    np.testing.assert_allclose(full.R,ref.R,rtol=1e-9,atol=1e-9)
    ok('historical C03 agenda/DST and phase summaries')
    x={};price_variables(t,b,full.start.to_numpy(),x);past_phases(full,x)
    d=pd.DataFrame(x);mask=(d.ATR_anchor>0)&d.ref_n.notna()
    with np.load(ROOT/'R09_1_tensores/contexto.npz',allow_pickle=False) as z:
        N=int(mask.sum());assert N==11237 and np.array_equal(full.loc[mask,'row_id'],z['row_id'][:N]);X=z['c122'][:N]
        np.testing.assert_allclose(d.loc[mask,names],X,rtol=1e-9,atol=1e-9,equal_nan=True)
        ok(f'C122 historical parity {N} x 122')
        md=full[mask].reset_index(drop=True)
        # Direct adapter from truncated M1 on 4 distinct DST/calendar windows.
        for i in [200,2997,8821,11200]:
            row=md.iloc[i];end=np.searchsorted(t,row.start+5*M);v,atr=build(t[:end],b[:end],row,names)
            np.testing.assert_allclose(v,X[i],rtol=1e-9,atol=1e-9,equal_nan=True)
            ix=np.searchsorted(t,row.start);v2,a2=build(t[:ix],b[:ix],row,names)
            np.testing.assert_array_equal(v,v2);assert atr==a2
        ok('four literal prefixes; future first-five does not affect C122')
def synthetic():
    # Continuous artificial weekday minutes, no market returns or labels used from real data.
    end=pd.Timestamp('2016-08-12T00:00Z').value
    start=pd.Timestamp('2016-01-03T22:00Z').value
    t=np.arange(start,end+7*24*60*M,M,dtype=np.int64)
    # deterministic OHLC, include weekends as source test only, calendar filters phases.
    base=110000+np.rint(15*np.sin(np.arange(len(t))/21)+8*np.sin(np.arange(len(t))/81)).astype(np.int64)
    b=np.c_[base,base+7,base-5,base+1]
    a=agenda(end);m=a[a.end<=end].copy();st=mc.new_state()
    for row in m.itertuples(index=False):
        i,j=np.searchsorted(t,[row.start,row.end])
        if j-i!=row.duration:continue
        meta=dict(phase=row.phase,start=int(row.start),end=int(row.end),atr=3.)
        st['pool'][mc.key(meta)].append(mc.entry(meta,t[i:j],b[i:j],meta['end']))
        st['last_end']=meta['end']
        for name in mc.MODELS:st['scores'][(meta['phase'],name)].append((meta['end'],.25))
    phase=next_phase(st['last_end']);assert phase['start']==end
    def pref(now,t=t,b=b):i=np.searchsorted(t,now);return t[:i],b[:i]
    def feed(l,now,t=t,b=b):
        u,v=pref(now,t,b);snap,_,_=l._verify();n=snap['count'];raw=raw_segment(u[n:],v[n:])
        return l.step_csv(u,v,now,raw=raw,expected_sha=sha(raw),clock='Europe/Helsinki/EET-start')
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder);seed=folder/'seed.joblib';joblib.dump(st,seed);seedsha=sha(seed.read_bytes())
        db=folder/'test.sqlite';l=Ledger(db,W,WS)
        u,v=pref(end)
        reject('wrong seed SHA',lambda:l.init(seed,'0'*64,u,v,end,source_anchor=digest(u,v)))
        reject('wrong source anchor',lambda:l.init(seed,seedsha,u,v,end,source_anchor='0'*64))
        l.init(seed,seedsha,u,v,end,source_anchor=digest(u,v))
        reject('duplicate init',lambda:l.init(seed,seedsha,u,v,end,source_anchor=digest(u,v)))
        reject('wrong emission time',lambda:feed(l,end+4*M))
        assert l.verify()[0]['seq']==1;ok('rollback after rejected step')
        now=end+5*M
        reject('future prefix',lambda:l.step(*pref(now+M),now,source_receipt='a'*64))
        u,v=pref(now);bad=v.copy();bad[0,1]+=1
        reject('historical revision',lambda:l.step(u,bad,now,source_receipt='a'*64))
        empty=raw_segment(u[:0],v[:0])
        reject('source segment mismatch',lambda:l.step_csv(u,v,now,raw=empty,expected_sha=sha(empty),clock='Europe/Helsinki/EET-start'))
        original=l._append
        def crash(body,snap):
            original(body,snap);raise ValueError('simulated crash before commit')
        l._append=crash
        reject('rollback after snapshot write',lambda:feed(l,now))
        l._append=original;assert l.verify()[0]['seq']==1
        rec,h=feed(l,now);assert rec['status']=='EMITTED';ok('atomic emission')
        l.close();l=Ledger(db,W,WS);assert l.verify()[1]==h;ok('restart pending emission')
        reject('duplicate emission',lambda:feed(l,now))
        # Missing late continuation minute; score-only settlement.
        at=np.searchsorted(t,now+M);t2=np.delete(t,at);b2=np.delete(b,at,axis=0)
        rec,h=feed(l,phase['end'],t2,b2);assert rec['status']=='SCORES_ONLY';ok('missing continuation, retain scores only')
        reject('duplicate close',lambda:feed(l,phase['end'],t2,b2))
        nxt=next_phase(phase['end'])
        # Past missing bar arrives after watermark: arrays differ, must reject.
        reject('late historical bar',lambda:feed(l,nxt['start']+5*M,t,b))
        at=np.searchsorted(t2,nxt['start']+2*M);t3=np.delete(t2,at);b3=np.delete(b2,at,axis=0)
        r,_=feed(l,nxt['start']+5*M,t3,b3);assert r['status']=='NO_PREFIX';ok('missing open recorded, no emission')
        r,_=feed(l,nxt['end'],t3,b3);assert r['status']=='NO_EMISSION';ok('missing open settlement')
        nxt2=next_phase(nxt['end'])
        r,_=feed(l,nxt2['start']+5*M,t3,b3);assert r['status']=='EMITTED'
        r,_=feed(l,nxt2['end'],t3,b3);assert r['status']=='COMPLETE_UPDATE';ok('complete settlement')
        l.close();l=Ledger(db,W,WS);assert l.verify()[0]['status']=='COMPLETE_UPDATE';ok('restart closed state')
        payload=l.db.execute('SELECT payload FROM snapshot WHERE id=1').fetchone()[0]
        l.db.execute('UPDATE snapshot SET payload=? WHERE id=1',(b'corrupt',))
        reject('snapshot tamper detected',lambda:l.verify())
        l.db.execute('UPDATE snapshot SET payload=? WHERE id=1',(payload,))
        # Change ledger bytes, detect on re-open.
        l.db.execute("UPDATE events SET body=? WHERE seq=2",(b'{}',))
        reject('ledger tamper detected',lambda:l.verify())
        l.close()
if __name__=='__main__':
    source_tests();historical();synthetic()
    print('TOTAL',len(checks),'PASS; no performance evaluation',flush=True)
