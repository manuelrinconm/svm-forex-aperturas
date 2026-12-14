"""Auditoría independiente de P05.4 y 4B. Sin modelos nuevos ni evaluación externa.
Uso: python auditar.py RAIZ_REPO DIRECTORIO_NUEVO [--replica RUTA]
La opción final compara las salidas nativas generadas previamente con el código fijado.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,io,json,math,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm,binom,rankdata
if not __debug__:raise RuntimeError("Se requieren aserciones")
arg=argparse.ArgumentParser()
arg.add_argument('repo',type=Path);arg.add_argument('destino',type=Path);arg.add_argument('--replica',type=Path)
opts=arg.parse_args();E=Path(__file__).resolve().parent
D=opts.destino;D.mkdir(exist_ok=False,parents=True)
P=opts.repo/'research/predictiva'
C=['Tokio','Londres','Nueva York'];Y=[2018,2019];T=['d_pips','u_inf','u_sup']
K=['fecha','sesion','apertura_utc'];M=['B0','B1','B2','B3','M1','M2'];F=['A30','R','E30','X30']
def csvout(file,rows):
    pd.DataFrame(rows).to_csv(D/(file+'.csv'),index=False,float_format='%.14g')
def dump(name,d):
    (D/(name+'.json')).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')
def read(f):return pd.read_csv(f,float_precision='round_trip')
def sha(b):return hashlib.sha256(b).hexdigest()
def eq(x,y,eps=1e-11):
    np.testing.assert_allclose(x,y,atol=eps,rtol=0,equal_nan=True)
def tree(x,y):
    if isinstance(x,dict):
        assert x.keys()==y.keys()
        return max((tree(x[k],y[k]) for k in x),default=0.)
    if isinstance(x,list):
        assert len(x)==len(y)
        return max((tree(i,j) for i,j in zip(x,y)),default=0.)
    if isinstance(x,float):return abs(x-y)
    assert x==y
    return 0.
def j(f):return json.loads(f.read_bytes())
A={};rep={}
for ident,dig in [('16785280254','d2bbc55191daab09b8e148f5aded25189d0088e7841fa74e62a31653a8c4ded7'),('16789444112','36790f58021ec0beec68266ed9eecd20f3f49500e48fc4e9e77bc97dd61401f5')]:
    file=E/('acciones_'+ident+'.zip')
    assert sha(file.read_bytes())==dig
    with zipfile.ZipFile(file) as z:
        assert z.testzip() is None
        for n in z.namelist():A[n]=z.read(n)
sm,ft,pw,bl=[json.loads(A[q+'.json']) for q in ['resumen','ajustes','potencia','potencia_bloques']]
for n,dig in sm['sha256_salidas'].items():assert sha(A[n])==dig
assert sha(A['predicciones_internas.csv'])==bl['input_sha256']
for x,name in [(sm,'piloto_interno_resumen'),(bl,'potencia_bloques_resultado')]:
    y=j(P/'p05'/(name+'.json'))
    assert set(y)-set(x)=={'commit_ejecucion','github_job','github_run'} and all(y[k]==v for k,v in x.items())
rep['huellas_contenido']={k:sha(v) for k,v in A.items()}
g=read(io.BytesIO(A['predicciones_internas.csv']))
assert len(g)==18696 and set(g.year)==set(Y) and g.fecha.str[:4].astype(int).eq(g.year).all()
assert not g.duplicated(['fecha','sesion','method','lam']).any()
assert g.groupby(['fecha','sesion']).size().eq(12).all()
if opts.replica:
    loc=opts.replica/'piloto'
    other=read(loc/'predicciones_internas.csv')
    assert other[['fecha','sesion','year','method','lam','observable']+T].equals(g[['fecha','sesion','year','method','lam','observable']+T])
    cols=g.select_dtypes('number').columns
    eq(other[cols],g[cols])
    r={'max_abs_pred':float((other[cols]-g[cols]).abs().max().max()),
       'max_abs_ajustes':tree(ft,j(loc/'ajustes.json')),'max_abs_potencia_HAC':tree(pw,j(loc/'potencia.json')),
       'identidad_4B':A['potencia_bloques.json']==(opts.replica/'potencia/potencia_bloques.json').read_bytes()}
    assert r['identidad_4B']
    assert r['max_abs_ajustes']<1e-9 and r['max_abs_potencia_HAC']<1e-11
    dump('comparacion_nativa',r)
# Validación de la agenda y de la cobertura. Los resultados externos no se puntúan.
hashes={'cobertura':'bbac826f2b3dca7672fc7dabf24bdd47a7c39aea90ba9289dcf9c63d0255876d','predictores_candidatos':'5d1e6170747c4c6102b6f4368c402dc4cfad5fa1819cd0336cc374477a7be06c','objetivos_v2':'7518958367494bca5631235f5ddd13444d5bbd8acfa9660eef4b27741478926e'}
def p01(n):
    f=P/'p01'/(n+'.csv');assert sha(f.read_bytes())==hashes[n]
    x=read(f);assert len(x)==7044 and not x.duplicated(K).any() and x.fecha.str[:4].astype(int).between(2016,2024).all()
    return x
c=p01('cobertura')
for city,zone,h in zip(C,['Asia/Tokyo','Europe/London','America/New_York'],[9,8,8]):
    loc=pd.bdate_range('2016-01-01','2024-12-31',tz=zone)+pd.Timedelta(hours=h)
    zz=c[c.sesion==city].sort_values('fecha')
    assert list(zz.apertura_utc)==[d.isoformat() for d in loc.tz_convert('UTC')] and list(zz.fecha)==list(loc.strftime('%Y-%m-%d'))
t0=pd.to_datetime(c.apertura_utc,utc=True)
assert pd.to_datetime(c.prediccion_utc,utc=True).eq(t0-pd.Timedelta(minutes=1)).all()
assert pd.to_datetime(c.etiqueta_fin_utc,utc=True).eq(t0+pd.Timedelta(minutes=30)).all()
c['emite']=c.pre60_validos==60;c['obs']=c.post30_validos==30;c['ok']=c.emite&c.obs;c['year']=c.fecha.str[:4].astype(int)
assert [c.emite.sum(),c.obs.sum(),c.ok.sum()]==[7019,7014,7013]
pur=[];sup=[]
for y in range(2018,2025):
    fr=t0[c.year==y].min()-pd.Timedelta(minutes=61)
    purge=c[(c.year<y)&(t0+pd.Timedelta(minutes=30)>fr)].fecha.nunique()
    assert not purge;pur.append(int(purge))
    for s in C:
        w=c[(c.year==y)&(c.sesion==s)]
        a=[q for q in j(P/'p05/soporte_preliminar_por_plaza.json')['summary'] if q['year']==y and q['s']==s][0]
        assert [len(w),w.emite.sum(),w.ok.sum()]==[a[k] for k in ['agenda','emision','puntuables']]
        monday=[]
        if s==C[0]:
            ny=t0.loc[w.index].dt.tz_convert('America/New_York')
            for name,hh in [('invierno',19),('verano',20)]:
                u=w[(ny.dt.hour==hh)&(t0.loc[w.index].dt.weekday==0)]
                assert [len(u),u.emite.sum(),u.ok.sum()]==[a['lunes'][name][k] for k in ['agenda','emision','puntuables']]
                monday.append(u.ok.mean())
        assert w.ok.mean()>=.9 and w.ok.sum()>=200 and min(monday or [1])>=.8
        sup.append(dict(year=y,plaza=s,agenda=len(w),emision=w.emite.sum(),observables=w.obs.sum(),pares=w.ok.sum(),lunes_min=min(monday or [np.nan]),purgadas=purge))
csvout('soporte',sup)
a=c[c.year<=2019].copy()
for n in ['predictores_candidatos','objetivos_v2']:
    m=p01(n)
    assert set(map(tuple,m[K].values))==set(map(tuple,c[K].values))
    a=a.merge(m[m.fecha.str[:4]<'2020'],on=K,validate='1:1')
a['A30']=a.pre30_rango_vela_medio_pips
a['R']=np.log((a.A30+.1)/(a.pre60_rango_vela_medio_pips+.1))
a['E30']=a.pre30_eficiencia;a['X30']=abs(2*a.pre30_posicion_cierre-1)
a=a.sort_values('apertura_utc')
assert a.loc[a.emite,F].notna().all().all()
pos=a.obs&a.d_pips.gt(0)
for u,ma in [('u_inf','m_sup_pips'),('u_sup','m_inf_pips')]:
    eq(a.loc[pos,u],a.d_pips[pos]/(a.d_pips[pos]+a.loc[pos,ma]))
    assert a.loc[a.d_pips==0,u].eq(0).all() and a.loc[a.d_pips==0,ma].isna().all()
assert set(map(tuple,a.loc[(a.year>=2018)&a.emite,K[:2]].values))==set(map(tuple,g[K[:2]].values))
# Reproducir sin optimizar sobre las filas ya emitidas. Comparar también las escalas de ajuste.
def iqr(q):return np.percentile(q,75,axis=0)-np.percentile(q,25,axis=0)
# Certificación adicional del mismo problema, sin cambiar ni devolver coeficientes.
from scipy.optimize import linprog
from scipy.optimize import brentq
def certificado(x,y,lam,b,it):
    n=len(y);cap=1/n
    primal=abs(x@b-y).mean()+lam*np.dot(b[1:],b[1:])
    if not lam:
        q=linprog(y,A_eq=x.T,b_eq=np.zeros(len(b)),bounds=(-cap,cap),method="highs")
        assert q.success; p=q.x
        feas=max(abs(x.T@p));dual=-p@y
    else:
        # Sólo replicar los pasos originales hasta la iteración guardada; reconstruir el dual.
        H=x.T@x+np.diag([0]+[2*n*lam]*(len(b)-1)); U=np.linalg.solve(H,x.T)
        r=y.copy();v=np.zeros(n)
        for j in range(it):
            z=y-x@(U@(y-r-v))-v;r=np.clip(z,-1.,1.)
            v=-r;r=z-r
        p0=v/n
        mean0=brentq(lambda a:np.clip(p0-a,-cap,cap).sum(),p0.min()-cap,p0.max()+cap,xtol=1e-16)
        p=np.clip(p0-mean0,-cap,cap)
        feas=abs(p.sum());dual=-p@y-np.sum((x[:,1:].T@p)**2)/(4*lam)
    feas=max(feas,max(abs(p))-cap)
    assert feas<1e-9 and -1e-9<=primal-dual<=1e-6+1e-10
    return dict(primal=primal,dual=dual,gap_verificado=primal-dual,violacion=feas)

checks=[];raw=['raw_'+t for t in T];pred=['pred_'+t for t in T]
dg=[]
for (s,y,met,lam),e in g.groupby(['sesion','year','method','lam'],dropna=False):
    tr=a[(a.year<y)&(a.sesion==s)&a.ok]; te=a[(a.year==y)&(a.sesion==s)&a.emite]
    e=e.sort_values('fecha');assert list(e.fecha)==list(te.fecha)
    assert np.array_equal(e.observable,te.obs) and tr.etiqueta_fin_utc.max()<te.prediccion_utc.min()
    eq(e[T],te[T])
    if met=='B0':hat=np.tile(tr[tr.year<2018][T].median(),(len(te),1))
    elif met=='B1':
        known=a.loc[(a.sesion==s)&a.ok&(a.year<=y)]
        hat=np.stack([known.loc[(known.fecha<q.fecha)&(known.etiqueta_fin_utc<=q.prediccion_utc),T].median().values for q in te.itertuples()])
    elif met=='B2':
        cuts=np.quantile(tr.A30,[1/3,2/3])
        tier=lambda v:(v[:,None]>cuts).sum(1)
        b2={i:w[T].median().values for i,w in tr.groupby(tier(tr.A30.values)) if len(w)>=30}
        assert len(b2)==3
        hat=np.stack([b2[i] for i in tier(te.A30.values)])
    else:
        knots=np.quantile(np.log1p(tr.A30),[1/3,2/3])
        def X(data):
            z=np.log1p(data.A30.values)
            return np.column_stack([z,np.maximum(z[:,None]-knots,0),data[['R','E30','X30']].values])[:,:{'B3':3,'M1':4,'M2':6}[met]]
        xx=X(tr);cen=np.median(xx,axis=0);sd=iqr(xx);use=sd>0
        out=[]
        for target in T:
            q,=[f for f in ft if (f['year'],f['sesion'],f['method'],f.get('lam'),f.get('target'))==(y,s,met,lam,target)]
            assert q['n']==len(tr) and q['keep']==use.tolist()
            for v,l in [(cen,'center'),(sd,'scale'),(knots,'knots'),(iqr(tr[target]),'y_scale'),(tr[target].median(),'y_center')]:eq(v,q[l])
            b=np.array(q['beta']);out.append(q['y_center']+q['y_scale']*(b[0]+((X(te)[:,use]-cen[use])/sd[use])@b[1:]))
            assert -1e-9<=q['gap']<=1e-6
            A0=np.column_stack((np.ones(len(xx)),((xx-cen)[:,use]/sd[use])))
            cert=certificado(A0,(tr[target].values-q['y_center'])/q['y_scale'],lam,b,q['iterations'])
            dg.append(dict(**cert,plaza=s,year=y,metodo=met,lam=lam,objetivo=target,n=len(tr),solver=q['solver'],iteraciones=q['iterations'],brecha=q['gap'],excluidos=int(sum(~use))))
        hat=np.stack(out,axis=1)
    eq(hat,e[raw]);clip=np.minimum(np.maximum(hat,0),[np.inf,1.,1.])
    cross=clip[:,1]>clip[:,2];final=clip.copy()
    final[cross,1:]=clip[cross,1:].mean(axis=1,keepdims=True);eq(final,e[pred])
    for i,t in enumerate(T):
        loss=lambda h:np.nanmean(np.abs(h[:,i]-e[t].values))
        checks.append(dict(plaza=s,year=y,metodo=met,lam=lam,objetivo=t,n=len(e),pares=e.observable.sum(),recortes=sum(hat[:,i]!=clip[:,i]),cruces=sum(cross),mae_crudo=loss(hat),mae_truncado=loss(clip),mae_final=loss(final)))
csvout('configuraciones',checks);csvout('optimizador',dg)
rep.update(filas=len(g),emisiones=len(g[g.method=='B0']),pares=int(g.loc[g.method=='B0','observable'].sum()),ajustes=len(dg),cruces_total=int((g.raw_u_inf>g.raw_u_sup).sum()),d_negativos=int((g.raw_d_pips<0).sum()),purgas=pur)
print(rep,flush=True)
# Semántica de la pérdida y HAC. Bartlett calculado vía sumas móviles con bordes de cero.
FIX=g[(g.lam.isna()|g.lam.eq(.01))&g.observable.eq(1)].copy()
spec=[(s,t,'M1' if i==0 else 'M2',r) for s in C for i,t in enumerate(T) for r in M[:(4 if i==0 else 5)]]
alpha=.05/len(spec);zn=norm.ppf(1-alpha);zp=norm.ppf(.8)
calendar={y:pd.bdate_range(str(y)+'-01-01',str(y)+'-12-31').strftime('%Y-%m-%d') for y in Y}
source=[];segment=[];res=[]
for y in Y:
    w=FIX[FIX.year==y]
    diff=[]
    for s,t,met,r in spec:
        q=w[w.sesion==s];loss=abs(q[t]-q['pred_'+t])
        mat=q.assign(e=loss).pivot(index='fecha',columns='method',values='e').reindex(calendar[y])
        eb,ec=mat[r].to_numpy(),mat[met].to_numpy()
        assert np.array_equal(np.isnan(eb),np.isnan(ec))
        d=.98*eb-ec if t==T[0] else eb-ec-.005
        diff.append(d)
        segment.append(dict(plaza=s,objetivo=t,modelo=met,base=r,year=y,n=np.isfinite(d).sum(),mae_base=np.nanmean(eb),mae_modelo=np.nanmean(ec),margen_D=np.nanmean(d),mejora=1-np.nanmean(ec)/np.nanmean(eb)))
    mat=np.stack(diff,axis=1);mask=np.isfinite(mat);mu=np.nanmean(mat,axis=0)
    source.append((np.where(mask,mat-mu,0),mask.astype(float)))
csvout('efectos_anuales',segment)
for i,(s,t,met,r) in enumerate(spec):
    old=pw[i];bn=bl['contrasts'][i];assert all((k['sesion'],k['target'],k['candidato'],k['referencia'])==(s,t,met,r) for k in (old,bn))
    q=[segment[i],segment[42+i]];m0,m1,df=[np.mean([row[n] for row in q]) for n in ['mae_base','mae_modelo','margen_D']]
    delta=.02*m0 if t==T[0] else .005
    eq([m0,m1,df,delta],[old['mae_ref'],old['mae_candidato'],bn['diferencial_interno'],bn['delta']])
    def v(x,k):
        return np.sum(np.convolve(x,np.ones(k+1))**2)/(len(x)*(k+1))
    variances=[np.mean([v(xx[:,i]/mask[:,i].mean(),k) for xx,mask in source]) for k in [0,4,9,19]]
    req=np.ceil(np.array(variances[1:])*(zn+zp)**2/delta**2).astype(int)
    eq(req,old['n_requerido_hac4_9_19'],0)
    sd=math.sqrt(variances[2])
    pot=norm.cdf(math.sqrt(1305)*delta/sd-zn)
    eq(pot,old['potencia_aproximada_n1305'])
    res.append(dict(plaza=s,objetivo=t,modelo=met,base=r,mae_base=m0,mae_modelo=m1,mejora=1-m1/m0,bruta=m0-m1,D=df,delta=delta,sigma9=sd,n4=req[0],n9=req[1],n19=req[2],potencia_HAC=pot,n_equiv_522=522*variances[0]/variances[2],delta80=(zn+zp)*sd/math.sqrt(1305),delta80_rel=(zn+zp)*sd/math.sqrt(1305)/m0))
csvout('contrastes',res)
deltas=np.array([r['delta'] for r in res])
# Correlaciones de las influencias y rango de participación. No se modifica la familia.
imp=np.vstack([v/m.mean(axis=0) for v,m in source])
for i,s in enumerate(C):
    h=np.corrcoef(imp[:,14*i:14*i+14],rowvar=False)
    rep['Rango_participacion_'+s]=float(14**2/np.trace(h@h))
    rep['rho_dif_cotas_'+s]=[float(h[4+j,9+j]) for j in range(5)]
# Simulación independiente. Reconstruir fechas de agenda por índices, comprimir en frecuencias de fecha.
B=20000
def reamostrar(rng,L):
    z=np.zeros((B,42))
    for j in range(0,B,128):
        tmp=z[j:j+128];n=len(tmp)
        for size in [262,261,260,260,262]:
            pick=rng.integers(0,2,size=n)
            for yr,(v,ma) in enumerate(source):
                ids=np.where(pick==yr)[0];a0=len(ids);days=len(v)
                starts=rng.integers(0,days,size=(a0,size//L));idx=(starts[:,:,None]+np.arange(L)).reshape(a0,-1)
                if size%L:idx=np.column_stack((idx,rng.integers(0,days,size=(a0,1))+np.arange(size%L)))
                ix=idx%days+np.arange(a0)[:,None]*days
                wt=np.bincount(ix.ravel(),minlength=a0*days).reshape(a0,days).astype(float)
                den=wt@ma;assert (den>0).all()
                tmp[ids]+=(wt@v)/den
    return z/5
def wil(x):
    t=norm.ppf(.975);h=t*t/B;c=(x+h/2)/(1+h);r=t*np.sqrt((x*(1-x)+h/4)/B)/(1+h)
    return c-r,c+r
def holm(p):
    ix=np.argsort(p,axis=1); ps=np.take_along_axis(p,ix,axis=1)
    pass0=np.minimum.accumulate(ps<=.05/np.arange(42,0,-1),axis=1)
    return np.take_along_axis(pass0,np.argsort(ix,axis=1),axis=1)
mont=[];joint=[]
for L in [5,10,20]:
    rng=np.random.Generator(np.random.PCG64(4205+L))
    z=np.sort(reamostrar(rng,L),axis=0); alt=reamostrar(rng,L)
    q=1-alpha;idx=math.ceil((B-1)*q);crit=z[idx];pwr=((alt+deltas)>crit).mean(0)
    # Banda de estadísticos de orden para el cuantil nulo suponiendo ley continua.
    lo,hi=binom.ppf([.025,.975],B,q).astype(int)
    pcmin=((alt+deltas)>z[hi]).mean(0);pcmax=((alt+deltas)>z[lo-1]).mean(0)
    pp=((alt+deltas)>crit);mc=np.zeros_like(alt)
    for i in range(42):
        ob=bl['contrasts'][i]['bloques'][str(L)]
        eq(crit[i],ob['critico']);eq(pwr[i],ob['potencia'],0);eq(wil(pwr[i]),ob['wilson95'])
        mc[:,i]=(1+B-np.searchsorted(z[:,i],alt[:,i]+deltas[i],side='left'))/(1+B)
        mont.append(dict(**{k:res[i][k] for k in ['plaza','objetivo','modelo','base']},L=L,potencia=pwr[i],wilson_inf=wil(pwr[i])[0],wilson_sup=wil(pwr[i])[1],critico=crit[i],crit_inf=z[lo-1,i],crit_sup=z[hi,i],pot_crit_sup=pcmin[i],pot_crit_inf=pcmax[i],nulo_misma_muestra=(z[:,i]>crit[i]).mean(),nulo_segunda_muestra=(alt[:,i]>crit[i]).mean()))
    for test,yes in [('Bonferroni',pp),('Holm_simultaneo',holm(mc))]:
        for i,s in enumerate(C):
            for nam,mn,mx in [('d',0,4),('u',4,14),('ambos',0,14)]:
                joint.append(dict(bloque=L,plaza=s,grupo=nam,correccion=test,fraccion=yes[:,14*i+mn:14*i+mx].all(axis=1).mean()))
    print('MC verificado',L,int((pwr>=.8).sum()),lo,hi,flush=True)
csvout('montecarlo',mont);csvout('conjuncion',joint);dump('verificaciones',rep)
# Pregunta de selección. Diagnóstico posterior al piloto, sin ajustar un nuevo modelo.
# Se usa la construcción de superación conjunta de P04, anclada sólo a 2016-2017.
def auc(x,y):
    n=sum(y);return (rankdata(x)[y].sum()-n*(n+1)/2)/(n*(len(y)-n))
def top(x):
    # Quinto superior por plaza y año sobre emisiones, con reparto fraccionario de empates.
    k=len(x)/5; u=np.sort(x)[-math.ceil(k)]
    return (x>u).astype(float)+(x==u)*(k-sum(x>u))/sum(x==u)
def limites(w,lo,hi):
    return np.minimum(w*lo,w*hi).sum(),np.maximum(w*lo,w*hi).sum()
rank=[];prev=[];cmp=[]
for s in C:
    base=a[(a.year<2018)&(a.sesion==s)&a.ok]
    cut=base.d_pips.quantile(2/3); cap=base.m_sup_pips.median()
    for y in Y:
        e=a[(a.year==y)&(a.sesion==s)&a.emite].sort_values('fecha')
        scores={'A30':e.A30.values}
        for mt in ['B3','M1','M2']:
            z0=g[(g.sesion==s)&(g.year==y)&(g.method==mt)&g.lam.eq(.01)].sort_values('fecha')
            assert list(e.fecha)==list(z0.fecha)
            scores[mt+'_d']=z0.pred_d_pips.values
            if mt=='M2':scores['M2_u_inf']=z0.pred_u_inf.values
        ok=e.obs.values;obs=e[ok];amp=obs.d_pips.values>=cut
        lo=amp&(obs.m_sup_pips.values<=cap);hi=amp&(obs.m_inf_pips.values<=cap)
        prev.append(dict(plaza=s,year=y,ref=len(base),a=cut,b=cap,n=len(obs),amplias=amp.sum(),seguras=lo.sum(),posibles=hi.sum(),ceros=obs.d_pips.eq(0).sum()))
        ws={key:top(x)[ok] for key,x in scores.items()}
        for cod,x in scores.items():
            w=ws[cod]; mass=w.sum();n=w/mass
            d1,d2=limites(n-1/len(lo),lo,hi)
            rank.append(dict(plaza=s,year=y,score=cod,masa=mass,cobertura=mass/len(lo),P_amplia=n@amp,P_inferior=n@lo,P_superior=n@hi,aporte_min=d1,aporte_max=d2,AUC_inferior=auc(x[ok],lo),AUC_superior=auc(x[ok],hi),fraccion_captada=w@lo/lo.sum()))
            if cod!='B3_d':
                b3=ws['B3_d'];r=b3/b3.sum()
                l,u=limites(n-r,lo,hi)
                cmp.append(dict(plaza=s,year=y,score=cod,retencion_B3=np.minimum(n,r).sum(),dif_inf=(n-r)@lo,dif_min=l,dif_max=u))
csvout('soporte_evento',prev);csvout('ordenacion',rank);csvout('ordenacion_vs_B3',cmp)

# Sensibilidad retrospectiva. Recalcular cortes del quinto sólo como estadístico de orden.
# No se ajusta ningún clasificador. Las fechas comunes conservan las máscaras de las plazas.
def fraccion(x,y,p=0.20):
    n=np.isfinite(x).sum(1);k=n*p
    z=np.sort(np.where(np.isfinite(x),x,-np.inf),axis=1)
    u=z[np.arange(len(z)),-np.ceil(k).astype(int),None]
    w=(x>u)+(x==u)*((k-(x>u).sum(1))/(x==u).sum(1))[:,None]
    w*=np.isfinite(y);assert min(w.sum(1))>0
    return (w*np.nan_to_num(y)).sum(1)/w.sum(1)
resb=[];shift=[]
for s in C:
    ds=[p for p in prev if p['plaza']==s][0]
    X0={}
    for y in Y:
        e=a[(a.year==y)&(a.sesion==s)].set_index('fecha').sort_index()
        assert list(e.index)==list(calendar[y])
        df0=pd.DataFrame(index=e.index)
        df0['amplia']=e.d_pips.ge(ds['a']).astype(float).where(e.ok)
        df0['segura']=(df0.amplia*e.m_sup_pips.le(ds['b'])).where(e.ok)
        for mt in ['B3','M1']:
            xx=g[(g.sesion==s)&(g.year==y)&(g.method==mt)&g.lam.eq(.01)]
            df0[mt]=xx.set_index('fecha').pred_d_pips
        X0[y]=df0
    for mt in ['B3','M1']:
        cut=X0[2018][mt].quantile(.8)
        df0=X0[2019];w=df0[mt].gt(cut)
        shift.append(dict(plaza=s,metodo=mt,corte_2018=cut,emitidas=df0[mt].notna().sum(),superan_2019=w.sum(),observables=df0.segura[w].count(),seguras=df0.segura[w].sum()))
    for L in [5,10,20]:
        rng=np.random.Generator(np.random.PCG64(14050+L))
        chunks=[];obs=[]
        for y in Y:
            u=X0[y];n=len(u)
            starts=rng.integers(0,n,size=(5000,math.ceil(n/L)))
            idx=(starts[:,:,None]+np.arange(L)).reshape(5000,-1)[:,:n]%n
            ix=np.vstack((np.arange(n),idx))
            yy=u.segura.values[ix];aa=u.amplia.values[ix]
            x=u.M1.values[ix];p1=fraccion(x,yy);p0=fraccion(u.B3.values[ix],yy)
            t=np.stack([p1-np.nanmean(yy,axis=1),p1-p0,fraccion(x,aa)-np.nanmean(aa,axis=1)],axis=1)
            for name in ['M1_d']:
                rr=next(z for z in rank if z['plaza']==s and z['score']==name and z['year']==y)
                eq(t[0,0],rr['P_inferior']-np.nanmean(yy[0]))
            chunks.append(t)
        for lab,v in zip(['segura_vs_todas','segura_vs_B3','amplia_vs_todas'],np.mean(chunks,axis=0).T):
            q=np.quantile(v[1:],[.025,.975])
            resb.append(dict(plaza=s,L=L,contraste=lab,estimado=v[0],p025=q[0],p975=q[1]))
csvout('sensibilidad_ordenacion',resb);csvout('traslado_corte',shift)

# Descripción de las cuatro entradas sobre pares del piloto; sin cribar variables.
from itertools import combinations
seen=[]
for pars in prev:
    s=pars['plaza']; year=pars['year']
    h=a[(a.sesion==s)&(a.year==year)&a.ok].copy()
    h['Y_inf']=(h.d_pips.ge(pars['a'])&h.m_sup_pips.le(pars['b'])).astype(float)
    target=F+['d_pips','u_inf','Y_inf']
    R=h[target].corr(method='spearman')
    for i,k in combinations(target,2):
        if i in F:seen.append(dict(plaza=s,year=year,n=len(h),entrada=i,otra=k,rho=R.loc[i,k]))
csvout('dependencias',seen)

print('Comprobaciones terminadas')
