"""Auditoría descriptiva OHLC M1 BID, sin volumen ni acceso a precios de 2025–2026.
Ejecutar desde la raíz: python -m caracterizacion.auditar_datos --csv RUTA --salida outputs/caracterizacion/auditoria
"""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from analizar_multianual import precios_eet, FormatoOHLCError
from potencial_eurusd import ancla, ZONAS

UTC = timezone.utc
INICIO = date(2016, 1, 1)
FIN = date(2024, 12, 31)
MINUTO = timedelta(minutes=1)
DURACION = 540


def sesiones(inicio, fin):
    """Convención provisional de nueve horas; conservar los solapamientos."""
    por_dia = defaultdict(list)
    d = inicio
    while d <= fin:
        if d.weekday() < 5:
            for plaza in ZONAS:
                t = ancla(plaza, d)
                por_dia[t.date()].append(dict(fecha=d.isoformat(), sesion=plaza,
                    apertura_utc=t.isoformat(), cierre_utc=(t+DURACION*MINUTO).isoformat(),
                    esperados=DURACION, validos=0, invalidos=0))
        d += timedelta(days=1)
    return por_dia


def auditar(path, salida, inicio=INICIO, fin=FIN, zona="Europe/Helsinki", sello="inicio"):
    if not INICIO <= inicio <= fin <= FIN:
        raise ValueError("Solo se permite 2016–2024; preservar reserva 2025–2026")
    if sello not in ("inicio", "cierre"):
        raise ValueError("Sello no admitido")
    tz = ZoneInfo(zona)
    desde = datetime.combine(inicio, datetime.min.time(), UTC)
    hasta = datetime.combine(fin+timedelta(days=1), datetime.min.time(), UTC)
    agenda = sesiones(inicio, fin)
    intervalos = {d: [(datetime.fromisoformat(r["apertura_utc"]),
        datetime.fromisoformat(r["cierre_utc"]), r) for r in rs] for d,rs in agenda.items()}
    por_anio = defaultdict(Counter)
    total = Counter()
    sha = hashlib.sha256()
    bytes_leidos = 0
    actual = None
    valores = set()
    n = malos = 0
    primera = ultima = None
    prev = None
    salida.mkdir(parents=True, exist_ok=True)
    # No dejar un resumen anterior si la nueva auditoría falla.
    (salida/"resumen_auditoria.json").unlink(missing_ok=True)

    def cerrar():
        if actual is None:
            return
        c = por_anio[str(actual.year)]
        valido = malos == 0 and len(valores) == 1
        # Una fila ambigua/inválida o conflicto invalida el minuto entero.
        delta = dict(filas=n, minutos_unicos=1, minutos_validos=int(valido),
            minutos_invalidos=int(not valido), filas_ohlc_invalidas=malos,
            filas_duplicadas=n-1, minutos_duplicados_identicos=int(n>1 and valido),
            minutos_duplicados_conflictivos=int(len(valores)>1))
        c.update(delta)
        total.update(delta)
        for a,b,r in intervalos.get(actual.date(), []):
            if a <= actual < b:
                r["validos" if valido else "invalidos"] += 1

    with path.open("rb") as f:
        raw = f.readline()
        header = next(csv.reader([raw.decode("utf-8-sig")]))
        if [s.strip().lower() for s in header[:5]] != ["time (eet)","open","high","low","close"]:
            raise ValueError("Cabecera EET/OHLC no compatible")
        sha.update(raw)
        bytes_leidos += len(raw)
        for linea, raw in enumerate(f, 2):
            if not raw.strip():
                sha.update(raw)
                bytes_leidos += len(raw)
                continue
            # Leer solo el sello antes de comprobar el límite de la reserva.
            try:
                local = datetime.strptime(raw.split(b",",1)[0].decode("ascii"), "%Y.%m.%d %H:%M:%S")
                l0 = local.replace(tzinfo=tz, fold=0)
                l1 = local.replace(tzinfo=tz, fold=1)
                if l0.utcoffset() != l1.utcoffset():
                    raise ValueError("hora local ambigua o inexistente")
                t = l0.astimezone(UTC)
                if sello == "cierre":
                    t -= MINUTO
                if t.second or t.microsecond:
                    raise ValueError("sello fuera de minuto")
            except ValueError as e:
                raise ValueError(f"Línea {linea}: {e}") from e
            if t >= hasta:
                break
            if prev is not None and t < prev:
                raise ValueError(f"Línea {linea}: reloj fuera de orden")
            prev = t
            sha.update(raw)
            bytes_leidos += len(raw)
            if t < desde:
                continue
            if actual != t:
                if actual is not None and t.year != actual.year:
                    print(f"Año {actual.year} leído", flush=True)
                cerrar()
                actual, valores, n, malos = t, set(), 0, 0
            if primera is None:
                primera = t
            ultima = t
            n += 1
            try:
                row = next(csv.reader([raw.decode("utf-8")]))
                valores.add(precios_eet(row, linea))
            except FormatoOHLCError:
                malos += 1
    cerrar()
    if primera is None:
        raise ValueError("No hay barras en el intervalo autorizado")
    filas = [r for d in sorted(agenda) for r in agenda[d]]
    for r in filas:
        r["ausentes"] = r["esperados"] - r["validos"] - r["invalidos"]
        r["cobertura_pct"] = round(100*r["validos"]/r["esperados"], 4)
        r["completa"] = r["validos"] == r["esperados"]
    def cobertura(rs):
        return dict(sesiones=len(rs), completas=sum(r["completa"] for r in rs),
            sin_barras=sum(r["ausentes"]==r["esperados"] for r in rs),
            minutos_esperados=sum(r["esperados"] for r in rs),
            minutos_validos=sum(r["validos"] for r in rs),
            minutos_invalidos=sum(r["invalidos"] for r in rs),
            minutos_ausentes=sum(r["ausentes"] for r in rs))
    resumen = dict(meta=dict(archivo=path.name, lado="BID (declarado)", zona=zona, sello=sello,
        inicio=inicio.isoformat(), fin=fin.isoformat(), primera_utc=primera.isoformat(),
        ultima_utc=ultima.isoformat(), sha256_prefijo=sha.hexdigest(), bytes_prefijo=bytes_leidos,
        volumen_usado=False, reserva="No se interpretan precios posteriores al límite",
        notas=["Zona EET/EEST y sello de inicio son convenciones pendientes de confirmación del proveedor.",
               "Sesiones de lunes a viernes, nueve horas locales desde el ancla; cierres convencionales.",
               "Ausentes no equivalen necesariamente a errores: incluyen festivos y cierres del proveedor.",
               "Las sesiones solapadas comparten barras; las coberturas no representan minutos independientes.",
               "El hash corresponde al prefijo leído, no al archivo íntegro."]),
        archivo=dict(total=dict(total), por_anio={y:dict(c) for y,c in sorted(por_anio.items())}),
        cobertura_total=cobertura(filas),
        por_sesion={s:cobertura([r for r in filas if r["sesion"]==s]) for s in ZONAS},
        por_anio={str(y):{s:cobertura([r for r in filas if r["fecha"][:4]==str(y) and r["sesion"]==s])
            for s in ZONAS} for y in range(inicio.year,fin.year+1)})
    with (salida/"cobertura_sesiones.csv").open("w",encoding="utf-8",newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    (salida/"resumen_auditoria.json").write_text(json.dumps(resumen,ensure_ascii=False,indent=2),encoding="utf-8")
    return resumen


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv", required=True, type=Path)
    p.add_argument("--salida", required=True, type=Path)
    p.add_argument("--inicio", type=date.fromisoformat, default=INICIO)
    p.add_argument("--fin", type=date.fromisoformat, default=FIN)
    p.add_argument("--zona", default="Europe/Helsinki")
    p.add_argument("--sello", choices=["inicio","cierre"], default="inicio")
    a = p.parse_args()
    r = auditar(a.csv,a.salida,a.inicio,a.fin,a.zona,a.sello)
    print(json.dumps({k:r[k] for k in ("meta","archivo","cobertura_total","por_sesion")},ensure_ascii=False,indent=2))
    print("Resumen:",a.salida/"resumen_auditoria.json")


if __name__ == "__main__":
    main()
