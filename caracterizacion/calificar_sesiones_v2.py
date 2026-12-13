"""V2 descriptiva: magnitud y forma acotada, sin nota global."""
import argparse,csv,hashlib,json,shutil,tempfile
from bisect import bisect_left,bisect_right
from collections import defaultdict
from datetime import date,datetime,timezone
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
H=(5,10,15,30,60,120,540)
CAMPOS=['d','m','k_den','signo','longitud','longitud_min_ohlc','m_inf','m_sup']
HASH='77f41f977529ed9636dca7e630cdb4b9d6dd2517710bb0ccdde26f943448ec15'
ZONAS={'Tokio':('Asia/Tokyo',9),'Londres':('Europe/London',8),'Nueva York':('America/New_York',8)}

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def forma(d,m):
    den=np.where(d>0,d+m,1)
    if np.any(den<=0) or np.any(den>2**26): raise ValueError('Denominador fuera del dominio exacto')
    # Los racionales distintos de este dominio distan al menos 2**-52.
    # float64 separa los valores; los centrales se recuperan exactamente.
    u=d/den; n=len(d); mid=((n-1)//2,n//2)
    i,j=np.argpartition(u,mid)[list(mid)]
    return (Fraction(int(d[i]),int(den[i]))+Fraction(int(d[j]),int(den[j])))/2,u

def medir(v,h):
    if v.shape!=(541-h,8) or v.dtype.kind!='i': raise ValueError('Matriz inválida')
    d,m,kd,s,L,Lmin,mi,ms=v.T.astype(np.int64,copy=False); nz=d>0
    if (np.any(d<0) or np.any(d>2**25) or np.any(d>L) or np.any(L>Lmin) or np.any(L<0)
        or np.any(~np.isin(s,[-1,0,1])) or np.any((s!=0)!=nz)
        or np.any(m[nz]<0) or np.any(m[nz]>mi[nz]) or np.any(mi[nz]>ms[nz])
        or any(np.any(x[~nz]!=-1) for x in (m,mi,ms)) or np.any(kd[~nz]!=0)
        or np.any(kd[nz]<=0) or np.any(kd[nz]>d[nz]**2) or np.any(h*kd[nz]<d[nz]**2)):
        raise ValueError('Invariante geométrica inválida')
    lo,ul=forma(d,ms); hi,uh=forma(d,mi); uc,u=forma(d,m)
    if not 0<=lo<=hi<=uc<=1: raise ValueError('Cotas inválidas')
    D=np.median(d); k=np.divide(d.astype(float)**2,kd,out=np.zeros(len(d)),where=nz)
    e=np.divide(d,L,out=np.zeros(len(d)),where=L>0)
    emin=np.divide(d,Lmin,out=np.zeros(len(d)),where=Lmin>0)
    def med(a): return float(np.median(a)) if len(a) else None
    def q(a,p): return float(np.quantile(a,p))
    soporte=sum(int(x)>0 and int(x)>=D and int(x)*lo.denominator>=lo.numerator*(int(x)+int(y)) for x,y in zip(d,ms))/len(d)
    return dict(n=len(d),D_pips=float(D)/10,D_p25_pips=q(d,.25)/10,D_p75_pips=q(d,.75)/10,D_max_pips=float(d.max())/10,
        U_inf=lo,U_sup=hi,U_cierres=uc,U_inf_p25=q(ul,.25),U_inf_p75=q(ul,.75),U_sup_p25=q(uh,.25),U_sup_p75=q(uh,.75),
        masa_cero=float(np.mean(~nz)),soporte_conjunto=soporte,m_inf_mediana_pips=med(mi[nz]/10),m_sup_mediana_pips=med(ms[nz]/10),
        m_cierres_mediana_pips=med(m[nz]/10),k_mediana=med(k[nz]),eficiencia_cierres_mediana=med(e[nz]),eficiencia_cota_sup_mediana=med(emin[nz]),
        inicios_alcistas=int((s==1).sum()),inicios_bajistas=int((s==-1).sum()),apertura_d_pips=float(d[0])/10,apertura_signo=int(s[0]),
        apertura_U_inf=float(ul[0]),apertura_U_sup=float(uh[0]),apertura_U_cierres=float(u[0]),
        apertura_m_inf_pips=float(mi[0])/10 if nz[0] else None,apertura_m_sup_pips=float(ms[0])/10 if nz[0] else None,apertura_k=float(k[0]) if nz[0] else None)

def rango(x,ref):
    if not ref: raise ValueError('Referencia vacía')
    l,r=bisect_left(ref,x),bisect_right(ref,x)
    return 50*(l+r)/len(ref),r-l

def domina(a,b):
    return a['D_pips']>=b['D_pips'] and a['U_inf']>=b['U_sup'] and (a['D_pips']>b['D_pips'] or a['U_inf']>b['U_sup'])

def calibrar(rows):
    grupos=defaultdict(list)
    for r in rows: grupos[r['sesion'],r['h']].append(r)
    for g in grupos.values():
        ref=[r for r in g if r['fecha'][:4]<='2019']
        D=sorted(r['D_pips'] for r in ref); lo=sorted(r['U_inf'] for r in ref); hi=sorted(r['U_sup'] for r in ref)
        for r in g:
            r['p_D'],r['empates_D']=rango(r['D_pips'],D)
            r['p_fino_inf'],r['empates_fino_inf']=rango(r['U_inf'],hi)
            r['p_fino_sup'],r['empates_fino_sup']=rango(r['U_sup'],lo)
            if r['p_fino_inf']>r['p_fino_sup']: raise ValueError('Percentiles incoherentes')
            r['n_ref']=len(ref)
        for r in g:
            for k in ('U_inf','U_sup','U_cierres'):
                r[k+'_exacto']=str(r[k]);r[k]=float(r[k])
    return rows

def calcular(perfiles,caracterizadas):
    mp=perfiles/'manifiesto.json'; man=json.loads(mp.read_text(encoding='utf-8'))
    if man['periodo']!='2016–2024' or man['sha256_prefijo']!=HASH or man['campos_npz']!=CAMPOS or man['horizontes']!=list(H) or man['sesiones']!=6998:
        raise ValueError('Manifiesto incompatible')
    origen={}
    with caracterizadas.open(encoding='utf-8',newline='') as f:
        for r in csv.DictReader(f):
            key=(r['fecha'],r['sesion']); day=date.fromisoformat(key[0]); zona,hora=ZONAS[key[1]]
            t=datetime(day.year,day.month,day.day,hora,tzinfo=ZoneInfo(zona)).astimezone(timezone.utc)
            if key in origen or not 2016<=day.year<=2024 or day.weekday()>=5 or r['velas']!='540' or datetime.fromisoformat(r['apertura_utc'])!=t: raise ValueError('Clave o calendario inválido')
            origen[key]=r
    rows=[]; ids=set(); hashes={'manifiesto.json':sha(mp),'sesiones_caracterizadas.csv':sha(caracterizadas)}
    for y in range(2016,2025):
        path=perfiles/f'ventanas_{y}.npz'; hashes[path.name]=sha(path)
        with np.load(path,allow_pickle=False) as z:
            keys=[tuple(map(str,k)) for k in z['ids']]
            if len(set(keys))!=len(keys) or ids.intersection(keys) or any(k not in origen or int(k[0][:4])!=y for k in keys): raise ValueError('IDs inválidos')
            ids.update(keys)
            for h in H:
                V=z[f'h{h}']
                if V.shape!=(len(keys),541-h,8): raise ValueError('Dimensiones inválidas')
                for key,v in zip(keys,V):
                    r=medir(v,h); o=origen[key]
                    esperado=float(o[f'ventana_{h}m_mediana_pips']) if h!=540 else float(o['desplazamiento_abs_pips'])
                    if abs(r['D_pips']-esperado)>1e-9: raise ValueError(f'Magnitud distinta: {key}, {h}')
                    rows.append(dict(fecha=key[0],sesion=key[1],h=h,tipo='control' if h==540 else 'perfil',apertura_utc=o['apertura_utc'],
                        periodo='referencia' if y<=2019 else 'evaluacion_retrospectiva',**r))
        print(f'V2 {y}: {len(ids)} sesiones acumuladas',flush=True)
    if ids!=set(origen) or len(ids)!=man['sesiones'] or len(rows)!=len(ids)*len(H): raise ValueError('Cohorte incompleta')
    for h in H:
        if len(ids)*(541-h)!=man['ventanas_por_h'][str(h)]: raise ValueError('Conteo distinto')
    return calibrar(rows),hashes,man

def ejecutar(perfiles,caracterizadas,salida):
    if salida.exists(): raise FileExistsError(salida)
    salida.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.v2-',dir=salida.parent))
    try:
        rows,hashes,man=calcular(perfiles,caracterizadas); out=tmp/'perfil_v2.csv'
        with out.open('x',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        meta=dict(version='2.0-descriptiva',sesiones=man['sesiones'],filas=len(rows),perfiles=sum(r['h']!=540 for r in rows),controles=sum(r['h']==540 for r in rows),periodo=man['periodo'],referencia='2016–2019 por plaza y horizonte; retrospectiva',sha256_prefijo=HASH,zona=man['zona'],sello=man['sello'],entradas_sha256=hashes,salida_sha256=sha(out),numpy=np.__version__,notas=['Sin nota global, clases, entrenamiento ni datos reservados.','Cotas de forma: identificación parcial, no intervalos de confianza.','Hashes identifican derivados recibidos, no certifican proveedor ni datos originales.','Anexos horarios, fases disjuntas y validación predictiva pendientes.'])
        (tmp/'manifiesto_v2.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
        tmp.rename(salida);print(json.dumps(meta,ensure_ascii=False,indent=2))
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True);raise

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--perfiles',type=Path,required=True);p.add_argument('--caracterizadas',type=Path,required=True);p.add_argument('--salida',type=Path,required=True);a=p.parse_args()
    ejecutar(a.perfiles,a.caracterizadas,a.salida)

if __name__=='__main__': main()
