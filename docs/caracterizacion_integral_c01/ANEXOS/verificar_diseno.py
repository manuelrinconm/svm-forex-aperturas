"""Comprobaciones auxiliares C01. Sólo calendario y ejemplos algebraicos.

No implementa el lector C03. No recibe archivos de mercado ni llama a flujos
de ejecución. Con --legado se requiere PYTHONPATH con el código auditado.
"""

import argparse
import csv
import hashlib
import io
import itertools
import json
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from importlib.resources import files
from pathlib import Path
from zoneinfo import ZoneInfo

import tzdata

NOMBRES = ("Asia/Tokyo", "Europe/London", "America/New_York", "Europe/Helsinki")
MIN = timedelta(minutes=1)
UTC = timezone.utc


def exigir(condicion, motivo):
    if not condicion:
        raise ValueError(motivo)


def zonas():
    zonas_iana, hashes = {}, {}
    for nombre in NOMBRES:
        datos = files("tzdata.zoneinfo").joinpath(*nombre.split("/")).read_bytes()
        hashes[nombre] = hashlib.sha256(datos).hexdigest()
        zonas_iana[nombre] = ZoneInfo.from_file(io.BytesIO(datos), key=nombre)
    return zonas_iana, hashes


def instante(d, h, z):
    naive = datetime.combine(d, time(h))
    candidatos = {naive.replace(tzinfo=z, fold=f).astimezone(UTC) for f in (0, 1)}
    validos = {t for t in candidatos if t.astimezone(z).replace(tzinfo=None) == naive}
    exigir(len(validos) == 1, "Hora inexistente o ambigua")
    return validos.pop()


def solape(a, b):
    return max(0, (min(a[1], b[1]) - max(a[0], b[0])) // MIN)


def parcial(a, h):
    return (h - a[0]) // MIN if a[0] < h < a[1] else None


def calendario(z, legado):
    if legado:
        from potencial_eurusd import ancla
    res = []
    d = date(2016, 1, 1)
    while d < date(2020, 1, 1):
        if d.weekday() < 5:
            intervalos = []
            r = dict(fecha=d.isoformat(), dia_iso=d.isoweekday())
            for zona, clave, hora, nombre in zip(
                NOMBRES[:3],
                ("tk", "ld", "ny"),
                (9, 8, 8),
                ("Tokio", "Londres", "Nueva York"),
                strict=True,
            ):
                t, e = [instante(d, h, z[zona]) for h in (hora, hora + 9)]
                exigir(t.date() == e.date() == d and e - t == 540 * MIN, "Extremos")
                if legado:
                    exigir(ancla(nombre, d) == t, "Ancla heredada")
                intervalos.append((t, e))
                r[clave + "_utc"] = t.strftime("%H:%M")
                r[clave + "_fin_utc"] = e.strftime("%H:%M")
                r[clave + "_offset_min"] = t.astimezone(z[zona]).utcoffset() // MIN
            a, b, c = intervalos
            h = [parcial(a, b[0]), parcial(b, c[0]), parcial(c, b[1])]
            exigir(None not in h, "Hito fuera de sesión")
            ab, bc, ac = solape(a, b), solape(b, c), solape(a, c)
            exigir(
                ac == 0 and ab == 540 - h[0] and bc == 540 - h[1] == h[2], "Traslapes"
            )
            marcas = sorted(set(itertools.chain(*intervalos)))
            tramos = [
                (x, y, tuple(i for i, (u, v) in enumerate(intervalos) if u <= x < v))
                for x, y in itertools.pairwise(marcas)
            ]
            exigir(
                [s for _, _, s in tramos] == [(0,), (0, 1), (1,), (1, 2), (2,)],
                "Partición",
            )
            union = sum((y - x) // MIN for x, y, s in tramos if s)
            exigir(union == 3 * 540 - ab - bc, "Unión")
            alt = instante(d, 16, z[NOMBRES[1]])
            exigir(parcial(c, alt) == bc - 60, "Sensibilidad Londres")
            r.update(
                tk_par_min=h[0],
                ld_par_min=h[1],
                ny_par_min=h[2],
                tk_ld_min=ab,
                ld_ny_min=bc,
                tk_ny_min=ac,
                union_min=union,
                ny_par_ld16_min=parcial(c, alt),
            )
            res.append(r)
        d += timedelta(days=1)
    return res


def cotas(seq):
    pico, inf, sup, c, mc, tc, lmin = [seq[0][0], 0, 0, seq[0][0], 0, seq[0][0], 0]
    for a, h, bajo, b in seq:
        inf = max(inf, pico - bajo, a - bajo, h - b)
        sup = max(sup, inf, h - bajo)
        pico = max(pico, h)
        tc = max(tc, b)
        mc = max(mc, tc - b)
        lmin += abs(a - c) + 2 * (h - bajo) - abs(b - a)
        c = b
    return mc, inf, sup, lmin


def reflejar(seq):
    return [
        (300000 - a, 300000 - bajo, 300000 - h, 300000 - b) for a, h, bajo, b in seq
    ]


def por_orden(seq):
    # Enumeración independiente de las dos rutas extremas de cada barra.
    descensos, ascensos, longitudes = [], [], []
    for orden in itertools.product((0, 1), repeat=len(seq)):
        valores = []
        for (a, h, bajo, b), u in zip(seq, orden, strict=True):
            valores.extend((a, h, bajo, b) if u else (a, bajo, h, b))
        descensos.append(max(max(valores[: j + 1]) - p for j, p in enumerate(valores)))
        ascensos.append(max(p - min(valores[: j + 1]) for j, p in enumerate(valores)))
        longitudes.append(sum(abs(y - x) for x, y in itertools.pairwise(valores)))
    return (
        (min(descensos), max(descensos)),
        (min(ascensos), max(ascensos)),
        min(longitudes),
    )


def algebra():
    barras = [
        (a, h, bajo, b)
        for a, h, bajo, b in itertools.product((1, 2, 3), repeat=4)
        if bajo <= min(a, b) <= max(a, b) <= h
    ]
    counts = Counter()
    for n in (1, 2, 3):
        for s in itertools.product(barras, repeat=n):
            di, ui, minimo = por_orden(s)
            v, w = cotas(s), cotas(reflejar(s))
            exigir(v[1:3] == di and w[1:3] == ui, "Cotas")
            exigir(
                v[3] == minimo == w[3] and v[0] <= di[0] and w[0] <= ui[0], "Longitud"
            )
            exigir(cotas([tuple(p + 31 for p in b) for b in s]) == v, "Traslación")
            counts["secuencias"] += 1
            counts["rutas_extremas_con_multiplicidad"] += 2**n
    return dict(counts)


def comparar():
    from caracterizacion.perfiles_sesion import ventanas
    from caracterizacion.preparar_aperturas import objetivo

    pruebas = Counter()
    for n in (1, 30, 60, 120, 135, 180, 240, 270, 300, 405, 420, 480, 540):
        for k in range(12):
            s = []
            for i in range(n):
                o = 100000 + (i * (k + 3)) % 17
                b = o + (i + 2 * k) % 7 - 3
                if k == 0:
                    o = b = 100000
                elif i == n - 1:
                    b = 100000 + (k % 3 - 1) * 13
                s.append((o, max(o, b) + k % 4, min(o, b) - k % 3, b))
            v = ventanas(s, n)[0]
            d = abs(s[-1][-1] - s[0][0])
            sg = (s[-1][-1] > s[0][0]) - (s[-1][-1] < s[0][0])
            m, lo, hi, lmin = cotas(s if sg >= 0 else reflejar(s))
            if not sg:
                m = lo = hi = -1
            x = [s[0][0]] + [b[3] for b in s]
            largo = sum(abs(a - b) for a, b in itertools.pairwise(x))
            exigir(
                tuple(v[[0, 1, 3, 4, 5, 6, 7]]) == (d, m, sg, largo, lmin, lo, hi),
                "Ventanas",
            )
            pruebas["inicio_cero"] += 1
            if n == 30:
                # Contrato de compatibilidad. No se generan clases ni perfiles.
                y = objetivo(s)
                exigir(
                    y["d_pips"] == d / 10 and y["signo_diagnostico"] == sg, "Ancla 30"
                )
                for label, valor in (("inf", lo), ("sup", hi)):
                    exigir(
                        y["m_" + label + "_pips"] == (valor / 10 if d else None),
                        "Cota 30",
                    )
                exigir(
                    y["u_inf"] == (d / (d + hi) if d else 0), "Forma inferior de origen"
                )
                exigir(
                    y["u_sup"] == (d / (d + lo) if d else 0), "Forma superior de origen"
                )
                pruebas["contrato_30"] += 1
    return dict(pruebas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--legado", action="store_true")
    args = parser.parse_args()
    z, huellas = zonas()
    rows = calendario(z, args.legado)
    exigir(len(rows) == 1043, "Número de fechas")
    a, b, c = 0 * MIN, 60 * MIN, 120 * MIN
    for h in (a, b, c):
        exigir(parcial((a, b), h) is None, "Hito no interior")
    exigir(solape((a, b), (b, c)) == 0, "Contacto sin solape")
    for d in (date(2019, 3, 31), date(2019, 10, 27)):
        try:
            instante(d, 1, z["Europe/London"])
        except ValueError:
            continue
        raise ValueError("Hora local no unívoca admitida")
    casos = Counter((r["tk_par_min"], r["ld_par_min"], r["ny_par_min"]) for r in rows)
    exigir(
        set(casos) == {(480, 300, 240), (420, 300, 240), (480, 240, 300)},
        "Configuraciones",
    )
    rep = {
        "python": sys.version.split()[0],
        "tzdata": tzdata.__version__,
        "iana": tzdata.IANA_VERSION,
        "tzif_sha256": huellas,
        "fechas": len(rows),
        "plazas_fecha": 3 * len(rows),
        "patrones_minutos_tk_ld_ny": {str(k): v for k, v in sorted(casos.items())},
        "union_minutos": sum(r["union_min"] for r in rows),
        "algebra": algebra(),
        "anclas_contrastadas": 0,
        "legado": None,
    }
    if args.legado:
        import numpy

        rep.update(
            numpy=numpy.__version__,
            legado=comparar(),
            anclas_contrastadas=3 * len(rows),
        )
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    raw = buf.getvalue().encode()
    rep["calendario_sha256"] = hashlib.sha256(raw).hexdigest()
    args.salida.mkdir(exist_ok=False, parents=True)
    (args.salida / "calendario_2016_2019.csv").write_bytes(raw)
    (args.salida / "control.json").write_bytes(
        (json.dumps(rep, indent=2, sort_keys=True) + "\n").encode()
    )


if __name__ == "__main__":
    main()
