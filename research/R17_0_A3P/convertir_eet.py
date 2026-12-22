#!/usr/bin/env python3
"""R17.0-A3P: provisional UTC conversion using original CSVs, no new data."""
import argparse
import csv
import gzip
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo, TZPATH

import piloto_csv as a1

A1_SHA = "a3bc80f874a30a9bf722140a46eed487e24227c4a4a618480bf0c31660db518b"
A2_SHA = "3b0c6031681eb855d1e6e4642625d426814ca117d662f50b47dea3f4143cdd3b"
REF = "EURUSD_1 Min_Bid_2006.01.01_2026.12.21.csv"
RULES = ("FIXED_2", "EET_CIVIL_EU", "EET_US_DST")
NY = ZoneInfo("America/New_York")
EU = ZoneInfo("Europe/Helsinki")
M = timedelta(minutes=1)
LIMIT = datetime(2025, 1, 1)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def signature(path):
    s = path.stat()
    return s.st_size, s.st_mtime_ns, s.st_ino


def offsets(t, rule):
    if rule == "FIXED_2":
        return (120,)
    if rule == "EET_CIVIL_EU":
        found = set()
        for fold in (0, 1):
            local = t.replace(tzinfo=EU, fold=fold)
            utc = local.astimezone(timezone.utc)
            if utc.astimezone(EU).replace(tzinfo=None) == t:
                found.add(int(local.utcoffset().total_seconds() // 60))
        return tuple(sorted(found))
    if rule == "EET_US_DST":
        found = []
        for off in (120, 180):
            utc = (t - off * M).replace(tzinfo=timezone.utc)
            actual = 120 + int(utc.astimezone(NY).dst().total_seconds() // 60)
            if off == actual:
                found.append(off)
        return tuple(found)
    raise ValueError("unknown rule")


@lru_cache(maxsize=128)
def hour_offsets(hour, rule):
    # The relevant 2006–26 EU/US transitions occur at hour boundaries.
    # Check both endpoints; fall back to the exact per-minute rule if different.
    first, last = offsets(hour, rule), offsets(hour + 59 * M, rule)
    return first if first == last else None


def to_utc(t, rule):
    opts = hour_offsets(t.replace(minute=0), rule)
    if opts is None:
        opts = offsets(t, rule)
    if len(opts) != 1:
        return None, "ambiguous_local_time" if len(opts) > 1 else "nonexistent_local_time"
    return t - opts[0] * M, None


def ny_near(utc, weekday, minute):
    if utc is None:
        return False
    et = utc.replace(tzinfo=timezone.utc).astimezone(NY)
    return et.weekday() == weekday and abs(et.hour * 60 + et.minute - minute) <= 5


def gap_fits(before, after):
    return {r: ny_near(to_utc(before, r)[0], 4, 16 * 60 + 59)
            and ny_near(to_utc(after, r)[0], 6, 17 * 60) for r in RULES}


def eligible(before, after):
    return (before < LIMIT and after < LIMIT and before.weekday() in (4, 5)
            and after.weekday() in (6, 0)
            and timedelta(hours=36) <= after - before <= timedelta(hours=84))


def choose(gaps):
    fits = Counter({r: 0 for r in RULES})
    contrast = Counter({(r, s): 0 for r in RULES for s in RULES if r != s})
    year_counts = {}
    for year, flags in gaps:
        yr = year_counts.setdefault(str(year), Counter({"eligible": 0, **dict.fromkeys(RULES, 0)}))
        yr["eligible"] += 1
        for r in RULES:
            fits[r] += flags[r]
            yr[r] += flags[r]
            for s in RULES:
                if r != s and flags[r] and not flags[s]:
                    contrast[r, s] += 1
    n = len(gaps)
    # A conservative predeclared schedule-consistency diagnostic, not a source proof.
    candidates = [r for r in RULES if n and fits[r] / n >= 0.70
                  and all(contrast[r, s] >= 20 and contrast[s, r] <= 2
                          for s in RULES if s != r)]
    return {"weekend_candidates": n, "both_endpoints_within_5m": dict(fits),
            "exclusive_fits": {f"{r}_vs_{s}": v for (r, s), v in contrast.items()},
            "by_local_year": {y: dict(c) for y, c in year_counts.items()},
            "selected_rule": candidates[0] if len(candidates) == 1 else None,
            "evidence": "SCHEDULE_CONSISTENCY_ONLY_NOT_INDEPENDENT_UTC"}


def get_stamp(line):
    t = a1.parse_stamp(line.split(b",", 1)[0])
    if t is None:
        raise ValueError("invalid timestamp despite A2")
    return t


def check_header(line):
    if line.rstrip(b" \r\n").removeprefix(b"\xef\xbb\xbf") != a1.HEADER:
        raise ValueError("original EET header mismatch")


def diagnostic(path, receipt):
    before = signature(path)
    h = hashlib.sha256()
    gaps = []
    previous = None
    n = 0
    with path.open("rb", buffering=1024 * 1024) as f:
        header = f.readline()
        check_header(header)
        h.update(header)
        for line in f:
            h.update(line)
            n += 1
            # Never inspect holdout prices or use holdout timestamps for selection.
            if line[:4] >= b"2025":
                continue
            t = get_stamp(line)
            if previous is not None:
                if t <= previous:
                    raise ValueError("local source not strictly increasing")
                if eligible(previous, t):
                    gaps.append((t.year, gap_fits(previous, t)))
            previous = t
    if h.hexdigest() != receipt["observed_sha256"] or signature(path) != before or n != receipt["rows"]:
        raise ValueError("diagnostic source identity mismatch")
    return choose(gaps)


def receipts(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != A2_SHA:
        raise ValueError("A2 aggregate report differs from the received audited JSON")
    r = json.loads(raw)
    if (r["stage"], r["status"], r["rows_verified"], r["files_full_inspected"]) != (
            "R17.0-A2", "FULL_SCAN_COMPLETE", 109929456, 14):
        raise ValueError("invalid A2 report")
    result = {x["file"]: x for x in r["files"]}
    if set(result) != set(a1.NAMES) or len(r["files"]) != 14:
        raise ValueError("A2 inventory mismatch")
    for name, x in result.items():
        if x["observed_sha256"] != a1.EXPECTED_SHA256[name] or not all(x["checks"].values()):
            raise ValueError("A2 identity/check mismatch")
    return result


def quarantine(path, r):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != r["quarantine_index_sha256"]:
        raise ValueError("A2 quarantine hash mismatch")
    entries = {}
    for q in csv.DictReader(raw.decode("utf-8").splitlines(), delimiter="\t"):
        line = int(q["line_1based"])
        if line in entries or not 2 <= line <= r["rows"] + 1:
            raise ValueError("A2 quarantine line invalid")
        entries[line] = (int(q["byte_offset"]), int(q["length_bytes"]), q["line_sha256"], q["state"])
    if len(entries) != r["quarantine_rows"]:
        raise ValueError("A2 quarantine count mismatch")
    return entries


def numeric(line):
    parts = line.rstrip(b"\r\n").split(b",")[1:]
    if len(parts) == 10:
        if not all(x.isdigit() for x in parts):
            raise ValueError("unexpected numeric grammar")
        # A2 established exact unique valid OHLCV, and source identity is checked.
        return b",".join(parts[i] + b"." + parts[i+1] for i in range(0, 10, 2))
    valid = a1.candidates(parts)
    if valid is None or len(valid) != 1:
        raise ValueError("unexpected non-unique row outside A2 quarantine")
    return ",".join(format(x, "f") for x in next(iter(valid))).encode("ascii")


def convert_file(path, r, q, dest, rule, progress=1_000_000):
    before = signature(path)
    h = hashlib.sha256()
    counts = Counter()
    q_states = Counter()
    by_year = {}
    prev_utc = None
    prev_local = None
    first_utc = last_utc = None
    n = offset = 0
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    if dest.exists() or tmp.exists():
        raise ValueError("output already exists")
    try:
        with path.open("rb", buffering=1024*1024) as f, tmp.open("xb") as gzfile, gzip.GzipFile(
                fileobj=gzfile, mode="wb", compresslevel=1, mtime=0) as dst:
            header = f.readline()
            check_header(header)
            h.update(header)
            offset = len(header)
            dst.write(b"timestamp_utc,timestamp_eet,source_line,open,high,low,close,volume\n")
            batch = []
            for line in f:
                n += 1
                h.update(line)
                t = get_stamp(line)
                if prev_local is not None and t <= prev_local:
                    raise ValueError("local timestamp not increasing")
                prev_local = t
                utc, err = to_utc(t, rule)
                if utc is not None:
                    if prev_utc is not None and utc <= prev_utc:
                        raise ValueError("UTC not increasing under provisional hypothesis")
                    prev_utc = utc
                entry = q.get(n + 1)
                if entry is not None:
                    if entry[:3] != (offset, len(line), hashlib.sha256(line).hexdigest()):
                        raise ValueError("A2 quarantine pointer does not match original")
                    q_states[entry[3]] += 1
                    state = "a2_quarantine"
                elif err is not None:
                    state = err
                elif t >= LIMIT or utc >= LIMIT:
                    state = "holdout_not_materialized"
                else:
                    state = "written"
                    first_utc = first_utc or utc
                    last_utc = utc
                    batch.append(utc.isoformat(sep=" ").encode() + b"Z," +
                                 line.split(b",", 1)[0] + b"," + str(n+1).encode() + b"," + numeric(line) + b"\n")
                    if len(batch) >= 8192:
                        dst.write(b"".join(batch))
                        batch.clear()
                counts[state] += 1
                by_year.setdefault(str(t.year), Counter())[state] += 1
                offset += len(line)
                if progress and n % progress == 0:
                    print(f"  {n:,}/{r['rows']:,} filas; escritas {counts['written']:,}", flush=True)
            if batch:
                dst.write(b"".join(batch))
        want_q = {k: v for k, v in r["states"].items() if k != "unique_ohlcv"}
        if (h.hexdigest() != r["observed_sha256"] or n != r["rows"] or offset != r["bytes"]
                or signature(path) != before or sum(counts.values()) != n
                or dict(q_states) != want_q or counts["a2_quarantine"] != len(q)):
            raise ValueError("source identity or reconciliation failed")
        tmp.rename(dest)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return {"source": path.name, "source_sha256": h.hexdigest(), "rows": n,
            "states": dict(counts), "by_local_year": {y: dict(c) for y, c in by_year.items()},
            "first_written_utc": first_utc.isoformat()+"Z" if first_utc else None,
            "last_written_utc": last_utc.isoformat()+"Z" if last_utc else None,
            "output": dest.name, "output_bytes": dest.stat().st_size, "output_sha256": sha(dest)}


def write_report(out, report):
    path = out / "informe_A3P.json"
    tmp = out / "informe_A3P.json.tmp"
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def tz_hash(name):
    for root in TZPATH:
        p = Path(root) / name
        if p.is_file():
            return sha(p)
    raise ValueError("system IANA timezone data missing")


def run(src, a2_path, out):
    if sha(Path(a1.__file__)) != A1_SHA:
        raise ValueError("A1 parser integrity failed")
    entries = receipts(a2_path)
    if out.exists() or out.is_relative_to(src) or src.is_relative_to(out):
        raise ValueError("choose new output directory separate from originals")
    out.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(out.parent).free < 10 * 1024**3:
        raise ValueError("at least 10 GiB free required for derived compressed CSVs")
    # Check quarantine indexes up front; output has no 2025–26 prices.
    qsets = {name: quarantine(a2_path.parent / r["quarantine_index"], r) for name, r in entries.items()}
    out.mkdir()
    report = {"stage": "R17.0-A3P", "status": "INCOMPLETE", "certification": "NOT_CERTIFIED",
              "timezone": "PROVISIONAL", "timestamp_convention": "UNVERIFIED",
              "a2_report_sha256": A2_SHA, "script_sha256": sha(Path(__file__)),
              "tzdata_sha256": {z: tz_hash(z) for z in ("America/New_York", "Europe/Helsinki")},
              "files": []}
    write_report(out, report)
    try:
        print("Diagnóstico temporal EURUSD BID (sólo 2006–2024):", flush=True)
        report["diagnostic"] = diagnostic(src / REF, entries[REF])
        rule = report["diagnostic"]["selected_rule"]
        print(json.dumps(report["diagnostic"], indent=2), flush=True)
        if rule is None:
            report["status"] = "UTC_UNRESOLVED_NO_CONVERSION"
            write_report(out, report)
            return 1
        report["rule"] = rule
        for i, name in enumerate(a1.NAMES, 1):
            print(f"[{i}/14] {name} | {rule}", flush=True)
            dest = out / (Path(name).stem + "__UTC_PROVISIONAL_2006_2024.csv.gz")
            report["files"].append(convert_file(src / name, entries[name], qsets[name], dest, rule))
            write_report(out, report)
        totals = Counter()
        for r in report["files"]:
            totals.update(r["states"])
        if sum(totals.values()) != 109929456 or totals["a2_quarantine"] != 81691:
            raise ValueError("full library reconciliation failed")
        report["totals"] = dict(totals)
        report["status"] = "COMPLETE_PROVISIONAL"
        write_report(out, report)
        print(json.dumps({"status": report["status"], "rule": rule, "totals": dict(totals)}, indent=2))
        return 0
    except (OSError, ValueError, KeyError) as e:
        report["status"] = "BLOCKED_PARTIAL"
        report["error"] = str(e)
        write_report(out, report)
        raise
    finally:
        print(f"Informe: {out / 'informe_A3P.json'}", flush=True)


class Tests(unittest.TestCase):
    def test_regimes(self):
        for day, eu, us in (("2006-03-29",180,120),("2007-03-14",120,180),
                            ("2024-01-17",120,120),("2024-07-17",180,180),
                            ("2024-10-30",120,180)):
            t = datetime.fromisoformat(day+"T12:00:00")
            self.assertEqual(offsets(t,"EET_CIVIL_EU"),(eu,))
            self.assertEqual(offsets(t,"EET_US_DST"),(us,))

    def test_ambiguous_and_missing(self):
        for t, state in ((datetime(2024,3,31,3,30),"nonexistent_local_time"),
                         (datetime(2024,10,27,3,30),"ambiguous_local_time")):
            self.assertEqual(to_utc(t,"EET_CIVIL_EU"),(None,state))

    def test_hour_cache_exact_on_transition_days(self):
        for day in ("2006-03-26","2006-04-02","2006-10-29","2007-03-11",
                    "2024-03-10","2024-03-31","2024-10-27","2024-11-03"):
            start = datetime.fromisoformat(day)
            for i in range(1440):
                t = start + i*M
                for rule in RULES:
                    actual = offsets(t, rule)
                    result, error = to_utc(t,rule)
                    self.assertEqual(result, t-actual[0]*M if len(actual)==1 else None)
                    self.assertEqual(error is None, len(actual)==1)

    def test_schedule_selection(self):
        first = datetime(2006,1,6)
        for expected in RULES:
            gaps = []
            for w in range(19*52):
                friday = first + timedelta(weeks=w)
                et0 = friday.replace(hour=16,minute=59,tzinfo=NY)
                et1 = (friday+timedelta(days=2)).replace(hour=17,tzinfo=NY)
                u0,u1 = (x.astimezone(timezone.utc).replace(tzinfo=None) for x in (et0,et1))
                def local(u):
                    return next(t for t in (u+120*M,u+180*M) if to_utc(t,expected)[0]==u)
                t0,t1 = local(u0),local(u1)
                gaps.append((t1.year,gap_fits(t0,t1)))
            self.assertEqual(choose(gaps)["selected_rule"],expected)

    def test_tie_unresolved(self):
        self.assertIsNone(choose([(2024,{r:True for r in RULES})]*100)["selected_rule"])

    def test_numeric(self):
        line=b"2024.01.17 00:00:00,1,18436,1,1845,1,18436,1,18437,528,1\n"
        self.assertEqual(numeric(line),b"1.18436,1.1845,1.18436,1.18437,528.1")
        self.assertEqual(numeric(b"2024.01.17 00:00:00,1,2,1,2,0"),b"1,2,1,2,0")
        with self.assertRaises(ValueError):
            numeric(b"2024.01.17 00:00:00,1,1,1,1,1,1")

    def test_conversion_and_hash_failure(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d); p=base/"src.csv"; dest=base/"out.csv.gz"
            head=a1.HEADER+b"\n"
            l1=b"2024.01.17 00:00:00,1,2,1,2,0\n"
            l2=b"2024.01.17 00:01:00,1,1,1,1,1,1\n"
            l3=b"2025.01.01 00:00:00,1,2,1,2,0\n"
            data=head+l1+l2+l3; p.write_bytes(data)
            q={3:(len(head+l1),len(l2),hashlib.sha256(l2).hexdigest(),"ambiguous_ohlc")}
            r={"rows":3,"bytes":len(data),"observed_sha256":sha(p),
               "states":{"unique_ohlcv":2,"ambiguous_ohlc":1}}
            report=convert_file(p,r,q,dest,"EET_CIVIL_EU",0)
            self.assertEqual(report["states"],{"written":1,"a2_quarantine":1,"holdout_not_materialized":1})
            self.assertIn(b"2024-01-16 22:00:00Z,2024.01.17 00:00:00,2,1,2,1,2,0",gzip.decompress(dest.read_bytes()))
            self.assertEqual(p.read_bytes(),data)
            dest.unlink(); r["observed_sha256"]="0"*64
            with self.assertRaises(ValueError):
                convert_file(p,r,q,dest,"EET_CIVIL_EU",0)
            self.assertFalse(dest.exists())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--source",type=Path)
    p.add_argument("--a2-report",type=Path)
    p.add_argument("--output-dir",type=Path)
    args=p.parse_args()
    if args.self_test:
        return 0 if unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    if not all((args.source,args.a2_report,args.output_dir)):
        p.error("--source, --a2-report, --output-dir required")
    try:
        return run(args.source.resolve(),args.a2_report.resolve(),args.output_dir.resolve())
    except (OSError,ValueError,KeyError) as e:
        p.error(str(e))


if __name__=="__main__":
    sys.exit(main())
