"""P05.0: contraste focalizado BID M1 con Dukascopy; nunca reserva ni entrenamiento."""
import argparse
import csv
import hashlib
import json
import lzma
import struct
import tempfile
import time
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
from caracterizacion.preparar_aperturas import HASH, BYTES, agenda, previa, cargar
from caracterizacion.perfiles_sesion import aislar_prefijo

UTC = timezone.utc
EET = ZoneInfo("Europe/Helsinki")
NY = ZoneInfo("America/New_York")
MIN = timedelta(minutes=1)
DIAS = tuple(date.fromisoformat(s) for s in (
    "2016-03-14", "2016-03-28", "2016-10-31", "2016-11-07",
    "2024-01-08", "2024-03-11", "2024-07-08", "2024-10-28", "2024-11-04"))
ZONAS = ("EET_EU", "UTC", "UTC+2", "UTC+3", "EET_DST_US")
SELLOS = ("inicio", "cierre")


def decodificar(raw, d):
    b = lzma.decompress(raw)
    if not b or len(b) % 24 or len(b) > 1440*24:
        raise ValueError("Longitud BI5 no compatible")
    inicio = datetime.combine(d, datetime.min.time(), UTC)
    out = {}
    for sec, o, c, lo, hi, vol in struct.iter_unpack(">5If", b):
        if sec >= 86400 or sec % 60 or not 0 < lo <= min(o,c) <= max(o,c) <= hi:
            raise ValueError("BI5 OHLC o sello invalido")
        t = inicio + timedelta(seconds=sec)
        if t in out:
            raise ValueError("BI5 minuto duplicado")
        out[t] = (o, hi, lo, c)
    return out


def descarga(d):
    if d not in DIAS:
        raise ValueError("Fecha no autorizada por el diseño")
    url = (f"https://datafeed.dukascopy.com/datafeed/EURUSD/"
           f"{d.year}/{d.month-1:02d}/{d.day:02d}/BID_candles_min_1.bi5")
    with urlopen(Request(url, headers={"User-Agent":"SVM-clock-audit/1.0"}), timeout=25) as f:
        raw = f.read(1024*1024+1)
    if len(raw)>1024*1024:
        raise ValueError("Respuesta demasiado grande")
    bars = decodificar(raw,d)
    return bars, dict(url=url,sha256=hashlib.sha256(raw).hexdigest(),
                      bytes=len(raw),barras=len(bars))


def clave_local(t,zona,sello):
    # Transformar el inicio UTC de referencia al sello hipotetico del CSV;
    # cargar() indexa SIEMPRE con Helsinki e inicio. No cambia datos existentes.
    stamp = t + (MIN if sello=="cierre" else timedelta(0))
    if zona=="EET_EU":
        local=stamp.astimezone(EET).replace(tzinfo=None)
    elif zona=="EET_DST_US":
        dst=bool(stamp.astimezone(NY).dst())
        local=(stamp+timedelta(hours=3 if dst else 2)).replace(tzinfo=None)
    else:
        h={"UTC":0,"UTC+2":2,"UTC+3":3}[zona]
        local=(stamp+timedelta(hours=h)).replace(tzinfo=None)
    return local.replace(tzinfo=EET).astimezone(UTC)


def comparar(ref,bars,invalidos,zona,sello):
    # Horas liquidas fijas; incluir coincidencias de 4 precios exactos (0.1 pip).
    ts=[t for t in ref if 6<=t.hour<20]
    c=Counter()
    for t in ts:
        q=clave_local(t,zona,sello)
        if q in invalidos:
            c["invalidos"]+=1
        elif q not in bars:
            c["ausentes"]+=1
        else:
            c["comparables"]+=1
            c["exactas"]+=int(ref[t]==bars[q])
            c["difieren"]+=int(ref[t]!=bars[q])
    return dict(referencia=len(ts),**{k:c[k] for k in
        ("comparables","exactas","difieren","invalidos","ausentes")})


def ejecutar(path,auditoria,salida,dias=DIAS,intentos=1):
    if not dias or len(set(dias))!=len(dias) or any(d not in DIAS for d in dias):
        raise ValueError("Solo fechas originales del diseno, sin duplicados")
    if not 1<=intentos<=3:
        raise ValueError("Maximo tres intentos por fecha")
    meta=json.loads(auditoria.read_text(encoding="utf-8"))["meta"]
    if (meta["sha256_prefijo"],int(meta["bytes_prefijo"]),meta["zona"],meta["sello"])!=(HASH,BYTES,"Europe/Helsinki","inicio"):
        raise ValueError("Auditoria incompatible con P01")
    if salida.exists():
        raise FileExistsError(salida)
    refs, downloads = {}, {}
    for d in dias:
        errores=[]
        for intento in range(1,intentos+1):
            try:
                refs[d],downloads[str(d)]=descarga(d)
                downloads[str(d)].update(intentos=intento,errores_previos=errores)
                break
            except (OSError,ValueError,lzma.LZMAError) as e:
                errores.append(str(e))
                downloads[str(d)]={"error":str(e),"intentos":intento,"errores":errores}
                if intento<intentos:
                    time.sleep(2*intento)
    lunes=[(d,t) for d,s,t in agenda() if s=="Tokio" and d.weekday()==0]
    wanted={q for d,t in lunes for q in previa(t,120)}
    for ref in refs.values():
        for t in ref:
            if 6<=t.hour<20:
                wanted.update(clave_local(t,z,s) for z in ZONAS for s in SELLOS)
    with tempfile.TemporaryDirectory(prefix="p050-") as tmp:
        prefijo=Path(tmp)/"prefijo.csv"
        aislar_prefijo(path,prefijo,meta)
        bars,invalidos=cargar(prefijo,wanted)
    detalle=[]
    for d,t in lunes:
        ts=previa(t,120)
        aus=[q for q in ts if q not in bars and q not in invalidos]
        inv=[q for q in ts if q in invalidos]
        if len(aus)==1 and not inv:
            detalle.append(dict(fecha=str(d),apertura_utc=t.isoformat(),
                ausente_utc=aus[0].isoformat(),
                minutos_antes=int((t-aus[0])/MIN),
                ny_invierno=not bool(t.astimezone(NY).dst())))
    comps=[]
    for d,ref in refs.items():
        for z in ZONAS:
            for s in SELLOS:
                comps.append(dict(fecha=str(d),zona=z,sello=s,**comparar(ref,bars,invalidos,z,s)))
    totals=[]
    for z in ZONAS:
        for s in SELLOS:
            rr=[r for r in comps if r["zona"]==z and r["sello"]==s]
            totals.append(dict(zona=z,sello=s,dias=len(rr),**{
                k:sum(r[k] for r in rr) for k in ("referencia","comparables","exactas","difieren","invalidos","ausentes")}))
    totals.sort(key=lambda r:r["exactas"],reverse=True)
    res=dict(version="P05.0-contraste-2",periodo="2016-2024",sha256_prefijo=HASH,
        fechas_solicitadas=[str(d) for d in dias],
        fechas_externas=len(refs),descargas=downloads,comparaciones_por_dia=comps,
        totales=totals,lunes_un_ausente=len(detalle),
        ausente_T_menos_121=sum(r["minutos_antes"]==121 for r in detalle),
        lunes_invierno=sum(r["ny_invierno"] for r in detalle),
        reloj_confirmado=False,recepcion_historica_confirmada=False,
        notas=["No usa volumen ni reserva. No entrena.",
               "BI5 de referencia es un contraste de coincidencia de OHLC, no prueba de hora de recepcion.",
               "Endpoint y formato de velas BI5 documentados por implementaciones publicas; no especificacion oficial del formato.",
               "Descargas fallidas quedan registradas; no interpretar como discrepancia de precios."])
    salida.mkdir(parents=True,exist_ok=False)
    with (salida/"lunes_tokio.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["fecha","apertura_utc","ausente_utc","minutos_antes","ny_invierno"])
        w.writeheader()
        w.writerows(detalle)
    (salida/"resumen.json").write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding="utf-8")
    return res


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",required=True,type=Path)
    p.add_argument("--auditoria",required=True,type=Path)
    p.add_argument("--salida",required=True,type=Path)
    p.add_argument("--fechas",nargs="+",type=date.fromisoformat,choices=DIAS,default=DIAS)
    p.add_argument("--intentos",type=int,choices=(1,2,3),default=1)
    a=p.parse_args()
    r=ejecutar(a.csv,a.auditoria,a.salida,a.fechas,a.intentos)
    print(json.dumps({k:v for k,v in r.items() if k!="comparaciones_por_dia"},indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
