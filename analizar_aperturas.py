"""Piloto descriptivo de aperturas EUR/USD M1. Sin operaciones ni predicción."""
import argparse
import csv
import hashlib
import html
import json
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

from potencial_eurusd import ancla, medir_apertura, ZONAS

UTC = timezone.utc
PIP = Decimal("0.0001")

def leer_csv(path, formato, zona, sello):
    """Acepta OHLC con decimales ordinarios o CSV exportado con comas decimales sin comillas."""
    if sello not in ("inicio", "cierre"):
        raise ValueError("Declarar la semántica del sello")
    bars = {}
    identicos = 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = [c.strip().lower() for c in next(reader)]
        if formato == "eet-coma":
            if header[:5] != ["time (eet)", "open", "high", "low", "close"]:
                raise ValueError(f"Cabecera incompatible: {header}")
        elif formato == "iso-ohlc":
            if header[:5] != ["timestamp", "open", "high", "low", "close"]:
                raise ValueError(f"Cabecera incompatible: {header}")
        else:
            raise ValueError("Formato desconocido")
        prev = None
        for line, row in enumerate(reader, 2):
            if not row:
                continue
            if formato == "eet-coma":
                if len(row) not in (10, 11):
                    raise ValueError(f"Línea {line}: se esperaban 10 u 11 campos: OHLC con coma decimal y volumen ignorado")
                dt = datetime.strptime(row[0], "%Y.%m.%d %H:%M:%S")
                # La una o dos piezas restantes corresponden al volumen: nunca se procesan.
                vals = [Decimal(row[i] + "." + row[i+1]) for i in (1,3,5,7)]
            else:
                if len(row) < 5:
                    raise ValueError(f"Línea {line}: OHLC incompleto")
                dt = datetime.fromisoformat(row[0].replace("Z", "+00:00"))
                vals = [Decimal(v) for v in row[1:5]]
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=ZoneInfo(zona))
            dt = dt.astimezone(UTC)
            if sello == "cierre":
                dt -= timedelta(minutes=1)
            if dt.second or dt.microsecond:
                raise ValueError(f"Línea {line}: sello fuera de minuto")
            if not all(v.is_finite() and v>0 and v*100000 == (v*100000).to_integral_value() for v in vals):
                raise ValueError(f"Línea {line}: precio inválido")
            o,h,l,c = vals
            if not l <= min(o,c) <= max(o,c) <= h:
                raise ValueError(f"Línea {line}: OHLC inconsistente")
            if prev is not None and dt < prev:
                raise ValueError(f"Línea {line}: timestamps fuera de orden")
            if dt in bars:
                if bars[dt] != tuple(vals):
                    raise ValueError(f"Línea {line}: minuto duplicado conflictivo")
                identicos += 1
            bars[dt] = tuple(vals)
            prev = dt
    if not bars:
        raise ValueError("CSV vacío")
    return bars, identicos

def analizar(bars, inicio, fin):
    if fin < inicio:
        raise ValueError("El fin no puede preceder al inicio")
    results=[]
    fecha=inicio
    while fecha <= fin:
        if fecha.weekday() < 5:
            for plaza in ZONAS:
                t=ancla(plaza, fecha)
                mins=[t+timedelta(minutes=i) for i in range(30)]
                missing=[d.isoformat() for d in mins if d not in bars]
                row={"fecha":fecha.isoformat(),"sesion":plaza,"t_utc":t.isoformat(),
                     "t_colombia":t.astimezone(ZoneInfo("America/Bogota")).isoformat(),
                     "faltantes":len(missing)}
                if missing:
                    row.update(estado="no_observable", minutos_faltantes=missing)
                else:
                    obs=[(d,*bars[d]) for d in mins]
                    r=medir_apertura(t,obs)
                    first=obs[0][1]
                    row.update(estado="medido", resultado=r,
                               ohlc_relativo_pips=[[float((v-first)/PIP) for v in b[1:]] for b in obs])
                results.append(row)
        fecha+=timedelta(days=1)
    return results

def resumen(row):
    r=row.get("resultado")
    result={k:v for k,v in row.items() if k not in ("resultado","ohlc_relativo_pips","minutos_faltantes")}
    result.update({k:None for k in ("presencia_puntos","global_puntos","rango_pips","avance_pips","mejor_tramo","evolucion","marcas")})
    if r:
        g=r["ventanas"][0]
        result.update(presencia_puntos=round(r["puntos"],2),global_puntos=round(r["puntos_globales"],2),
                      rango_pips=g["rango"],avance_pips=g["D"],
                      mejor_tramo=("-".join(map(str,r["mejor_ventana"])) if r["mejor_ventana"] else None),
                      evolucion=r["evolucion"],marcas=", ".join(r["marcas"]))
    return result

def grafico(row, resaltar=True, limites=None):
    bars=row["ohlc_relativo_pips"]
    lo=min(0,*[b[2] for b in bars]); hi=max(0,*[b[1] for b in bars])
    if limites is not None:
        lo,hi=limites
    margin=max((hi-lo)*.08,.3); lo-=margin; hi+=margin
    def y(p): return 18+155*(hi-p)/(hi-lo)
    def x(i): return 43+i*13
    svg=['<svg viewBox="0 0 459 210" role="img" aria-label="Velas de un minuto en pips relativos">']
    for level in [lo, (lo+hi)/2, hi,0]:
        yp=y(level); svg.append(f'<path d="M38 {yp:.2f} H445" stroke="#ccd4dd" stroke-dasharray="3 4"/><text x="33" y="{yp+3:.2f}" text-anchor="end" font-size="9">{level:.1f}</text>')
    w=row["resultado"]["mejor_ventana"]
    if w and resaltar:
        svg.append(f'<rect x="{x(w[0]) - 6.5}" y="10" width="{13*(w[1]-w[0])}" height="169" fill="#dcefe5" opacity=".6"/>')
    for i,(o,h,l,c) in enumerate(bars):
        col="#137f53" if c>=o else "#b83232"
        svg.append(f'<line x1="{x(i)}" y1="{y(h):.2f}" x2="{x(i)}" y2="{y(l):.2f}" stroke="{col}"/><rect x="{x(i)-4}" y="{min(y(o),y(c)):.2f}" width="8" height="{max(1,abs(y(o)-y(c))):.2f}" fill="{col}"/>')
    for i in [0,5,10,15,20,25,30]:
        svg.append(f'<text x="{x(i)-6}" y="195" font-size="10" text-anchor="middle">{i}</text>')
    svg.append('<text x="240" y="207" font-size="9" text-anchor="middle">Minutos tras la apertura · pips relativos al precio inicial</text></svg>')
    return "".join(svg)

def informe(resultados, meta):
    valid=[r for r in resultados if r["estado"]=="medido"]
    sections=[]
    for row in resultados:
        s=resumen(row); title=html.escape(row["sesion"]+" · "+row["fecha"])
        if row["estado"]!="medido":
            sections.append(f'<section><h2>{title}</h2><p>No observable: faltan {row["faltantes"]} minutos. Sin puntuación.</p></section>')
            continue
        sections.append(f'<section><h2>{title}</h2><p class="score">{s["presencia_puntos"]:.2f} puntos de presencia</p><p>Global: {s["global_puntos"]:.2f} · Rango: {s["rango_pips"]:.1f} pips · Avance neto: {s["avance_pips"]:.1f} pips · Mejor tramo: {html.escape(s["mejor_tramo"] or "ninguno")} min</p>{grafico(row)}<p>{html.escape(s["evolucion"])} · {html.escape(s["marcas"] or "sin marca adicional")}</p></section>')
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Piloto de aperturas EUR/USD M1</title><style>body{{margin:0 auto;max-width:1000px;padding:30px;font:16px system-ui;color:#182b3b;background:#f5f7fa}}h1{{font-size:32px}}section{{background:white;border:1px solid #dde4eb;border-radius:12px;padding:20px;break-inside:avoid}}h2{{margin-top:0;font-size:19px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:16px}}.score{{font-weight:700;color:#137f53;font-size:23px}}svg{{width:100%;height:auto}}.note{{background:#e4eefa;padding:14px;border-radius:8px}}p{{line-height:1.55}}small{{overflow-wrap:anywhere}}</style><h1>Prueba 01 · Potencial observable EUR/USD</h1><p class="note"><b>{len(valid)} de {len(resultados)} aperturas medibles.</b> Puntuaciones descriptivas; no son probabilidades ni ganancias. La clasificación relativa se calcula por separado con resumir_anual.py y requiere 60 fechas completas anteriores. Se utiliza únicamente OHLC M1 ({html.escape(meta["lado"].upper())}).</p><p>Fuente: {html.escape(meta["archivo"])}. Zona de los sellos sin offset: {html.escape(meta["zona"])}. Convención del sello: {html.escape(meta["sello"])} (declarada, pendiente de confirmación del proveedor).</p><div class="grid">{''.join(sections)}</div><p><small>SHA-256: {meta["sha256"]}</small></p></html>"""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",required=True,type=Path)
    p.add_argument("--formato",required=True,choices=["eet-coma","iso-ohlc"])
    p.add_argument("--zona",required=True,help="Zona IANA para sellos sin offset")
    p.add_argument("--sello",required=True,choices=["inicio","cierre"])
    p.add_argument("--lado",required=True,choices=["bid","ask","mid","desconocido"])
    p.add_argument("--inicio",required=True,type=date.fromisoformat)
    p.add_argument("--fin",required=True,type=date.fromisoformat)
    p.add_argument("--salida",required=True,type=Path)
    args=p.parse_args()
    bars,dup=leer_csv(args.csv,args.formato,args.zona,args.sello)
    results=analizar(bars,args.inicio,args.fin)
    meta={"archivo":args.csv.name,"sha256":hashlib.sha256(args.csv.read_bytes()).hexdigest(),
          "zona":args.zona,"sello":args.sello,"lado":args.lado,"inicio":args.inicio.isoformat(),"fin":args.fin.isoformat(),
          "minutos_unicos":len(bars),"duplicados_identicos":dup,"primera_barra":min(bars).isoformat(),"ultima_barra":max(bars).isoformat(),
          "volumen_usado":False,"calificacion_relativa":"no calculada por este comando; usar resumir_anual.py con 60 fechas completas anteriores",
          "alcance":"descriptivo; no ML; no operaciones"}
    args.salida.mkdir(parents=True,exist_ok=True)
    rows=[resumen(r) for r in results]
    with open(args.salida/"aperturas.csv","w",newline="",encoding="utf-8") as f:
        if rows:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader(); writer.writerows(rows)
    (args.salida/"detalle.json").write_text(json.dumps({"meta":meta,"eventos":results},ensure_ascii=False,indent=2),encoding="utf-8")
    (args.salida/"informe.html").write_text(informe(results,meta),encoding="utf-8")
    print(json.dumps({"meta":meta,"resumen":rows},ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
