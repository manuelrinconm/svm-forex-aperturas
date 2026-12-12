"""Resume aperturas ya medidas, sin volver a leer el CSV de mercado.
Percentiles causales: 60 fechas completas estrictamente anteriores (180 eventos).
No predice, no simula operaciones y no mide rentabilidad.
"""
import argparse
import csv
import json
from collections import deque
from itertools import groupby
from pathlib import Path
from statistics import median

from analizar_aperturas import resumen, informe
from potencial_eurusd import ZONAS, contexto


def clasificar(eventos):
    """Calendario común de tres plazas; una fecha parcial nunca entra en la referencia."""
    orden = {plaza: i for i, plaza in enumerate(ZONAS)}
    hist = deque(maxlen=60)
    salida = []
    for fecha, grupo in groupby(sorted(eventos, key=lambda r:(r["fecha"], orden[r["sesion"]])), key=lambda r:r["fecha"]):
        dia=list(grupo)
        if len({r["sesion"] for r in dia}) != len(dia):
            raise ValueError(f"Evento duplicado: {fecha}")
        for row in dia:
            item=resumen(row)
            item.update(U_max=None, fechas_previas_completas=len(hist),
                        percentil_potencial=None, percentil_en_plaza=None, percentil_rango=None,
                        clasificacion="no_observable", Y=None)
            if row["estado"]=="medido":
                r=row["resultado"]
                item["U_max"]=r["U_max"]
                item["clasificacion"]="sin_60_antecedentes"
                if len(hist)==60:
                    c=contexto(r,list(hist))
                    item.update(c)
                    item["Y"]=int(c["potencial_relativo_alto"])
                    item["clasificacion"]="alto_relativo" if item["Y"] else "no_alto_relativo"
            salida.append(item)
        # La terna actual solo estará disponible para fechas futuras.
        if list(r["sesion"] for r in dia)==list(ZONAS) and all(r["estado"]=="medido" for r in dia):
            hist.append(tuple(r["resultado"] for r in dia))
    return salida


def cuantil(x,p):
    if not x: return None
    vals=sorted(x); k=(len(vals)-1)*p; i=int(k); a=k-i
    return round(vals[i]*(1-a)+vals[min(i+1,len(vals)-1)]*a,2)


def estadisticas(filas):
    m=[r for r in filas if r["estado"]=="medido"]
    c=[r for r in m if r["Y"] is not None]
    altos=sum(r["Y"]==1 for r in c)
    vals=[r["presencia_puntos"] for r in m]
    return dict(eventos=len(filas), medidos=len(m), no_observables=len(filas)-len(m),
                sin_historial=len(m)-len(c), clasificados=len(c), potencial_alto_relativo=altos,
                porcentaje_alto=round(100*altos/len(c),2) if c else None,
                mediana_puntos=cuantil(vals,.5), Q25_puntos=cuantil(vals,.25), Q75_puntos=cuantil(vals,.75),
                mediana_rango_pips=cuantil([r["rango_pips"] for r in m],.5))


def seleccion_visual(eventos,filas,n=5):
    """Ejemplos extremos para inspección, no muestra representativa ni validación independiente."""
    m=[r for r in filas if r["estado"]=="medido"]
    key=lambda r:(r["fecha"],r["sesion"])
    # Los empates se resuelven por fecha y plaza para mantener el resultado reproducible.
    groups=[("Mayor presencia",sorted(m,key=lambda r:(-r["U_max"],*key(r)))),
            ("Menor presencia",sorted(m,key=lambda r:(r["U_max"],*key(r)))),
            ("Mayor diferencia presencia-global",sorted(m,key=lambda r:(-(r["presencia_puntos"]-r["global_puntos"]),*key(r))))]
    lookup={key(r):r for r in eventos}
    seen=set(); cases=[]; report_rows=[]
    for name,ranked in groups:
        count=0
        for r in ranked:
            k=key(r)
            if k in seen: continue
            seen.add(k); cases.append(dict(grupo=name,**r)); report_rows.append(lookup[k]); count+=1
            if count>=n:break
    return cases,report_rows


def generar(detalle,salida):
    p=json.loads(detalle.read_text(encoding="utf-8"))
    eventos=p["eventos"]
    rows=clasificar(eventos)
    if not rows: raise ValueError("No hay eventos en detalle.json")
    cases,visual=seleccion_visual(eventos,rows)
    reporte=dict(meta=p["meta"], total=estadisticas(rows),
                 por_sesion={s:estadisticas([r for r in rows if r["sesion"]==s]) for s in ZONAS},
                 por_mes={mes:estadisticas([r for r in rows if r["fecha"].startswith(mes)]) for mes in sorted({r["fecha"][:7] for r in rows})},
                 casos_visuales=cases,
                 nota="Alto relativo = U_max positivo y percentil común >=75 contra 180 eventos de 60 fechas completas anteriores. No alto no significa sin oportunidad; sin historial/no observable no se etiquetan.")
    salida.mkdir(parents=True,exist_ok=True)
    campos=list(dict.fromkeys(k for r in rows for k in r))
    with open(salida/"aperturas_clasificadas.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=campos);w.writeheader();w.writerows(rows)
    (salida/"resumen_anual.json").write_text(json.dumps(reporte,ensure_ascii=False,indent=2),encoding="utf-8")
    doc=informe(visual,p["meta"]).replace("Prueba 01 · Potencial observable EUR/USD","Selección de casos · Potencial observable EUR/USD")
    doc=doc.replace("aperturas medibles.", "casos de inspección visual (mayor presencia, menor presencia y mayor diferencia presencia-global). Los percentiles se encuentran en aperturas_clasificadas.csv.")
    (salida/"seleccion_visual.html").write_text(doc,encoding="utf-8")
    return reporte


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--detalle",required=True,type=Path)
    p.add_argument("--salida",required=True,type=Path)
    args=p.parse_args()
    report=generar(args.detalle,args.salida)
    print(json.dumps({k:report[k] for k in ("total","por_sesion","por_mes","nota")},ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
