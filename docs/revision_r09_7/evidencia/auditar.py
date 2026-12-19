"""R09.7. Auditoría retrospectiva reproducible sobre los paquetes originales.
Ejecutar con Python 3.12 sin -O. No extrae ZIP a disco ni ejecuta código de los paquetes.
"""
from pathlib import Path
import io
import json
import sys
import hashlib
import zipfile
from collections import defaultdict, deque
import platform
import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import roc_auc_score as auc, average_precision_score as ap
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(sys.argv[1])
MIN = 60_000_000_000
YEARS = range(2020, 2025)
R05 = 'R05_XGBoost_amplitud_sesiones_2016_2024.zip'
R06 = 'R06_XGBoost_caracteristicas_amplitud_2016_2024.zip'
R07 = 'R07_comparacion_modelos_amplitud_2016_2024.zip'
V31 = 'V31_definicion_consolidada_validacion_2016_2024.zip'
MAG = 'V31_etapa1_predictibilidad_magnitud.zip'
ADV = 'V31_etapa2_predictibilidad_adversidad_previa.zip'
M15 = 'R09_1_tensores_M15_2016_2026.zip'
MULTI = 'R09_6_multitemporal_2016_2024.zip'


def path(name):
    found = list(ROOT.rglob(name))
    assert len(found) == 1, (name, 'Se requiere una sola copia', len(found))
    return found[0]


def content(package, name):
    with zipfile.ZipFile(path(package)) as z:
        hits = [n for n in z.namelist() if n.split('/')[-1] == name]
        assert len(hits) == 1, (package, name)
        return z.read(hits[0])


def csv(package, name, **kw):
    return pd.read_csv(io.BytesIO(content(package, name)),
                       compression='gzip' if name.endswith('.gz') else None, **kw)


def arrays(package, name):
    return np.load(io.BytesIO(content(package, name)), allow_pickle=False)


def check(a, b, eps=1e-7):
    np.testing.assert_allclose(a, b, atol=eps, rtol=0, equal_nan=True)


def stamps(values):
    return pd.to_datetime(values, utc=True).astype('datetime64[ns, UTC]').astype('int64').to_numpy()


def raw():
    """Vía independiente. Comprueba identidad y reconstruye ticks con columnas de texto."""
    manifest = json.loads(content(R05, 'manifest_entrada.json'))
    q = json.loads(content(R05, 'cuarentena_fija.json'))
    chunks = []
    times = []
    rows = 0
    for y in range(2016, 2025):
        if y == 2019:
            data = path('EURUSD_M1_2019(1).csv').read_bytes()
        else:
            z = 'EURUSD_M1_2016_2018.zip' if y < 2019 else 'EURUSD_M1_2020_2024.zip'
            data = content(z, f'EURUSD_M1_{y}.csv')
        meta = manifest[str(y)]
        assert len(data) == meta['bytes'] and hashlib.sha256(data).hexdigest() == meta['sha256']
        lines = data.splitlines()
        assert len(lines)-1 == meta['filas']
        rows += len(lines)-1
        drops = []
        for i, rec in q.get(str(y), {}).items():
            assert hashlib.sha256(lines[int(i)-1]).hexdigest() == rec['sha256']
            drops.append(int(i)-1)
        del lines
        d = pd.read_csv(io.BytesIO(data), header=None, skiprows=[0]+drops, dtype=str,
                        usecols=list(range(9)), keep_default_na=False)
        assert len(d) == meta['filas']-len(drops)
        dt = pd.to_datetime(d[0], format='%Y.%m.%d %H:%M:%S').dt.tz_localize('Europe/Helsinki')
        times.append(stamps(dt))
        v = np.column_stack([d[i].astype('int64')*100000+d[i+1].str.ljust(5,'0').astype('int64')
                             for i in (1,3,5,7)])
        o,h,l,c = v.T
        assert (l > 0).all() and (np.minimum(o,c) >= l).all() and (np.maximum(o,c) <= h).all()
        chunks.append(v)
    t = np.concatenate(times)
    assert np.all(np.diff(t)>0) and (t%MIN == 0).all()
    print('M1 originales, utilizables, cuarentena', rows, len(t), rows-len(t))
    return t, np.concatenate(chunks)



def threshold(ref):
    """Primer tick cuyo percentil M histórico llega a 80, sin conocer el máximo futuro."""
    sorted_f = np.sort(np.asarray(ref))
    def high(t):
        return 100*((sorted_f<t).sum()+.5*(sorted_f==t).sum()+.5) >= 80*253
    t = int(sorted_f[201])
    if not high(t):
        t += 1
    assert high(t) and not high(t-1)
    return t


def first_hit(a, sign, goal):
    """Banda de éxito. El límite relativo inclusivo se viola al exceder 20%."""
    b = sign*(a-a[0,0])
    fav = b.max(axis=1)
    adv = -b.min(axis=1)
    hits = np.flatnonzero(fav>=goal)
    if not len(hits):
        return 0,0
    i = hits[0]
    if 5*max(-b[i,0],adv[:i].max(initial=0))>goal:
        return 0,0
    if b[i,0]>=goal or 5*adv[i]<=goal:
        return 1,1
    return 0,1


def test_hit():
    path = np.array([[0,3,-2,2],[2,10,-3,-2]])
    assert first_hit(path,1,10)==(0,1)
    assert first_hit(-path,-1,10)==(0,1)
    assert first_hit(path[::-1].copy()*0,1,10)==(0,0)
    assert first_hit(np.array([[0,4,-2,4],[4,10,1,3],[3,5,-10,-6]]),1,10)==(1,1)
    assert first_hit(np.array([[0,4,-3,1],[1,10,1,5]]),1,10)==(0,0)
    assert first_hit(np.array([[0,4,-2,1],[10,10,-6,0]]),1,10)==(1,1)
    assert first_hit(np.array([[0,4,-2,1],[-3,10,-6,0]]),1,10)==(0,0)


def labels(t, x, z):
    v = csv(V31, 'calificaciones_V31_consolidadas_2016_2024.csv')
    g = csv(R05, 'agenda_verificada.csv')
    start, end = stamps(g.inicio_utc), stamps(g.fin_utc)
    assert len(v) == len(g) == 11740
    assert np.array_equal(start,stamps(v.inicio_utc)) and np.array_equal(end,stamps(v.fin_utc))
    assert (start[1:] >= end[:-1]).all() and (g.fase == v.fase).all()
    first, last = t.searchsorted(start), t.searchsorted(end)
    assert np.array_equal(last-first,g.n) and np.array_equal(end-start,g.duracion_min*MIN)
    state = np.where(last-first==g.duracion_min,'COMPLETA',np.where(last==first,'SIN_FILAS','INCOMPLETA'))
    assert (state==v.estado).all() and (state==g.estado).all()
    ix = np.flatnonzero(state=='COMPLETA')
    assert np.array_equal(ix,z.row_id) and np.array_equal(start[ix],z.start)
    assert np.array_equal(end[ix],z.end) and np.array_equal(g.fase.iloc[ix],z.phase)
    assert np.array_equal(g.duracion_min.iloc[ix],z.duration)
    print('Cobertura', v.estado.value_counts().to_dict())
    hist = defaultdict(lambda:deque(maxlen=252))
    scores = np.full(len(g),np.nan)
    ordered = []
    first_order = []
    diffs = np.zeros(3,dtype=int)
    for j,i in enumerate(ix):
        a = x[first[i]:last[i]]
        o = a[0,0]
        u, d = a[:,1].max()-o, o-a[:,2].min()
        row = v.iloc[i]
        assert (u,d) == (round(10*z.up.iat[j]),round(10*z.down.iat[j]))
        assert u+d==round(10*z.R.iat[j]) and o==round(1e5*row.precio_referencia)
        assert a[-1,3]-o==round(10*z.phase_net.iat[j])
        if u==d:
            assert row.estado_V31=='SIN_DIRECCION_DOMINANTE'
            continue
        side = 1 if u>d else -1
        assert row.direccion == ('ALCISTA' if side==1 else 'BAJISTA')
        f = max(u,d)
        b = side*(a-o)
        k = np.flatnonzero(b.max(axis=1)==f)[0]
        pre0 = max(0, -b[:k].min(initial=0), -b[k,0])
        pre1 = pre0 if b[k,0]==f else max(pre0,-b[k].min())
        post0 = max(0,-b[k+1:].min(initial=0),-b[k,3])
        post1 = max(post0,-b[k].min())
        if b[k,0]==f:
            post0 = post1
        assert (f,k+1,pre0,pre1,post0,post1) == (round(10*row.F_pips),row.vela_pico,
                round(10*row.A_pre_inf_pips),round(10*row.A_pre_sup_pips),
                round(10*row.A_post_inf_pips),round(10*row.A_post_sup_pips))
        diffs += [pre0!=pre1,post0!=post1,pre0!=pre1 and post0!=post1]
        ref = hist[row.fase,row.duracion_min]
        if len(ref)==252:
            r = np.asarray(ref)
            m = 100*((r<f).sum()+0.5*(r==f).sum()+0.5)/253
            assert abs(m-row.M_verificado)<1e-6
            if 5*pre1<=f:
                scores[i] = m/(1+(pre1+0.25*post1)/f)
                assert row.estado_V31=='VALIDA'
            else:
                assert 5*pre0>f and row.estado_V31=='RECHAZADA_ADVERSIDAD_PREVIA'
            goal = threshold(ref)
            assert (f>=goal)==(m>=80)
            u0,u1 = first_hit(a,1,goal)
            d0,d1 = first_hit(a,-1,goal)
            assert not (u0 and d0)
            zero = False
            for side0 in (1,-1):
                movement=side0*(a-o)
                ids=np.flatnonzero(movement.max(axis=1)>=goal)
                if len(ids):
                    j0=ids[0]
                    zero |= (movement[:j0].min(initial=0)>=0 and
                             (movement[j0,0]>=goal or movement[j0].min()>=0))
            assert not zero or u0 or d0
            first_order.append((goal/10,u0,u1,d0,d1,int(zero)))
            ordered.append(i)
        else:
            assert row.estado_V31=='SIN_HISTORIAL_W252'
        ref.append(f)
    check(scores,v.Q_valida,2e-6)
    print('Cotas diferentes previa, posterior, ambas',diffs)
    print('V3.1',v.estado_V31.value_counts().to_dict(),'Q>=60',sum(scores>=60))
    vv = v.iloc[ordered].copy()
    print('Referencias y ambigüedad de nota al corte 60',len(vv),
          sum((vv.Q_valida<60)&(vv.Q_sup_diagnostica>=60)))
    vv[['goal','lo_up','hi_up','lo_dn','hi_dn','zero']] = np.asarray(first_order)
    return vv


def atr(t, x, z):
    """ATR14 M15 por recurrencia escalar, reinicio tras hueco."""
    pos = np.flatnonzero(t%(15*MIN)==0)
    pos = pos[pos+14<len(t)]
    pos = pos[t[pos+14]==t[pos]+14*MIN]
    blocks = x[pos[:,None]+np.arange(15)]
    h,l = blocks[:,:,1].max(1),blocks[:,:,2].min(1)
    out = np.full(len(pos),np.nan)
    for i,j in enumerate(pos):
        if i==0 or t[pos[i-1]]+15*MIN!=t[j]:
            count,total=0,0
        prev = x[j-1,3] if count else x[j,0]
        tr = (max(h[i],prev)-min(l[i],prev))/10
        count += 1
        if count<=14:
            total += tr
            if count==14:
                out[i] = total/14
        else:
            out[i]=(out[i-1]*13+tr)/14
    good = np.isfinite(out)&(out>0)
    ends = t[pos[good]]+15*MIN
    k = ends.searchsorted(z.start,side='right')-1
    check(z.ATR_anchor,np.where(k>=0,out[good][k],np.nan))
    assert np.array_equal(z.ATR_anchor_end,np.where(k>=0,ends[k],-1))
    check(z.ATR_anchor_age,np.where(k>=0,(z.start-ends[k])/MIN,np.nan))
    check(z.R_ATR,z.R/z.ATR_anchor)
    print('Anclas ATR14 verificadas',sum(k>=0))


def tensors(z):
    """Limita el uso analítico del paquete mixto al prefijo histórico."""
    e = z[z.eligible]
    s = csv(M15,'muestras.csv',nrows=len(e))
    assert s.year.max()==2024 and len(s)==11237
    assert s.phase.tolist()==e.phase.tolist()
    for k in ['year','row_id','start','end','duration','high_R']:
        assert np.array_equal(s[k],e[k])
    for k in ['R','R_ATR','ref_q80','ATR_anchor']:
        check(s[k],e[k])
    assert np.array_equal(s.phase_index,e.index)
    for j in (1,2,3):
        assert (s[f'prev{j}_phase_index']==s.phase_index-j).all()
    with arrays(M15,'contexto.npz') as a:
        assert np.array_equal(a['row_id'][:len(e)],e.row_id)
        keys = a['c122_features'].tolist()
        assert keys==json.loads(content(R07,'features.json'))['XGB']
        assert len(set(keys))==122 and not set(keys)&{'up','down','R','R_ATR','high_R','rank_R'}
        for k,c in [('x','features'),('c122','c122_features')]:
            m = a[k][:len(e)]
            check(m, e[a[c].tolist()].to_numpy().astype(m.dtype), 1e-6)
            print(k,m.shape,'fracción ausente',round(np.isnan(m).mean(),6))
    f = csv(R06,'custodia_fuentes.csv.gz')
    assert np.array_equal(f.row_id,z.row_id) and (f.iloc[:,1:].to_numpy()<=z.start.to_numpy()[:,None]).all()
    assert (z[['ATR_anchor_end']+[f'i{i}_source_end' for i in (5,15,30,60)]].to_numpy()
            <=z.start.to_numpy()[:,None]).all()
    print('Saltos de fase, anclas antiguas y edad máxima (min)',sum(e.p1_scheduled_distance>1),
          sum(e.ATR_anchor_age>0),e.ATR_anchor_age.max())
    for tf in [5,15,30,60]:
        with arrays(M15 if tf==15 else MULTI,f'M{tf}_fases.npz') as a:
            off = a['offsets'][:len(z)+1]
            ends = a['end_ns'][:off[-1]]
            xx = a['x'][:off[-1]]
            assert xx.shape==(len(ends),28) and off[0]==0
            assert np.array_equal(np.diff(off)*tf,z.duration)
            assert np.array_equal(ends[off[1:]-1],z.end)
            k = np.repeat(np.arange(len(z)),np.diff(off))
            assert np.array_equal(ends,z.start.to_numpy()[k]+(np.arange(len(k))-off[k]+1)*tf*MIN)
            assert (ends[off[s.phase_index]-1]<=s.start).all()
            check(np.maximum.reduceat(xx[:,1],off[:-1]),z.up,0.0001)
            check(np.minimum.reduceat(xx[:,2],off[:-1]),-z.down,0.0001)
            check(xx[off[1:]-1,3],z.phase_net,0.0001)
            print('M',tf,len(ends),'velas, ausencias 11 indicadores (%)',
                  round(np.isnan(xx[:,9:20]).mean()*100,4),'ATR14 (%)',
                  round(np.isnan(xx[:,9]).mean()*100,4))


def ranges(z):
    groups = defaultdict(lambda: deque(maxlen=252))
    atr_base = []
    for i, r in enumerate(z.itertuples()):
        g = groups[r.phase,r.duration]
        assert (len(g)>=40 and r.ATR_anchor>0)==r.eligible
        if r.eligible:
            v = np.asarray(g)
            p50,p80 = np.quantile(v[:,0],[.5,.8])
            assert abs(p50-r.ref_med)<1e-7 and abs(p80-r.ref_q80)<1e-7
            assert (r.R>=p80)==r.high_R
            if r.year>=2020:
                atr_base.append(r.ATR_anchor*np.nanmedian(v[:,1]))
        g.append([r.R,r.R_ATR])
    e = z[z.eligible].copy()
    d = csv(R07,'predicciones_2020_2024.csv.gz')
    assert len(d)==6449 and d.row_id.is_unique
    test = e[e.year>=2020]
    for k in ['row_id','phase','start','end','high_R','year']:
        assert np.array_equal(test[k],d[k])
    for k in ['R','ref_q80','R_ATR','ATR_anchor']:
        check(test[k],d[k])
    check(atr_base,d.BASE_ATR)
    refs = csv(M15,'referencias_2024.csv')
    check(d.loc[d.year==2024,refs.columns],refs)
    models = ['XGB','LightGBM','CatBoost','RandomForest','ElasticNet','SVR','HAR_adaptado']
    check(d[models].mean(axis=1),d.ENS_media)
    frames = []
    for year in YEARS:
        tr = e[e.year<year].copy()
        te = e[e.year==year].copy()
        assert tr.end.max()<=te.start.min()
        key = ['phase','duration']
        hist = tr.groupby(key)
        te['CAL'] = hist.R.median().reindex(pd.MultiIndex.from_frame(te[key])).to_numpy()
        assert te.CAL.notna().all()
        def features(u):
            return np.log(u[['ATR_anchor','ref_med']].to_numpy())
        X = features(tr)
        y = np.log(tr.R.to_numpy())
        av = hist[['ATR_anchor','ref_med','R']].transform(lambda a: np.log(a).mean())
        beta = np.linalg.lstsq(X-av.iloc[:,:2].to_numpy(), y-av.R.to_numpy(),rcond=None)[0]
        means = av.assign(phase=tr.phase,duration=tr.duration).groupby(key).first()
        base = means.reindex(pd.MultiIndex.from_frame(te[key]))
        te['LOG'] = np.exp(base.R.to_numpy()+(features(te)-base.iloc[:,:2].to_numpy())@beta)
        limits = hist.ATR_anchor.quantile([1/3,2/3]).unstack().reindex(pd.MultiIndex.from_frame(te[key]))
        te['tercil'] = (te.ATR_anchor.to_numpy()[:,None]>limits.to_numpy()).sum(axis=1)+1
        frames.append(te[['row_id','duration','CAL','LOG','tercil','ref_med','ATR_anchor_age']])
    d = d.merge(pd.concat(frames),on='row_id',validate='one_to_one')
    assert len(d)==6449 and d.start.is_monotonic_increasing
    assert np.isfinite(d[['CAL','LOG','ref_med']]).all().all()
    p = pd.concat([csv(R05,f'pred_{y}.csv.gz') for y in YEARS])
    assert np.array_equal(d.row_id,p.row_id)
    d['direct'] = p.prob_P80.to_numpy()
    d['analogo'] = p.ALL_P3_ATRtarget.to_numpy()
    return d


def blocks(year,start,loss,length=4):
    """IC descriptivo circular por semanas dentro de año. Una fila por objetivo."""
    rng = np.random.default_rng(19067)
    a = np.asarray(loss)
    samples = np.zeros((5000,a.shape[1]+1))
    for y in YEARS:
        keep = year==y
        week = (start[keep]//(1440*MIN)+3)//7
        w = np.asarray(week-week.min(),int)
        n = w.max()+1
        sums = np.zeros((n,a.shape[1]+1))
        np.add.at(sums,w,np.column_stack([a[keep],np.ones(len(w))]))
        j = rng.integers(0,n,(5000,(n+length-1)//length))
        idx = ((j[:,:,None]+np.arange(length))%n).reshape(5000,-1)[:,:n]
        samples += sums[idx].sum(axis=1)
    dist = samples[:,:-1]/samples[:,[-1]]
    return np.column_stack([a.mean(axis=0),np.quantile(dist,[.025,.975],axis=0).T])


def metrics(g,name):
    y, yh = g.R.to_numpy(),g[name].to_numpy()
    err = yh-y
    score = yh/g.ref_q80.to_numpy()
    return [np.mean(abs(err)), np.sqrt(np.mean(err**2)),1-np.mean(err**2)/np.var(y),
            auc(g.high_R,score),ap(g.high_R,score),np.mean(abs(err)<=10),np.mean(err)]


def compare(d):
    cols = ['mae','rmse','r2','auc_P80','ap_P80','within10','bias']
    prior = csv(R07,'metricas.csv')
    for r in prior.itertuples():
        g = d if r.period=='ALL' else d[d.year==int(r.period)]
        check(metrics(g,r.model),[getattr(r,k) for k in cols],2e-7)
    assert len(prior) == 84
    print('R07 filas de métricas verificadas', len(prior))
    names = ['CAL','ref_med','BASE_ATR','LOG','XGB_R06','XGB','CatBoost','ENS_media']
    for label,g in [('2020-24',d),('2024',d[d.year==2024])]:
        print(label)
        print(pd.DataFrame([metrics(g,m) for m in names],columns=cols,index=names).round(5).to_string())
        print('P80 por clasificador R05, AUC, AP, Brier y p media',
              np.round([auc(g.high_R,g.direct),ap(g.high_R,g.direct),
                        np.mean((g.high_R-g.direct)**2),g.direct.mean()],5))
        print('P80 por regresión R05, AUC y AP',np.round(metrics(g,'analogo')[3:5],5))
    for key in ['year','phase','tercil',['year','phase'],['year','phase','duration']]:
        rows = []
        for value,g in d.groupby(key):
            vals = [len(g),g.high_R.sum(),g.high_R.mean()]
            vals += [abs(g[m]-g.R).mean() for m in ['CAL','ref_med','BASE_ATR','LOG','ENS_media']]
            for m in ['BASE_ATR','LOG','ENS_media']:
                vals+=metrics(g,m)[3:5] if g.high_R.nunique()==2 else [np.nan,np.nan]
            rows.append(vals)
        v = pd.DataFrame(rows,index=list(d.groupby(key).groups),
                         columns=['n','pos','prev','CAL','med','ATR','LOG','ENS','AUC_ATR','AP_ATR',
                                  'AUC_LOG','AP_LOG','AUC_ENS','AP_ENS'])
        if isinstance(key,str):
            print(key,v.round(4).to_string(),sep='\n')
        print('Media entre grupos',key,len(v),'grupos con ambas clases',v.AUC_ENS.count())
        print(v.mean().round(5).to_dict())
    pairs = [('LOG','CAL'),('ENS_media','CAL'),('ENS_media','ref_med'),
             ('ENS_media','BASE_ATR'),('ENS_media','LOG'),('ENS_media','CatBoost'),
             ('XGB','XGB_R06'),('ENS_media','XGB_R06')]
    loss = np.column_stack([abs(d[m]-d.R)-abs(d[r]-d.R) for m,r in pairs])
    for L in [1,4,8]:
        print('Diferencias de MAE, semanas',L)
        for p,res in zip(pairs,blocks(d.year.to_numpy(),d.start.to_numpy(),loss,L)):
            print(*p,res.round(5))
    g25 = d.assign(diff=abs(d.ENS_media-d.R)-abs(d.BASE_ATR-d.R)).groupby(['year','phase']).mean(numeric_only=True)['diff']
    print('Grupos año-fase mejora ENS vs ATR', sum(g25<0), 'de', len(g25))
    print(g25.unstack().round(4).to_string())
    print('Rango real según P80 y errores ENS')
    for k,g in d.groupby('high_R'):
        print(k,len(g),np.round([g.R.median(),(g.ENS_media-g.R).mean(),abs(g.ENS_media-g.R).mean()],4))
    for label,g in [('todo',d),('2024',d[d.year==2024])]:
        print('Diagnóstico',label,'AUC, AP del umbral inverso',
              np.round([auc(g.high_R,1/g.ref_q80),ap(g.high_R,1/g.ref_q80)],4))
        print('Antigüedad del ancla, MAE de ATR, LOG y ENS por grupo')
        for k,u in g.groupby(g.ATR_anchor_age>0):
            print(k,len(u), np.round([abs(u[m]-u.R).mean() for m in ['BASE_ATR','LOG','ENS_media']],4))


def matched(v):
    """Controles sobre las mismas ventanas, fases y reglas de ajuste de etapa 1."""
    m = csv(MAG,'datos_magnitud.csv').sort_values('inicio_utc')
    cols = json.loads(content(MAG,'config_B.json'))['columns']['1']
    assert len(cols)==62
    v = v.set_index('inicio_utc').loc[m.inicio_utc].reset_index()
    check(m.M,v.M_verificado,1e-6)
    check(m.F_pips,v.F_pips)
    check(m.target,v.Q_valida.ge(60))
    assert len(m)==9204 and m.inicio_utc.is_unique and m.year.max()==2024
    y = m.year.to_numpy()
    start,end = stamps(m.inicio_utc),stamps(m.fin_utc)
    target = pd.DataFrame(dict(M80=v.M_verificado.ge(80),Q60=v.Q_valida.ge(60),
                           G=v.estado_V31.eq('VALIDA'),UP=v.direccion.eq('ALCISTA'),
                           POST=v.A_post_sup_pips.gt(0),
                           ANY=(v.lo_up+v.lo_dn).gt(0),UP_T=v.lo_up,DN_T=v.lo_dn,
                           OPT=(v.hi_up+v.hi_dn).gt(0))).astype(int)
    check(target.M80,m.high_M80)
    print('Diagnóstico posterior, inciertas en desarrollo',sum((y>=2020)&v.orden_post_verificado.eq('INCIERTO')))
    te = y>=2020
    assert te.sum()==6185
    saved = {}
    for label in target:
        true = target[label].to_numpy()
        score,base = np.zeros(len(m)),np.zeros(len(m))
        for yr in YEARS:
            a,b = y<yr,y==yr
            assert end[a].max()<=start[b].min()
            mod=make_pipeline(StandardScaler(),LogisticRegression(C=.2,max_iter=1000,random_state=42))
            mod.fit(m.loc[a,cols],true[a])
            score[b]=mod.predict_proba(m.loc[b,cols])[:,1]
            rates = pd.Series(true[a]).groupby(m.fase.to_numpy()[a]).mean()
            base[b]=m.loc[b,'fase'].map(rates).to_numpy()
        if label in ('M80','G'):
            old = csv(MAG if label=='M80' else ADV,
                      'predicciones_B.csv' if label=='M80' else 'predicciones_G.csv')
            old = old[old.model=='LINEAL_p1'].set_index('inicio_utc').loc[m.loc[te,'inicio_utc']]
            check(old.target,true[te])
            check(old.score.to_numpy(), score[te], 1e-9)
            print('Máxima diferencia vs score guardado',label,abs(old.score.to_numpy()-score[te]).max())
        u,p,q=true[te],score[te],base[te]
        ay = np.array([[auc(u[k],p[k]),ap(u[k],p[k]),u[k].mean(),auc(u[k],q[k]),ap(u[k],q[k])]
                        for k in [y[te]==yr for yr in YEARS]])
        loss = (u-p)**2-(u-q)**2
        print(label,'n+, AUC/AP/prevalencia/AUCref/APref macro, AUC anuales',
              u.sum(),ay.mean(axis=0).round(6),ay[:,0].round(4))
        print('Brier, Brierref, delta e IC95% 4 semanas',np.mean((u-p)**2).round(6),
              np.mean((u-q)**2).round(6),blocks(y[te],start[te],loss[:,None])[0].round(6))


        if label in ('M80','ANY','UP_T','DN_T','POST'):
            saved[label]=p.copy()
    print('Objetivo histórico por fase y duración, T en pips')
    test = v.loc[te].copy()
    assert len(test) == 6185
    print(test.groupby('fase').goal.agg(['size','median','min','max']).to_string())
    print('Primer alcance conservador/posible, intersección con Q60, total')
    hit = target.M80.to_numpy()[te].astype(bool)
    clean = target.ANY.to_numpy()[te].astype(bool)
    print(int(clean.sum()),int((test.hi_up.gt(0)|test.hi_dn.gt(0)).sum()),sum(clean & target.Q60.to_numpy()[te].astype(bool)),int(target.Q60.to_numpy()[te].sum()))
    print('Frecuencia con M80',hit.sum(),'y sin adversidad (cota segura)',test.zero.sum())
    assert not np.any(clean & ~hit)
    assert hit.sum() == 1281 and clean.sum() == 852
    year = y[te]
    def macro(y0,s,sel):
        return np.mean([(auc(y0[k],s[k]),ap(y0[k],s[k]),np.mean(y0[k]))
                        for k in [(year==yr)&sel for yr in YEARS]],axis=0)
    for lab in ('M80','ANY'):
        for sel in [np.ones(len(test),bool),hit]:
            print('AUC, AP, prev. del evento limpio por',lab,'n',sel.sum(),macro(clean,saved[lab],sel).round(5))
    lhs = saved['UP_T']+saved['DN_T']
    print('Suma de probabilidades por lado >1',sum(lhs>1))
    print('AUC AP prev. lado alcista entre limpios, según razón de probabilidades pronosticadas',
          macro(target.UP_T.to_numpy()[te],saved['UP_T']/lhs,clean).round(5))

    # Diagnóstico, sin cambiar las etiquetas consolidadas.
    qmask=target.Q60.to_numpy()[te].astype(bool)
    print('Q60 sin alcance, Q60 con alcance sin limpieza segura, limpios sin Q60',
          sum(qmask & ~hit),sum(qmask & hit & ~clean),sum(clean & ~qmask))
    print('Limpios sin nota por veto, por nota baja',
          sum(clean & ~qmask & test.estado_V31.ne('VALIDA').to_numpy()),
          sum(clean & ~qmask & test.estado_V31.eq('VALIDA').to_numpy()))
    cond,rate = np.zeros(len(m)),np.zeros(len(m))
    for yr in YEARS:
        a = (y<yr)&target.M80.to_numpy().astype(bool)
        b = y==yr
        assert end[a].max()<=start[b].min()
        mod = make_pipeline(StandardScaler(),LogisticRegression(C=.2,max_iter=1000,random_state=42))
        mod.fit(m.loc[a,cols],target.ANY.to_numpy()[a])
        # Al pronosticar no se filtra por alcance futuro.
        cond[b] = mod.predict_proba(m.loc[b,cols])[:,1]
        rate[b] = target.ANY.to_numpy()[a].mean()
        print(yr,'n ajuste condicional, frecuencia histórica, n test, alcances, limpios',
              sum(a),round(rate[b][0],4),sum(b),target.M80.to_numpy()[b].sum(),target.ANY.to_numpy()[b].sum())
    cond,rate=cond[te],rate[te]
    print('AUC/AP condicional entre alcances realizados', macro(clean,cond,hit).round(6))
    print('Brier condicional, frecuencia sobre alcances',
          np.round([np.mean((clean[hit]-p[hit])**2) for p in [cond,rate]],6))
    scaled = saved['M80']*rate
    joint = saved['M80']*cond
    print('Producto con frecuencia constante, producto con regresión, regresión directa')
    losses = []
    for pred in (scaled,joint,saved['ANY']):
        loss = (clean-pred)**2
        print(macro(clean,pred,np.ones(len(clean),bool)).round(6),
              'Brier',round(loss.mean(),7),'media prevista',round(pred.mean(),6))
        losses.append(loss)
    print('Diferencias Brier producto-variable menos fijo, directo menos fijo, variable menos directo')
    delta = np.column_stack([losses[1]-losses[0],losses[2]-losses[0],losses[1]-losses[2]])
    print(blocks(year,start[te],delta).round(7))
    print('Diferencia Brier condicional entre alcances, variable menos frecuencia')
    print(blocks(year[hit],start[te][hit],((clean-cond)**2-(clean-rate)**2)[hit,None]).round(7))


def main():
    if not __debug__:
        raise RuntimeError('Ejecutar sin -O para habilitar los controles')
    print(platform.python_version(), np.__version__,pd.__version__,sklearn.__version__)
    test_hit()
    t,x = raw()
    z = csv(R06,'datos.csv.gz')
    assert len(z)==11637 and z.year.between(2016,2024).all()
    assert len(z[z.eligible & (z.year<=2022)])==8644 and len(z[z.eligible & (z.year==2023)])==1292
    v = labels(t,x,z)
    atr(t,x,z)
    tensors(z)
    compare(ranges(z))
    matched(v)
    print('FIN. Controles reproducidos en histórico 2016–2024.')


if __name__=='__main__':
    main()
