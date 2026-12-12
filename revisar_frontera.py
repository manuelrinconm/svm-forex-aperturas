"""Inspección visual ciega de eventos cercanos al percentil común 75.
No entrena, no mide ganancias y no cambia la definición de potencial.
"""
import argparse
import html
import json
import random
from pathlib import Path

from analizar_aperturas import grafico
from potencial_eurusd import ZONAS
from resumir_anual import clasificar


def seleccionar(filas, n=3, seed=2016):
    """Los n eventos más próximos a cada lado del corte por plaza; orden ciego reproducible."""
    if n < 1:
        raise ValueError("n debe ser positivo")
    seleccion=[]
    cobertura=[]
    for plaza in ZONAS:
        for clase in (0,1):
            candidatos=[r for r in filas if r["sesion"]==plaza and r["Y"]==clase
                        and r["percentil_potencial"] is not None
                        and ((r["percentil_potencial"]>=75)==bool(clase))]
            candidatos.sort(key=lambda r:(abs(r["percentil_potencial"]-75),r["fecha"],r["t_utc"]))
            chosen=candidatos[:n]
            cobertura.append(dict(sesion=plaza,Y=clase,solicitados=n,seleccionados=len(chosen),
                                  distancia_max=round(max(abs(r["percentil_potencial"]-75) for r in chosen),2) if chosen else None))
            seleccion.extend(chosen)
    random.Random(seed).shuffle(seleccion)
    return [dict(caso=f"C{i+1:02}",**r) for i,r in enumerate(seleccion)],cobertura


CSS="""
body{font:16px system-ui;color:#183040;background:#f2f5f7;max-width:1100px;margin:auto;padding:28px}
h1{font-size:30px} h2{font-size:19px;margin-top:0} .note{background:#e0edf8;padding:15px;border-radius:9px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,415px),1fr));gap:15px}
section{background:white;border:1px solid #d6e0e8;border-radius:10px;padding:16px;break-inside:avoid}
svg{width:100%;height:auto} button{padding:12px 18px;border:0;border-radius:8px;background:#245a96;color:white;font-weight:600;cursor:pointer}
label{display:inline-block;margin:8px 10px 0 0} select,textarea{width:100%;box-sizing:border-box;font:inherit;padding:8px;margin-top:7px;border:1px solid #bbc7d0;border-radius:5px}
small{color:#526574} .actions{position:sticky;bottom:0;padding:14px;background:#e0edf8;border-radius:9px}
@media print{.actions{display:none} body{background:white;padding:0}}
"""

JS=r"""
function exportar() {
 const q=s=>'"'+String(s).replaceAll('"','""')+'"';
 const lines=['caso,valoracion,comentario'];
 for(const c of document.querySelectorAll('section[data-caso]')){
   lines.push([c.dataset.caso,c.querySelector('select').value,c.querySelector('textarea').value].map(q).join(','));
 }
 const url=URL.createObjectURL(new Blob([lines.join('\r\n')],{type:'text/csv;charset=utf-8'}));
 const a=document.createElement('a');a.href=url;a.download='respuestas_frontera.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
"""


def construir_informes(casos,eventos):
    lookup={(r["fecha"],r["sesion"]):r for r in eventos}
    matched=[lookup[(c["fecha"],c["sesion"])] for c in casos]
    limites=(min(0,*(b[2] for r in matched for b in r["ohlc_relativo_pips"])),
             max(0,*(b[1] for r in matched for b in r["ohlc_relativo_pips"]))) if matched else (0,0)
    ciegos=[]; revelados=[]
    for c,r in zip(casos,matched):
        cid=html.escape(c["caso"])
        chart=grafico(r,resaltar=False,limites=limites)
        ciegos.append(f'<section data-caso="{cid}"><h2>Caso {cid}</h2>{chart}<label>Valoración visual</label><select aria-label="Valoración {cid}"><option value="">Sin evaluar</option><option>Favorable</option><option>Dudoso</option><option>Desfavorable</option></select><textarea rows="2" aria-label="Comentario {cid}" placeholder="Comentario opcional"></textarea></section>')
        titulo=html.escape(c["sesion"]+" · "+c["fecha"])
        label="Alto relativo" if c["Y"]==1 else "No alto relativo"
        revelados.append(f'<section><h2>{cid} · {titulo}</h2><p><b>{label}</b> · Percentil común: {c["percentil_potencial"]:.2f}</p><p>Presencia: {c["presencia_puntos"]:.2f} · Global: {c["global_puntos"]:.2f} · Rango: {c["rango_pips"]:.1f} pips · Mejor tramo: {html.escape(c["mejor_tramo"] or "ninguno")}</p>{grafico(r,resaltar=True,limites=limites)}</section>')
    prefix=f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>{CSS}</style>'
    blind=prefix+f'<title>Revisión ciega · Frontera P75</title></head><body><h1>Revisión ciega · Frontera P75</h1><p class="note">{len(casos)} casos seleccionados alrededor del umbral relativo. Observa magnitud, continuidad, retrocesos y duración; marca favorable, dudoso o desfavorable. Todos los gráficos usan los mismos límites en pips. La fecha, plaza, puntuación, clase y mejor tramo están ocultos deliberadamente.</p><div class="grid">{"".join(ciegos)}</div><div class="actions"><button onclick="exportar()">Descargar respuestas CSV</button></div><script>{JS}</script></body></html>'
    reveal=prefix+f'<title>Resultados · Frontera P75</title></head><body><h1>Resultados · Frontera P75</h1><p class="note">Abre este informe solo después de calificar los gráficos ciegos. Los casos se escogieron por sesión y cercanía al P75, no son una muestra aleatoria representativa. Una etiqueta relativa depende del contexto pasado; no es una señal de trading ni una ganancia. Los dos lados del umbral pueden verse muy parecidos.</p><div class="grid">{"".join(revelados)}</div></body></html>'
    return blind,reveal


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--detalle",required=True,type=Path)
    p.add_argument("--salida",required=True,type=Path)
    p.add_argument("--por-grupo",type=int,default=3)
    args=p.parse_args()
    data=json.loads(args.detalle.read_text(encoding="utf-8"))
    casos,cobertura=seleccionar(clasificar(data["eventos"]),n=args.por_grupo)
    if not casos:
        raise SystemExit("Sin eventos clasificados; hacen falta 60 fechas completas previas.")
    args.salida.mkdir(parents=True,exist_ok=True)
    blind,reveal=construir_informes(casos,data["eventos"])
    (args.salida/"frontera_ciega.html").write_text(blind,encoding="utf-8")
    (args.salida/"frontera_resultados.html").write_text(reveal,encoding="utf-8")
    (args.salida/"frontera_casos.json").write_text(json.dumps(dict(cobertura=cobertura,casos=casos),ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(dict(casos=len(casos),cobertura=cobertura,archivos=["frontera_ciega.html","frontera_resultados.html","frontera_casos.json"]),ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
