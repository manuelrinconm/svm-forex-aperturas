"""R19.4: shared HGB, only internal annual fits. No promotion."""
import argparse, json, time
from pathlib import Path
import numpy as np
import pandas as pd
import r19_1 as base
import r19_2 as dist
import r19_3 as sel
req=base.require
PAIRS=base.PAIRS
AUTH='R19.4_SHARED_TRAINING_AUTHORIZED'
REPORT='b572efecffc751ead4f4e346128983e11f1187df1ab907dbd7cc47ec8a5a00ba'
SCRIPT3='06e84ec18202de93c920741bca58d2feaa4c57b28ed07eb96e12fbe0fe3b816c'
N=20000

def receipt(a):
    r=json.loads(base.check(a.r19_3/'informe_R19_3.json',REPORT).read_text())
    base.check(Path(sel.__file__),SCRIPT3)
    req(r['status']=='INTERNAL_SELECTOR_COMPLETE' and r['decision']=='INTERNAL_ONLY_NO_PROMOTION'
        and r['script']==SCRIPT3 and r['R19_2']==sel.REPORT and not r['training']
        and not r['external_evaluation'] and not r['holdout_accessed'] and r['fits']==0
        and r['internal_years']==list(sel.YEARS) and r['openings']==3910
        and r['replicates']==N and r['seed']==67,'Recibo R19.3')
    for k in ('seleccion','contrastes'):base.check(a.r19_3/(k+'.csv.gz'),r[k+'_sha256'])
    return r

def inputs(a):
    r=receipt(a)
    r2,old,meta,probs,med,ranges=sel.inputs(a)
    req(r['files']==r2['files'] and int(np.isfinite(ranges).sum())==r['observations'],'Referencias')
    fixed={(f['year'],f['phase']):f['pair'] for f in r2['FIJO']}
    expected,w=sel.choose(meta,probs,med,fixed)
    fr=pd.read_csv(a.r19_3/'seleccion.csv.gz',float_precision='round_trip')
    for k in expected:
        req(base.eq(fr[k].to_numpy(),expected[k].to_numpy()),'Elección previa '+k)
    y=np.where(np.isfinite(ranges),ranges>=40,np.nan)
    x,deltas=sel.components(y,probs,w)
    req(np.allclose(sel.statistic(x.sum(0)),r['inference']['point'],rtol=0,atol=1e-12),'Paridad H1-H4')
    cf=pd.read_csv(a.r19_3/'contrastes.csv.gz',float_precision='round_trip')
    for k in ('start','end'):req(base.eq(cf[k],meta[k]),'Clave contraste')
    for k,v in deltas.items():
        for j,col in enumerate(('observed','lower','upper')):
            req(base.eq(cf[k+'_'+col],v[:,j]),'Contraste previo')
    req(base.eq(cf.winner_Y40,y[np.arange(len(y)),w['L']]),'Desenlace previo')
    del old
    data,_,counts=base.authenticate(a.audit,a.r18_0,a.r18_1)
    return data,meta,probs,med,ranges,w,counts

def pooled(data,year):
    req(set(data)==set(PAIRS),'Universo G')
    x=[];target=[];atr=[];counts={}
    for p in PAIRS:
        d=data[p];req((d['year']<=2019).all(),'Datos exteriores')
        m=base.train_mask(d,year);a=d['atr'][m];n=len(a)
        req(n>=100 and np.isfinite(a).all() and (a>0).all() and np.isfinite(d['R'][m]).all(),'Ajuste '+p)
        x.append(d['X'][m]);target.append(d['R'][m]/a);atr.append(a)
        counts[p]=dict(n=n,max_end=int(d['end'][m].max()))
    N0=sum(map(len,atr));weights=[N0*a/(7*a.sum()) for a in atr]
    req(all(np.isclose(w.sum(),N0/7,rtol=1e-12) for w in weights),'Peso por par')
    return np.concatenate(x),np.concatenate(target),np.concatenate(weights),counts

def fold(data,year):
    x,y,w,counts=pooled(data,year);models=[]
    for q in base.Q:
        m=base.HistGradientBoostingRegressor(quantile=q,**base.PARAM)
        m.fit(x,y,sample_weight=w);models.append(m)
    result={};report={'train_by_pair':counts,'total_train':len(y),'embargo':int(base.embargo(year)),'fits':5,'pairs':{}}
    for p,d in data.items():
        result[p]={};report['pairs'][p]={}
        for s,delay in (('',1),('2',2)):
            ix=np.flatnonzero(base.emissions(d,year,delay));req(len(ix)>0,'Emisiones')
            raw,q=base.predict(models,d['X'+s][ix],d['atr'+s][ix])
            for j in sorted(set((0,len(ix)//2,len(ix)-1))):
                k=ix[j];u,v=base.predict(models,d['X'+s][k:k+1],d['atr'+s][k:k+1])
                req(base.eq(u[0],raw[j]) and base.eq(v[0],q[j]),'Prefijo G')
            result[p][s]=(ix,raw,q)
            report['pairs'][p]['PRE'+str(delay)]=dict(n=len(ix),crossings=int((np.diff(raw,axis=1)<0).any(1).sum()),negative=int((raw<0).any(1).sum()),prefix='PASS')
    return result,report

def distributions(d,s,pair,raw,q):
    d={k:v for k,v in d.items() if k not in ('X','X2','names')}
    d['median'+s]=q[:,2]
    rows=[]
    def law(i,b):
        support,pr,qs=dist.empirical(d['R'][b]/np.maximum(.1,d['median'+s][b])*max(.1,d['median'+s][i]))
        return support,pr,qs
    for i,b,h,mode in dist.history(d,s):
        row=dict(pair=pair,row=i,start=d['start'][i],year=d['year'][i],phase=d['phase'][i],duration=d['duration'][i],
                 cut=d['cut'+s][i],n=len(b),mode=mode,last_end=d['end'][b[-1]] if len(b) else -1)
        row.update({'P'+str(k):v for k,v in zip(dist.LEVELS,q[i])})
        row.update({'raw_P'+str(k):v for k,v in zip(dist.LEVELS,raw[i])})
        if len(b):
            support,pr,qs=law(i,b)
            row.update({'p'+str(k):v for k,v in zip(dist.GOALS,pr)})
            row.update({'q'+str(k):v for k,v in zip(dist.LEVELS,qs)})
            row['support_sha256']=sel.hashlib.sha256(support.tobytes()).hexdigest()
            row['crps']=dist.crps(support,d['R'][i]) if d['observed'][i] else np.nan
        rows.append(row)
    fr=pd.DataFrame(rows)
    # Test exact earlier history and support under truncation and mutation of unresolved labels.
    for yr in base.YEARS:
        ids=np.flatnonzero((d['year']==yr)&d['ready'+s]);i=ids[len(ids)//2]
        expected=fr.loc[fr.row==i].iloc[0]
        for change in (False,True):
            v={k:a[:i+1].copy() for k,a in d.items()}
            if change:
                later=v['end']>v['cut'+s][i];v['R'][later]=999;v['observed'][later]=True
            _,b,_,mode=next(t for t in dist.history(v,s) if t[0]==i)
            req(len(b)==expected.n and mode==expected['mode'],'Prefijo soporte G')
            if len(b):req(sel.hashlib.sha256(law(i,b)[0].tobytes()).hexdigest()==expected.support_sha256,'Soporte G')
    req((fr.last_end<=fr.cut).all(),'Fuente futura G')
    return fr

def metric_summary(fr,d):
    z=fr[(fr.year>=2017)&(fr.n>0)]
    y=d['R'][z.row.to_numpy()]
    ok=np.isfinite(y);z=z.iloc[ok];y=y[ok]
    req(len(y)>0,'Sin desenlaces G')
    ans={'n':len(y),'CRPS':float(z.crps.mean()),'by_goal':{}}
    for prefix in ('P','q'):
        q=z[[prefix+str(k) for k in dist.LEVELS]].to_numpy()
        e=y[:,None]-q;u=np.array(base.Q)
        loss=np.maximum(u*e,(u-1)*e)
        a={'MAE':float(np.abs(e[:,2]).mean()),'RMSE':float(np.sqrt(np.mean(e[:,2]**2))),
           'pinball':loss.mean(0),'intervals':{}}
        for level,lo,hi in ((50,1,3),(80,0,4)):
            l,h=q[:,lo],q[:,hi];alpha=1-level/100
            a['intervals'][str(level)]=dict(coverage=((y>=l)&(y<=h)).mean(),width=(h-l).mean(),
                score=(h-l+2/alpha*(np.maximum(l-y,0)+np.maximum(y-h,0))).mean())
        ans[prefix]=a
    for g0 in sel.G:ans['by_goal'][str(g0)]=sel.calibration(z['p'+str(g0)].to_numpy(),(y>=g0).astype(float))
    return ans

def stat(x):
    # sums and denominators of H5, calibration bias, and seven paired Brier losses
    delta=sel.divide(x[...,:3],x[...,3:6])
    bias=sel.divide(x[...,6:9],x[...,9:12])
    losses=x[...,12:].reshape(x.shape[:-1]+(3,7,3))
    a=sel.divide(losses[...,0],losses[...,2]).mean(-1)
    b=sel.divide(losses[...,1],losses[...,2]).mean(-1)
    return np.stack((delta,bias,sel.divide(a,b)),axis=-1)

def simulate(tables,b,project,n):
    rng=np.random.default_rng(67);total=np.zeros((n,tables[0].shape[1]))
    for step in range(5 if project else 3):
        year=rng.integers(0,3,n) if project else np.full(n,step)
        for j,t in enumerate(tables):
            use=np.flatnonzero(year==j)
            if not len(use):continue
            size=len(t);starts=rng.integers(0,size,(len(use),(size+b-1)//b))
            idx=((starts[:,:,None]+np.arange(b))%size).reshape(len(use),-1)[:,:size]
            counts=np.zeros((len(use),size));np.add.at(counts,(np.arange(len(use))[:,None],idx),1)
            total[use]+=counts@t
    return stat(total)

def comparison(meta,p,lp,ranges,lwinner,n=N):
    req(p.shape==lp.shape==(len(meta),7,4) and np.isfinite(p).all() and ((p>=0)&(p<=1)).all()
        and (np.diff(p,axis=2)<=0).all(),'G incompleto: no filtrar L')
    y=np.where(np.isfinite(ranges),ranges>=40,np.nan);i=np.arange(len(y))
    order=sel.ranking(p[:,:,3],sel.tie_order(meta.start.to_numpy()));winner=order[:,0]
    delta=sel.bounds(y,winner,lwinner);v=y[i,winner];pr=p[i,winner,3]
    bias=np.column_stack((pr-v,pr-np.nan_to_num(v,nan=1.),pr-np.nan_to_num(v)))
    g=sel.losses(p[:,:,3],y);l=sel.losses(lp[:,:,3],y)
    loss=np.stack((g[:,[0,2,1]],l,np.stack((np.isfinite(y),np.ones_like(y),np.ones_like(y)),axis=1)),axis=-1)
    x=np.column_stack((np.nan_to_num(delta),np.isfinite(delta),np.nan_to_num(bias),np.isfinite(bias),np.nan_to_num(loss).reshape(len(y),-1)))
    point=stat(x.sum(0));tables=sel.weeks(meta,x);inf={'point':point,'block':{}}
    for b in (4,2,8):
        bs=simulate(tables,b,False,n);project=simulate(tables,b,True,n)
        noise=project[:,:,0]-point[:,0];crit=-np.quantile(noise,.005,axis=0)
        inf['block'][str(b)]=dict(percentiles=np.quantile(bs,[.005,.025,.5,.975,.995],axis=0),
            power_at_2pp=(noise+.02>crit).mean(0),MDE80=np.maximum(0,crit-np.quantile(noise,.2,axis=0)))
    for key in ('year','phase','omit_year'):
        inf[key]={}
        for k in sel.PH if key=='phase' else sel.YEARS:
            m=(meta.phase==k if key=='phase' else meta.year==k).to_numpy()
            if key=='omit_year':m=~m
            inf[key][str(k)]=stat(x[m].sum(0))
    result=dict(inference=inf,scenario_order=['observed','unfavorable','favorable'],columns=['H5','bias','Brier_ratio_G_L'],
                calibration=sel.calibration(pr,v),alert=sel.alert(pr,v),
                discordance=dict(same=int((winner==lwinner).sum()),G_only=int((delta[:,0]==1).sum()),L_only=int((delta[:,0]==-1).sum()),unresolved=int(np.isnan(delta[:,0]).sum())),
                by_pair={pair:dict(observed=int(np.isfinite(y[:,j]).sum()),G=float(np.nanmean((p[:,j,3]-y[:,j])**2)),L=float(np.nanmean((lp[:,j,3]-y[:,j])**2))) for j,pair in enumerate(PAIRS)},
                by_goal={},by_phase={})
    for j,g0 in enumerate(sel.G):
        w=sel.ranking(p[:,:,j],sel.tie_order(meta.start.to_numpy()))[:,0]
        result['by_goal'][str(g0)]=sel.calibration(p[i,w,j],np.where(np.isfinite(ranges[i,w]),ranges[i,w]>=g0,np.nan))
    for ph in sel.PH:
        m=(meta.phase==ph).to_numpy();result['by_phase'][ph]=sel.calibration(pr[m],v[m])
    out=meta.copy();out['G']=np.array(PAIRS)[winner];out['L']=np.array(PAIRS)[lwinner]
    out['G_p40']=pr;out['L_p40']=lp[i,lwinner,3];out['G_ranking']=''
    out['G_ranking']=['|'.join(row) for row in np.array(PAIRS)[order]]
    outcomes=meta[['start','end']].copy()
    for j,key in enumerate(('observed','lower','upper')):outcomes['H5_'+key]=delta[:,j]
    outcomes['G_Y40']=v;outcomes['L_Y40']=y[i,lwinner]
    return result,out,outcomes

def run(a):
    req(not a.execute or a.authorization==AUTH,'Falta autorización separada')
    req(not any(a.out.resolve().is_relative_to(p.resolve()) for p in (a.audit,a.run,a.source,a.r19_3,a.r18_0,a.r18_1)),'Salida en fuente')
    data,meta,lp,med,ranges,w,counts=inputs(a)
    a.out.mkdir(parents=True,exist_ok=False)
    rec=dict(stage='R19.4',status='INPUTS_VERIFIED_NO_TRAINING',training=False,fits=0,holdout_accessed=False,
             external_evaluation=False,inference_years=list(sel.YEARS),counts=counts,report_R19_3=REPORT,script=base.sha(Path(__file__)),folds={})
    path=a.out/('informe_R19_4.json' if a.execute else 'informe_PREP_R19_4.json')
    if not a.execute:
        base.dump(path,rec);print(rec['status'],path);return
    rec.update(status='RUNNING',training=True);base.dump(path,rec)
    try:
        preds={p:{s:(np.full((len(d['year']),5),np.nan),np.full((len(d['year']),5),np.nan)) for s in ('','2')} for p,d in data.items()}
        for year in base.YEARS:
            vals,info=fold(data,year)
            for p in PAIRS:
                for s,(ix,raw,q) in vals[p].items():
                    preds[p][s][0][ix]=raw;preds[p][s][1][ix]=q
            rec['fits']+=5;rec['folds'][str(year)]=info;base.dump(path,rec);print('G corte',year,info['total_train'],flush=True)
        req(rec['fits']==20,'Ajustes')
        rec['files']={};rec['metrics']={}
        for s in ('','2'):
            frames=[];tag='PRE'+(s or '1');rec['metrics'][tag]={}
            for p,d in data.items():
                raw,q=preds[p][s];mask=(d['year']>=2016)&d['ready'+s]
                req(np.isfinite(q[mask]).all() and np.isnan(q[~mask]).all(),'Emisiones G')
                fr=distributions(d,s,p,raw,q);frames.append(fr);rec['metrics'][tag][p]=metric_summary(fr,d)
            df=pd.concat(frames,ignore_index=True).sort_values(['start','pair'])
            req(not df.duplicated(['start','pair']).any(),'Duplicados G')
            tag='PRE'+(s or '1')
            for name,f in [('G_distribuciones',df.drop(columns='crps')),('G_perdidas',df[['start','pair','crps']])]:
                dest=a.out/f'{name}_{tag}.csv.gz';f.to_csv(dest,index=False,compression={'method':'gzip','mtime':0});rec['files'][dest.name]=base.sha(dest)
            inner=df[df.year>=2017]
            req(len(inner)==len(meta)*7 and (inner.n>0).all(),'G omite aperturas de L')
            pp=[]
            for p in PAIRS:
                z=inner[inner.pair==p];req(base.eq(z.start,meta.start),'Clave G/L');pp.append(z[['p'+str(g) for g in sel.G]].to_numpy())
            if s:continue # EURUSD L PRE2 unavailable: no seven-way H5 PRE2
            result,out,loss=comparison(meta,np.stack(pp,axis=1),lp['L'],ranges,w['L'])
            rec.update(result)
            for k,f in [('seleccion_G_L',out),('contrastes_H5',loss)]:
                dest=a.out/(k+'.csv.gz');f.to_csv(dest,index=False,compression={'method':'gzip','mtime':0});rec['files'][dest.name]=base.sha(dest)
        rec.update(status='INTERNAL_SHARED_COMPLETE',decision='INTERNAL_ONLY_NO_PROMOTION',replicates=N,seed=67,PRE2='G emissions only; L EURUSD fixed PRE2 unavailable')
    except Exception as e:
        rec.update(status='STOP_CONTROL_FAILURE',error=str(e));base.dump(path,sel.clean(rec));raise
    base.dump(path,sel.clean(rec));print(rec['status'],path)

if __name__=='__main__':
    p=argparse.ArgumentParser(allow_abbrev=False);g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--verify',action='store_true');g.add_argument('--execute',action='store_true')
    for k in ('audit','run','source','r19-3','r18-0','r18-1','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--authorization');run(p.parse_args())
