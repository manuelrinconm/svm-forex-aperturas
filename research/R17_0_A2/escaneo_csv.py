#!/usr/bin/env python3
"""R17.0-A2: full, read-only technical scan; NOT a certified dataset."""
import argparse
import csv
import hashlib
import importlib.util
import itertools
import json
import random
import sys
import tempfile
import time
import unittest
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

A1_HASH = "a3bc80f874a30a9bf722140a46eed487e24227c4a4a618480bf0c31660db518b"
HERE = Path(__file__).resolve().parent
A1_PATH = HERE / "piloto_csv.py"
if not A1_PATH.exists():
    A1_PATH = HERE.parent / "R17_0_A1" / "piloto_csv.py"
if not A1_PATH.is_file() or hashlib.sha256(A1_PATH.read_bytes()).hexdigest() != A1_HASH:
    raise SystemExit("STOP: exact A1 parser missing or SHA-256 mismatch")
spec = importlib.util.spec_from_file_location("r17_a1", A1_PATH)
a1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a1)

EXPECTED_ROWS = dict(zip(a1.NAMES, (
    7852085, 7852089, 7852075, 7852078, 7852093, 7852098, 7852102,
    7852106, 7852112, 7852115, 7852119, 7852125, 7852128, 7852131,
)))
EXPECTED_PILOT_AMBIGUOUS = {n: (161 if "USDJPY_1 Min_Ask" in n else
                                189 if "USDJPY_1 Min_Bid" in n else 0) for n in a1.NAMES}
BASE = datetime(2006, 1, 1)
END = datetime(2026, 12, 22)
MINUTES = (END - BASE).days * 1440
ACCEPTED = "unique_ohlcv"


def price_key(whole, fraction):
    # Exact numerical comparison of nonnegative plain decimal tokens, no quantization.
    # Strip trailing zeroes: finite fractional strings compare lexicographically.
    return int(whole), fraction.rstrip(b"0")


def classify_numeric(parts):
    if len(parts) != 10:
        return a1.classify(parts)
    # Exactly 10 tokens for five numbers => the only possible partition is 2+2+2+2+2.
    if not all(x.isdigit() for x in parts):
        return "unsupported_numeric_grammar"
    o, h, l, c = (price_key(parts[i], parts[i + 1]) for i in (0, 2, 4, 6))
    return ACCEPTED if (0, b"") < l <= min(o, c) <= max(o, c) <= h else "no_valid_candidate"


def validate_pilot(path):
    raw = path.read_bytes()
    r = json.loads(raw)
    expected_summary = {"unique_ohlcv": 699650, "ambiguous_ohlc": 350}
    if (r.get("stage"), r.get("scope"), r.get("certification"), r.get("script_sha256")) != (
            "R17.0-A1", "TECHNICAL_SAMPLE_ONLY", "NOT_CERTIFIED", A1_HASH):
        raise ValueError("unexpected A1 report identity/scope")
    if (r.get("files_expected"), r.get("files_pilot_inspected"), r.get("sample_rows"),
            r.get("states")) != (14, 14, 700000, expected_summary):
        raise ValueError("A1 report does not match reported pilot totals")
    f = r.get("files", [])
    if len(f) != len(a1.NAMES) or {x["file"] for x in f} != set(a1.NAMES):
        raise ValueError("pilot inventory mismatch")
    for x in f:
        name = x["file"]
        want = {"unique_ohlcv": 50000 - EXPECTED_PILOT_AMBIGUOUS[name]}
        if EXPECTED_PILOT_AMBIGUOUS[name]:
            want["ambiguous_ohlc"] = EXPECTED_PILOT_AMBIGUOUS[name]
        if (x.get("status"), x.get("sample_rows"), x.get("states"), x.get("observed_sha256"),
                x.get("expected_sha256")) != (
                "PILOT_INSPECTED", 50000, want, a1.EXPECTED_SHA256[name], a1.EXPECTED_SHA256[name]):
            raise ValueError("pilot per-file mismatch: " + name)
    return hashlib.sha256(raw).hexdigest()


def dump_json(path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("x", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp.rename(path)


def scan_file(path, expected_hash, expected_rows, out, progress=1_000_000):
    initial = path.stat()
    digest = hashlib.sha256()
    counts, widths, chronology = Counter(), Counter(), Counter()
    by_year = defaultdict(Counter)
    seen = bytearray(MINUTES)
    previous = None
    first = last = minimum = maximum = None
    n = offset = quarantined = 0
    start_time = time.monotonic()
    qtemp = out / (path.name + ".quarantine.tsv.tmp")
    qfinal = out / (path.name + ".quarantine.tsv")
    with path.open("rb", buffering=1024 * 1024) as src, qtemp.open("x", encoding="utf-8", newline="") as q:
        header = src.readline()
        digest.update(header)
        offset += len(header)
        if header.rstrip(b" \r\n").removeprefix(b"\xef\xbb\xbf") != a1.HEADER:
            raise ValueError("Unrecognized CSV header")
        writer = csv.writer(q, delimiter="\t", lineterminator="\n")
        writer.writerow(["line_1based", "byte_offset", "length_bytes", "line_sha256", "state"])
        for line in src:
            n += 1
            length = len(line)
            digest.update(line)
            year = "UNKNOWN"
            t = None
            if length > a1.MAX_LINE:
                state = "oversized_row"
            else:
                parts = line.rstrip(b"\r\n").split(b",")
                widths[str(len(parts))] += 1
                t = a1.parse_stamp(parts[0])
                if t is None:
                    state = "invalid_timestamp"
                else:
                    year = str(t.year)
                    if not BASE <= t < END:
                        state = "timestamp_outside_nominal_range"
                        t = None
                    else:
                        state = classify_numeric(parts[1:])
            counts[state] += 1
            by_year[year][state] += 1
            # Timestamp diagnostics include all syntactically valid in-range timestamps
            # even if prices were ambiguous. No timezone normalization, no gap inference.
            if t is not None:
                if first is None:
                    first = minimum = maximum = t
                last = t
                if t < minimum:
                    minimum = t
                if t > maximum:
                    maximum = t
                diff = t - BASE
                idx = diff.days * 1440 + diff.seconds // 60
                if seen[idx]:
                    chronology["repeated_local_timestamp_occurrences"] += 1
                else:
                    seen[idx] = 1
                    chronology["distinct_local_timestamps"] += 1
                if previous is not None:
                    delta = idx - previous
                    if delta == 0:
                        chronology["adjacent_equal_local_timestamp"] += 1
                    elif delta < 0:
                        chronology["backwards_local_timestamp"] += 1
                    elif delta == 1:
                        chronology["next_minute"] += 1
                    else:
                        chronology["local_gap_gt_1_minute"] += 1
                        chronology["slots_skipped_on_positive_transitions"] += delta - 1
                        chronology["largest_positive_gap_minutes"] = max(
                            chronology["largest_positive_gap_minutes"], delta)
                previous = idx
            else:
                previous = None
            if state != ACCEPTED:
                writer.writerow([n + 1, offset, length, hashlib.sha256(line).hexdigest(), state])
                quarantined += 1
            offset += length
            if progress and n % progress == 0:
                print(f"  {path.name}: {n:,}/{expected_rows:,} | cuarentena={quarantined:,}",
                      file=sys.stderr, flush=True)
        q.flush()
    final = path.stat()
    observed = digest.hexdigest()
    checks = {
        "sha256_matches": observed == expected_hash,
        "row_count_matches": n == expected_rows,
        "bytes_reconcile": offset == initial.st_size,
        "source_stat_stable": (initial.st_size, initial.st_mtime_ns, initial.st_ino) ==
                              (final.st_size, final.st_mtime_ns, final.st_ino),
        "state_counts_reconcile": sum(counts.values()) == n and quarantined == n - counts[ACCEPTED],
        "year_state_counts_reconcile": sum(sum(c.values()) for c in by_year.values()) == n,
        "field_counts_reconcile": sum(widths.values()) + counts["oversized_row"] == n,
        "timestamp_counts_reconcile": (
            chronology["distinct_local_timestamps"] + chronology["repeated_local_timestamp_occurrences"] ==
            n - counts["oversized_row"] - counts["invalid_timestamp"] - counts["timestamp_outside_nominal_range"]),
    }
    status = "FULL_SCAN_INSPECTED" if all(checks.values()) else "BLOCKED_IDENTITY_OR_RECONCILIATION"
    # Publish quarantine pointers only for an intact, reconciled original.
    if status == "FULL_SCAN_INSPECTED":
        qtemp.rename(qfinal)
        with qfinal.open("rb") as qstream:
            qhash = hashlib.file_digest(qstream, "sha256").hexdigest()
        quarantine_file = qfinal.name
    else:
        qtemp.unlink()
        quarantine_file = qhash = None
    return {
        "file": path.name, "status": status, "checks": checks,
        "expected_sha256": expected_hash, "observed_sha256": observed,
        "bytes": offset, "expected_rows": expected_rows, "rows": n,
        "states": dict(counts), "field_counts": dict(widths),
        "states_by_local_year": {y: dict(c) for y, c in sorted(by_year.items())},
        "chronology_local_unresolved": dict(chronology),
        "first_local_timestamp": first.isoformat(sep=" ") if first else None,
        "last_local_timestamp": last.isoformat(sep=" ") if last else None,
        "min_local_timestamp": minimum.isoformat(sep=" ") if minimum else None,
        "max_local_timestamp": maximum.isoformat(sep=" ") if maximum else None,
        "quarantine_rows": quarantined, "quarantine_index": quarantine_file,
        "quarantine_index_sha256": qhash, "elapsed_seconds": round(time.monotonic() - start_time, 3),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path)
    p.add_argument("--manifest", type=Path)
    p.add_argument("--pilot-report", type=Path)
    p.add_argument("--output-dir", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        return 0 if unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    if not all((args.source, args.manifest, args.pilot_report, args.output_dir)):
        p.error("all input paths and output-dir required")
    src, out = args.source.resolve(), args.output_dir.resolve()
    if out.is_relative_to(src) or out.exists():
        p.error("choose new output directory outside original CSV directory")
    try:
        manifest = a1.read_manifest(args.manifest)
        if manifest != a1.EXPECTED_SHA256:
            raise ValueError("Original recorded SHA-256 manifest mismatch")
        pilot_sha = validate_pilot(args.pilot_report)
    except (OSError, ValueError, KeyError, TypeError) as e:
        p.error(str(e))
    out.mkdir(parents=True, exist_ok=False)
    results = []
    for i, name in enumerate(a1.NAMES, 1):
        print(f"[{i}/14] Escaneo completo y SHA-256: {name}", file=sys.stderr, flush=True)
        try:
            r = scan_file(src / name, manifest[name], EXPECTED_ROWS[name], out)
        except (OSError, ValueError) as e:
            r = {"file": name, "status": "BLOCKED_READ_OR_HEADER", "error": type(e).__name__}
        results.append(r)
        dump_json(out / (name + ".receipt.json"), r)
        print(f"  {r['status']} | {r.get('rows', 0):,} filas | {r.get('states', {})}",
              file=sys.stderr, flush=True)
        if r["status"] != "FULL_SCAN_INSPECTED":
            # Fail closed; the partial aggregate is clearly marked; do not process later files.
            break
    inspected = [r for r in results if r["status"] == "FULL_SCAN_INSPECTED"]
    counts = Counter()
    by_file = {}
    for r in inspected:
        counts.update(r["states"])
        by_file[r["file"]] = r["states"]
    completed = len(inspected) == len(a1.NAMES)
    report = {
        "stage": "R17.0-A2", "scope": "TECHNICAL_FULL_SCAN_ONLY",
        "status": "FULL_SCAN_COMPLETE" if completed else "BLOCKED_PARTIAL_SCAN",
        "certification": "NOT_CERTIFIED", "timezone": "EET_HEADER_UNRESOLVED",
        "expected_files": len(a1.NAMES), "files_full_inspected": len(inspected),
        "expected_rows": sum(EXPECTED_ROWS.values()), "rows_verified": sum(counts.values()),
        "states": dict(counts), "pilot_report_sha256": pilot_sha,
        "a1_script_sha256": A1_HASH, "a2_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "files": results,
        "limitations": ["Uniqueness conditional on A1 grammar; no price authentication.",
                        "Local timestamps only; repeated stamps and gaps are not UTC findings.",
                        "Quarantine pointers reference original rows, not repaired values.",
                        "No normalized bars/Parquet, no BID/ASK pairing or multi-pair coverage.",
                        "2025-26 technical integrity only; no training, evaluation, labels or warmup."],
    }
    dump_json(out / "informe_A2.json", report)
    summary = {k: report[k] for k in ("stage", "status", "expected_files", "files_full_inspected",
                                       "expected_rows", "rows_verified", "states", "certification")}
    summary["states_by_file"] = by_file
    print(json.dumps(summary, indent=2))
    print(f"Informe agregado: {out / 'informe_A2.json'}", flush=True)
    return 0 if completed else 1


class Tests(unittest.TestCase):
    def test_fast_path_exact_parity(self):
        rng = random.Random(3017)
        for _ in range(20000):
            parts = [str(rng.randrange(0, 10 ** rng.randrange(1, 6))).encode() for _ in range(10)]
            for j in range(10):
                parts[j] = b"0" * rng.randrange(0, 4) + parts[j] + (
                    b"0" * rng.randrange(0, 4) if j % 2 else b"")
            self.assertEqual(classify_numeric(parts), a1.classify(parts))

    def test_fast_path_valid_decimals(self):
        for raw in (b"1,10,1,100,1,1,1,1000,0,00",
                    b"117,75,117,75,117,735,117,744,334,3",
                    b"0,00001,0,000010,0,00001,0,0000100,0,0",
                    b"0001,02,01,0201,001,020,1,02001,0,0"):
            self.assertEqual(classify_numeric(raw.split(b",")), ACCEPTED)

    def test_fast_path_unsupported_and_invalid(self):
        for raw in (b"1,0,1,0,1,1,1,0,0,0", b"1,0,1,0,0,0,1,0,0,0",
                    b"1,0,1,0,1,0,1,0,0,-1", b"1,0,1,0,1,0,1,0,0,"):
            self.assertEqual(classify_numeric(raw.split(b",")), a1.classify(raw.split(b",")))

    def test_variable_width_parity(self):
        for raw in (b"1,1,1,1,1,1", b"1,1,1,1,0,2", b"2,1,3,2,0", b"1,2,1,2,0",
                    b"1,18436,1,1845,1,18436,1,18437,528", b"1,1,1,1"):
            self.assertEqual(classify_numeric(raw.split(b",")), a1.classify(raw.split(b",")))

    @staticmethod
    def fixture(directory):
        path = directory / "fixture.csv"
        rows = [
            b"2006.01.02 00:00:00,1,10,1,100,1,1,1,1000,0,00\r\n",
            b"2006.01.02 00:02:00,1,1,1,1,1,1\r\n",
            b"2006.01.02 00:00:00,1,1,1,1,0,2\r\n",
            b"2006.01.02 00:00:00,2,1,3,2,0\r\n",
            b"2006.01.02 00:03:00,1,2,1,2,0\r\n",
            b"2006.02.30 00:00:00,1,2,1,2,0\r\n",
            b"2005.12.31 23:59:00,1,2,1,2,0\r\n",
            b"2006.01.02 00:04:00,1,2,1,2,0",
        ]
        data = a1.HEADER + b"\r\n" + b"".join(rows)
        path.write_bytes(data)
        return path, data, rows

    def test_complete_scan_and_quarantine(self):
        with tempfile.TemporaryDirectory() as d:
            directory = Path(d)
            path, data, rows = self.fixture(directory)
            r = scan_file(path, hashlib.sha256(data).hexdigest(), len(rows), directory, 0)
            self.assertEqual(r["status"], "FULL_SCAN_INSPECTED")
            self.assertTrue(all(r["checks"].values()))
            self.assertEqual(r["states"], {
                "unique_ohlcv": 3, "ambiguous_ohlc": 1, "unique_ohlc_ambiguous_volume": 1,
                "no_valid_candidate": 1, "invalid_timestamp": 1, "timestamp_outside_nominal_range": 1})
            self.assertEqual(r["quarantine_rows"], 5)
            chrono = r["chronology_local_unresolved"]
            self.assertEqual(chrono["repeated_local_timestamp_occurrences"], 2)
            self.assertEqual(chrono["distinct_local_timestamps"], 4)
            self.assertEqual(chrono["backwards_local_timestamp"], 1)
            self.assertEqual(chrono["adjacent_equal_local_timestamp"], 1)
            self.assertEqual(chrono["local_gap_gt_1_minute"], 2)
            with (directory / r["quarantine_index"]).open() as f:
                entries = list(csv.DictReader(f, delimiter="\t"))
            for e in entries:
                start, length = int(e["byte_offset"]), int(e["length_bytes"])
                original = data[start:start + length]
                self.assertEqual(hashlib.sha256(original).hexdigest(), e["line_sha256"])
                self.assertEqual(original, rows[int(e["line_1based"]) - 2])
            self.assertEqual(path.read_bytes(), data)

    def test_hash_failure_blocks_publication(self):
        with tempfile.TemporaryDirectory() as d:
            path, data, rows = self.fixture(Path(d))
            r = scan_file(path, "0" * 64, len(rows), Path(d), 0)
            self.assertEqual(r["status"], "BLOCKED_IDENTITY_OR_RECONCILIATION")
            self.assertIsNone(r["quarantine_index"])
            self.assertFalse(list(Path(d).glob("*.tsv*")))

    def test_row_count_failure_blocks_publication(self):
        with tempfile.TemporaryDirectory() as d:
            path, data, rows = self.fixture(Path(d))
            r = scan_file(path, hashlib.sha256(data).hexdigest(), len(rows) - 1, Path(d), 0)
            self.assertEqual(r["status"], "BLOCKED_IDENTITY_OR_RECONCILIATION")
            self.assertFalse(r["checks"]["row_count_matches"])

    def test_oversized_row(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "fixture.csv"
            data = a1.HEADER + b"\n" + b"9" * (a1.MAX_LINE + 1) + b"\n"
            path.write_bytes(data)
            r = scan_file(path, hashlib.sha256(data).hexdigest(), 1, Path(d), 0)
            self.assertEqual(r["status"], "FULL_SCAN_INSPECTED")
            self.assertEqual(r["states"], {"oversized_row": 1})

    def test_new_inventory_total(self):
        self.assertEqual(set(EXPECTED_ROWS), set(a1.NAMES))
        self.assertEqual(sum(EXPECTED_ROWS.values()), 109929456)
        self.assertEqual(sum(EXPECTED_PILOT_AMBIGUOUS.values()), 350)

    def test_pilot_report_contract(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "pilot.json"
            report = {"stage": "R17.0-A1", "scope": "TECHNICAL_SAMPLE_ONLY",
                      "certification": "NOT_CERTIFIED", "script_sha256": A1_HASH,
                      "files_expected": 14, "files_pilot_inspected": 14, "sample_rows": 700000,
                      "states": {"unique_ohlcv": 699650, "ambiguous_ohlc": 350}, "files": []}
            for n in a1.NAMES:
                states = {"unique_ohlcv": 50000 - EXPECTED_PILOT_AMBIGUOUS[n]}
                if EXPECTED_PILOT_AMBIGUOUS[n]:
                    states["ambiguous_ohlc"] = EXPECTED_PILOT_AMBIGUOUS[n]
                report["files"].append({"file": n, "status": "PILOT_INSPECTED", "sample_rows": 50000,
                                        "states": states, "observed_sha256": a1.EXPECTED_SHA256[n],
                                        "expected_sha256": a1.EXPECTED_SHA256[n]})
            path.write_text(json.dumps(report))
            self.assertEqual(validate_pilot(path), hashlib.sha256(path.read_bytes()).hexdigest())
            report["files"][0]["observed_sha256"] = "0" * 64
            path.write_text(json.dumps(report))
            with self.assertRaises(ValueError):
                validate_pilot(path)


if __name__ == "__main__":
    sys.exit(main())

