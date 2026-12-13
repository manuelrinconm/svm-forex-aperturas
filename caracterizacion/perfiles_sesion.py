"""Perfiles de potencial observable, v1. OHLC BID M1, 2016–2024.
No califica, no entrena, no simula órdenes. Requiere numpy.
"""
import argparse
import csv
import hashlib
import json
import shutil
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

from caracterizacion.auditar_datos import sesiones, INICIO, FIN, MINUTO
from caracterizacion.caracterizar_sesiones import leer_dias

HORIZONTES = (5, 10, 15, 30, 60, 120, 540)
CAMPOS = ("d", "m", "k_den", "signo", "longitud", "longitud_min_ohlc", "m_inf", "m_sup")


def ventanas(barras, h):
    """Una fila por inicio admisible. Precios enteros en décimas de pip.
    k = d**2 / k_den; m y cotas -1 si d=0. No se elige el mejor inicio.
    """
    b = np.asarray(barras, dtype=np.int64)
    n = len(b)
    if b.shape != (n, 4) or not 1 <= h <= n:
        raise ValueError("OHLC u horizonte incompatible")
    o, hi, lo, c = b.T
    if np.any(lo > np.minimum(o,c)) or np.any(hi < np.maximum(o,c)):
        raise ValueError("OHLC incoherente")
    x = np.r_[o[0], c]
    v = np.lib.stride_tricks.sliding_window_view(x, h+1)
    y = v - v[:, :1]
    d = np.abs(y[:, -1])
    s = np.sign(y[:, -1])
    z = s[:, None] * y
    pico = np.maximum.accumulate(z, axis=1)
    m = np.max(pico-z, axis=1)
    g = np.diff(np.minimum(pico, d[:, None]), axis=1)
    kden = np.sum(g*g, axis=1)
    L = np.sum(np.abs(np.diff(y, axis=1)), axis=1)
    # Longitud mínima compatible con las velas, incluida discontinuidad entre barras.
    lbar = np.abs(o-x[:-1])+2*(hi-lo)-np.abs(c-o)
    Lmin = np.lib.stride_tricks.sliding_window_view(lbar,h).sum(axis=1)
    a = s[:,None]*(np.lib.stride_tricks.sliding_window_view(o,h)-v[:,:1])
    u = s[:,None]*(np.lib.stride_tricks.sliding_window_view(hi,h)-v[:,:1])
    l = s[:,None]*(np.lib.stride_tricks.sliding_window_view(lo,h)-v[:,:1])
    U,B = np.maximum(u,l),np.minimum(u,l)
    K = np.maximum.accumulate(np.column_stack((np.zeros(len(v),dtype=np.int64),U)),axis=1)[:,:-1]
    mi = np.maximum.reduce([np.zeros(len(v),dtype=np.int64),np.max(K-B,axis=1),
        np.max(a-B,axis=1),np.max(U-z[:,1:],axis=1)])
    ms = np.maximum(mi,np.max(U-B,axis=1))
    nz = d>0
    if (np.any(L>Lmin) or np.any(d>L) or np.any(m[nz]>mi[nz])
        or np.any(mi[nz]>ms[nz]) or np.any(g<0) or np.any(g.sum(axis=1)!=d)
        or np.any(kden[nz]>d[nz]**2) or np.any(h*kden[nz]<d[nz]**2)):
        raise ValueError("Invariante geométrica incumplida")
    m[~nz]=mi[~nz]=ms[~nz]=-1
    return np.column_stack((d,m,kden,s,L,Lmin,mi,ms))


def aislar_prefijo(path,dest,meta):
    """Copia exactamente los bytes auditados; no lee OHLC del periodo reservado."""
    if meta["inicio"]!="2016-01-01" or meta["fin"]!="2024-12-31":
        raise ValueError("Auditoría requerida: 2016–2024")
    faltan=int(meta["bytes_prefijo"])
    sha=hashlib.sha256()
    with path.open("rb",buffering=0) as f,dest.open("wb") as out:
        while faltan:
            buf=f.read(min(faltan,1024*1024))
            if not buf: raise ValueError("Fuente truncada")
            out.write(buf)
            sha.update(buf)
            faltan-=len(buf)
    if sha.hexdigest()!=meta["sha256_prefijo"]:
        raise ValueError("Prefijo distinto al auditado")


def guardar_anio(dest,year,ids,datos):
    if not ids: return
    np.savez_compressed(dest/f"ventanas_{year}.npz",ids=np.asarray(ids),
        **{f"h{h}":np.stack(datos[h]) for h in HORIZONTES})


def cuantiles_enteros(x):
    # Cortes ilustrativos de soporte, no umbrales de calidad.
    if not len(x): raise ValueError("Sin observaciones de calibración")
    return sorted(set(int(v) for v in np.quantile(x,[.25,.5,.75],method="nearest")))


def rejillas(dest):
    """Rejilla común entre plazas, calculada solo con 2016–2019.
    Las distribuciones exactas quedan conservadas en NPZ.
    """
    archivos=sorted(dest.glob("ventanas_*.npz"))
    cal=[p for p in archivos if int(p.stem[-4:])<=2019]
    rej={}
    for h in HORIZONTES:
        ds=[]; ms=[]; ks=[]
        for p in cal:
            with np.load(p,allow_pickle=False) as f:
                a=f[f"h{h}"].reshape(-1,len(CAMPOS))
                a=a[a[:,0]>0]
                ds.append(a[:,0]); ms.append(a[:,1])
                ks.append(a[:,0].astype(float)**2/a[:,2])
        D=np.concatenate(ds); M=np.concatenate(ms); K=np.concatenate(ks)
        rej[h]={"d_ticks":cuantiles_enteros(D),"m_ticks":cuantiles_enteros(M),
                "k":sorted(set(float(v) for v in np.quantile(K,[.25,.5,.75],method="nearest")))}
    return archivos,rej


def fracciones_retroceso(mask, m, mi, ms, b):
    """Cotas de la trayectoria fina, no del perfil observado de cierres.
    m <= mi <= m_fino <= ms implica F_ms <= F_fino <= F_mi <= F_m.
    """
    p = float(np.mean(mask & (m <= b)))
    low = float(np.mean(mask & (ms <= b)))
    high = float(np.mean(mask & (mi <= b)))
    if not 0 <= low <= high <= p <= 1:
        raise ValueError("Cotas incoherentes: F_ms <= F_mi <= F_cierres")
    return p, low, high


def tabla_perfiles(dest):
    archivos,rej=rejillas(dest)
    resumen={}
    campos=["fecha","sesion","h","n","masa_cero","d_mediana_pips","m_mediana_pips","k_mediana",
            "a_pips","b_pips","r","fraccion","fraccion_cota_inf_ohlc","fraccion_cota_sup_ohlc"]
    with (dest/"perfiles_rejilla.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=campos);w.writeheader()
        for path in archivos:
            with np.load(path,allow_pickle=False) as z:
                ids=z["ids"]
                for h in HORIZONTES:
                    datos=z[f"h{h}"]
                    R=rej[h]
                    for (fecha,sesion),v in zip(ids,datos):
                        d,m,kden,sg,L,Lmin,mi,ms=v.T
                        nz=d>0
                        k=np.divide(d.astype(float)**2,kden,out=np.zeros(len(d)),where=nz)
                        base=dict(fecha=fecha,sesion=sesion,h=h,n=len(d),masa_cero=int((~nz).sum()),
                            d_mediana_pips=float(np.median(d))/10,
                            m_mediana_pips=float(np.median(m[nz]))/10 if nz.any() else None,
                            k_mediana=float(np.median(k[nz])) if nz.any() else None)
                        periodo="2016–2019" if fecha[:4]<="2019" else "2020–2024"
                        for a in R["d_ticks"]:
                            for b in R["m_ticks"]:
                                for r in sorted(set([1.0]+R["k"])):
                                    mask=(d>=a)&nz&(k>=r)
                                    p,low,high=fracciones_retroceso(mask,m,mi,ms,b)
                                    w.writerow(dict(base,a_pips=a/10,b_pips=b/10,r=r,fraccion=p,
                                        fraccion_cota_inf_ohlc=low,fraccion_cota_sup_ohlc=high))
                                    key=(periodo,str(sesion),h,a,b,r)
                                    acc=resumen.setdefault(key,[0,0.,0.,0.])
                                    acc[0]+=1;acc[1]+=p;acc[2]+=low;acc[3]+=high
    rows=[]
    for (periodo,s,h,a,b,r),(n,p,l,u) in sorted(resumen.items()):
        rows.append(dict(periodo=periodo,sesion=s,h=h,a_pips=a/10,b_pips=b/10,r=r,n=n,
            media_fraccion=p/n,media_cota_inf=l/n,media_cota_sup=u/n))
    with (dest/"comparacion_perfiles.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return rej


def ejecutar(path,auditoria,salida):
    """Publica solo un conjunto completo; no sobrescribe ejecuciones anteriores."""
    if salida.exists(): raise FileExistsError(f"Salida ya existe: {salida}; elija otra ruta")
    salida.parent.mkdir(parents=True,exist_ok=True)
    meta=json.loads((auditoria/"resumen_auditoria.json").read_text(encoding="utf-8"))["meta"]
    with (auditoria/"cobertura_sesiones.csv").open(encoding="utf-8",newline="") as f:
        esperadas={(r["fecha"],r["sesion"]) for r in csv.DictReader(f) if r["completa"]=="True"}
    agenda=sesiones(INICIO,FIN)
    tmp=Path(tempfile.mkdtemp(prefix=".perfiles-",dir=salida.parent))
    try:
        pref=tmp/"prefijo.csv"
        aislar_prefijo(path,pref,meta)
        year=None;ids=[];datos={h:[] for h in HORIZONTES};hechas=set();cnt=Counter()
        for dia,barras in leer_dias(pref,meta):
            if dia.year!=year:
                if year is not None: guardar_anio(tmp,year,ids,datos)
                year=dia.year;ids=[];datos={h:[] for h in HORIZONTES}
                print(f"Perfiles {year}...",flush=True)
            for s in agenda.get(dia,[]):
                key=(s["fecha"],s["sesion"])
                t=datetime.fromisoformat(s["apertura_utc"])
                bs=[barras.get(t+i*MINUTO) for i in range(540)]
                completa=all(v is not None for v in bs)
                if completa!=(key in esperadas): raise ValueError(f"Cobertura discrepante {key}")
                if not completa: continue
                ids.append(key);hechas.add(key)
                for h in HORIZONTES:
                    v=ventanas(bs,h)
                    if len(v)!=541-h: raise ValueError("Denominador incorrecto")
                    datos[h].append(v);cnt[h]+=len(v)
        guardar_anio(tmp,year,ids,datos)
        if hechas!=esperadas: raise ValueError("Sesiones distintas a las auditadas")
        pref.unlink()
        print("Calculando rejillas descriptivas y cotas...",flush=True)
        rej=tabla_perfiles(tmp)
        manifest=dict(version="1.0.1",sha256_prefijo=meta["sha256_prefijo"],periodo="2016–2024",
            zona=meta["zona"],sello=meta["sello"],sesiones=len(hechas),horizontes=HORIZONTES,
            ventanas_por_h=cnt,total_ventanas=sum(cnt.values()),campos_npz=CAMPOS,
            unidad="décimas de pip; k=d²/k_den; índice de inicio implícito; -1 en m y cotas si d=0",
            rejilla_calibracion_2016_2019=rej,numpy=np.__version__,
            notas=["Rejilla exploratoria común: no es puntuación ni clasificación.",
                   "Cotas intravela: F_ms <= F_mi <= F_cierres; no encierran F_cierres.",
                   "NPZ conserva cada inicio; ventanas y plazas solapadas no son independientes.",
                   "2025–2026 no leídos por el cálculo; prefijo aislado por bytes y SHA-256.",
                   "Reloj provisional según auditoría. Controles nulos y decisión de calidad pendientes."])
        (tmp/"manifiesto.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        tmp.rename(salida)
        print(json.dumps(manifest,ensure_ascii=False,indent=2))
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True)
        raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",type=Path,required=True)
    p.add_argument("--auditoria",type=Path,required=True)
    p.add_argument("--salida",type=Path,required=True)
    a=p.parse_args()
    ejecutar(a.csv,a.auditoria,a.salida)

if __name__=="__main__":
    main()
