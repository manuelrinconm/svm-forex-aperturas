"""Auditoría descriptiva independiente. Sólo tablas derivadas del corte P04."""

import argparse
import hashlib
import json
import math
import platform
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

KEY = ["fecha", "sesion", "apertura_utc"]
Y = ["d_pips", "u_inf", "u_sup"]
SITES = {
    "Tokio": ("Asia/Tokyo", 9),
    "Londres": ("Europe/London", 8),
    "Nueva York": ("America/New_York", 8),
}
PERIODS = ["2016-2019", "2020-2024"]
ACT = "pre30_rango_vela_medio_pips"
FORM = "pre30_forma_inf"
TOL = 1e-12
REPS = 5000
SEED = 14042024


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(p):
    return pd.read_csv(p, float_precision="round_trip", encoding="utf-8-sig")


def metadata(path):
    return json.loads(path.read_text(encoding="utf8"))


def save(data, path):
    pd.DataFrame(data).to_csv(
        path, index=False, float_format="%.12g", lineterminator="\n"
    )


def verify_files(root):
    inventory = metadata(Path(__file__).with_name("insumos.json"))
    files = inventory["archivos"]
    for f in files:
        if not f["ruta"].startswith("research/predictiva/"):
            continue
        b = (root / f["ruta"]).read_bytes()
        check(hashlib.sha256(b).hexdigest() == f["sha256"], "SHA-256: " + f["ruta"])
        check(
            hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()
            == f["git_blob"],
            "Git: " + f["ruta"],
        )
    base = root / "research/predictiva"
    m1 = metadata(base / "p01/manifiesto.json")
    m3 = metadata(base / "p03b/manifiesto.json")
    check(m1["sha256_prefijo"] == m3["sha256_prefijo"], "prefijo declarado")
    summary = metadata(base / "p04/resumen.json")
    for folder, meta in [("p01", m1), ("p03b", m3)]:
        for name, h in meta["sha256_salidas"].items():
            check(
                hashlib.sha256((base / folder / name).read_bytes()).hexdigest()
                == h
                == summary["hashes"][name],
                name,
            )
    return base, m1, m3


def schedule():
    rows = []
    for day in pd.bdate_range("2016-01-01", "2024-12-31"):
        for site, (zone, hour) in SITES.items():
            t = datetime.combine(day.date(), time(hour), ZoneInfo(zone)).astimezone(
                ZoneInfo("UTC")
            )
            rows.append((day.date().isoformat(), site, t.isoformat()))
    return pd.DataFrame(rows, columns=KEY)


def close(a, b, why):
    check(np.allclose(a, b, rtol=0, atol=TOL, equal_nan=True), why)


def cohort(base, m1, m3):
    data = schedule()
    for filename in (
        "p01/cobertura.csv",
        "p01/predictores_candidatos.csv",
        "p01/objetivos_v2.csv",
        "p03b/predictores_estructura.csv",
    ):
        chunk = read(base / filename)
        check(
            len(chunk) == len(data) == 7044 and not chunk.duplicated(KEY).any(),
            filename,
        )
        data = data.merge(chunk, on=KEY, how="inner", validate="one_to_one")
        check(len(data) == 7044, "agenda " + filename)
    data = data.sort_values("apertura_utc").reset_index(drop=True)
    t = pd.to_datetime(data.apertura_utc, utc=True)
    check((t.dt.strftime("%Y-%m-%d") == data.fecha_utc).all(), "fecha UTC")
    for c, offset in (
        ("prediccion_utc", -1),
        ("corte_utc", -1),
        ("etiqueta_fin_utc", 30),
    ):
        check(
            (
                pd.to_datetime(data[c], utc=True) == t + pd.Timedelta(minutes=offset)
            ).all(),
            c,
        )
    for w, count in [
        ("pre30", 30),
        ("pre31", 31),
        ("pre60", 60),
        ("pre120", 120),
        ("pre121", 121),
        ("post30", 30),
    ]:
        columns = data[[w + "_" + v for v in ("validos", "invalidos", "ausentes")]]
        check(
            (columns.ge(0).all(axis=1) & columns.sum(axis=1).eq(count)).all(),
            "cobertura " + w,
        )
    check(
        (
            data.elegible.eq(1)
            == (data.pre120_validos.eq(120) & data.post30_validos.eq(30))
        ).all(),
        "elegible",
    )
    for s, z in data.groupby("sesion"):
        counts = {
            "eventos": len(z),
            "elegibles": int(z.elegible.sum()),
            "post30": int(z.post30_validos.eq(30).sum()),
        }
        counts.update(
            {f"pre{h}": int(z[f"pre{h}_validos"].eq(h).sum()) for h in (30, 60, 120)}
        )
        check(counts == m1["por_sesion"][s], "conteos P01")
        check(
            z[m3["variables"]].count().to_dict() == m3["por_sesion"][s], "conteos P03B"
        )
        close(
            z.historia_previa,
            z.F01.notna().cumsum().shift(fill_value=0).clip(upper=60),
            "historia previa",
        )
        # Rehacer F03 con las últimas 60 F01 válidas previas, independientemente de Y.
        values = z.F01.dropna()
        hist = np.lib.stride_tricks.sliding_window_view(values.to_numpy(), 61)
        med = np.median(hist[:, :60], axis=1)
        den = 1.4826 * np.median(abs(hist[:, :60] - med[:, None]), axis=1)
        q25, q75 = np.quantile(hist[:, :60], [0.25, 0.75], axis=1)
        den = np.where(den > 0, den, (q75 - q25) / 1.349)
        close(
            z.loc[values.index[60:], "F03"],
            (hist[:, -1] - med) / np.where(den > 0, den, np.nan),
            "F03",
        )
    check(data[m3["variables"]].count().to_dict() == m3["no_nulos"], "márgenes P03B")
    check(data.F01.notna().equals(data.pre31_validos.eq(31)), "soporte F01")
    check(
        data[Y].notna().eq(data.post30_validos.eq(30), axis=0).all().all(),
        "soporte de Y",
    )
    check(not np.isinf(data.select_dtypes("number").values).any(), "infinito")
    p1 = list(read(base / "p01/predictores_candidatos.csv").columns[3:])
    for h in (30, 60, 120):
        prefix = f"pre{h}_"
        fields = [x for x in p1 if x.startswith(prefix)]
        check(
            len(fields) == 11
            and data[fields]
            .notna()
            .eq(data[prefix + "validos"].eq(h), axis=0)
            .all()
            .all(),
            prefix,
        )
        z = data[fields].dropna().rename(columns=lambda x, pref=prefix: x[len(pref) :])
        close(z.neto_pips.abs(), z.abs_pips, "neto")
        close(
            z.eficiencia,
            (z.abs_pips / z.recorrido_pips).where(z.recorrido_pips.ne(0), 0),
            "eficiencia",
        )
        check(
            (z.rango_pips.ge(z.abs_pips) & z.posicion_cierre.between(0, 1)).all(),
            "rango",
        )
    for d, lo, hi, mi, ms in [
        ("d_pips", "u_inf", "u_sup", "m_inf_pips", "m_sup_pips"),
        (
            "pre30_abs_pips",
            FORM,
            "pre30_forma_sup",
            "pre30_retroceso_inf_pips",
            "pre30_retroceso_sup_pips",
        ),
    ]:
        v = data[d]
        check(
            data[[mi, ms]].notna().eq(v.gt(0), axis=0).all().all(),
            "soporte de retroceso",
        )
        check(
            (data.loc[v.gt(0), mi].between(0, data.loc[v.gt(0), ms])).all(), "cotas m"
        )
        for u, m in ((lo, ms), (hi, mi)):
            close(data[u], (v / (v + data[m])).mask(v.eq(0), 0), u)
    data["year"] = t.dt.year
    data["monday"] = t.dt.weekday.eq(0)
    return data, p1, m3["variables"]


def derived(a):
    out = {}
    activity = {}
    for h in (30, 60, 120):
        x = a[f"pre{h}_rango_vela_medio_pips"]
        activity[h] = x
        hist = (
            x.dropna()
            .groupby(a.sesion)
            .transform(lambda v: v.shift().rolling(60).median())
        )
        out[f"actividad{h}_relativa60eventos"] = (
            (x + 0.1) / (hist.reindex(a.index) + 0.1)
        ).map(math.log)
    for i, j in [(30, 60), (60, 120), (30, 120)]:
        out[f"log_actividad{i}_{j}"] = ((activity[i] + 0.1) / (activity[j] + 0.1)).map(
            math.log
        )
    for h in (30, 60, 120):
        out[f"extremidad{h}"] = abs(2 * a[f"pre{h}_posicion_cierre"] - 1)
        out[f"balance_signos{h}"] = abs(
            a[f"pre{h}_fraccion_alcista"] - a[f"pre{h}_fraccion_bajista"]
        )
    for i, j in [(30, 60), (60, 120)]:
        net = a[f"pre{i}_neto_pips"]
        out[f"cambio_neto{i}_{j}"] = abs(net / i - (a[f"pre{j}_neto_pips"] - net) / i)
    return pd.DataFrame(out)


def periods(a):
    yield PERIODS[0], a.year < 2020
    yield PERIODS[1], a.year >= 2020
    for year in range(2016, 2025):
        yield str(year), a.year.eq(year)


def compare(label, actual, reference, keys, metrics, checks, dest):
    lhs, rhs = (
        actual.set_index(keys).sort_index(),
        reference.set_index(keys).sort_index(),
    )
    check(
        lhs.index.is_unique and rhs.index.is_unique and lhs.index.equals(rhs.index),
        label + " claves",
    )
    fields = metrics + ["n"]
    diff = (lhs[fields] - rhs[fields]).abs()
    bad = (diff > TOL) | (lhs[fields].isna() != rhs[fields].isna())
    fail = bad.any(axis=1)
    checks.append(
        {
            "tabla": label,
            "filas": len(lhs),
            "discrepantes": int(fail.sum()),
            "error_max": float(diff.max().max()),
            "conteos_distintos": int(bad.n.sum()),
        }
    )
    if fail.any():
        log = (
            lhs.loc[fail, fields]
            .add_suffix("_replica")
            .join(rhs.loc[fail, fields].add_suffix("_publicado"))
        )
        save(log.reset_index(), dest / (label + "_diferencias.csv"))


def correlations(a, p1, pa, pb, base, checks, dest):
    names = p1 + pa + pb
    records = {k: [] for k in ("p02", "p02_red", "p03a", "p04")}
    redundant = []
    for s, z in a.groupby("sesion"):
        for period, dates in periods(z):
            for label, mask, xs, sample in [
                ("p02", z.elegible.eq(1), p1, "comun"),
                ("p03a", z.a3, pa, "comun"),
                ("p04", z.common, names, "comun"),
                ("p04", z.d_pips.notna(), names, "disponible"),
            ]:
                block = z.loc[dates & mask, xs + Y]
                # pandas calcula rangos promedios de nuevo para cada par completo.
                cor = block.corr(method="spearman")
                counts = block[xs].count()
                for x in xs:
                    for y in Y:
                        records[label].append(
                            [s, period, sample, int(counts[x]), x, y, cor.loc[x, y]]
                        )
                if period not in PERIODS or sample != "comun":
                    continue
                for i, x in enumerate(xs):
                    for y in xs[i + 1 :]:
                        row = [s, period, sample, len(block), x, y, cor.loc[x, y]]
                        if label == "p02":
                            records["p02_red"].append(row)
                        if label == "p04":
                            redundant.append([x, y, abs(cor.loc[x, y])])
    frames = {
        k: pd.DataFrame(v, columns=["s", "p", "sample", "n", "x", "y", "rho"])
        for k, v in records.items()
    }
    for label, filename in [
        ("p02", "p02/asociaciones.csv"),
        ("p02_red", "p02/redundancia.csv"),
        ("p03a", "p03/asociaciones_derivadas.csv"),
        ("p04", "p04/asociaciones.csv"),
    ]:
        ref = read(base / filename).rename(
            columns={"period": "p", "feature": "x", "target": "y"}
        )
        keys = ["s", "p", "x", "y"] + (["sample"] if label == "p04" else [])
        compare(label, frames[label], ref, keys, ["rho"], checks, dest)
    red = pd.DataFrame(redundant, columns=["x", "y", "abs_rho"])
    stats = red.groupby(["x", "y"]).abs_rho.agg(["min", "max", "count"]).reset_index()
    save(
        stats[(stats["min"] >= 0.90) & (stats["count"] == 6)],
        dest / "redundancia_estable.csv",
    )
    return frames["p04"]


def groups(a, names, base, checks, dest):
    bins = []
    joint = []
    diagnostics = []
    for s, z in a.loc[a.common].groupby("sesion"):
        before = z.year < 2020
        for name, col in [(ACT, "act"), (FORM, "form")]:
            cuts = np.quantile(z.loc[before, name], [1 / 3, 2 / 3], method="linear")
            a.loc[z.index, col] = np.searchsorted(cuts, z[name], side="left") + 1
        for x in names:
            cuts = np.quantile(z.loc[before, x], [0.2, 0.4, 0.6, 0.8], method="linear")
            labels = np.searchsorted(cuts, z[x], side="left")
            for p, mask in zip(PERIODS, [before, ~before]):
                for j in range(5):
                    part = z.loc[mask & (labels == j), Y]
                    stats = [
                        val for y in Y for val in (part[y].mean(), part[y].median())
                    ]
                    bins.append(
                        [
                            s,
                            p,
                            x,
                            j + 1,
                            cuts[j - 1] if j else np.nan,
                            cuts[j] if j < 4 else np.nan,
                            len(part),
                            *stats,
                        ]
                    )
        z = a.loc[z.index]
        for p, mask in zip(PERIODS, [before, ~before]):
            for i in (1, 2, 3):
                for j in (1, 2, 3):
                    part = z.loc[mask & z.act.eq(i) & z.form.eq(j), Y]
                    joint.append([s, p, i, j, len(part), *part.mean()])
        for p, mask in periods(z):
            for i, part in z.loc[mask].groupby("act"):
                diagnostics.append(
                    [
                        s,
                        p,
                        int(i),
                        len(part),
                        part.d_pips.mean(),
                        part.d_pips.median(),
                        part.u_inf.mean(),
                        part.u_sup.mean(),
                        part.m_inf_pips.mean(),
                        part.m_sup_pips.mean(),
                        int(part.d_pips.eq(0).sum()),
                        part.d_pips.quantile(0.9),
                    ]
                )
    ref = read(base / "p04/quintiles.csv")
    b = pd.DataFrame(bins, columns=ref.columns)
    compare(
        "quintiles",
        b,
        ref,
        ["s", "p", "x", "bin"],
        ["lower", "upper", *ref.columns[7:]],
        checks,
        dest,
    )
    ref = read(base / "p04/conjunto_actividad_forma.csv")
    compare(
        "cruce",
        pd.DataFrame(joint, columns=ref.columns),
        ref,
        ["s", "p", "actividad", "forma_previa"],
        list(ref.columns[5:]),
        checks,
        dest,
    )
    activity = diagnostics_frame(diagnostics)
    save(activity, dest / "actividad.csv")
    annual = activity[activity.periodo.isin([str(y) for y in range(2020, 2025)])]
    contrasts = {}
    for value in [
        "d_media",
        "d_mediana",
        "ui_media",
        "us_media",
        "ms_media_si_d_positiva",
    ]:
        table = annual.pivot(index=["plaza", "periodo"], columns="tercil", values=value)
        contrasts[value] = table[3] - table[1]
    save(pd.DataFrame(contrasts).reset_index(), dest / "contrastes_anuales.csv")
    return b


def diagnostics_frame(rows):
    return pd.DataFrame(
        rows,
        columns=[
            "plaza",
            "periodo",
            "tercil",
            "n",
            "d_media",
            "d_mediana",
            "ui_media",
            "us_media",
            "mi_media_si_d_positiva",
            "ms_media_si_d_positiva",
            "d_cero",
            "d_p90",
        ],
    )


def selection(a, dest):
    rows = []
    for s, z in a.groupby("sesion"):
        for subset, mask in [
            ("total", z.year > 0),
            ("lunes", z.monday),
            ("martes_viernes", ~z.monday),
        ]:
            b = z.loc[mask]
            eligible = b.elegible.eq(1)
            obs = b.d_pips.notna()
            rows.append(
                {
                    "plaza": s,
                    "grupo": subset,
                    "agenda": len(b),
                    "y": int(obs.sum()),
                    "h30": int((obs & b.pre30_validos.eq(30)).sum()),
                    "h60": int((obs & b.pre60_validos.eq(60)).sum()),
                    "p01": int(eligible.sum()),
                    "p03a": int(b.a3.sum()),
                    "p04": int(b.common.sum()),
                    "perdidas_pre120": int((obs & ~eligible).sum()),
                    "sin_historia": int((eligible & ~b.a3).sum()),
                    "cero_previo_tras_historia": int(
                        (b.a3 & b.pre30_abs_pips.eq(0)).sum()
                    ),
                    "otros_tras_historia": int(
                        (b.a3 & ~b.common & b.pre30_abs_pips.ne(0)).sum()
                    ),
                    "d_h60_excluidos_p01": b.loc[
                        obs & ~eligible & b.pre60_validos.eq(60), "d_pips"
                    ].mean(),
                    "d_elegibles": b.loc[eligible, "d_pips"].mean(),
                }
            )
    save(rows, dest / "seleccion.csv")
    check(
        a.loc[a.a3 & ~a.common & a.pre30_abs_pips.ne(0), "F11"].isna().all(),
        "otra ausencia",
    )
    monday = a.loc[(a.sesion == "Tokio") & a.monday].copy()
    monday["hora_ny"] = (
        pd.to_datetime(monday.apertura_utc, utc=True)
        .dt.tz_convert("America/New_York")
        .dt.hour
    )
    monday["y_observable"] = monday.d_pips.notna()
    monday["h60_con_y"] = monday.y_observable & monday.pre60_validos.eq(60)
    monday["h30_con_y"] = monday.y_observable & monday.pre30_validos.eq(30)
    summary = (
        monday.groupby(["hora_ny", "y_observable", "pre120_validos"])
        .agg(
            n=("fecha", "size"),
            con_h30=("h30_con_y", "sum"),
            con_h60=("h60_con_y", "sum"),
            elegibles=("elegible", "sum"),
            comun=("common", "sum"),
        )
        .reset_index()
    )
    save(summary, dest / "lunes_tokio.csv")
    rows = []
    for group in [*SITES, "Total"]:
        z = a.loc[a.d_pips.notna() & ((a.sesion == group) | (group == "Total"))]
        width = z.u_sup - z.u_inf
        pos = z.d_pips.gt(0)
        rows.append(
            {
                "plaza": group,
                "n": len(z),
                "d_cero": int((~pos).sum()),
                "cota_distinta": int(width.gt(0).sum()),
                "ancho_medio": width.mean(),
                "p95_ancho": width.quantile(0.95),
                "max_ancho": width.max(),
                "rho_d_ui": z.d_pips.corr(z.u_inf, method="spearman"),
                "rho_d_ms": z.d_pips[pos].corr(z.m_sup_pips[pos], method="spearman"),
                "rho_ui_us": z.u_inf.corr(z.u_sup, method="spearman"),
            }
        )
    save(rows, dest / "geometria.csv")


def variable_audit(a, names, assoc, bins, dest):
    # Correlaciones agregadas y estrictamente intra-año. Misma muestra para cada pareja.
    rows = []
    tab = assoc.set_index(["s", "x", "sample", "p", "y"])
    for s, z in a.loc[a.common].groupby("sesion"):
        post = z.loc[z.year.ge(2020)]
        centered = post.groupby("year")[names + Y].rank()
        scale = centered.groupby(post.year).transform(
            lambda c: (c - c.mean()) / c.std(ddof=0)
        )
        within = scale.corr()
        for x in names:
            r = {"plaza": s, "variable": x, "n_comun": len(post)}
            for y in Y:
                common = tab.loc[(s, x, "comun", PERIODS[1], y)]
                available = tab.loc[(s, x, "disponible", PERIODS[1], y)]
                years = [
                    tab.loc[(s, x, "comun", str(k), y), "rho"]
                    for k in range(2020, 2025)
                ]
                r["n_propia"] = int(available.n)
                r[y + "_ref"] = tab.loc[(s, x, "comun", PERIODS[0], y), "rho"]
                r[y + "_post"] = common.rho
                r[y + "_propia"] = available.rho
                r[y + "_intra"] = within.loc[x, y]
                r[y + "_min"] = min(years)
                r[y + "_max"] = max(years)
                r[y + "_positivos"] = sum(v > 0 for v in years)
                # Contraste descriptivo no lineal. Extremos Q1 y Q5 juntos frente a Q3.
                for p, suffix in zip(PERIODS, ["ref", "post"]):
                    q = bins.loc[
                        (bins.s == s) & (bins.x == x) & (bins.p == p)
                    ].set_index("bin")
                    extremes = q.loc[[1, 5]]
                    value = np.nan
                    if q.loc[[1, 3, 5], "n"].min() > 0:
                        value = (
                            np.average(extremes[y + "_mean"], weights=extremes.n)
                            - q.loc[3, y + "_mean"]
                        )
                    r[y + "_extremos_menos_centro_" + suffix] = value
            rows.append(r)
    save(rows, dest / "diagnostico_62.csv")


def session_context(a, dest):
    # Otra plaza del mismo día UTC. Sólo actividad previa a la apertura anterior.
    result = []
    for earlier, later in [
        ("Tokio", "Londres"),
        ("Tokio", "Nueva York"),
        ("Londres", "Nueva York"),
    ]:
        lag = a.loc[a.sesion.eq(earlier), ["fecha_utc", "prediccion_utc", ACT]]
        joined = (
            a.loc[a.sesion.eq(later) & a.common]
            .merge(lag, on="fecha_utc", suffixes=("", "_prev"), validate="one_to_one")
            .dropna(subset=[ACT + "_prev"])
        )
        check(
            (joined.prediccion_utc_prev < joined.prediccion_utc).all(),
            "orden de plazas",
        )
        for p, part in zip(
            PERIODS, [joined[joined.year < 2020], joined[joined.year >= 2020]]
        ):
            for y in Y:
                x = ACT + "_prev"
                raw = part[x].corr(part[y], method="spearman")
                # Rangos centrados y escalados dentro de año y tercil actual.
                keys = [part.year, part.act]
                ranks = part.groupby(["year", "act"])[[x, y]].rank()
                normalized = ranks.groupby(keys).transform(
                    lambda v: (v - v.mean()) / v.std(ddof=0)
                )
                result.append(
                    {
                        "origen": earlier,
                        "destino": later,
                        "periodo": p,
                        "objetivo": y,
                        "n": len(part),
                        "n_estratos": int(normalized.dropna().shape[0]),
                        "rho": raw,
                        "rho_estratificada": normalized[x].corr(normalized[y]),
                    }
                )
    save(result, dest / "contexto_plazas.csv")


def intervals(a, dest):
    # Fechas hábiles UTC completas, incluso las que carecen de una o más plazas.
    # Bloques circulares por año. Las tres plazas reciben los mismos índices.
    post = a.loc[a.year.ge(2020)]
    days = pd.Index(sorted(post.fecha_utc.unique()))
    positions = [np.flatnonzero(days.str.startswith(str(y))) for y in range(2020, 2025)]
    matrices, descriptions = [], []
    for s in SITES:
        z = (
            post.loc[(post.sesion == s) & post.common]
            .set_index("fecha_utc")
            .reindex(days)
        )
        for low, high, label, cols in [
            (z.act.eq(1), z.act.eq(3), "actividad", [*Y, "m_inf_pips", "m_sup_pips"]),
            (
                z.act.eq(3) & z.form.eq(1),
                z.act.eq(3) & z.form.eq(3),
                "forma_en_actividad_alta",
                Y,
            ),
        ]:
            for col in cols:
                for mask in (low, high):
                    vals = z[col].where(mask)
                    matrices.extend(
                        [vals.fillna(0).values, vals.notna().astype(float).values]
                    )
                descriptions.append([s, label, col])
    matrix = np.column_stack(matrices)

    def difference(sums):
        means = sums[..., ::2] / sums[..., 1::2]
        return means[..., 1::2] - means[..., ::2]

    estimate = difference(matrix.sum(axis=0))
    rows = []
    for length in (5, 10, 20):
        rng = np.random.default_rng(SEED + length)
        out = np.zeros((REPS, matrix.shape[1]))
        for pos in positions:
            values = matrix[pos]
            n, k = len(pos), len(pos) // length
            cumulative = np.vstack(
                (np.zeros(values.shape[1]), np.vstack((values, values)).cumsum(0))
            )
            offsets = rng.integers(n, size=(REPS, k))
            # Al agregar sumas y conteos se mantienen los denominadores de cada réplica.
            block = cumulative[length : length + n] - cumulative[:n]
            for j in range(k):
                out += block[offsets[:, j]]
            offset = rng.integers(n, size=REPS)
            out += cumulative[offset + n % length] - cumulative[offset]
        check((out[:, 1::2] > 0).all(), "réplica sin observaciones")
        lo, hi = np.quantile(difference(out), [0.025, 0.975], axis=0)
        for j, (s, contrast, target) in enumerate(descriptions):
            rows.append(
                {
                    "plaza": s,
                    "contraste": contrast,
                    "objetivo": target,
                    "bloque": length,
                    "n_bajo": int(matrix[:, 4 * j + 1].sum()),
                    "n_alto": int(matrix[:, 4 * j + 3].sum()),
                    "delta": estimate[j],
                    "li95": lo[j],
                    "ls95": hi[j],
                }
            )
    save(rows, dest / "intervalos_bloques.csv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--raiz",
        required=True,
        type=Path,
        help="raíz del repositorio en el corte auditado",
    )
    parser.add_argument(
        "--salida", required=True, type=Path, help="directorio nuevo para agregados"
    )
    opts = parser.parse_args()
    dest = opts.salida
    base, m1, m3 = verify_files(opts.raiz)
    dest.mkdir(parents=True, exist_ok=False)
    a, p1, pb = cohort(base, m1, m3)
    tr = derived(a)
    a = pd.concat([a, tr], axis=1)
    a["a3"] = a.elegible.eq(1) & tr.notna().all(axis=1)
    a["common"] = a.a3 & a[pb].notna().all(axis=1)
    names = p1 + list(tr) + pb
    check(len(set(names)) == 62, "lista de variables")
    check(
        (a.common == (a[names + Y].notna().all(axis=1) & a.elegible.eq(1))).all(),
        "muestra común",
    )
    checks = []
    assoc = correlations(a, p1, list(tr), pb, base, checks, dest)
    bins = groups(a, names, base, checks, dest)
    save(checks, dest / "replica.csv")
    selection(a, dest)
    variable_audit(a, names, assoc, bins, dest)
    session_context(a, dest)
    intervals(a, dest)
    old = read(base / "p03/asociaciones.csv")
    check(
        not old.duplicated(
            ["sesion", "variable", "cohorte", "periodo", "objetivo"]
        ).any(),
        "P03 alternativo",
    )
    results = {
        "corte": metadata(Path(__file__).with_name("insumos.json"))["commit"],
        "tipo": "auditoría descriptiva de derivados 2016-2024",
        "tolerancia_absoluta": TOL,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "agenda": len(a),
        "objetivos": int(a.d_pips.count()),
        "elegibles": int(a.elegible.sum()),
        "p03a": int(a.a3.sum()),
        "p04": int(a.common.sum()),
        "cero_previo": int(a.pre30_abs_pips.eq(0).sum()),
        "referencia": int((a.common & a.year.lt(2020)).sum()),
        "posterior": int((a.common & a.year.ge(2020)).sum()),
        "grupos_utc": int(a.fecha_utc.nunique()),
        "bootstrap": {
            "replicas": REPS,
            "semilla_base": SEED,
            "bloques": [5, 10, 20],
            "generador": "PCG64, semilla base + longitud",
            "cortes": "fijos 2016-2019",
        },
        "tabla_alterna_p03": {
            "filas": len(old),
            "variables": old.variable.nunique(),
            "cohortes": sorted(old.cohorte.unique()),
            "uso": "Sólo inventario y claves. No alimenta la lista de 62.",
        },
        "comprobaciones": checks,
    }
    (dest / "resultado.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print(json.dumps(results, ensure_ascii=False))
    check(
        not any(v["discrepantes"] for v in checks), "Revisar las diferencias tabuladas"
    )


if __name__ == "__main__":
    main()
