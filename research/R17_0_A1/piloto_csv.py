#!/usr/bin/env python3
"""R17.0-A1: read-only pilot for ambiguous JForex CSV exports.

No prices are exported, no timezone is assigned, no model is run.
Only aggregate diagnostics and original SHA-256 values are written.
"""
import argparse
import hashlib
import itertools
import json
import re
import sys
import tempfile
import unittest
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path

PAIRS = ("AUDUSD", "EURUSD", "GBPUSD", "NZDUSD", "USDCAD", "USDCHF", "USDJPY")
SIDES = ("Ask", "Bid")
NAMES = tuple(f"{p}_1 Min_{s}_2006.01.01_2026.12.21.csv" for p in PAIRS for s in SIDES)
EXPECTED_SHA256 = dict(zip(NAMES, (
    "4da6aab08f63ea84789165ae40a790e06a5867b8da7250015de4130eba9da1af",
    "481ff28ff9a2be4892a22043fffdf9b4d915b063c4a8e8ddfe88b463266cfa12",
    "31c7c8542f01aa7352d2698b8e9a6f736b716ae42990e7af0b63ec9305540b1f",
    "2478e0c8cef5374fb845b0001a68a380f79da4268987a119ad47d47802c3333b",
    "b180bd89ae94f09b4edabcd5772f32754272f33e340f604fcecd155860108d8b",
    "bc8ea8ba09ce0a0ced4439881ba46a5019ba1c7646bfbdd9192db2dab99e7658",
    "642076337538eeaccaf314781783b064e95452768dee86b848267ae07a9b837d",
    "aba5b6eff793188c0d48edd0521a191d8aec4e3d8f971a29185a153a64549d3f",
    "708ca9371b54d699cea8ad6eaae772368fa006ac8911120f6e310b7b6e5f915c",
    "7fc22527a3c1d293a4fac4e1c7fbd826daa4582f48f34981f2492e0dab6e6bab",
    "b4bde22622207426f583facea0c404522d002afa1b2c40be3e7cf7eb8ebe0fbd",
    "a22d5df0a9482e2c1a8308092725855d03356d6081ade890752b528b080493b2",
    "95cc9668230068c1be5c36b48cb34876839161e6695cc61a2b16737439ba117c",
    "454b940999fa9a0e378d3c151a43ea651fa8da2d058fddf8728d5d3cacdffd37",
)))
HEADER = b"Time (EET),Open,High,Low,Close,Volume"
FRACTIONS = (0, 25, 50, 75, 98)
DIGITS = re.compile(rb"[0-9]+")
STAMP = re.compile(rb"[0-9]{4}\.[0-9]{2}\.[0-9]{2} [0-9]{2}:[0-9]{2}:00")
HASH_LINE = re.compile(r"([0-9a-f]{64}) [ *](.+)")
MAX_LINE = 4096
STATES = ("unique_ohlcv", "unique_ohlc_ambiguous_volume", "ambiguous_ohlc",
          "no_valid_candidate", "unsupported_numeric_grammar", "invalid_timestamp", "oversized_row")


def parse_stamp(token):
    if not STAMP.fullmatch(token):
        return None
    try:
        return datetime.fromisoformat(token.decode("ascii").replace(".", "-"))
    except ValueError:
        return None


def candidates(parts):
    """All 5-number partitions: each plain unsigned number has 1 or 2 tokens.
    Decimal values are exact. No price caps, tick precision, continuity,
    spread, or previous/future rows are used to choose a candidate.
    """
    n = len(parts)
    if not 5 <= n <= 10 or any(not DIGITS.fullmatch(x) for x in parts):
        return None
    feasible = set()
    for two in itertools.combinations(range(5), n - 5):
        pos = 0
        vals = []
        for j in range(5):
            if j in two:
                token = parts[pos] + b"." + parts[pos + 1]
                pos += 2
            else:
                token = parts[pos]
                pos += 1
            vals.append(Decimal(token.decode("ascii")))
        o, h, lo, c, v = vals
        if 0 < lo <= min(o, c) <= max(o, c) <= h and v >= 0:
            feasible.add(tuple(vals))
    return feasible


def classify(parts):
    possible = candidates(parts)
    if possible is None:
        return "unsupported_numeric_grammar"
    if not possible:
        return "no_valid_candidate"
    if len(possible) == 1:
        return "unique_ohlcv"
    if len({x[:4] for x in possible}) == 1:
        return "unique_ohlc_ambiguous_volume"
    return "ambiguous_ohlc"


def read_manifest(path, expected=NAMES):
    seen = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = HASH_LINE.fullmatch(line)
        if not m or m[2] in seen:
            raise ValueError("Invalid or duplicate SHA256SUMS entry")
        seen[m[2]] = m[1]
    if set(seen) != set(expected):
        raise ValueError("SHA256SUMS inventory does not match the 14 expected CSV names")
    return seen


def observe_line(line, previous, counts, widths, years, chronology):
    if len(line) > MAX_LINE:
        counts["oversized_row"] += 1
        return None
    parts = line.rstrip(b"\r\n").split(b",")
    widths[str(len(parts))] += 1
    t = parse_stamp(parts[0])
    if t is None:
        counts["invalid_timestamp"] += 1
        return None
    years[str(t.year)] += 1
    counts[classify(parts[1:])] += 1
    if previous is not None:
        delta = (t - previous).total_seconds()
        if delta == 0:
            chronology["adjacent_equal_local_timestamp"] += 1
        elif delta < 0:
            chronology["backwards_local_timestamp"] += 1
        elif delta > 60:
            chronology["local_gap_gt_1_minute"] += 1
        else:
            chronology["next_minute"] += 1
    return t


def sample_stream(stream, size, rows_per_block):
    header = stream.readline(MAX_LINE + 1)
    if header.rstrip(b" \r\n").removeprefix(b"\xef\xbb\xbf") != HEADER:
        raise ValueError("Unrecognized CSV header")
    data_start = stream.tell()
    stop = data_start
    blocks = []
    for pct in FRACTIONS:
        offset = data_start + (size - data_start) * pct // 100
        offset = max(offset, stop)
        if offset >= size:
            continue
        # Align to beginning of complete line; never parse a partial record.
        if offset > data_start:
            stream.seek(offset - 1)
            if stream.read(1) != b"\n":
                stream.readline()
        else:
            stream.seek(data_start)
        start = stream.tell()
        counts, widths, years, chronology = Counter(), Counter(), Counter(), Counter()
        previous = None
        n = 0
        digest = hashlib.sha256()
        for _ in range(rows_per_block):
            line = stream.readline()
            if not line:
                break
            n += 1
            digest.update(line)
            previous = observe_line(line, previous, counts, widths, years, chronology)
        stop = stream.tell()
        blocks.append({"target_percent_bytes": pct, "offset_start": start,
                       "offset_end_exclusive": stop, "sample_bytes_sha256": digest.hexdigest(),
                       "rows": n, "states": dict(counts), "field_counts": dict(widths),
                       "local_year_counts": dict(years), "within_block_local_chronology": dict(chronology)})
    return blocks


def inspect(path, expected_hash, rows_per_block):
    result = {"file": path.name, "expected_sha256": expected_hash}
    stat1 = path.stat()
    result["bytes"] = stat1.st_size
    with path.open("rb") as stream:
        observed = hashlib.file_digest(stream, "sha256").hexdigest()
        result["observed_sha256"] = observed
        if observed != expected_hash:
            result["status"] = "HASH_MISMATCH"
            return result
        stream.seek(0)
        blocks = sample_stream(stream, stat1.st_size, rows_per_block)
    stat2 = path.stat()
    if (stat1.st_size, stat1.st_mtime_ns, stat1.st_ino) != (stat2.st_size, stat2.st_mtime_ns, stat2.st_ino):
        result["status"] = "SOURCE_CHANGED_DURING_READ"
        return result
    states, widths, years, chronology = Counter(), Counter(), Counter(), Counter()
    for block in blocks:
        states.update(block["states"])
        widths.update(block["field_counts"])
        years.update(block["local_year_counts"])
        chronology.update(block["within_block_local_chronology"])
    result.update(status="PILOT_INSPECTED", blocks=blocks, sample_rows=sum(b["rows"] for b in blocks),
                  states=dict(states), field_counts=dict(widths), local_year_counts=dict(years),
                  within_block_local_chronology=dict(chronology))
    if result["sample_rows"] != sum(states.values()):
        raise RuntimeError("Internal row reconciliation failed")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--rows-per-block", type=int, default=10000)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    if not all((args.source, args.manifest, args.output)) or not 1 <= args.rows_per_block <= 100000:
        parser.error("source, manifest, output and rows-per-block in 1..100000 required")
    source = args.source.resolve()
    output = args.output.resolve()
    if output.is_relative_to(source):
        parser.error("output must be outside source directory")
    if output.exists():
        parser.error("output already exists; choose a new path")
    try:
        manifest = read_manifest(args.manifest)
        if manifest != EXPECTED_SHA256:
            raise ValueError("Local manifest differs from the 14 hashes reported by Manuel on 2026-12-21")
    except (OSError, ValueError) as e:
        parser.error(str(e))
    results = []
    for name in NAMES:
        print(f"Verificando SHA-256 y muestreo: {name}", file=sys.stderr, flush=True)
        try:
            result = inspect(source / name, manifest[name], args.rows_per_block)
        except (OSError, ValueError) as e:
            result = {"file": name, "status": "READ_OR_HEADER_ERROR", "error_type": type(e).__name__}
        results.append(result)
        print(f"  {result['status']}: {result.get('sample_rows', 0)} filas; {result.get('states', {})}",
              file=sys.stderr, flush=True)
    totals = Counter()
    for result in results:
        totals.update(result.get("states", {}))
    verified = sum(r["status"] == "PILOT_INSPECTED" for r in results)
    report = {
        "stage": "R17.0-A1", "scope": "TECHNICAL_SAMPLE_ONLY",
        "certification": "NOT_CERTIFIED", "timezone": "EET_HEADER_UNRESOLVED",
        "timestamp_convention": "UNVERIFIED", "numeric_grammar": "unsigned digits; 1 or 2 comma-separated tokens per number",
        "rows_per_block": args.rows_per_block, "target_percent_bytes": FRACTIONS,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "files_expected": len(NAMES), "files_pilot_inspected": verified,
        "sample_rows": sum(totals.values()), "states": dict(totals), "files": results,
        "limitations": ["Sample not random or representative; no coverage estimates.",
                        "Candidate uniqueness conditional on declared grammar, not source authentication.",
                        "Local chronology only within each sampled block; DST unresolved.",
                        "2025-26 technical integrity only; no labels, forecasts or model fitting."],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
        f.write("\n")
    summary = {k: report[k] for k in ("stage", "files_expected", "files_pilot_inspected", "sample_rows", "states", "certification")}
    print(json.dumps(summary, indent=2))
    print(f"Informe: {output}")
    return 0 if verified == len(NAMES) else 1


class Tests(unittest.TestCase):
    def test_eurusd_example(self):
        raw = b"1,18436,1,1845,1,18436,1,18437,528,1"
        self.assertEqual(candidates(raw.split(b",")), {(Decimal("1.18436"), Decimal("1.1845"),
                        Decimal("1.18436"), Decimal("1.18437"), Decimal("528.1"))})

    def test_jpy_example(self):
        self.assertEqual(classify(b"117,75,117,75,117,735,117,744,334,3".split(b",")), "unique_ohlcv")

    def test_integer_price_and_volume(self):
        self.assertEqual(classify(b"1,2,1,2,0".split(b",")), "unique_ohlcv")

    def test_ambiguous_prices(self):
        self.assertEqual(classify(b"1,1,1,1,1,1".split(b",")), "ambiguous_ohlc")

    def test_ambiguous_volume_only(self):
        self.assertEqual(classify(b"1,1,1,1,0,2".split(b",")), "unique_ohlc_ambiguous_volume")

    def test_invalid_ohlc(self):
        self.assertEqual(classify(b"2,1,3,2,0".split(b",")), "no_valid_candidate")

    def test_unsupported(self):
        for raw in (b"1,1,1,1", b"1,1,1,1,-1", b"1.0,1,1,1,0", b"1,1,1,1,"):
            self.assertEqual(classify(raw.split(b",")), "unsupported_numeric_grammar")

    def test_bad_stamp(self):
        for raw in (b"2020.02.30 00:00:00", b"2020.01.01 00:00:01", b"2020.1.01 00:00:00"):
            self.assertIsNone(parse_stamp(raw))

    def test_hash_and_sampling(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "fixture.csv"
            data = HEADER + b"\n" + b"".join(
                f"2006.01.02 00:{i:02}:00,1,1,1,1,1,1\n".encode() for i in range(60))
            path.write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            r = inspect(path, sha, 3)
            self.assertEqual(r["status"], "PILOT_INSPECTED")
            self.assertGreater(r["sample_rows"], 0)
            self.assertEqual(r["sample_rows"], r["states"]["ambiguous_ohlc"])
            self.assertTrue(all(b["offset_end_exclusive"] <= c["offset_start"]
                                for b, c in zip(r["blocks"], r["blocks"][1:])))
            self.assertEqual(inspect(path, "0" * 64, 3)["status"], "HASH_MISMATCH")
            self.assertEqual(path.read_bytes(), data)

    def test_manifest_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "SHA256SUMS.txt"
            path.write_text("0" * 64 + "  test.csv\n")
            self.assertEqual(read_manifest(path, ("test.csv",)), {"test.csv": "0" * 64})
            with self.assertRaises(ValueError):
                read_manifest(path, ("other.csv",))


if __name__ == "__main__":
    sys.exit(main())

