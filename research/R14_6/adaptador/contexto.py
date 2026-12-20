"""C122 pure adapter; formulae from R12.2 independent reconstruction."""
import numpy as np
import pandas as pd
M=60_000_000_000
NAMES=["TK","TK+LD","LD","LD+NY","NY"]

def wilder(x,n):
    z=np.full(len(x),np.nan)
    if len(x)>=n:
        # Semilla de Wilder seguida de media exponencial recursiva.
        z[n-1:]=pd.Series(np.r_[np.mean(x[:n]),x[n:]]).ewm(alpha=1/n,adjust=False).mean().to_numpy()
    return z
def price_variables(ts,b,opening,x):
    rows=[]
    for k in (5,15,30,60):
        # Una barra existe si contiene k minutos íntegros, del primero al último.
        a=np.flatnonzero(ts%(M*k)==0);a=a[a+k<=len(ts)];a=a[ts[a+k-1]-ts[a]==M*(k-1)]
        end=ts[a]+M*k
        adjacent=np.r_[False,np.diff(end)==k*M]
        hi=b[a[:,None]+np.arange(k),1].max(1)
        lo=b[a[:,None]+np.arange(k),2].min(1)
        prev=np.where(adjacent,b[a-1,3],b[a,0])
        tr=(np.maximum(hi,prev)-np.minimum(lo,prev))/10
        last=np.searchsorted(end,opening,side='right')-1
        good=last>=0
        assert (end[last[good]]<=opening[good]).all() and np.all(np.diff(end)>0)
        def measure(values):
            arr=np.full(len(last),np.nan)
            arr[good]=values[last[good]]
            return arr
        # ATR reiniciado tras hueco e indicadores multiescala sin reinicio.
        bounds=np.r_[np.flatnonzero(~adjacent),len(end)]
        fresh={}
        for n in [14,56]:
            values=np.concatenate([wilder(tr[a0:a1],n) for a0,a1 in zip(bounds,bounds[1:])])
            fresh[n]=values
            x[f'i{k}_atr{n}']=measure(values)
        x[f'i{k}_atr_ratio']=measure(fresh[14]/fresh[56])
        x[f'i{k}_bar_age']=(opening-measure(end))/M
        if k==15:
            valid=(fresh[14]>0);er=end[valid];v=fresh[14][valid]
            j=np.searchsorted(er,opening,side='right')-1
            x['ATR_anchor']=np.where(j>=0,v[j],np.nan)
            x['ATR_anchor_age']=np.where(j>=0,(opening-er[j])/M,np.nan)
            assert np.all(er[j[j>=0]]<=opening[j>=0])
        multi={n:wilder(tr,n) for n in [5,10,14,28,56,112,224]}
        for n in [5,10,28,112,224]:x[f'v{k}_atr{n}']=measure(multi[n])
        for n,m in [(5,28),(10,56),(14,112),(28,224),(56,224)]:x[f'v{k}_ratio_{n}_{m}']=measure(multi[n]/multi[m])
        for n,m in [(14,3),(56,12)]:x[f'v{k}_accel{n}_{m}']=measure(multi[n]/np.r_[np.full(m,np.nan),multi[n][:-m]])
        x[f'v{k}_span_112']=measure(np.r_[np.full(111,np.nan),(end[111:]-end[:-111])/(M*k*111)])
        x[f'v{k}_gap_frac_112']=measure(pd.Series(~adjacent).rolling(112).mean().to_numpy())
        keep=last>=0
        rows.append(dict(tf=k,n_bars=len(end),aperturas_prueba=keep.sum(),previa_cierra_en_apertura=(end[last[keep]]==opening[keep]).sum(),
                    termina_despues=(end[last[keep]]>opening[keep]).sum(),edad_max_min=int(((opening[keep]-end[last[keep]])/M).max()) if keep.any() else 0))
    return rows
def past_phases(m,x):
    day=pd.to_datetime(m.start,unit='ns',utc=True)
    x.update(duration=m.duration,weekday=day.dt.dayofweek,hour=day.dt.hour,month=day.dt.month)
    for nm in NAMES:x['cal_'+nm.replace('+','_')]=(m.phase==nm).astype(float)
    for field in ['duration','up','down','R','phase_rv','phase_rvlog','phase_net','phase_eff','phase_meanbar','phase_norm_R','phase_norm_RV']:
        x['p1_'+field]=m[field].shift()
    x['p1_gap']=(m.start-m.end.shift())/M
    x['p1_scheduled_distance']=m.row_id.diff()
    assert (m.start.to_numpy()[1:]>=m.end.to_numpy()[:-1]).all()
    for _,ids in m.groupby(['phase','duration']).groups.items():
        w=m.R.loc[ids].shift().rolling(252,min_periods=40)
        for a,b in [('n',w.count().where(w.count()>=40)),('med',w.median()),('q80',w.quantile(.80)),('q25',w.quantile(.25)),('q75',w.quantile(.75)),('mean',w.mean())]:
            x.setdefault('ref_'+a,np.full(len(m),np.nan))[ids]=b
    for nm,ids in m.groupby('phase').groups.items():
        def put(k,v):
            x.setdefault('same_'+k,np.full(len(m),np.nan))[ids]=np.asarray(v)
        g=m.loc[ids]
        n=g.phase_norm_R.shift();vv=g.phase_norm_RV.shift()
        r=g.R.shift();ra=(g.R/x['ATR_anchor'][ids]).shift()
        put('last_R',r);put('last_Rnorm',n);put('last_R_ATR',ra);put('last_RVnorm',vv)
        put('last_minutes',g.duration.shift());put('gap_hours',(g.start-g.end.shift())/(M*60))
        for k in [3,5,20,60]:put(f'm{k}_Rnorm',n.rolling(k).median())
        for k in [5,20]:
            put(f'm{k}_R_ATR',ra.rolling(k,min_periods=1).median().where(g.reset_index(drop=True).index>=k))
            put(f'm{k}_RVnorm',vv.rolling(k).median())
        for k,l in [(5,20),(20,60)]:put(f'm{k}_m{l}',n.rolling(k).median()/n.rolling(l).median())
        put('iqr20',n.rolling(20).quantile(.75)-n.rolling(20).quantile(.25))
        put('prev_rank20',(n.rolling(20).rank(method='average')-.5)/20)
        for k in [20,60]:
            z=(g.R/np.maximum(.1,x['ref_med'][ids])).shift()
            put(f'mean_excess{k}',z.rolling(k,min_periods=1).median().where(np.arange(len(g))>=k))

def agenda(until):
    days=pd.bdate_range('2016-01-01',pd.Timestamp(until,tz='UTC').date()+pd.Timedelta(days=4))
    def edge(zone,h):return (days+pd.Timedelta(hours=h)).tz_localize(zone).tz_convert('UTC').as_unit('ns').asi8
    e=np.stack([edge('Asia/Tokyo',9),edge('Europe/London',8),edge('Asia/Tokyo',18),edge('America/New_York',8),edge('Europe/London',17),edge('America/New_York',17)],axis=1)
    start=e[:,:-1].ravel();end=e[:,1:].ravel()
    assert np.all(end[:-1]<=start[1:]) and np.all(end>start)
    return pd.DataFrame(dict(row_id=np.arange(len(start)),year=np.repeat(days.year,5),phase=np.tile(NAMES,len(days)),start=start,end=end,duration=(end-start)//M))

def summaries(t,b,a):
    # All rows in a must have closed before requested opening.
    i,j=np.searchsorted(t,a.start),np.searchsorted(t,a.end)
    mask=(j-i)==a.duration.to_numpy()
    m=a.loc[mask].reset_index(drop=True).copy()
    rows=[]
    for u,v in zip(i[mask],j[mask]):
        z=b[u:v];o=z[0,0];up=(z[:,1].max()-o)/10;down=(o-z[:,2].min())/10
        ch=np.diff(np.r_[o,z[:,3]])/10
        rv=np.linalg.norm(ch);rvlog=np.linalg.norm(np.diff(np.log(np.r_[o,z[:,3]])))*1e4
        rows.append([up,down,(z[:,1].max()-z[:,2].min())/10,rv,rvlog,ch.sum(),np.abs(ch.sum())/max(.1,np.abs(ch).sum()),(z[:,1]-z[:,2]).mean()/10])
    cols=['up','down','R','phase_rv','phase_rvlog','phase_net','phase_eff','phase_meanbar']
    m[cols]=np.array(rows).reshape(-1,len(cols))
    m['phase_norm_R']=m.R/np.sqrt(m.duration);m['phase_norm_RV']=m.phase_rv/np.sqrt(m.duration)
    return m

def build(t,b,meta,names):
    # Slice on the opening before ANY summaries/indicators, even if caller has five extra bars.
    start=int(meta['start']);end=int(meta['end']);a=agenda(end)
    match=a.loc[a.start==start]
    if len(match)!=1 or match.iloc[0].end!=end or match.iloc[0].phase!=meta['phase']:raise ValueError('not a C03 scheduled phase')
    n=int(np.searchsorted(t,start));t=t[:n];b=b[:n]
    if len(t)==0 or t[0]>pd.Timestamp('2016-01-04',tz='UTC').value:raise ValueError('historical initialization unavailable')
    if not np.all(t+M<=start):raise ValueError('future in context')
    closed=summaries(t,b,a[a.end<=start]);row={k:np.nan for k in closed.columns}
    row.update(match.iloc[0].to_dict());m=pd.concat([closed,pd.DataFrame([row])],ignore_index=True)
    x={};price_variables(t,b,m.start.to_numpy(dtype=np.int64),x);past_phases(m,x)
    df=pd.DataFrame(x)
    if set(df.columns)!=set(names) or len(names)!=122:raise ValueError('C122 schema')
    v=df.iloc[-1]
    if not np.isfinite(v.ATR_anchor) or v.ATR_anchor<=0 or not np.isfinite(v.ref_n):raise ValueError('C122 ineligible')
    return v[names].to_numpy(dtype=float),float(v.ATR_anchor)
