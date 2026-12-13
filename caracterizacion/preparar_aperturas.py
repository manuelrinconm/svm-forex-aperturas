"""P01: cohorte de aperturas y variables previas candidatas, sin entrenamiento."""
import argparse
import csv
import hashlib
import json
import math
import shutil
import tempfile
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, pstdev
from zoneinfo import ZoneInfo

from analizar_multianual import precios_eet, FormatoOHLCError
from potencial_eurusd import ancla, ZONAS
from caracterizacion.perfiles_sesion import aislar_prefijo, ventanas

MIN = timedelta(minutes=1)
UTC = timezone.utc
INICIO = date(2016, 1, 1)
FIN = date(2024, 12, 31)
HASH = "77f41f977529ed9636dca7e630cdb4b9d6dd2517710bb0ccdde26f943448ec15"
BYTES = 198495104
H = (30, 60, 120)


def agenda(inicio=INICIO, fin=FIN):
    if not INICIO <= inicio <= fin <= FIN:
        raise ValueError("Periodo fuera de 2016-2024")
    d = inicio
    while d <= fin:
        if d.weekday() < 5:
            for plaza in ZONAS:
                yield d, plaza, ancla(plaza, d)
        d += timedelta(days=1)


def minutos(t, h):
    return [t+i*MIN for i in range(h)]


def previa(t, h):
    # Prediccion en t-1 min; ultima vela inicia t-2 y termina t-1.
    if h not in H:
        raise ValueError("Horizonte previo no registrado")
    return minutos(t-(h+1)*MIN, h)


def cargar(prefijo, wanted):
    tz = ZoneInfo("Europe/Helsinki")
    desde = datetime(2016, 1, 1, tzinfo=UTC)
    hasta = datetime(2025, 1, 1, tzinfo=UTC)
    bars = {}
    invalidos = set()
    prev = None
    with prefijo.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        if [v.strip().lower() for v in header[:5]] != ["time (eet)", "open", "high", "low", "close"]:
            raise ValueError("Cabecera incompatible")
        for i, row in enumerate(reader, 2):
            if not row or not any(v.strip() for v in row):
                continue
            local = datetime.strptime(row[0], "%Y.%m.%d %H:%M:%S")
            a, b = local.replace(tzinfo=tz, fold=0), local.replace(tzinfo=tz, fold=1)
            if a.utcoffset() != b.utcoffset():
                raise ValueError(f"Reloj ambiguo: {i}")
            t = a.astimezone(UTC)
            if t.second or t.microsecond or (prev is not None and t < prev):
                raise ValueError(f"Reloj invalido: {i}")
            prev = t
            if t >= hasta:
                raise ValueError("Prefijo contiene sello reservado")
            if t < desde or t not in wanted or t in invalidos:
                continue
            try:
                vals = precios_eet(row, i)
                ticks = tuple(v*100000 for v in vals)
                if any(v != v.to_integral_value() for v in ticks):
                    raise ValueError("Precision invalida")
                bar = tuple(map(int, ticks))
                o, hi, lo, c = bar
                if not 0 < lo <= min(o,c) <= max(o,c) <= hi:
                    raise ValueError("OHLC invalido")
            except (FormatoOHLCError, ValueError):
                invalidos.add(t)
                bars.pop(t, None)
                continue
            if t in bars and bars[t] != bar:
                invalidos.add(t)
                bars.pop(t)
            else:
                bars[t] = bar
    return bars, invalidos


def cobertura(ts, bars, invalidos):
    n = sum(t in bars for t in ts)
    i = sum(t in invalidos for t in ts)
    return n, i, len(ts)-n-i


def variables(b):
    # Solo velas previas completas; precios enteros de 0.1 pip.
    o = b[0][0]
    x = [o]+[r[3] for r in b]
    ret = [j-i for i,j in zip(x,x[1:])]
    total = sum(map(abs,ret))
    neto = x[-1]-x[0]
    hi, lo = max(r[1] for r in b), min(r[2] for r in b)
    signs = [int(v>0)-int(v<0) for v in ret if v]
    cambios = sum(a!=z for a,z in zip(signs,signs[1:]))
    return dict(neto_pips=neto/10, abs_pips=abs(neto)/10,
        rango_pips=(hi-lo)/10, recorrido_pips=total/10,
        volatilidad_pips=pstdev(ret)/10, rango_vela_medio_pips=mean(r[1]-r[2] for r in b)/10,
        eficiencia=abs(neto)/total if total else 0.0,
        fraccion_alcista=sum(v>0 for v in ret)/len(ret),
        fraccion_bajista=sum(v<0 for v in ret)/len(ret),
        cambios_signo=cambios, posicion_cierre=(x[-1]-lo)/(hi-lo) if hi>lo else 0.5)


def objetivo(b):
    if len(b)!=30:
        raise ValueError("Objetivo requiere 30 velas")
    d,m,k,s,L,Lmin,mi,ms=map(int,ventanas(b,30)[0])
    return dict(d_pips=d/10, u_inf=d/(d+ms) if d else 0.0,
        u_sup=d/(d+mi) if d else 0.0,
        m_inf_pips=mi/10 if d else None, m_sup_pips=ms/10 if d else None,
        signo_diagnostico=s)


def construir_evento(d, plaza, t, bars, invalidos):
    key=dict(fecha=d.isoformat(), sesion=plaza, apertura_utc=t.isoformat())
    cov=dict(**key, fecha_utc=t.date().isoformat(),
        prediccion_utc=(t-MIN).isoformat(), etiqueta_fin_utc=(t+30*MIN).isoformat())
    feat=dict(key)
    lab=dict(key)
    for h in H:
        ts=previa(t,h)
        n,i,a=cobertura(ts,bars,invalidos)
        cov.update({f"pre{h}_validos":n,f"pre{h}_invalidos":i,f"pre{h}_ausentes":a})
        if n==h:
            feat.update({f"pre{h}_{k}":v for k,v in variables([bars[q] for q in ts]).items()})
    ts=minutos(t,30)
    n,i,a=cobertura(ts,bars,invalidos)
    cov.update(post30_validos=n,post30_invalidos=i,post30_ausentes=a,
        elegible=int(n==30 and cov["pre120_validos"]==120))
    if n==30:
        lab.update(objetivo([bars[q] for q in ts]))
    return cov, feat, lab


def escribir(path, rows, campos):
    with path.open("x",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=campos)
        w.writeheader()
        w.writerows(rows)
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def ejecutar(path, auditoria, salida):
    meta=json.loads(auditoria.read_text(encoding="utf-8"))["meta"]
    if (meta["sha256_prefijo"],int(meta["bytes_prefijo"]),meta["zona"],meta["sello"])!=(HASH,BYTES,"Europe/Helsinki","inicio"):
        raise ValueError("Auditoria incompatible con la fuente V2 congelada")
    if salida.exists():
        raise FileExistsError(salida)
    salida.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".p01-",dir=salida.parent))
    try:
        prefijo=tmp/"prefijo.csv"
        aislar_prefijo(path,prefijo,meta)
        eventos=list(agenda())
        wanted=set()
        for d,plaza,t in eventos:
            wanted.update(previa(t,120))
            wanted.update(minutos(t,30))
        bars,invalidos=cargar(prefijo,wanted)
        prefijo.unlink()
        cobertura_rows,features,labels=[],[],[]
        for d,plaza,t in eventos:
            c,x,y=construir_evento(d,plaza,t,bars,invalidos)
            cobertura_rows.append(c)
            features.append(x)
            labels.append(y)
        key=["fecha","sesion","apertura_utc"]
        fields=list(variables([(1,1,1,1)]))
        fcols=key+[f"pre{h}_{k}" for h in H for k in fields]
        lcols=key+["d_pips","u_inf","u_sup","m_inf_pips","m_sup_pips","signo_diagnostico"]
        if len(eventos)!=7044 or len({(c["fecha"],c["sesion"]) for c in cobertura_rows})!=7044:
            raise ValueError("Agenda inesperada")
        hashes={}
        for name,rows,cols in (("cobertura.csv",cobertura_rows,list(cobertura_rows[0])),
                               ("predictores_candidatos.csv",features,fcols),("objetivos_v2.csv",labels,lcols)):
            hashes[name]=escribir(tmp/name,rows,cols)
        counts={}
        for plaza in ZONAS:
            rr=[c for c in cobertura_rows if c["sesion"]==plaza]
            counts[plaza]=dict(eventos=len(rr),pre30=sum(c["pre30_validos"]==30 for c in rr),
                pre60=sum(c["pre60_validos"]==60 for c in rr),pre120=sum(c["pre120_validos"]==120 for c in rr),
                post30=sum(c["post30_validos"]==30 for c in rr),elegibles=sum(c["elegible"] for c in rr))
        man=dict(version="P01.0",periodo="2016-2024",sha256_prefijo=HASH,bytes_prefijo=BYTES,
            zona="Europe/Helsinki",sello="inicio",reloj_confirmado=False,
            estado="provisional; no entrenar",prediccion="t-1 minuto",previas=list(H),
            objetivo_minutos=30,eventos=len(eventos),por_sesion=counts,sha256_salidas=hashes,
            notas=["Sin imputacion ni volumen; no exige nueve horas completas.",
                   "Predictores candidatos no seleccionados; signo posterior solo diagnostico.",
                   "Reserva no leida; no modelos ni operaciones."])
        (tmp/"manifiesto.json").write_text(json.dumps(man,indent=2,ensure_ascii=False),encoding="utf-8")
        tmp.rename(salida)
        return man
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True)
        raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",type=Path,required=True)
    p.add_argument("--auditoria",type=Path,required=True)
    p.add_argument("--salida",type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(ejecutar(a.csv,a.auditoria,a.salida),indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
