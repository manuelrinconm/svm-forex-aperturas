"""R19.2. Distribuciones internas. Sin ajustes ni acceso a particiones M1."""
import argparse, hashlib, json, resource, time
from collections import defaultdict, deque
from pathlib import Path
import r19_1 as base
import numpy as np
import pandas as pd

req=base.require
PAIRS=base.PAIRS
PHASES=('TK','TK+LD','LD','LD+NY','NY')
GOALS=np.array([10,20,30,40])
LEVELS=(10,25,50,75,90)
AUTH='R19.2_DISTRIBUTIONS_AUTHORIZED'
REPORT='0471a9f8b37739f828f6f8c0c0705a5b4f9030a2931b3f6055f984c023f3d999'
SCRIPT='74c07a5d760f8e22df954a3ea6e093cfeaac5ae0b9dbce0a65f3357bb8d4a62d'
FILES={'emisiones_OOF.csv.gz':'cab1e947407ae03e5f99fc33c7865fe4d23178262565bcfd152431172a7697ef',
       'desenlaces_OOF.csv.gz':'60293434590d1a3bd06fdddcb93883610aedeafe266b14fc1f7c900af68499b3'}

def receipt(root):
    d=json.loads(base.check(root/'informe_R19_1.json',REPORT).read_text())
    req(d['status']=='INTERNAL_OOF_COMPLETE' and d['fits']==120 and d['training']
        and not d['holdout_accessed'] and not d['external_evaluation']
        and d['fit_and_emission_years']==[2006,2019] and d['params']==base.PARAM
        and d['audit_report_sha256']==base.REPORT_SHA and d['protocol_sha256']==base.PROTOCOL_SHA
        and d['script_sha256']==SCRIPT,'Informe incompatible')
    base.check(Path(base.__file__),SCRIPT)
    for name,h in FILES.items():req(d[name+'_sha256']==h,'Huella declarada '+name)
    for p in PAIRS[1:]:
        for y in base.YEARS:
            v=d['folds'][f'{p}|{y}']
            req(v['max_train_end']<v['embargo']==base.embargo(y) and
                all(v[k]['prefix_inference']=='PASS' for k in ('PRE1','PRE2')),'Embargo/prefijo')
    return d

def table(root,name):
    f=pd.read_csv(base.check(root/name,FILES[name]),float_precision='round_trip')
    req(len(f)==36505 and not f.duplicated(['pair','start']).any() and set(f.pair)==set(PAIRS)
        and f.year.between(2016,2019).all(),'Claves '+name)
    return f.sort_values(['pair','start'])

def reconcile(p,d,b0,e,l):
    use=d['year']>=2016
    req(d['year'].min()>=2006 and d['year'].max()<=2019,'Año fuera del ámbito')
    for frame,keys in ((e,('cut','cut2','ready','ready2','atr','atr2','prior_end','last_bar_end','prior_end2','last_bar_end2')),
                       (l,('observed','R','n_minutes'))):
        req((frame.pair==p).all(),'Par')
        for k in base.KEYS+keys:
            req(base.eq(frame[k].to_numpy(),d[k][use]),p+' '+k)
    req(base.eq(l.resolved_at.to_numpy(),np.where(l.observed,l.end,-1)),'Resolución')
    euro=p=='EURUSD'
    req((e.source==('B0_FROZEN' if euro else 'L')).all(),'Origen')
    for suffix,prefix,flag in (('','','emitted'),('2','PRE2_','emitted_PRE2')):
        mask=d['ready'+suffix][use] & (not (euro and suffix=='2'))
        req(base.eq(e[flag].to_numpy(),mask),'Emisión')
        q=e[[prefix+'P'+str(k) for k in LEVELS]].to_numpy(float)
        raw=e[[prefix+'raw_P'+str(k) for k in LEVELS]].to_numpy(float)
        req(np.isfinite(q[mask]).all() and np.isnan(q[~mask]).all() and
            (q[mask]>=0).all() and (np.diff(q[mask],axis=1)>=0).all(),'Cuantiles')
        if euro:
            req(np.isnan(raw).all(),'Crudos EURUSD')
            if not suffix:req(base.eq(q,b0[use]),'B0 modificado')
        else:
            req(base.eq(q,np.sort(np.maximum(raw,0),axis=1)),'Ordenación crudos')
        m=np.full(len(use),np.nan);m[use]=q[:,2]
        d['median'+suffix]=m

def load_inputs(a):
    info=receipt(a.run)
    e,l=[table(a.run,k) for k in FILES]
    data,b,counts=base.authenticate(a.audit,a.r18_0,a.r18_1)
    req(counts==info['counts'] and int(l.observed.sum())==34925,'Conteos')
    for p,d in data.items():
        reconcile(p,d,b,e[e.pair==p],l[l.pair==p])
        for k in ('X','X2','names'):del d[k]
    return data

def history(d,s):
    end=d['end'];cut=d['cut'+s];ready=d['ready'+s];m=d['median'+s]
    req((np.diff(cut)>0).all() and (np.diff(end)>0).all() and (end>cut).all(),'Cronología')
    group=defaultdict(lambda:deque(maxlen=252))
    local={p:deque(maxlen=252) for p in PHASES}
    glob=deque(maxlen=500);j=0
    for i,c in enumerate(cut):
        while j<i and end[j]<=c:
            if ready[j] and d['observed'][j]:
                ph=d['phase'][j];group[ph,int(d['duration'][j])].append(j)
                if np.isfinite(m[j]):
                    glob.append(j);local[ph].append(j)
            j+=1
        if d['year'][i]<2016 or not ready[i]:continue
        req(np.isfinite(m[i]),'P50 ausente')
        ph=d['phase'][i]
        h=np.array(group[ph,int(d['duration'][i])],int)
        if min(map(len,local.values()))>=100:ix,mode=local[ph],'LOCAL252'
        elif len(glob)==500:ix,mode=glob,'GLOBAL500'
        else:ix,mode=[],'NO_EMISSION_WARMUP'
        ix=np.array(ix,int)
        for ids in (h,ix):
            req((ids<i).all() and (end[ids]<=c).all(),'Fuga temporal')
        yield i,ix,h,mode

def empirical(x):
    x=np.sort(np.asarray(x,dtype='<f8'))
    n=len(x)
    req(n>0 and np.isfinite(x).all() and x[0]>=0,'Soporte inválido')
    prob=(n-np.searchsorted(x,GOALS,side='left'))/n
    req(1>=prob[0]>=prob[1]>=prob[2]>=prob[3]>=0,'Excedencias inválidas')
    return x,prob,x[(np.array(LEVELS)*n+99)//100-1]

def crps(x,y):
    n=len(x)
    return float(np.abs(x-y).mean()-np.dot(2*np.arange(1,n+1)-n-1,x)/(n*n))

def forecast(d,s,i,b,h):
    a=d['atr'+s];m=d['median'+s];r=d['R']
    if len(b):yield 'L',b,empirical(r[b]/np.maximum(.1,m[b])*max(.1,m[i]))
    if len(h):
        yield 'ATR_DIST',h,empirical(r[h]/a[h]*a[i])
        yield 'FREQ252',h,empirical(r[h])

def fixed(data,year,ph):
    req(year in (2017,2018,2019),'Año FIJO')
    d=data['EURUSD']
    common=(d['year']>=year-3)&(d['year']<year)&(d['end']<base.embargo(year))&(d['phase']==ph)
    for v in data.values():common &= v['ready']&v['observed']
    n=int(common.sum())
    hits={p:int((v['R'][common]>=40).sum()) for p,v in data.items()}
    key=lambda p:(-hits[p],hashlib.sha256(f'67|{year}|{ph}|{p}'.encode()).hexdigest())
    return dict(year=year,phase=ph,n=n,hits40=hits,pair=min(hits,key=key) if n>=100 else None)

def diagnostics(df,d):
    take=df.year.to_numpy()>=2017
    y=d['R'][df.row.to_numpy()]
    ok=take&np.isfinite(y)
    result={'emitted':len(df),'n2017_19':int(take.sum()),'observed':int(ok.sum()),
            'n_min':int(df.n.min()),'n_max':int(df.n.max()),'below40':int((df.n<40).sum())}
    if not ok.any():return result
    result['CRPS']=float(df.crps.to_numpy()[ok].mean())
    for g in GOALS:
        p=df['p'+str(g)].to_numpy()[ok];event=(y[ok]>=g).astype(float)
        bins=np.minimum(9,np.searchsorted(np.arange(11)/10,p,side='right')-1)
        bands=[]
        for j in range(10):
            u=bins==j
            if u.any():bands.append([j,int(u.sum()),float(p[u].mean()),float(event[u].mean())])
        result[str(g)]=dict(brier=float(((p-event)**2).mean()),bias=float((p-event).mean()),
             ECE=sum(n*abs(a-b) for _,n,a,b in bands)/len(p),bands=bands)
    return result

def verify_prefix(d,s,frame):
    checks=0
    for year in base.YEARS:
        ids=np.flatnonzero((d['year']==year)&d['ready'+s])
        req(len(ids)>0,'Falta año de emisión')
        i=ids[len(ids)//2]
        expected=frame[(frame.row==i)&(frame.n>0)].set_index('method').support_sha256.to_dict()
        for change in (False,True):
            v={k:a[:i+1].copy() for k,a in d.items()}
            if change:
                later=v['end']>v['cut'+s][i]
                v['R'][later]=999
                v['observed'][later]=True
            _,b,h,_=next(row for row in history(v,s) if row[0]==i)
            actual={name:hashlib.sha256(x.tobytes()).hexdigest() for name,_,(x,_,_) in forecast(v,s,i,b,h)}
            req(expected==actual,'Cambio de soporte al truncar o alterar futuro')
            checks+=1
    return checks

def build(p,d,s):
    rows=[];modes=defaultdict(int);lat=[]
    for i,b,h,mode in history(d,s):
        tick=time.perf_counter();modes[mode]+=1
        for method,ids,(x,pr,q) in forecast(d,s,i,b,h):
            row=dict(pair=p,row=i,start=d['start'][i],cut=d['cut'+s][i],phase=d['phase'][i],
                     year=d['year'][i],duration=d['duration'][i],method=method,mode=mode if method=='L' else 'PHASE_DURATION',
                     n=len(ids),n_unique=1+int(np.count_nonzero(np.diff(x))),last_end=d['end'][ids[-1]],
                     support_sha256=hashlib.sha256(x.tobytes()).hexdigest())
            row.update({'p'+str(g):v for g,v in zip(GOALS,pr)})
            row.update({'q'+str(k):v for k,v in zip(LEVELS,q)})
            rows.append(row)
            row['crps']=crps(x,d['R'][i]) if d['observed'][i] else np.nan
        if not len(b) or not len(h):
            for method in (['L'] if not len(b) else [])+(['ATR_DIST','FREQ252'] if not len(h) else []):
                rows.append(dict(pair=p,row=i,start=d['start'][i],cut=d['cut'+s][i],phase=d['phase'][i],
                      year=d['year'][i],duration=d['duration'][i],method=method,n=0,
                      mode=mode if method=='L' else 'NO_HISTORY',last_end=-1))
        lat.append(time.perf_counter()-tick)
    frame=pd.DataFrame(rows)
    # Keep integer nanoseconds lossless even for abstentions.
    emitted=frame[frame.n>0]
    stats={k:diagnostics(v,d) for k,v in emitted.groupby('method')}
    for k in ('ATR_DIST','FREQ252'):
        v=emitted[(emitted.method==k)&(emitted.n>=40)]
        if len(v):stats[k+'_min40']=diagnostics(v,d)
    return frame,dict(modes=dict(modes),methods=stats,seconds_per_row_mean=float(np.mean(lat)))

def execute(data,out):
    start=time.perf_counter();cpu=time.process_time()
    rec={'stage':'R19.2','status':'RUNNING','training':False,'fits':0,'holdout_accessed':False,
         'report_R19_1':REPORT,'script':base.sha(Path(__file__)),'years':[2016,2019],'diagnostic_years':[2017,2019],
         'versions':[np.__version__,pd.__version__],'threads':2,'seed':67,'summary':{},'files':{},
         'EURUSD_PRE2':'UNAVAILABLE_FIXED_B0_WEIGHTS','selector':'PENDING_R19_3'}
    path=out/'informe_R19_2.json';base.dump(path,rec)
    try:
        rec['FIJO']=[fixed(data,y,ph) for y in (2017,2018,2019) for ph in PHASES]
        for s in ('','2'):
            tag='PRE'+(s or '1');parts=[];rec['summary'][tag]={}
            for p,d in data.items():
                if s and p=='EURUSD':continue
                df,info=build(p,d,s)
                info['prefix_checks']=verify_prefix(d,s,df)
                req(len(df)==3*5215 and not df.duplicated(['start','method']).any(),'Agenda')
                req((df.last_end<=df.cut).all(),'Fuente futura')
                rec['summary'][tag][p]=info;parts.append(df)
                print(tag,p,info['modes'],flush=True)
            df=pd.concat(parts,ignore_index=True).sort_values(['start','pair','method'])
            for name,table0 in [('distribuciones',df.drop(columns='crps')),('perdidas',df[['start','pair','method','crps']])]:
                f=out/f'{name}_{tag}.csv.gz'
                table0.to_csv(f,index=False,compression={'method':'gzip','mtime':0})
                rec['files'][f.name]=base.sha(f)
        rec.update(status='INTERNAL_DISTRIBUTIONS_COMPLETE',seconds=time.perf_counter()-start,
                   cpu=time.process_time()-cpu,max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    except Exception as exc:
        rec.update(status='STOP_CONTROL_FAILURE',error=str(exc));base.dump(path,rec);raise
    base.dump(path,rec);print(rec['status'],path)

def run(a):
    req(not a.execute or a.authorization==AUTH,'Requiere permiso de ejecución')
    req(not any(a.out.resolve().is_relative_to(p.resolve()) for p in (a.run,a.audit,a.r18_0,a.r18_1)),'Salida en fuente')
    data=load_inputs(a)
    a.out.mkdir(parents=True,exist_ok=False)
    if a.execute:return execute(data,a.out)
    rec=dict(stage='R19.2',status='INPUTS_VERIFIED_NO_DISTRIBUTIONS',files=FILES,report_R19_1=REPORT,
             script=base.sha(Path(__file__)),fits=0,holdout_accessed=False,eligible=36505,observed=34925)
    path=a.out/'informe_PREP_R19_2.json';base.dump(path,rec);print(json.dumps(rec,indent=2));print('Informe',path)

if __name__=='__main__':
    parser=argparse.ArgumentParser(allow_abbrev=False)
    g=parser.add_mutually_exclusive_group(required=True)
    for op in ('verify','execute'):g.add_argument('--'+op,action='store_true')
    for k in ('run','audit','r18-0','r18-1','out'):parser.add_argument('--'+k,type=Path,required=True)
    parser.add_argument('--authorization')
    run(parser.parse_args())
