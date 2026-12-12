"""Medición de varios años en una pasada, sin acceder al periodo reservado.
Conserva solo los minutos de las ventanas posteriores de 30 minutos.
No entrena, no emplea volumen y no simula órdenes.
"""
import argparse
import csv
import hashlib
import json
import re
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

from analizar_aperturas import analizar, informe
from potencial_eurusd import ancla, ZONAS
from resumir_anual import clasificar, estadisticas, seleccion_visual

UTC=timezone.utc


def ventanas(inicio,fin):
    if fin<inicio:
        raise ValueError("Fin anterior al inicio")
    wanted=set()
    d=inicio
    while d<=fin:
        if d.weekday()<5:
            for s in ZONAS:
                t=ancla(s,d)
                wanted.update(t+timedelta(minutes=i) for i in range(30))
        d+=timedelta(days=1)
    if not wanted:
        raise ValueError("No hay aperturas previstas")
    return wanted


def validar_precios(vals):
    return (len(vals)==4 and all(v.is_finite() and v>0 and v*100000==(v*100000).to_integral_value() for v in vals)
            and vals[2]<=min(vals[0],vals[3])<=max(vals[0],vals[3])<=vals[1])


class FormatoOHLCError(ValueError):
    """El CSV sin comillas no permite reconstruir un OHLC único."""
    def __init__(self,line,interpretaciones):
        self.linea=line
        self.interpretaciones=interpretaciones
        super().__init__(f"Línea {line}: OHLC decimal ambiguo o inválido ({interpretaciones} interpretaciones); detener para revisar el CSV")


def precios_eet(row,line):
    """Formato sin comillas: admite el caso poco frecuente de un precio entero.
    La frontera del volumen se usa únicamente para separar campos, nunca se lee su valor.
    Un registro con más de una interpretación OHLC válida se rechaza.
    """
    pieces=row[1:]
    # Hasta cuatro componentes OHLC con una o dos piezas cada uno.
    possibles=set()
    def solve(i, vals):
        if len(vals)==4:
            if len(pieces)-i in (1,2) and validar_precios(vals):
                possibles.add(tuple(vals))
            return
        if i>=len(pieces): return
        w=pieces[i].strip()
        if w not in ("0","1","2"):
            return
        # EUR/USD permite una tasa redonda escrita sin parte decimal.
        if w in ("1","2"):
            solve(i+1,vals+[Decimal(w)])
        if i+1<len(pieces) and re.fullmatch(r"[0-9]{1,5}",pieces[i+1].strip()):
            v=Decimal(w+"."+pieces[i+1].strip())
            if Decimal("0.5")<=v<=Decimal("2"):
                solve(i+2,vals+[v])
    solve(0,[])
    if len(possibles)!=1:
        raise FormatoOHLCError(line,len(possibles))
    return next(iter(possibles))


def leer_ventanas(path,formato,zona,sello,wanted):
    """Lee el prefijo hasta la última ventana requerida; valida el reloj y OHLC retenido."""
    if sello not in ("inicio","cierre"):
        raise ValueError("Declarar inicio o cierre")
    if formato not in ("eet-coma","iso-ohlc"):
        raise ValueError("Formato no admitido")
    tz=ZoneInfo(zona)
    first,last=min(wanted),max(wanted)
    bars={}; duplicados=0; leidos=0; prev=None; first_seen=None; last_seen=None
    digest=hashlib.sha256(); scanned_bytes=0
    with open(path,"rb") as f:
        header_raw=f.readline()
        header=[v.strip().lower() for v in next(csv.reader([header_raw.decode("utf-8-sig")]))]
        expected=["time (eet)" if formato=="eet-coma" else "timestamp","open","high","low","close"]
        if header[:5]!=expected:
            raise ValueError(f"Cabecera incompatible: {header}")
        digest.update(header_raw);scanned_bytes+=len(header_raw)
        for line,raw in enumerate(f,2):
            if not raw.strip():
                digest.update(raw);scanned_bytes+=len(raw);continue
            row=next(csv.reader([raw.decode("utf-8-sig")]))
            dt=(datetime.strptime(row[0],"%Y.%m.%d %H:%M:%S") if formato=="eet-coma" else datetime.fromisoformat(row[0].replace("Z","+00:00")))
            if dt.tzinfo is None:
                dt=dt.replace(tzinfo=tz)
            dt=dt.astimezone(UTC)
            if sello=="cierre":dt-=timedelta(minutes=1)
            if dt.second or dt.microsecond:raise ValueError(f"Línea {line}: sello fuera de minuto")
            if prev is not None and dt<prev:raise ValueError(f"Línea {line}: timestamps fuera de orden")
            if dt>last:break # no interpretar OHLC posterior al último minuto requerido
            prev=dt;leidos+=1;digest.update(raw);scanned_bytes+=len(raw)
            if first_seen is None:first_seen=dt
            last_seen=dt
            if dt not in wanted:continue
            if formato=="eet-coma":
                vals=precios_eet(row,line)
            else:
                vals=tuple(Decimal(v) for v in row[1:5])
            if not validar_precios(vals):raise ValueError(f"Línea {line}: OHLC inválido")
            if dt in bars:
                if vals!=bars[dt]:raise ValueError(f"Línea {line}: duplicado conflictivo")
                duplicados+=1
            bars[dt]=vals
    audit=dict(sha256_prefijo_leido=digest.hexdigest(),bytes_prefijo_leido=scanned_bytes,
               filas_leidas=leidos,primera_barra_leida=first_seen.isoformat() if first_seen else None,
               ultima_barra_leida=last_seen.isoformat() if last_seen else None,
               primer_minuto_requerido=first.isoformat(),ultimo_minuto_requerido=last.isoformat(),
               minutos_requeridos=len(wanted),minutos_retenidos=len(bars),duplicados_identicos_retenidos=duplicados,
               alcance_validacion="Reloj de todas las filas leídas; OHLC únicamente de ventanas retenidas. Hash del prefijo, no del archivo íntegro.")
    return bars,audit


def resumen_periodo(rows):
    years=sorted({r["fecha"][:4] for r in rows})
    return dict(total=estadisticas(rows),
                por_anio={y:dict(total=estadisticas([r for r in rows if r["fecha"].startswith(y)]),
                                 por_sesion={s:estadisticas([r for r in rows if r["fecha"].startswith(y) and r["sesion"]==s]) for s in ZONAS}) for y in years},
                por_sesion={s:estadisticas([r for r in rows if r["sesion"]==s]) for s in ZONAS},
                desarrollo_2016_2019=estadisticas([r for r in rows if "2016"<=r["fecha"][:4]<="2019"]),
                estabilidad_2020_2024=estadisticas([r for r in rows if "2020"<=r["fecha"][:4]<="2024"]))


def ejecutar(args):
    if not date(2016,1,1)<=args.inicio<=args.fin<=date(2024,12,31):
        raise ValueError("Esta investigación se limita a 2016-2024; 2025-2026 permanecen reservados.")
    wanted=ventanas(args.inicio,args.fin)
    print("Leyendo solo hasta el último minuto requerido...",flush=True)
    bars,audit=leer_ventanas(args.csv,args.formato,args.zona,args.sello,wanted)
    print(f"Minutos retenidos: {len(bars)}. Midiendo aperturas...",flush=True)
    eventos=analizar(bars,args.inicio,args.fin)
    # Una cronología única; nunca se reinicia el historial por cambio de año.
    rows=clasificar(eventos)
    meta=dict(archivo=args.csv.name,lado=args.lado,zona=args.zona,sello=args.sello,
              inicio=args.inicio.isoformat(),fin=args.fin.isoformat(),volumen_usado=False,
              sha256=audit["sha256_prefijo_leido"],**audit,
              reserva="2025-2026 no procesado",alcance="descriptivo retrospectivo, sin ML, sin operaciones")
    cases,visual=seleccion_visual(eventos,rows)
    resumen=dict(meta=meta,**resumen_periodo(rows),casos_visuales=cases,
                 nota="Clasificación relativa contra 60 fechas completas anteriores; no se reinicia por año. No alto no equivale a sin oportunidad. No representa rentabilidad.")
    args.salida.mkdir(parents=True,exist_ok=True)
    campos=list(dict.fromkeys(k for r in rows for k in r))
    with open(args.salida/"aperturas_clasificadas.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=campos);w.writeheader();w.writerows(rows)
    # JSON compacto para reutilizar resultados, evitando relectura del histórico.
    (args.salida/"detalle.json").write_text(json.dumps(dict(meta=meta,eventos=eventos),ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    (args.salida/"resumen_multianual.json").write_text(json.dumps(resumen,ensure_ascii=False,indent=2),encoding="utf-8")
    doc=informe(visual,meta).replace("Prueba 01 · Potencial observable EUR/USD","Selección multianual · Potencial observable EUR/USD").replace("SHA-256:","SHA-256 del prefijo leído:")
    (args.salida/"seleccion_multianual.html").write_text(doc,encoding="utf-8")
    print("\nAÑO    | MEDIDOS | CLASIFICADOS | ALTOS | % ALTOS | MEDIANA PUNTOS")
    for year,x in resumen["por_anio"].items():
        a=x["total"]; pct=a["porcentaje_alto"]
        print(f'{year}   | {a["medidos"]:7d} | {a["clasificados"]:12d} | {a["potencial_alto_relativo"]:5d} | {pct if pct is not None else "N/D":>7} | {a["mediana_puntos"] if a["mediana_puntos"] is not None else "N/D"}')
    t=resumen["total"]
    print("\nTOTAL:",json.dumps(t,ensure_ascii=False))
    print("Resumen:",args.salida/"resumen_multianual.json")
    return resumen


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",required=True,type=Path)
    p.add_argument("--formato",required=True,choices=["eet-coma","iso-ohlc"])
    p.add_argument("--zona",required=True)
    p.add_argument("--sello",required=True,choices=["inicio","cierre"])
    p.add_argument("--lado",required=True,choices=["bid","ask","mid","desconocido"])
    p.add_argument("--inicio",required=True,type=date.fromisoformat)
    p.add_argument("--fin",required=True,type=date.fromisoformat)
    p.add_argument("--salida",required=True,type=Path)
    ejecutar(p.parse_args())


if __name__=="__main__":
    main()
