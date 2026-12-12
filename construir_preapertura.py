"""Ocho características previas (OHLC M1) del anexo predictivo.
Una fila por evento. Corte T−1; última barra admisible empieza en T−2.
No entrena ni ejecuta operaciones; 2025–2026 nunca se procesan.
"""
import argparse
import csv
import hashlib
import json
from collections import deque
from datetime import date, datetime, timedelta, timezone
from math import log, sqrt
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

from analizar_multianual import precios_eet, validar_precios, FormatoOHLCError
from potencial_eurusd import ZONAS, ancla

UTC=timezone.utc
EPS=.1
FEATURES=("F01","F03","F04","F06","F10","F11","F12","F13")


def cuant(v,p):
    k=(len(v)-1)*p;i=int(k)
    return v[i]+(v[min(i+1,len(v)-1)]-v[i])*(k-i)


def escala_habitual(v,hist):
    if len(hist)<60:return None
    med=median(hist);mad=median(abs(x-med) for x in hist)
    den=1.4826*mad
    if not den:
        ordered=sorted(hist);den=(cuant(ordered,.75)-cuant(ordered,.25))/1.349
    return (v-med)/den if den else None


def fechas_pre(t):
    """121 barras: T−122 a T−2 (120 incrementos entre cierres)."""
    return [t-timedelta(minutes=i) for i in range(122,1,-1)]


def diferencias(b):
    c=[round(float(x[3])*100000) for x in b]
    return [(v-u)/10 for u,v in zip(c,c[1:])]


def volatilidad(r):
    return sqrt(sum(x*x for x in r))


def precio_pips(b):
    # 0,1 pip: el lector valida que cada precio tenga como máximo cinco decimales.
    return [tuple(round(float(v)*100000)/10 for v in row) for row in b]


def calculo_pre(b, hist):
    """b contiene exactamente 121 velas validadas, no futuras; hist es anterior al evento."""
    if len(b)!=121:raise ValueError("Se requieren 121 barras")
    r=diferencias(b); r30=r[-30:]; v30=volatilidad(r30)
    f01=log(1+v30)
    pp=precio_pips(b); last=pp[-30:]
    def rango(z):return max(x[1] for x in z)-min(x[2] for x in z)
    hi=max(x[1] for x in last);lo=min(x[2] for x in last);rg=hi-lo
    rec=sum(abs(x) for x in r30)
    pares=[a*b for a,b in zip(r30,r30[1:]) if a!=0 and b!=0]
    cuerpos=sum(abs(x[3]-x[0]) for x in last);total_r=sum(x[1]-x[2] for x in last)
    return {"F01":f01,
            "F03":escala_habitual(f01,hist),
            "F04":log((rango(last[-15:])+EPS)/(rango(last[:15])+EPS)),
            "F06":abs(2*last[-1][3]-hi-lo)/rg if rg else None,
            "F10":abs(sum(r30))/rec if rec else 0.,
            "F11":sum(x<0 for x in pares)/len(pares) if pares else None,
            "F12":cuerpos/total_r if total_r else None,
            "F13":log((v30/sqrt(30)+EPS)/(volatilidad(r[:-30])/sqrt(90)+EPS))}


def cargar_eventos(path):
    rows=[]
    seen=set()
    with open(path,newline="",encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d=date.fromisoformat(r["fecha"])
            if not date(2016,1,1)<=d<=date(2024,12,31):
                raise ValueError("Periodo reservado o fuera de 2016-2024")
            raw_t=datetime.fromisoformat(r["t_utc"])
            if raw_t.utcoffset() is None:raise ValueError("Ancla sin zona explícita")
            t=raw_t.astimezone(UTC)
            plaza=r["sesion"]
            if t!=ancla(plaza,d) or (plaza,t) in seen:
                raise ValueError("Evento duplicado o ancla incoherente")
            seen.add((plaza,t))
            y=r["Y"]
            if y not in ("","0","1"):raise ValueError("Etiqueta inválida")
            rows.append(dict(fecha=d.isoformat(),sesion=plaza,t=t,Y=None if y=="" else int(y)))
    if not rows:raise ValueError("CSV de eventos vacío")
    rows.sort(key=lambda r:r["t"])
    if any(a["t"]>=b["t"]-timedelta(minutes=122) for a,b in zip(rows,rows[1:])):
        raise ValueError("Ventanas previas solapadas o eventos duplicados")
    return rows


def iterar_previas(path,eventos,zona,sello,audit):
    """Retiene como máximo una ventana previa; lee solo precios admisibles de cada evento."""
    tz=ZoneInfo(zona)
    if sello not in ("inicio","cierre"):raise ValueError("Convención de sello inválida")
    i=0;bars={};prev=None;cuarentena=set()
    start,end=fechas_pre(eventos[i]["t"])[0],fechas_pre(eventos[i]["t"])[-1]
    audit.update(filas_leidas=0,duplicados_identicos_retenidos=0,minutos_retenidos=0,
                 minutos_cuarentena=0,minutos_ambiguos=0,minutos_invalidos=0,incidencias=[],
                 ultimo_minuto_admisible=fechas_pre(eventos[-1]["t"])[-1].isoformat())
    with open(path,newline="",encoding="utf-8-sig") as f:
        reader=csv.reader(f)
        header=[x.strip().lower() for x in next(reader)]
        if header[:5]!=["time (eet)","open","high","low","close"]:
            raise ValueError(f"Cabecera incompatible: {header}")
        for line,row in enumerate(reader,2):
            if not row:continue
            t=datetime.strptime(row[0],"%Y.%m.%d %H:%M:%S").replace(tzinfo=tz).astimezone(UTC)
            if sello=="cierre":t-=timedelta(minutes=1)
            if t.second or t.microsecond:raise ValueError(f"Línea {line}: sello no exacto")
            if prev is not None and t<prev:raise ValueError(f"Línea {line}: desorden temporal")
            while i<len(eventos) and t>end:
                yield eventos[i],bars
                i+=1;bars={};cuarentena=set()
                if i<len(eventos):
                    fechas=fechas_pre(eventos[i]["t"]);start,end=fechas[0],fechas[-1]
            if i>=len(eventos):break
            prev=t;audit["filas_leidas"]+=1
            if t<start:continue
            if t in cuarentena:continue
            try:
                vals=precios_eet(row,line)
                if not validar_precios(vals):raise FormatoOHLCError(line,0)
            except FormatoOHLCError as exc:
                # Rechazar el minuto completo, aunque exista una fila duplicada válida.
                # No escoger una de las interpretaciones ni interpolar el OHLC.
                cuarentena.add(t)
                if t in bars:
                    del bars[t];audit["minutos_retenidos"]-=1
                tipo="ambiguo" if exc.interpretaciones>1 else "invalido"
                audit["minutos_cuarentena"]+=1
                audit["minutos_ambiguos" if tipo=="ambiguo" else "minutos_invalidos"]+=1
                audit["incidencias"].append(dict(linea=line,t_utc=t.isoformat(),
                    sesion=eventos[i]["sesion"],fecha_evento=eventos[i]["fecha"],
                    tipo=tipo,interpretaciones=exc.interpretaciones))
                continue
            if t in bars:
                if bars[t]!=vals:raise ValueError(f"Línea {line}: duplicado conflictivo")
                audit["duplicados_identicos_retenidos"]+=1
            else:audit["minutos_retenidos"]+=1
            bars[t]=vals
        while i<len(eventos):
            yield eventos[i],bars
            i+=1;bars={}


def fila_pre(evento,bars,historial):
    t=evento["t"];fechas=fechas_pre(t);hist=historial[evento["sesion"]]
    b30=[bars[x] for x in fechas[-31:] if x in bars]
    f01=log(1+volatilidad(diferencias(b30))) if len(b30)==31 else None
    previas=len(hist)
    completo=all(x in bars for x in fechas)
    values={f:None for f in FEATURES}
    if completo:
        values=calculo_pre([bars[x] for x in fechas],hist)
    elif f01 is not None:
        values.update(F01=f01,F03=escala_habitual(f01,hist))
    # A diferencia del resultado futuro, la volatilidad previa queda disponible
    # al corte incluso si faltan datos en otra parte de una ventana larga.
    if f01 is not None:hist.append(f01)
    lista=completo and previas>=60
    return dict(fecha=evento["fecha"],sesion=evento["sesion"],t_utc=t.isoformat(),
                corte_utc=(t-timedelta(minutes=1)).isoformat(),ultima_barra_admisible=fechas[-1].isoformat(),
                pre_minutos_presentes=sum(x in bars for x in fechas),pre_minutos_faltantes=sum(x not in bars for x in fechas),
                previas_validas=previas,preapertura_lista=lista,**values,
                Y=evento["Y"],modelo_elegible=lista and evento["Y"] is not None)


def estadisticas(rows):
    elegibles=[r for r in rows if r["modelo_elegible"]]
    return dict(eventos=len(rows),pre_completa=sum(r["pre_minutos_faltantes"]==0 for r in rows),
                pre_lista=sum(r["preapertura_lista"] for r in rows),
                con_etiqueta=sum(r["Y"] is not None for r in rows),
                elegibles=len(elegibles),positivos=sum(r["Y"]==1 for r in elegibles),
                faltantes_matematicos={f:sum(r[f] is None for r in elegibles) for f in FEATURES})


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",required=True,type=Path)
    p.add_argument("--eventos",required=True,type=Path)
    p.add_argument("--zona",required=True,help="Zona IANA declarada")
    p.add_argument("--sello",required=True,choices=["inicio","cierre"])
    p.add_argument("--salida",required=True,type=Path)
    args=p.parse_args()
    eventos=cargar_eventos(args.eventos)
    anterior=args.eventos.parent/"resumen_multianual.json"
    if not anterior.is_file():
        raise SystemExit("Falta resumen_multianual.json junto al CSV de etiquetas.")
    base=json.loads(anterior.read_text(encoding="utf-8"))["meta"]
    if (base["archivo"],base["zona"],base["sello"],base["lado"])!=(args.csv.name,args.zona,args.sello,"bid"):
        raise SystemExit("La fuente, lado o interpretación del reloj no coincide con las etiquetas.")
    hist={s:deque(maxlen=60) for s in ZONAS}
    rows=[];audit={}
    print("Calculando características anteriores a las aperturas...",flush=True)
    for i,(ev,b) in enumerate(iterar_previas(args.csv,eventos,args.zona,args.sello,audit),1):
        rows.append(fila_pre(ev,b,hist))
        if i%1000==0:print(f"Eventos procesados: {i}/{len(eventos)}",flush=True)
    args.salida.mkdir(parents=True,exist_ok=True)
    with open(args.salida/"dataset_preapertura.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    campos_inc=["linea","t_utc","sesion","fecha_evento","tipo","interpretaciones"]
    with open(args.salida/"incidencias_preapertura.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=campos_inc);w.writeheader();w.writerows(audit["incidencias"])
    meta=dict(fuente=args.csv.name,etiquetas=args.eventos.name,sha256_etiquetas=hashlib.sha256(args.eventos.read_bytes()).hexdigest(),
              sha256_prefijo_etapa_descriptiva=base.get("sha256_prefijo_leido"),zona=args.zona,sello=args.sello,lado="bid",
              features=list(FEATURES),columnas_permitidas_modelo=["sesion",*FEATURES],
              target="Y, procedente exclusivamente del periodo posterior; no predictor",
              reloj="Última barra previa inicia T-2 y cierra T-1; no se usa T-1",
              volumen_usado=False,reserva="2025-2026 no procesado",audit=audit)
    res=dict(meta=meta,total=estadisticas(rows),
             por_sesion={s:estadisticas([r for r in rows if r["sesion"]==s]) for s in ZONAS},
             por_anio={y:estadisticas([r for r in rows if r["fecha"].startswith(y)]) for y in sorted({r["fecha"][:4] for r in rows})})
    (args.salida/"resumen_preapertura.json").write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8")
    salida_terminal={k:res[k] for k in ("total","por_sesion","por_anio")}
    salida_terminal["auditoria_cuarentena"]={k:audit[k] for k in ("minutos_cuarentena","minutos_ambiguos","minutos_invalidos")}
    print(json.dumps(salida_terminal,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
