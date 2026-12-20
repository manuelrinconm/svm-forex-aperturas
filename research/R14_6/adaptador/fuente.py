"""C03-compatible segmented import; not an authenticated live feed."""
import hashlib,re
import numpy as np,pandas as pd
M=60_000_000_000
HEADER=b'Time (EET),Open,High,Low,Close,Volume'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def decode(raw,expected_sha,watermark,*,clock):
    if clock!='Europe/Helsinki/EET-start':raise ValueError('clock unapproved')
    if sha(raw)!=expected_sha:raise ValueError('source SHA mismatch')
    lines=raw.splitlines()
    if not lines or lines[0].strip()!=HEADER or not raw.endswith(b'\n'):raise ValueError('header/termination')
    times=[];values=[];norm=hashlib.sha256()
    for line in lines[1:]:
        p=line.split(b',')
        if len(p) not in (10,11) or not re.fullmatch(rb'\d{4}\.\d\d\.\d\d \d\d:\d\d:00',p[0]):raise ValueError('grammar')
        if not all(v.isdigit() for v in p[1:]) or not all(1<=len(p[i])<=5 for i in (2,4,6,8)):raise ValueError('precision')
        a=tuple(int(p[i])*100000+int(p[i+1].ljust(5,b'0')) for i in (1,3,5,7))
        o,h,l,c=a
        if not 0<l<=min(o,c)<=max(o,c)<=h<2**63:raise ValueError('OHLC')
        times.append(p[0].decode('ascii'));values.append(a);norm.update(p[0]+b';'+b';'.join(str(v).encode() for v in a)+b'\n')
    ts=pd.DatetimeIndex(pd.to_datetime(times,format='%Y.%m.%d %H:%M:%S')).tz_localize('Europe/Helsinki',ambiguous='raise',nonexistent='raise').tz_convert('UTC').as_unit('ns').asi8
    b=np.array(values,dtype=np.int64).reshape(-1,4)
    validate(ts,b,watermark)
    return ts,b,dict(raw_sha=expected_sha,normalized_sha=norm.hexdigest(),rows=len(ts),clock=clock,watermark=int(watermark))
def validate(t,b,now):
    if t.ndim!=1 or b.shape!=(len(t),4) or t.dtype!=np.int64 or b.dtype!=np.int64:raise ValueError('types/shapes')
    if len(t) and (np.any(t%M) or np.any(np.diff(t)<=0) or t[-1]+M>now):raise ValueError('time order/future')
    if np.any(b<=0) or np.any(b[:,1]<np.maximum(b[:,0],b[:,3])) or np.any(b[:,2]>np.minimum(b[:,0],b[:,3])):raise ValueError('OHLC')
