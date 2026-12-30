"""R19.3. Selección interna con pronósticos fijos."""
import argparse, hashlib, json, itertools, time, resource
from pathlib import Path
import r19_2 as prev
from r19_1 import sha, check, require as req, dump, eq
import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import precision_recall_curve

PAIRS=prev.PAIRS
PH=prev.PHASES
METHODS=('L','ATR_DIST','FREQ252')
G=(10,20,30,40)
YEARS=(2017,2018,2019)
REPORT='07b4d771d00ad81da0ea7a05c1453b45661b2786dcb4d08433beab763ccfbd01'
SCRIPT='114371ec59375b7b3cc17f58e58c8302cd371aa7a5f6c5b1a309a099b8bb1320'
AUTH='R19.3_INTERNAL_SELECTOR_AUTHORIZED'
MARGINS=np.array([.01,.02,.02,.02])
N=20000

def receipt(root):
    r=json.loads(check(root/'informe_R19_2.json',REPORT).read_text())
    check(Path(prev.__file__),SCRIPT)
    req(r['status']=='INTERNAL_DISTRIBUTIONS_COMPLETE' and r['report_R19_1']==prev.REPORT and
        r['script']==SCRIPT and r['diagnostic_years']==[2017,2019] and not r['holdout_accessed']
        and not r['training'] and r['fits']==0,'Recibo R19.2')
    req(set(r['files'])=={f'{k}_PRE{s}.csv.gz' for s in (1,2) for k in ('distribuciones','perdidas')},'Inventario')
    return r

def validate_csv(df,loss,data,s,report):
    pairs=PAIRS if s=='' else PAIRS[1:]
    keys=['start','pair','method']
    req(len(df)==5215*3*len(pairs) and not df.duplicated(keys).any() and
        df[keys].equals(loss[keys]) and set(df.pair)==set(pairs) and set(df.method)==set(METHODS),'Claves CSV')
    req((df.last_end<=df.cut).all(),'Historial futuro')
    req((df.n>=0).all() and (df.n<=500).all(),'Tamaño soporte')
    p=df[['p'+str(g) for g in G]].to_numpy()
    q=df[['q'+str(g) for g in prev.LEVELS]].to_numpy()
    ok=df.n.to_numpy()>0
    req(np.isfinite(p[ok]).all() and ((p[ok]>=0)&(p[ok]<=1)).all() and
        (np.diff(p[ok],axis=1)<=0).all() and np.isnan(p[~ok]).all(),'Probabilidades')
    req(np.isfinite(q[ok]).all() and (q[ok]>=0).all() and (np.diff(q[ok],axis=1)>=0).all()
        and np.isnan(q[~ok]).all(),'Cuantiles')
    req(df.loc[ok,'support_sha256'].str.fullmatch('[a-f0-9]{64}').all(),'Huella soporte')
    groups=df.groupby(['pair','method'],sort=False)
    parts={}
    for pair in pairs:
        d=data[pair];ids=np.flatnonzero(d['year']>=2016)
        X=report[pair]
        req(X['prefix_checks']==8,'Pruebas de prefijo')
        for k in METHODS:
            v=groups.get_group((pair,k)).sort_values('start')
            req(eq(v.row.to_numpy(),ids),'Clave de fila')
            for col in ('year','start','duration','phase','cut'):
                req(eq(v[col].to_numpy(),d[col+s if col=='cut' else col][ids]),'Desalineación '+col)
            have=v.n.to_numpy()>0
            req(eq(np.isfinite(loss.loc[v.index,'crps'].to_numpy()),have&d['observed'][ids]),'CRPS/etiqueta')
            inner=d['year'][ids]>=2017
            req(int((have&inner).sum())==X['methods'][k]['n2017_19']==3910,'Soporte interno incompleto')
            req(int((have&inner&d['observed'][ids]).sum())==X['methods'][k]['observed'],'Observados')
            parts[pair,k]=v.iloc[inner]
    return parts

def inputs(a):
    r=receipt(a.source)
    for name,h in r['files'].items():check(a.source/name,h)
    data=prev.load_inputs(a)
    for s in ('2',''):
        tag='PRE'+(s or '1')
        df,loss=[pd.read_csv(a.source/f'{k}_{tag}.csv.gz',float_precision='round_trip') for k in ('distribuciones','perdidas')]
        parts=validate_csv(df,loss,data,s,r['summary'][tag])
    d=data['EURUSD'];use=d['year']>=2017
    meta=pd.DataFrame({k:d[k][use] for k in ('start','cut','end','year','phase','duration')})
    req(len(meta)==3910 and meta.start.is_unique and meta.start.is_monotonic_increasing,'Agenda')
    probs={k:np.stack([parts[p,k][['p'+str(g) for g in G]].to_numpy() for p in PAIRS],axis=1) for k in METHODS}
    med=np.column_stack([data[p]['median'][use] for p in PAIRS])
    ranges=np.column_stack([data[p]['R'][use] for p in PAIRS])
    return r,data,meta,probs,med,ranges

def tie_order(starts):
    stamps=pd.to_datetime(starts,unit='ns',utc=True).strftime('%Y-%m-%dT%H:%M:%SZ')
    return np.array([sorted(range(7),key=lambda j:hashlib.sha256(f'67|{t}|{PAIRS[j]}'.encode()).digest()) for t in stamps])

def ranking(p,tie):
    req(p.shape==tie.shape and p.shape[1]==7 and np.isfinite(p).all(),'Ranking')
    return np.take_along_axis(tie,np.argsort(-np.take_along_axis(p,tie,axis=1),kind='stable'),axis=1)

def choose(meta,probs,med,fixed):
    stamp=meta.start.to_numpy();i=np.arange(len(meta));tie=tie_order(stamp)
    names=np.array(PAIRS);w={};out=meta.copy()
    for k in METHODS:
        for j,g in enumerate(G):
            x=probs[k][:,:,j];order=ranking(x,tie)
            out[f'{k}_{g}_ranking']=['|'.join(row) for row in names[order]]
            out[f'{k}_{g}_max']=x[i,order[:,0]]
            if g==40:
                w[k]=order[:,0]
                out[k+'_tie']=(x==x.max(1)[:,None]).sum(1)>1
                out[k+'_margin']=x[i,order[:,0]]-x[i,order[:,1]]
                if k=='L':w['second']=order[:,1]
        out[k+'_alert']=out[k+'_40_max']>=.70
    w['P50']=ranking(med,tie)[:,0]
    w['FIJO']=np.array([PAIRS.index(fixed[y,h]) if fixed.get((y,h)) in PAIRS else -1 for y,h in zip(meta.year,meta.phase)])
    for k,j in w.items():out[k]=np.where(j>=0,names[j],'UNAVAILABLE')
    out['variable_goal']=0;out['variable_pair']='ABSTAIN'
    for g in G:
        yes=out[f'L_{g}_max']>=.70
        out.loc[yes,'variable_goal']=g
        out.loc[yes,'variable_pair']=out.loc[yes,f'L_{g}_ranking'].str.split('|',regex=False).str[0]
    return out,w

def bounds(y,a,b):
    i=np.arange(len(y));same=(a==b)&(a>=0);valid=(a>=0)&(b>=0)
    x=y[i,a];z=y[i,b]
    v=np.column_stack((x-z,np.nan_to_num(x)-np.nan_to_num(z,nan=1.),np.nan_to_num(x,nan=1.)-np.nan_to_num(z)))
    v[same]=0;v[~valid]=np.nan
    return v

def losses(p,y):
    lo=np.minimum(p*p,(1-p)**2);hi=np.maximum(p*p,(1-p)**2)
    x=(p-y)**2
    return np.stack((x,np.where(np.isnan(x),lo,x),np.where(np.isnan(x),hi,x)),axis=1)

def components(y,probs,w):
    # 3 scenarios x 6 pairs x 2 losses. Missing losses use opposite bounds.
    a=losses(probs['L'][:,1:,3],y[:,1:]);b=losses(probs['ATR_DIST'][:,1:,3],y[:,1:])
    h1=np.stack((a[:,[0,2,1]],b),axis=-1).reshape(len(y),36)
    deltas={k:bounds(y,w['L'],w[k]) for k in ('ATR_DIST','FREQ252','FIJO')}
    diff=np.stack(list(deltas.values()),axis=2)
    i=np.arange(len(y));v=y[i,w['L']];p=probs['L'][i,w['L'],3]
    bias=np.column_stack((p-v,p-np.nan_to_num(v,nan=1.),p-np.nan_to_num(v)))
    return np.column_stack((np.nan_to_num(h1),np.nan_to_num(diff).reshape(len(y),9),
           np.isfinite(diff).reshape(len(y),9),np.nan_to_num(bias),np.isfinite(bias))),deltas

def divide(a,b):
    return np.divide(a,b,out=np.full_like(a,np.nan,dtype=float),where=b!=0)

def statistic(t):
    q=t[...,:36].reshape(t.shape[:-1]+(3,6,2))
    h1=(1-divide(q[...,0],q[...,1])).mean(-1)
    rest=divide(t[...,36:45],t[...,45:54]).reshape(t.shape[:-1]+(3,3))
    bias=divide(t[...,54:57],t[...,57:60])
    return np.concatenate((h1[...,None],rest,bias[...,None]),axis=-1)

def weeks(meta,x):
    tables=[]
    for year in YEARS:
        a=pd.Timestamp(f'{year}-01-01',tz='UTC');b=pd.Timestamp(f'{year}-12-31',tz='UTC')
        monday=(a-pd.Timedelta(days=a.weekday())).value;week=7*86400*10**9
        table=np.zeros(((b.value-monday)//week+1,x.shape[1]))
        take=meta.year.to_numpy()==year
        np.add.at(table,(meta.start.to_numpy()[take]-monday)//week,x[take])
        tables.append(table)
    return tables

def simulate(tables,block,project,n=N):
    rng=np.random.default_rng(67)
    total=np.zeros((n,tables[0].shape[1]))
    for step in range(5 if project else 3):
        year=rng.integers(0,3,n) if project else np.full(n,step)
        for j,t in enumerate(tables):
            use=np.flatnonzero(year==j)
            if not len(use):continue
            size=len(t)
            starts=rng.integers(0,size,(len(use),(size+block-1)//block))
            idx=((starts[:,:,None]+np.arange(block))%size).reshape(len(use),-1)[:,:size]
            counts=np.zeros((len(use),size))
            np.add.at(counts,(np.arange(len(use))[:,None],idx),1)
            total[use]+=counts@t
    return statistic(total)

def power(draws,point):
    noise=draws[:,:,:4]-point[None,:,:4]
    critical=-np.quantile(noise,.005,axis=0)
    passed=noise+MARGINS>critical
    ok=np.isfinite(noise).all(0)
    return dict(marginal=np.where(ok,passed.mean(0),np.nan),
       MDE80=np.where(ok,np.maximum(0,critical-np.quantile(noise,.20,axis=0)),np.nan),
       joint_H2_H4=np.where(ok[:,1:].all(1),passed[:,:,1:].all(2).mean(0),np.nan))

def inference(meta,x,n=N):
    tables=weeks(meta,x);point=statistic(x.sum(0))
    result={'point':point,'block':{}}
    for b in (4,2,8):
        boot=simulate(tables,b,False,n)
        pr=simulate(tables,b,True,n)
        result['block'][str(b)]={'percentiles':np.quantile(boot,[.005,.025,.5,.975,.995],axis=0),
                                 'power':power(pr,point)}
    for key in ('year','phase','omit_year'):
        result[key]={}
        for v in PH if key=='phase' else YEARS:
            mask=(meta.phase==v if key=='phase' else meta.year==v).to_numpy()
            if key=='omit_year':mask=~mask
            result[key][str(v)]=statistic(x[mask].sum(0))
    return result

def calibration(p,y):
    ok=np.isfinite(y);x=p[ok];v=y[ok];n=len(x)
    res=dict(total=len(p),observed=n,hits=v.sum(),interpretable=bool(v.sum()>=30 and n-v.sum()>=30))
    if not n:return res
    bins=np.minimum(9,np.searchsorted(np.arange(11)/10,x,side='right')-1)
    bands=[]
    for j in range(10):
        z=bins==j
        if z.any():bands.append([j,z.sum(),x[z].mean(),v[z].mean()])
    res.update(bands=bands,ECE=sum(m*abs(a-b) for _,m,a,b in bands)/n,bias=(x-v).mean(),
       predicted=x.mean(),frequency=v.mean(),brier=((x-v)**2).mean(),
       bias_bounds=[p.mean()-np.nan_to_num(y,nan=1.).mean(),p.mean()-np.nan_to_num(y).mean()])
    return res

def alert(p,y):
    flag=p>=.7;obs=np.isfinite(y);hits=np.nansum(y[flag]);n=flag.sum();k=(flag&obs).sum()
    return dict(scheduled=len(y),alerts=n,observed=k,hits=hits,coverage=flag.mean(),
         precision=hits/k if k else None,precision_bounds=[hits/n,(hits+n-k)/n] if n else None,
         hits_per_scheduled_bounds=[hits/len(y),(hits+n-k)/len(y)],abstentions=len(y)-n,
         missed_observed_hits=np.nansum(y[~flag]),unresolved_abstentions=(~flag&~obs).sum(),
         sensitivity=hits/np.nansum(y) if np.nansum(y)>0 else None,minimum_alerts_met=n>=200)

def corr(a,b):
    if len(a)<2 or np.ptp(a)==0 or np.ptp(b)==0:return None
    return np.corrcoef(a,b)[0,1]

def analyse(meta,probs,med,ranges,fixed,n=N):
    sel,w=choose(meta,probs,med,fixed)
    i=np.arange(len(meta));y=np.where(np.isfinite(ranges),(ranges>=40).astype(float),np.nan)
    x,delta=components(y,probs,w)
    details=meta[['start','end']].copy()
    report=dict(inference=inference(meta,x,n),discordance={},alert={},calibration={},dependence={},ties={},
        by_goal={},by_pair={},concentration=sel.L.value_counts().to_dict())
    for k,v in delta.items():
        for j,col in enumerate(('observed','lower','upper')):details[k+'_'+col]=v[:,j]
        report['discordance'][k]=dict(same=(w['L']==w[k]).sum(),different=((w['L']!=w[k])&(w[k]>=0)).sum(),
            L_only=(v[:,0]==1).sum(),control_only=(v[:,0]==-1).sum(),unresolved=np.isnan(v[:,0]).sum(),
            discordant_rate=np.abs(v[np.isfinite(v[:,0]),0]).mean() if np.isfinite(v[:,0]).any() else None)
    for j,pair in enumerate(PAIRS):
        ok=np.isfinite(y[:,j])
        loss={k:np.mean((probs[k][ok,j,3]-y[ok,j])**2) for k in METHODS}
        report['by_pair'][pair]=dict(observed=ok.sum(),brier40=loss,
           absolute=loss['ATR_DIST']-loss['L'],relative=1-loss['L']/loss['ATR_DIST'] if loss['ATR_DIST'] else None)
    for k in METHODS:
        p=probs[k][i,w[k],3];v=y[i,w[k]]
        report['alert'][k]=alert(p,v);report['ties'][k]=sel[k+'_tie'].sum()
        report['calibration'][k]=calibration(p,v)
    report['precision_comparable']={k:abs(report['alert'][k]['coverage']-report['alert']['L']['coverage'])<=.02 for k in METHODS[1:]}
    p=sel.L_40_max.to_numpy();v=y[i,w['L']];ok=np.isfinite(v)
    details['winner_Y40']=v
    if ok.any() and np.unique(v[ok]).size==2:
        iso=IsotonicRegression().fit(p[ok],v[ok])
        report['isotonic_diagnostic']=[iso.X_thresholds_,iso.y_thresholds_]
        precision,recall,threshold=precision_recall_curve(v[ok],p[ok])
        report['PR_curve']=[precision,recall,threshold]
    for key in ('year','phase','L','L_margin'):
        values=sel[key].to_numpy()
        if key=='L_margin':values=np.minimum(9,np.searchsorted(np.arange(11)/10,values,side='right')-1)
        report['calibration'][key]={str(h):calibration(p[values==h],v[values==h]) for h in np.unique(values)}
    report['calibration']['L']['IC95_bias']=report['inference']['block']['4']['percentiles'][[1,3],:,4]
    for j,g in enumerate(G):
        yy=np.where(np.isfinite(ranges),ranges>=g,np.nan)
        report['by_goal'][str(g)]={}
        for k in METHODS:
            best=np.argmax(np.array([a.split('|')[0] for a in sel[f'{k}_{g}_ranking']])[:,None]==np.array(PAIRS),axis=1)
            report['by_goal'][str(g)][k]=calibration(probs[k][i,best,j],yy[i,best])
    var=sel.variable_goal.to_numpy();pairs=sel.variable_pair.to_numpy()
    observed=np.full(len(i),np.nan)
    for j,pair in enumerate(PAIRS):
        flag=(pairs==pair)&np.isfinite(ranges[:,j])
        observed[flag]=(ranges[flag,j]>=var[flag])
    report['variable']=dict(alerts=(var>0).sum(),observed=np.isfinite(observed).sum(),hits=np.nansum(observed),
        by_goal=sel.variable_goal.value_counts().to_dict())
    for key in ('FIJO','P50'):
        a=np.where(w[key]>=0,y[i,w[key]],np.nan)
        report[key]=dict(observed=np.isfinite(a).sum(),hits=np.nansum(a),unavailable=(w[key]<0).sum())
    second=y[i,w['second']];both=ok&np.isfinite(second)
    report['top2']=dict(complete=both.sum(),per_pair=((v[both]+second[both])/2).mean(),
        at_least_one=np.maximum(v[both],second[both]).mean())
    report['uniform_bounds']=[np.nan_to_num(y,nan=c).mean() for c in (0.,1.)]
    for ph in PH:
        sub={}
        for a,b in itertools.combinations(range(7),2):
            z=(meta.phase.to_numpy()==ph)&np.isfinite(y[:,a])&np.isfinite(y[:,b])
            u,t=y[z,a],y[z,b]
            sub[PAIRS[a]+'|'+PAIRS[b]]=dict(n=z.sum(),Y=corr(u,t),joint=(u*t).mean() if z.any() else None,
                residual=corr(u-probs['L'][z,a,3],t-probs['L'][z,b,3]))
        report['dependence'][ph]=sub
    return report,sel,details

def clean(v):
    if isinstance(v,dict):return {str(k):clean(t) for k,t in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)):return [clean(t) for t in v]
    if isinstance(v,np.generic):return clean(v.item())
    if isinstance(v,float) and not np.isfinite(v):return None
    return v

def run(a):
    req(not a.execute or a.authorization==AUTH,'Requiere permiso separado')
    req(not any(a.out.resolve().is_relative_to(p.resolve()) for p in (a.source,a.run,a.audit,a.r18_0,a.r18_1)),'Salida en fuentes')
    r,data,meta,probs,med,ranges=inputs(a)
    a.out.mkdir(parents=True,exist_ok=False)
    rec=dict(stage='R19.3',script=sha(Path(__file__)),R19_2=REPORT,files=r['files'],training=False,
       fits=0,holdout_accessed=False,external_evaluation=False,internal_years=list(YEARS),openings=len(meta),
       observations=int(np.isfinite(ranges).sum()),status='INPUTS_VERIFIED_NO_SELECTION')
    if not a.execute:
        path=a.out/'informe_PREP_R19_3.json';dump(path,rec);print(json.dumps(rec,indent=2));print('Informe',path);return
    path=a.out/'informe_R19_3.json';rec['status']='RUNNING';dump(path,rec)
    try:
        tick=time.perf_counter()
        fs=[prev.fixed(data,y,h) for y in YEARS for h in PH]
        req(fs==r['FIJO'],'FIJO no reproducible')
        report,sel,details=analyse(meta,probs,med,ranges,{(f['year'],f['phase']):f['pair'] for f in fs})
        rec.update(report)
        for name,frame in (('seleccion',sel),('contrastes',details)):
            f=a.out/(name+'.csv.gz');frame.to_csv(f,index=False,compression={'method':'gzip','mtime':0});rec[name+'_sha256']=sha(f)
        rec.update(status='INTERNAL_SELECTOR_COMPLETE',replicates=N,seed=67,
           scenario_order=['observed','unfavorable','favorable'],columns=['H1','H2','H3','H4','bias'],
           percentiles=[.005,.025,.5,.975,.995],seconds=time.perf_counter()-tick,
           max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
           decision='INTERNAL_ONLY_NO_PROMOTION',versions=[np.__version__,pd.__version__])
        dump(path,clean(rec));print(rec['status'],path)
    except Exception as error:
        dump(path,dict(stage='R19.3',status='STOP_CONTROL_FAILURE',error=str(error)));raise

if __name__=='__main__':
    ap=argparse.ArgumentParser(allow_abbrev=False)
    op=ap.add_mutually_exclusive_group(required=True)
    for m in ('execute','verify'):op.add_argument('--'+m,action='store_true')
    for k in ('run','source','audit','r18-0','r18-1','out'):ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--authorization')
    run(ap.parse_args())
