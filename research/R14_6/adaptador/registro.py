"""Local technical-only atomic ledger for frozen R14.5.
No broker, external data acquisition, live clock, or performance evaluation."""
import io,sqlite3,json,hashlib
from pathlib import Path
import numpy as np,joblib
import motor_congelado as mc
from contexto import agenda,build
from fuente import validate
M=mc.M
ZERO='0'*64
def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(data):return hashlib.sha256(data).hexdigest()
def pack(obj):
    x=io.BytesIO();joblib.dump(obj,x,compress=3);return x.getvalue()
def unpack(b):return joblib.load(io.BytesIO(b))
def need(c,msg):
    if not c:raise ValueError(msg)
def next_phase(last_end):
    a=agenda(last_end);r=a[a.start>=last_end].iloc[0]
    return dict(row_id=int(r.row_id),phase=r.phase,start=int(r.start),end=int(r.end))
def load_model(path,expected):
    raw=Path(path).read_bytes();need(sha(raw)==expected,'weights SHA')
    w=unpack(raw);need(len(w['features122'])==122 and len(w['quantiles'])==5,'model schema')
    return w
def digest(t,b):return mc.fingerprint(t,b)
class Ledger:
    def __init__(self,path,model_path,expected_weights_sha):
        need(__debug__,'no -O')
        self.path=Path(path);self.model_path=Path(model_path);self.weights_sha=expected_weights_sha
        self.w=load_model(model_path,expected_weights_sha)
        self.db=sqlite3.connect(path,timeout=10,isolation_level=None)
        self.db.execute('PRAGMA journal_mode=WAL');self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, body BLOB NOT NULL, hash TEXT NOT NULL UNIQUE); CREATE TABLE IF NOT EXISTS snapshot(id INTEGER PRIMARY KEY CHECK(id=1), payload BLOB NOT NULL);')
    def close(self):self.db.close()
    def _append(self,body,snap):
        payload=pack(snap);old=self.db.execute('SELECT seq,hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        seq,prev=(old[0]+1,old[1]) if old else (1,ZERO)
        obj=dict(body,seq=seq,prev=prev,state_sha=sha(payload),weights_sha=self.weights_sha)
        bb=canonical(obj);h=sha(bb)
        self.db.execute('INSERT INTO events VALUES(?,?,?)',(seq,bb,h))
        self.db.execute('INSERT INTO snapshot VALUES(1,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload',(payload,))
        return obj,h
    def _verify(self):
        prev=ZERO;n=0;last=None
        for i,body,h in self.db.execute('SELECT seq,body,hash FROM events ORDER BY seq'):
            o=json.loads(body);need(i==n+1==o.get('seq') and o.get('prev')==prev and sha(body)==h,'ledger chain')
            need(o['weights_sha']==self.weights_sha,'weights changed')
            n=i;prev=h;last=o
        row=self.db.execute('SELECT payload FROM snapshot WHERE id=1').fetchone()
        need(last is not None and row is not None and sha(row[0])==last['state_sha'],'snapshot digest')
        need(sha(self.model_path.read_bytes())==self.weights_sha,'weights file changed')
        return unpack(row[0]),last,prev
    def verify(self):return self._verify()[1:]
    def init(self,seed_path,expected_seed_sha,t,b,watermark,*,source_anchor):
        raw=Path(seed_path).read_bytes();need(sha(raw)==expected_seed_sha,'seed SHA')
        state=unpack(raw);validate(t,b,watermark)
        need(state['last_end']<=watermark<=next_phase(state['last_end'])['start'],'seed gap or time')
        need(source_anchor==digest(t,b),'source anchor mismatch')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            need(self.db.execute('SELECT COUNT(*) FROM events').fetchone()[0]==0,'already initialized')
            snap=dict(state=state,pending=None,watermark=int(watermark),count=len(t),prefix=digest(t,b))
            result=self._append(dict(kind='INIT',mode='TECHNICAL_ONLY',watermark=int(watermark),prefix=snap['prefix'],source_anchor=source_anchor,seed_sha=expected_seed_sha),snap)
            self.db.execute('COMMIT');return result
        except BaseException:self.db.execute('ROLLBACK');raise
    def step(self,t,b,now,*,source_receipt,expected_prior=None):
        # The supplier must furnish the append-only full prefix (including off-phase bars).
        # Each step is a technical replay at an externally supplied scheduled timestamp.
        validate(t,b,now);n=len(t)
        need(isinstance(source_receipt,str) and len(source_receipt)==64 and all(c in '0123456789abcdef' for c in source_receipt),'source receipt SHA')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            snap,last,prior=self._verify()
            need(expected_prior is None or prior==expected_prior,'stale source batch')
            old=snap['count'];need(n>=old and digest(t[:old],b[:old])==snap['prefix'],'past data modified')
            need(n==old or t[old]>=snap['watermark'],'late/revised bar')
            s=snap['state'];meta=next_phase(s['last_end']);pend=snap['pending'];is_open=pend is None
            need(now==(meta['start']+5*M if is_open else meta['end']),'wrong scheduled time or duplicate')
            a,c=np.searchsorted(t,[meta['start'],meta['end']]);tt,bb=t[a:c],b[a:c]
            body=dict(kind='EMIT' if is_open else 'CLOSE',**meta,watermark=int(now),source_receipt=source_receipt,prefix=digest(t,b))
            if is_open:
                valid=len(tt)==5 and np.array_equal(tt,meta['start']+np.arange(5)*M)
                receipt=None;reason='NO_PREFIX'
                if valid:
                    try:x,atr=build(t,b,meta,list(self.w['features122']))
                    except ValueError as exc:
                        # Only explicitly defined missing-history/ineligible conditions may abstain.
                        if str(exc) not in ('historical initialization unavailable','C122 ineligible'):raise
                        reason='CONTEXT_UNAVAILABLE'
                    else:
                        meta['atr']=atr
                        if not s['pool'].get(mc.key(meta)):reason='NO_HISTORY'
                        else:
                            r=mc.r50_from_features(self.w,x,list(self.w['features122']),meta['start'],meta['start'],atr)
                            receipt=mc.emit(s,meta,tt,bb,r,now);reason='EMITTED'
                            body.update(feature_sha=sha(np.asarray(x,dtype='<f8').tobytes()),atr=atr,r50=r,choices=receipt['choices'],probabilities={k:v.tolist() for k,v in receipt['p'].items()},possible=receipt['possible'].tolist(),alive=receipt['alive'].tolist(),remaining=receipt['remaining'].tolist(),first5_sha=receipt['prefix_hash'])
                body['status']=reason;snap['pending']=dict(meta=meta,receipt=receipt,status=reason)
            else:
                need(pend['meta']['start']==meta['start'],'pending phase mismatch')
                complete=len(tt)==(meta['end']-meta['start'])//M and np.array_equal(tt,meta['start']+np.arange(len(tt))*M)
                r=pend['receipt']
                if r is not None:
                    # Internal labels update frozen state; no evaluation output in technical mode.
                    mc.settle(s,r,tt if complete else None,bb if complete else None,now)
                    status='COMPLETE_UPDATE' if complete else 'SCORES_ONLY'
                else:
                    s['last_end']=meta['end'];status='NO_EMISSION'
                body.update(status=status,complete=bool(complete),opening_status=pend['status'],bars=len(tt));snap['pending']=None
            snap.update(watermark=int(now),count=n,prefix=body['prefix'])
            result=self._append(body,snap);self.db.execute('COMMIT');return result
        except BaseException:self.db.execute('ROLLBACK');raise
    def step_csv(self,t,b,now,*,raw,expected_sha,clock):
        """Verify exact newly appended slice against C03-format segment bytes."""
        from fuente import decode
        s,_,prior=self._verify();n=s['count']
        u,v,receipt=decode(raw,expected_sha,now,clock=clock)
        need(np.array_equal(t[n:],u) and np.array_equal(b[n:],v),'source segment differs from appended prefix')
        # step validates again inside immediate transaction; stale callers cannot bypass the checks.
        return self.step(t,b,now,source_receipt=expected_sha,expected_prior=prior)
