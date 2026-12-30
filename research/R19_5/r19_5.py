"""R19.5 retrospective unique evaluation; frozen internal predictions and power."""
import r19_5_base as base
import r19_5_shared as shared
import r19_4 as oldg
import r19_3 as sel
import r19_2 as dist
import numpy as np
import pandas as pd
import argparse,json
from pathlib import Path
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import precision_recall_curve
req=base.require
PAIRS=base.PAIRS
YEARS=tuple(range(2020,2025))
N=20000
AUTH='R19.5_OUTER_EVALUATION_AUTHORIZED'
REPORT='9a1effde6353e2266fe72a7fb8fa579eaf1d7bb3be3f63e73c4bcbefa3e7de26'
SCRIPT4='c14c7fad4f3785b406714a361e4eabb5ca7511b5b6214263c7632fb4bb9530cd'
METHODS=('L','ATR_DIST','FREQ252','G')

def receipt(a):
    r=json.loads(base.check(a.r19_4/'informe_R19_4.json',REPORT).read_text())
    base.check(Path(oldg.__file__),SCRIPT4)
    req(r['status']=='INTERNAL_SHARED_COMPLETE' and r['decision']=='INTERNAL_ONLY_NO_PROMOTION'
        and r['training'] and r['fits']==20 and r['report_R19_3']==oldg.REPORT and r['script']==SCRIPT4
        and not r['holdout_accessed'] and not r['external_evaluation'] and r['replicates']==N
        and r['inference_years']==list(sel.YEARS) and r['seed']==67,'Recibo R19.4')
    req(set(r['files'])=={'G_distribuciones_PRE1.csv.gz','G_perdidas_PRE1.csv.gz','G_distribuciones_PRE2.csv.gz','G_perdidas_PRE2.csv.gz','seleccion_G_L.csv.gz','contrastes_H5.csv.gz'},'Inventario G')
    for name,h in r['files'].items():base.check(a.r19_4/name,h)
    return r

def read_csv(p):return pd.read_csv(p,float_precision='round_trip')

def check_g(a,r,meta,lp,ranges,w):
    parts={}
    for s in ('','2'):
        tag='PRE'+(s or '1');f=read_csv(a.r19_4/f'G_distribuciones_{tag}.csv.gz')
        loss=read_csv(a.r19_4/f'G_perdidas_{tag}.csv.gz')
        req(len(f)==36505 and not f.duplicated(['start','pair']).any() and f[['start','pair']].equals(loss[['start','pair']]) and f.year.between(2016,2019).all(),'Claves G')
        req((f.last_end<=f.cut).all(),'Historia futura G')
        f['crps']=loss.crps;parts[s]=f
        p=f[['p'+str(k) for k in sel.G]].to_numpy();ok=f.n.to_numpy()>0
        req(np.isfinite(p[ok]).all() and ((p[ok]>=0)&(p[ok]<=1)).all() and (np.diff(p[ok],axis=1)<=0).all(),'Excedencias G')
    p=np.stack([parts[''].loc[(parts[''].pair==p)&(parts[''].year>=2017),['p'+str(k) for k in sel.G]].to_numpy() for p in PAIRS],axis=1)
    result,df,cf=oldg.comparison(meta,p,lp['L'],ranges,w['L'],n=8)
    req(np.allclose(result['inference']['point'],r['inference']['point'],rtol=0,atol=1e-12),'Paridad H5')
    for expected,name in ((df,'seleccion_G_L'),(cf,'contrastes_H5')):
        v=read_csv(a.r19_4/(name+'.csv.gz'))
        for col in expected:req(base.eq(v[col],expected[col]),'Paridad G '+col)
    return parts

def inputs(a):
    r=receipt(a);r3=oldg.receipt(a)
    data0,meta,lp,med,ranges,w,counts0=oldg.inputs(a)
    g=check_g(a,r,meta,lp,ranges,w)
    del data0,meta,lp,med,ranges,w
    data,b,counts=base.authenticate(a.audit,a.r18_0,a.r18_1)
    req(all({str(y):counts[p][str(y)] for y in sel.prev.base.YEARS}==counts0[p] for p in PAIRS),'Cohorte interna distinta')
    l=dist.table(a.run,'emisiones_OOF.csv.gz')
    refs={}
    for s in ('','2'):
        tag='PRE'+(s or '1')
        f=read_csv(a.source/f'distribuciones_{tag}.csv.gz')
        f['crps']=read_csv(a.source/f'perdidas_{tag}.csv.gz').crps
        refs[s]=f
    power={str(k):{'H1_H4':r3['inference']['block'][str(k)]['power'],'H5':{
        x:r['inference']['block'][str(k)][x] for x in ('power_at_2pp','MDE80')}} for k in (4,2,8)}
    return data,b,counts,l,g,refs,power

def initialize(data,b,l,g):
    preds={m:{p:{s:(np.full((len(d['year']),5),np.nan),np.full((len(d['year']),5),np.nan)) for s in ('','2')} for p,d in data.items()} for m in ('L','G')}
    preds['L']['EURUSD'][''][1][:]=b
    for p,d in data.items():
        mask=(d['year']>=2016)&(d['year']<=2019)
        for s in ('','2'):
            f=l.loc[l.pair==p].sort_values('start')
            req(base.eq(f.start,d['start'][mask]),'Clave L')
            prefix='PRE2_' if s else ''
            raw=f[[prefix+'raw_P'+str(q) for q in dist.LEVELS]].to_numpy()
            q=f[[prefix+'P'+str(q) for q in dist.LEVELS]].to_numpy()
            if p=='EURUSD' and not s:req(base.eq(q,b[mask]),'B0 histórico')
            preds['L'][p][s][0][mask]=raw;preds['L'][p][s][1][mask]=q
            f=g[s].loc[g[s].pair==p].sort_values('start')
            ix=np.flatnonzero(mask&d['ready'+s]);req(base.eq(f.start,d['start'][ix]),'Clave G')
            raw=f[['raw_P'+str(q) for q in dist.LEVELS]].to_numpy()
            q=f[['P'+str(q) for q in dist.LEVELS]].to_numpy()
            req(np.isfinite(raw).all() and base.eq(q,np.sort(np.maximum(raw,0),axis=1)),'Cuantiles G históricos')
            preds['G'][p][s][0][ix]=raw;preds['G'][p][s][1][ix]=q
    return preds

def expand(data,preds,rec,path):
    for year in YEARS:
        for p in PAIRS[1:]:
            vals,info=base.fold(data[p],year)
            for s,(ix,raw,q) in vals.items():preds['L'][p][s][0][ix]=raw;preds['L'][p][s][1][ix]=q
            rec['fits']+=5;rec['folds'][f'L|{p}|{year}']=info;base.dump(path,rec)
        vals,info=shared.fold(data,year)
        for p in PAIRS:
            for s,(ix,raw,q) in vals[p].items():preds['G'][p][s][0][ix]=raw;preds['G'][p][s][1][ix]=q
        rec['fits']+=5;rec['folds'][f'G|{year}']=info;base.dump(path,rec)
        print('Corte exterior',year,'ajustes acumulados',rec['fits'],flush=True)
    req(rec['fits']==175,'Número de ajustes')

def laws(d,s,model,q):
    # Same chronology and support as R19.2/R19.4, extending only annual scope.
    v={k:x for k,x in d.items() if k not in ('X','X2','names')}
    v['median'+s]=q[:,2];rows=[]
    for i,b,h,mode in dist.history(v,s):
        items=list(dist.forecast(v,s,i,b,h))
        if model=='G':items=[(model,ids,x) for name,ids,x in items if name=='L']
        methods=('G',) if model=='G' else ('L','ATR_DIST','FREQ252')
        actual={name:(ids,x) for name,ids,x in items}
        for name in methods:
            ids,x=actual.get(name,([],None))
            row=dict(row=i,start=v['start'][i],year=v['year'][i],phase=v['phase'][i],duration=v['duration'][i],cut=v['cut'+s][i],
                method=name,n=len(ids),last_end=v['end'][ids[-1]] if len(ids) else -1,
                mode=(mode if name in ('L','G') else ('PHASE_DURATION' if len(ids) else 'NO_HISTORY')))
            if x is not None:
                support,pr,qs=x
                row['support_sha256']=sel.hashlib.sha256(support.tobytes()).hexdigest()
                row.update({'p'+str(k):a for k,a in zip(sel.G,pr)})
                row.update({'q'+str(k):a for k,a in zip(dist.LEVELS,qs)})
                row['crps']=dist.crps(support,v['R'][i]) if v['observed'][i] else np.nan
            rows.append(row)
    frame=pd.DataFrame(rows)
    req((frame.last_end<=frame.cut).all(),'Soporte futuro')
    # Same prefix perturbation at each annual midpoint, including outer years.
    for yr in base.YEARS:
        ids=np.flatnonzero((v['year']==yr)&v['ready'+s]);i=ids[len(ids)//2]
        expected=frame[(frame.row==i)&(frame.n>0)].set_index('method').support_sha256.to_dict()
        for change in (False,True):
            z={k:x[:i+1].copy() for k,x in v.items()}
            if change:
                future=z['end']>z['cut'+s][i];z['R'][future]=999;z['observed'][future]=True
            _,b,h,_=next(t for t in dist.history(z,s) if t[0]==i)
            actual={('G' if model=='G' else name):sel.hashlib.sha256(x.tobytes()).hexdigest() for name,_,(x,_,_) in dist.forecast(z,s,i,b,h) if model!='G' or name=='L'}
            req(actual==expected,'Prefijo soporte exterior')
    return frame

def parity(frame,old):
    a=frame[frame.year<=2019].sort_values(['start','method']).reset_index(drop=True)
    b=old.sort_values(['start','method']).reset_index(drop=True)
    req(len(a)==len(b),'Número de emisiones históricas')
    for k in ('row','start','year','phase','duration','cut','method','n','last_end','mode','support_sha256','p10','p20','p30','p40','q10','q25','q50','q75','q90','crps'):
        if k=='support_sha256':req(a[k].fillna('').equals(b[k].fillna('')),'Paridad soporte')
        else:req(base.eq(a[k],b[k]),'Paridad distribución '+k)

def fixed(data,year,ph):
    d=data['EURUSD'];common=(d['year']>=year-3)&(d['year']<year)&(d['end']<base.embargo(year))&(d['phase']==ph)
    for v in data.values():common&=v['ready']&v['observed']
    n=int(common.sum());hits={p:int((v['R'][common]>=40).sum()) for p,v in data.items()}
    key=lambda p:(-hits[p],sel.hashlib.sha256(f'67|{year}|{ph}|{p}'.encode()).hexdigest())
    return dict(year=year,phase=ph,n=n,hits40=hits,pair=min(hits,key=key) if n>=100 else None)

def g_components(y,p,lp,w,lw):
    delta=sel.bounds(y,w,lw);i=np.arange(len(y));v=y[i,w];pr=p[i,w,3]
    bias=np.column_stack((pr-v,pr-np.nan_to_num(v,nan=1.),pr-np.nan_to_num(v)))
    g=sel.losses(p[:,:,3],y);l=sel.losses(lp[:,:,3],y)
    loss=np.stack((g[:,[0,2,1]],l,np.stack((np.isfinite(y),np.ones_like(y),np.ones_like(y)),axis=1)),axis=-1)
    return np.column_stack((np.nan_to_num(delta),np.isfinite(delta),np.nan_to_num(bias),np.isfinite(bias),np.nan_to_num(loss).reshape(len(y),-1))),delta

def statistic(x):
    a=sel.statistic(x[...,:60]);b=oldg.stat(x[...,60:])
    return np.concatenate((a[...,:4],b[...,:1],a[...,4:5],b[...,1:]),axis=-1)

def tables(meta,x):
    out=[]
    for year in YEARS:
        a=pd.Timestamp(f'{year}-01-01',tz='UTC');b=pd.Timestamp(f'{year}-12-31',tz='UTC')
        monday=(a-pd.Timedelta(days=a.weekday())).value;week=7*86400*10**9
        t=np.zeros(((b.value-monday)//week+1,x.shape[1]));take=meta.year.to_numpy()==year
        np.add.at(t,(meta.start.to_numpy()[take]-monday)//week,x[take]);out.append(t)
    return out

def inference(meta,x,n=N):
    point=statistic(x.sum(0));tt=tables(meta,x);result=dict(point=point,block={})
    for block in (4,2,8):
        rng=np.random.default_rng(67);total=np.zeros((n,x.shape[1]))
        for t in tt:
            size=len(t);starts=rng.integers(0,size,(n,(size+block-1)//block))
            idx=((starts[:,:,None]+np.arange(block))%size).reshape(n,-1)[:,:size]
            counts=np.zeros((n,size));np.add.at(counts,(np.arange(n)[:,None],idx),1);total+=counts@t
        result['block'][str(block)]={'percentiles':np.quantile(statistic(total),[.005,.025,.5,.975,.995],axis=0)}
    for k in ('year','phase','omit_year'):
        result[k]={}
        for v in sel.PH if k=='phase' else YEARS:
            m=(meta.phase==v if k=='phase' else meta.year==v).to_numpy()
            if k=='omit_year':m=~m
            result[k][str(v)]=statistic(x[m].sum(0))
    return result

def coverage(meta,ok):
    result={}
    for k,values,threshold in [('year',YEARS,.90),('phase',sel.PH,.80)]:
        result[k]={}
        for v in values:
            m=(meta[k]==v).to_numpy();n=int(m.sum());rate=float(ok[m].mean()) if n else 0.
            result[k][str(v)]=dict(scheduled=n,eligible=int((ok&m).sum()),rate=rate,pass_gate=rate>=threshold)
    return result

def evaluate(meta,probs,med,ranges,fixed_rows,power,n=N):
    req(len(meta)>0,'Sin aperturas')
    for p in probs.values():req(p.shape==(len(meta),7,4) and np.isfinite(p).all() and ((p>=0)&(p<=1)).all() and (np.diff(p,axis=2)<=0).all(),'Probabilidades')
    f={(v['year'],v['phase']):v['pair'] for v in fixed_rows}
    df,w=sel.choose(meta,probs,med,f)
    req((w['FIJO']>=0).all(),'FIJO sin historia suficiente')
    y=np.where(np.isfinite(ranges),ranges>=40,np.nan);i=np.arange(len(y))
    x,deltas=sel.components(y,probs,w);rank=sel.ranking(probs['G'][:,:,3],sel.tie_order(meta.start.to_numpy()));wg=rank[:,0]
    g,dg=g_components(y,probs['G'],probs['L'],wg,w['L'])
    inf=inference(meta,np.column_stack((x,g)),n);point=inf['point'];percent=inf['block']['4']['percentiles']
    choices={'L':w['L'],'G':wg,'ATR_DIST':w['ATR_DIST'],'FREQ252':w['FREQ252']}
    df['G']=np.array(PAIRS)[wg];df['G_margin']=probs['G'][i,wg,3]-probs['G'][i,rank[:,1],3]
    out=meta[['start','end']].copy()
    for k,v in {**deltas,'H5':dg}.items():
        for j,c in enumerate(('observed','lower','upper')):out[k+'_'+c]=v[:,j]
    result=dict(inference=inf,scenario_order=['observed','unfavorable','favorable'],columns=['H1','H2','H3','H4','H5','bias_L','bias_G','Brier_ratio_G_L'],by_goal={},calibration={},alert={},discordance={},by_pair={},dependence={},fixed_rows=fixed_rows)
    for k,ww in choices.items():
        p=probs[k][i,ww,3];v=y[i,ww];out[k+'_Y40']=v
        cal=sel.calibration(p,v);diag={}
        for col,sub in [('year',meta.year),('phase',meta.phase),('pair',np.array(PAIRS)[ww]),('margin',np.minimum(9,np.floor((np.sort(probs[k][:,:,3],axis=1)[:,-1]-np.sort(probs[k][:,:,3],axis=1)[:,-2])*10).astype(int)))]:
            arr=np.asarray(sub);diag[col]={str(z):sel.calibration(p[arr==z],v[arr==z]) for z in np.unique(arr)}
        ok=np.isfinite(v)
        if np.unique(v[ok]).size==2:
            iso=IsotonicRegression().fit(p[ok],v[ok]);cal['isotonic_diagnostic']=[iso.X_thresholds_,iso.y_thresholds_]
            cal['PR_curve']=precision_recall_curve(v[ok],p[ok])
        result['calibration'][k]=dict(global_=cal,subgroups=diag);result['alert'][k]=sel.alert(p,v)
        for j,goal in enumerate(sel.G):
            order=sel.ranking(probs[k][:,:,j],sel.tie_order(meta.start.to_numpy()));ww0=order[:,0]
            df[k+'_'+str(goal)+'_ranking']=['|'.join(q) for q in np.array(PAIRS)[order]]
            df[k+'_'+str(goal)+'_max']=probs[k][i,ww0,j]
            result['by_goal'].setdefault(str(goal),{})[k]=sel.calibration(probs[k][i,ww0,j],np.where(np.isfinite(ranges[i,ww0]),ranges[i,ww0]>=goal,np.nan))
    for k,v in {**deltas,'H5':dg}.items():result['discordance'][k]=dict(positive=int((v[:,0]==1).sum()),negative=int((v[:,0]==-1).sum()),unknown=int(np.isnan(v[:,0]).sum()))
    for j,p in enumerate(PAIRS):
        b={k:float(np.nanmean((probs[k][:,j,3]-y[:,j])**2)) for k in METHODS}
        result['by_pair'][p]=dict(Brier40=b,relative_L_ATR=1-b['L']/b['ATR_DIST'] if b['ATR_DIST'] else np.nan)
    for ph in sel.PH:
        from itertools import combinations
        sub={}
        for a,b in combinations(range(7),2):
            ok=(meta.phase.to_numpy()==ph)&np.isfinite(y[:,a])&np.isfinite(y[:,b]);u=y[ok,a];v=y[ok,b]
            sub[PAIRS[a]+'|'+PAIRS[b]]=dict(n=int(ok.sum()),Y=sel.corr(u,v),joint=(u*v).mean() if len(u) else None,
                residual_L=sel.corr(u-probs['L'][ok,a,3],v-probs['L'][ok,b,3]),residual_G=sel.corr(u-probs['G'][ok,a,3],v-probs['G'][ok,b,3]))
        result['dependence'][ph]=sub
    # Secondary fixed, P50, top2, variable magnitudes and uniform controls.
    for name in ('FIJO','P50'):
        v=y[i,w[name]];result[name]=dict(observed=int(np.isfinite(v).sum()),hits=float(np.nansum(v)))
    v=y[i,w['L']];second=y[i,w['second']];ok=np.isfinite(v)&np.isfinite(second)
    result['top2']=dict(complete=int(ok.sum()),per_pair=((v[ok]+second[ok])/2).mean(),at_least_one=np.maximum(v[ok],second[ok]).mean())
    result['uniform_bounds']=[np.nan_to_num(y,nan=c).mean() for c in (0.,1.)]
    for k in ('L','G'):
        alert=result['alert'][k];result['alert'][k]['comparable_coverage']={k0:abs(alert['coverage']-result['alert'][k0]['coverage'])<=.02 for k0 in choices if k0!=k}
        goals=np.zeros(len(meta),int);wp=np.zeros(len(meta),int)
        for j,g0 in enumerate(sel.G):
            r=sel.ranking(probs[k][:,:,j],sel.tie_order(meta.start.to_numpy()))[:,0];yes=probs[k][i,r,j]>=.7;goals[yes]=g0;wp[yes]=r[yes]
        eligible=goals>0;observed=eligible&np.isfinite(ranges[i,wp]);hit=observed&(ranges[i,wp]>=goals)
        result.setdefault('variable',{})[k]=dict(alerts=int(eligible.sum()),observed=int(observed.sum()),hits=int(hit.sum()),goals={str(g0):int((goals==g0).sum()) for g0 in (0,*sel.G)})
        df[k+'_variable_goal']=goals;df[k+'_variable_pair']=np.where(eligible,np.array(PAIRS)[wp],'ABSTAIN')
    margins=[.01,.02,.02,.02,.02];gates={}
    pw=power['4'];mp=list(pw['H1_H4']['marginal'][0])+[pw['H5']['power_at_2pp'][0]]
    for j,m in enumerate(margins):
        key='H'+str(j+1)
        checks=dict(point_margin=bool(point[0,j]>=m),adverse_IC99_positive=bool(percent[0,1,j]>0),
                    individual_power=bool(mp[j]>=.8),years_positive=sum(v[0,j]>0 for v in inf['year'].values())>=4,
                    phases_positive=sum(v[0,j]>0 for v in inf['phase'].values())>=3,
                    omit_year_positive=all(v[0,j]>0 for v in inf['omit_year'].values()),
                    block_sign=all(inf['block'][str(b)]['percentiles'][2,0,j]>0 for b in (2,8)))
        if j==0:
            vals=[v['relative_L_ATR'] for p,v in result['by_pair'].items() if p!='EURUSD']
            checks['four_pairs']=sum(v>0 for v in vals)>=4;checks['no_pair_worse_3pct']=all(v>=-.03 for v in vals)
        if j==4:checks['Brier_ratio']=bool(point[0,7]<=1.01)
        gates[key]=dict(checks=checks,pass_gate=all(checks.values()),close_practical=bool(percent[4,2,j]<m))
    for k,j in [('L',5),('G',6)]:
        c=result['calibration'][k]['global_']
        checks=dict(bias_observed=abs(point[0,j])<=.03,bias_bounds=max(abs(point[1,j]),abs(point[2,j]))<=.03,
                    IC95=bool((percent[1,:,j]>=-.05).all() and (percent[3,:,j]<=.05).all()),ECE=c['ECE']<=.05)
        gates['calibration_'+k]=dict(checks=checks,pass_gate=all(checks.values()))
    gates['joint_power_L']=bool(pw['H1_H4']['joint_H2_H4'][0]>=.8)
    result['gates']=gates
    result['dictamen']=dict(H1_eligible=gates['H1']['pass_gate'],L_eligible=all(gates['H'+str(k)]['pass_gate'] for k in (2,3,4)) and gates['joint_power_L'] and gates['calibration_L']['pass_gate'])
    result['dictamen']['G_eligible']=result['dictamen']['L_eligible'] and gates['H5']['pass_gate'] and gates['calibration_G']['pass_gate']
    return result,df,out

def save(out,name,frame,rec):
    f=out/(name+'.csv.gz');frame.to_csv(f,index=False,compression={'method':'gzip','mtime':0});rec['files'][f.name]=base.sha(f)

def build(data,preds,g,refs,out,rec):
    rec['files']={};rec['metrics']={};rec['coverage']={};matrix={}
    d0=data['EURUSD'];take=d0['year']>=2020
    meta=pd.DataFrame({k:d0[k][take] for k in ('start','cut','end','year','phase','duration')})
    ranges=np.column_stack([data[p]['R'][take] for p in PAIRS]);req(len(meta)==6525,'Agenda exterior')
    med=np.column_stack([preds['L'][p][''][1][take,2] for p in PAIRS])
    for s in ('','2'):
        tag='PRE'+(s or '1');frames=[];emissions=[];rec['metrics'][tag]={}
        for p,d in data.items():
            rec['metrics'][tag][p]={}
            for m in ('L','G'):
                if s and p=='EURUSD' and m=='L':continue
                raw,q=preds[m][p][s];mask=(d['year']>=2016)&d['ready'+s]
                req(np.isfinite(q[mask]).all() and np.isnan(q[~mask]).all(),'Emisión incompleta')
                fr=laws(d,s,m,q)
                old=refs[s][refs[s].pair==p] if m=='L' else g[s][g[s].pair==p].assign(method='G')
                parity(fr,old)
                fr=fr[fr.year>=2020].copy();fr['pair']=p
                ix=fr.row.to_numpy();fr['atr']=d['atr'+s][ix]
                for j,lev in enumerate(dist.LEVELS):
                    fr['P'+str(lev)]=q[ix,j];fr['raw_P'+str(lev)]=raw[ix,j]
                for method,v in fr.groupby('method'):
                    rec['metrics'][tag][p][method]=oldg.metric_summary(v,d)
                    if method in ('ATR_DIST','FREQ252'):
                        z=v[v.n>=40];rec['metrics'][tag][p][method]['min40_n']=int(len(z))
                        if (z.n>0).any() and np.isfinite(d['R'][z.row.to_numpy()]).any():rec['metrics'][tag][p][method]['min40']=oldg.metric_summary(z,d)
                frames.append(fr)
                jj=np.flatnonzero(take)
                f=pd.DataFrame({k:d[k][jj] for k in ('start','end','year','phase','duration')})
                f['cut']=d['cut'+s][jj];f['pair']=p;f['model']=m;f['ready']=d['ready'+s][jj]
                f['emitted']=np.isfinite(q[jj]).all(1);f['reason']=np.where(f.emitted,'EMITTED','NOT_ELIGIBLE')
                for j,lev in enumerate(dist.LEVELS):f['P'+str(lev)]=q[jj,j];f['raw_P'+str(lev)]=raw[jj,j]
                emissions.append(f)
        df=pd.concat(frames,ignore_index=True).sort_values(['start','pair','method'])
        req(not df.duplicated(['start','pair','method']).any(),'Distribuciones duplicadas')
        save(out,'emisiones_'+tag,pd.concat(emissions,ignore_index=True).sort_values(['start','pair','model']),rec)
        save(out,'distribuciones_'+tag,df.drop(columns='crps'),rec)
        save(out,'perdidas_'+tag,df[['start','pair','method','crps']],rec)
        probs={};masks={}
        for m in METHODS:
            pp=[];ok=[]
            for p in PAIRS:
                if s and p=='EURUSD' and m!='G':continue
                f=df[(df.pair==p)&(df.method==m)].set_index('start').reindex(meta.start)
                pp.append(f[['p'+str(a) for a in sel.G]].to_numpy());ok.append(f.n.fillna(0).to_numpy()>0)
            probs[m]=np.stack(pp,axis=1);masks[m]=np.column_stack(ok).all(1)
        rec['coverage'][tag]={m:coverage(meta,ok) for m,ok in masks.items()}
        if s=='':
            # Audit R19.0 expected every scheduled PRE1 opening eligible for all seven;
            # no silent changes of the cohort if the frozen pipeline differs.
            req(all(ok.all() for ok in masks.values()),'Divergencia de cobertura PRE1 frente a agenda auditada; detener y revisar')
            matrix=probs
        else:
            # No EURUSD L PRE2; sensitivity on identical six-pair universe only.
            l=probs['L'];gg=probs['G'][:,1:];valid=np.isfinite(l).all((1,2))&np.isfinite(gg).all((1,2))
            rec['PRE2_diagnostic']=dict(universe=list(PAIRS[1:]),valid=int(valid.sum()),scheduled=len(meta),H5_seven='UNAVAILABLE_FIXED_B0_PRE2',
                sensitivity='Brier per pair on same observed labels, no promotion')
            rr=ranges[:,1:]
            for name,pp in [('L',l),('G',gg)]:
                rec['PRE2_diagnostic'][name]={p:float(np.nanmean(np.where(valid,np.where(np.isfinite(rr[:,j]),(pp[:,j,3]-(rr[:,j]>=40))**2,np.nan),np.nan))) for j,p in enumerate(PAIRS[1:])}
    labels=[]
    for p,d in data.items():
        v=pd.DataFrame({k:d[k][take] for k in ('start','end','year','phase','duration','R','observed','n_minutes')})
        v['pair']=p;v['resolved_at']=np.where(v.observed,v.end,-1);labels.append(v)
    save(out,'desenlaces',pd.concat(labels,ignore_index=True).sort_values(['start','pair']),rec)
    return meta,matrix,med,ranges

def run(a):
    req(not a.execute or a.authorization==AUTH,'Falta autorización independiente')
    req(not any(a.out.resolve().is_relative_to(p.resolve()) for p in (a.audit,a.run,a.source,a.r19_3,a.r19_4,a.r18_0,a.r18_1)),'Salida en fuentes')
    data,b,counts,l,g,refs,power=inputs(a)
    preds=initialize(data,b,l,g)
    a.out.mkdir(parents=True,exist_ok=False)
    rec=dict(stage='R19.5',status='INPUTS_VERIFIED_NO_TRAINING',training=False,fits=0,holdout_accessed=False,
             external_evaluation=False,report_R19_4=REPORT,script=base.sha(Path(__file__)),power_frozen=power,
             counts=counts,folds={},years=list(YEARS),max_fits=175,
             clock='EET_CIVIL_EU_PROVISIONAL',decision='NO_PROMOTION_WITHOUT_R19_6')
    path=a.out/('informe_R19_5.json' if a.execute else 'informe_PREP_R19_5.json')
    if not a.execute:
        base.dump(path,rec);print(rec['status'],path);return
    rec.update(training=True,status='RUNNING');base.dump(path,rec)
    try:
        expand(data,preds,rec,path)
        meta,p,med,ranges=build(data,preds,g,refs,a.out,rec)
        fs=[fixed(data,y,ph) for y in YEARS for ph in sel.PH]
        result,df,loss=evaluate(meta,p,med,ranges,fs,power)
        rec.update(result)
        save(a.out,'seleccion',df,rec);save(a.out,'contrastes',loss,rec)
        rec.update(status='OUTER_RETROSPECTIVE_COMPLETE',external_evaluation=True,replicates=N,seed=67)
    except Exception as error:
        rec.update(status='STOP_CONTROL_FAILURE',error=str(error));base.dump(path,sel.clean(rec));raise
    base.dump(path,sel.clean(rec));print(rec['status'],path)

if __name__=='__main__':
    ap=argparse.ArgumentParser(allow_abbrev=False);g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--verify',action='store_true');g.add_argument('--execute',action='store_true')
    for k in ('audit','run','source','r19-3','r19-4','r18-0','r18-1','out'):ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--authorization');run(ap.parse_args())
