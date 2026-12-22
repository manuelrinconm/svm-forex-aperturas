#!/usr/bin/env python3
"""R17.0-A3.1: compare six explicitly UTC EURUSD BID M1 exports locally.

Read-only, no price output. A unique exact fit is evidence on six dates only,
not certification of all years or proof of opening-vs-closing timestamp.
"""
import argparse
import hashlib
import json
import re
import sys
import tempfile
import unittest
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

import piloto_csv as a1

A1_SHA = "a3bc80f874a30a9bf722140a46eed487e24227c4a4a618480bf0c31660db518b"
DATES = ("2006-03-29", "2007-03-14", "2016-03-16", "2024-01-17", "2024-07-17", "2024-10-30")
NAME = "EURUSD_1 Min_Bid_2006.01.01_2026.12.21.csv"
UTC_HEADERS = {b"Time (UTC),Open,High,Low,Close,Volume", b"Time (GMT),Open,High,Low,Close,Volume"}
RULES = ("FIXED_2", "EUROPE_HELSINKI", "US_NY_DST")
MINUTE = timedelta(minutes=1)
DAY = timedelta(days=1)
DOT = re.compile(rb"[0-9]+(?:\.[0-9]+)?")
EXPECTED_ROWS = 1440


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def identity(path):
    st = path.stat()
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns


def trim_header(line):
    return line.rstrip(b" \r\n").removeprefix(b"\xef\xbb\xbf")


def offset_minutes(t, rule):
    aware = t.replace(tzinfo=timezone.utc)
    if rule == "FIXED_2":
        return 120
    if rule == "EUROPE_HELSINKI":
        return int(aware.astimezone(ZoneInfo("Europe/Helsinki")).utcoffset().total_seconds() / 60)
    if rule == "US_NY_DST":
        return 120 + int(aware.astimezone(ZoneInfo("America/New_York")).dst().total_seconds() / 60)
    raise ValueError("Unknown rule")


def control_name(day):
    return f"EURUSD_BID_M1_UTC_{day}.csv"


def decode(line, allow_dot=False):
    if len(line) > a1.MAX_LINE:
        raise ValueError("Oversized input record")
    parts = line.rstrip(b"\r\n").split(b",")
    t = a1.parse_stamp(parts[0])
    if t is None:
        raise ValueError("Invalid timestamp format; expected yyyy.mm.dd HH:MM:00")
    nums = parts[1:]
    if allow_dot and len(nums) == 5 and all(DOT.fullmatch(x) for x in nums):
        values = tuple(Decimal(x.decode("ascii")) for x in nums)
        o, h, lo, c, v = values
        if 0 < lo <= min(o, c) <= max(o, c) <= h and v >= 0:
            return t, values[:4]
        return t, None
    possible = a1.candidates(nums)
    # Exclude even volume-only ambiguity, consistent with the A2 quarantine.
    return t, next(iter(possible))[:4] if possible is not None and len(possible) == 1 else None


def read_control(path, day):
    before = identity(path)
    sha = hashlib.sha256()
    start = datetime.fromisoformat(day)
    rows = {}
    valid = 0
    previous = None
    with path.open("rb") as f:
        header = f.readline(a1.MAX_LINE + 1)
        sha.update(header)
        if trim_header(header) not in UTC_HEADERS:
            raise ValueError(f"{path.name}: header must explicitly say Time (UTC) or Time (GMT)")
        for line in f:
            sha.update(line)
            t, ohlc = decode(line, allow_dot=True)
            if not start <= t < start + DAY:
                raise ValueError(f"{path.name}: row outside specified UTC day")
            if previous is not None and t <= previous:
                raise ValueError(f"{path.name}: timestamps not strictly increasing")
            rows[t] = ohlc
            valid += ohlc is not None
            previous = t
    if identity(path) != before:
        raise ValueError(f"{path.name}: source changed during read")
    return rows, {"file": path.name, "sha256": sha.hexdigest(), "rows": len(rows),
                  "unique_ohlcv": valid, "expected_rows": EXPECTED_ROWS}


def target_timestamps(controls):
    return {t + timedelta(minutes=offset_minutes(t, rule) + shift)
            for rows in controls.values() for t in rows
            for rule in RULES for shift in (-1, 0, 1)}


def read_original(path, targets, expected_hash):
    """Hash full source, decode only target timestamps; do not evaluate holdout prices."""
    before = identity(path)
    sha = hashlib.sha256()
    prefixes = {t.strftime("%Y.%m.%d").encode("ascii") for t in targets}
    rows = {}
    with path.open("rb") as f:
        header = f.readline(a1.MAX_LINE + 1)
        sha.update(header)
        if trim_header(header) != a1.HEADER:
            raise ValueError("Original header differs from A1")
        for line in f:
            sha.update(line)
            if line[:10] not in prefixes:
                continue
            stamp = a1.parse_stamp(line.split(b",", 1)[0])
            if stamp is None:
                raise ValueError("Invalid local timestamp on a target date")
            if stamp not in targets:
                continue
            if stamp in rows:
                raise ValueError("Duplicate timestamp on target set")
            t, ohlc = decode(line)
            rows[t] = ohlc
    observed = sha.hexdigest()
    if observed != expected_hash or before != identity(path):
        raise ValueError("Original SHA-256 mismatch or source changed during read")
    return rows, observed


def compare(controls, control_meta, original):
    results = []
    for rule in RULES:
        for shift in (-1, 0, 1):
            per_day = {}
            for day, rows in controls.items():
                c = Counter()
                offsets = set()
                for t, control in rows.items():
                    offset = offset_minutes(t, rule)
                    offsets.add(offset)
                    local = t + timedelta(minutes=offset + shift)
                    if control is None:
                        c["control_quarantine"] += 1
                    elif local not in original:
                        c["original_missing"] += 1
                    elif original[local] is None:
                        c["original_quarantine"] += 1
                    elif original[local] == control:
                        c["exact_ohlc"] += 1
                    else:
                        c["different_ohlc"] += 1
                counts = {k: c[k] for k in ("control_quarantine", "original_missing",
                          "original_quarantine", "exact_ohlc", "different_ohlc")}
                per_day[day] = {"offset_minutes": sorted(offsets), **counts,
                                "full_exact": len(rows) == EXPECTED_ROWS and c["exact_ohlc"] == EXPECTED_ROWS}
            results.append({"rule": rule, "shift_minutes": shift, "days": per_day,
                            "all_dates_exact": all(x["full_exact"] for x in per_day.values())})
    fits = [{"rule": x["rule"], "shift_minutes": x["shift_minutes"]}
            for x in results if x["all_dates_exact"]]
    complete = all(x["rows"] == EXPECTED_ROWS and x["unique_ohlcv"] == EXPECTED_ROWS
                   for x in control_meta.values())
    accepted = complete and len(fits) == 1 and fits[0]["shift_minutes"] == 0
    return {"control_complete": complete, "hypotheses": results, "exact_fits": fits,
            "gate": "SIX_DATE_UNIQUE_ZERO_SHIFT_MATCH" if accepted else "UTC_UNRESOLVED",
            "certification": "NOT_CERTIFIED", "timestamp_convention": "UNVERIFIED",
            "all_years_rule": "UNVERIFIED"}


def run(source, control_dir):
    if digest(Path(a1.__file__)) != A1_SHA:
        raise ValueError("A1 dependency checksum mismatch")
    if control_dir == source or control_dir.is_relative_to(source):
        raise ValueError("Control directory must be outside original library")
    expected = {control_name(day) for day in DATES}
    actual = {p.name for p in control_dir.glob("*.csv")}
    if actual != expected:
        raise ValueError("Control directory must contain exactly the six named CSV files")
    controls, meta = {}, {}
    for day in DATES:
        controls[day], meta[day] = read_control(control_dir / control_name(day), day)
    original, original_sha = read_original(source / NAME, target_timestamps(controls),
                                           a1.EXPECTED_SHA256[NAME])
    return {"stage": "R17.0-A3.1", "scope": "SIX_DATE_CONTROL_ONLY",
            "script_sha256": digest(Path(__file__)), "a1_sha256": A1_SHA,
            "original_file": NAME, "original_sha256": original_sha,
            "controls": meta, "provider_configuration": "USER_EVIDENCE_REQUIRED",
            **compare(controls, meta, original)}


class Tests(unittest.TestCase):
    def fixtures(self, rule, shift=0, flat=False):
        controls, meta, original = {}, {}, {}
        for day in DATES:
            start = datetime.fromisoformat(day)
            rows = {}
            for i in range(EXPECTED_ROWS):
                t = start + i * MINUTE
                value = Decimal("1.1") + Decimal(0 if flat else i) / Decimal("100000")
                price = (value,) * 4
                rows[t] = price
                original[t + timedelta(minutes=offset_minutes(t, rule) + shift)] = price
            controls[day] = rows
            meta[day] = {"rows": len(rows), "unique_ohlcv": len(rows)}
        return controls, meta, original

    def test_offsets(self):
        self.assertEqual([offset_minutes(datetime.fromisoformat(d), "EUROPE_HELSINKI") for d in DATES],
                         [180, 120, 120, 120, 180, 120])
        self.assertEqual([offset_minutes(datetime.fromisoformat(d), "US_NY_DST") for d in DATES],
                         [120, 180, 180, 120, 180, 180])

    def test_three_rules(self):
        for rule in RULES:
            report = compare(*self.fixtures(rule))
            self.assertEqual(report["gate"], "SIX_DATE_UNIQUE_ZERO_SHIFT_MATCH")
            self.assertEqual(report["exact_fits"], [{"rule": rule, "shift_minutes": 0}])

    def test_one_minute_shift_unresolved(self):
        report = compare(*self.fixtures("US_NY_DST", 1))
        self.assertEqual(report["gate"], "UTC_UNRESOLVED")
        self.assertEqual(report["exact_fits"], [{"rule": "US_NY_DST", "shift_minutes": 1}])

    def test_missing_or_different(self):
        controls, meta, original = self.fixtures("EUROPE_HELSINKI")
        original.pop(next(iter(original)))
        self.assertEqual(compare(controls, meta, original)["gate"], "UTC_UNRESOLVED")
        controls, meta, original = self.fixtures("EUROPE_HELSINKI")
        original[next(iter(original))] = (Decimal("2"),) * 4
        self.assertEqual(compare(controls, meta, original)["gate"], "UTC_UNRESOLVED")

    def test_ambiguous_control(self):
        controls, meta, original = self.fixtures("FIXED_2")
        controls[DATES[0]][next(iter(controls[DATES[0]]))] = None
        meta[DATES[0]]["unique_ohlcv"] -= 1
        self.assertEqual(compare(controls, meta, original)["gate"], "UTC_UNRESOLVED")

    def test_flat_non_unique(self):
        controls, meta, original = self.fixtures("FIXED_2", flat=True)
        # On a flat series with extended coverage, distinct shifts can all fit.
        for day in DATES:
            start = datetime.fromisoformat(day)
            for i in range(-120, 1700):
                original[start + i * MINUTE] = (Decimal("1.1"),) * 4
        self.assertEqual(compare(controls, meta, original)["gate"], "UTC_UNRESOLVED")

    def test_decode(self):
        stem = b"2024.01.17 00:00:00,"
        self.assertEqual(decode(stem + b"1.18436,1.1845,1.18436,1.18437,528.1", True)[1],
                         decode(stem + b"1,18436,1,1845,1,18436,1,18437,528,1")[1])
        self.assertIsNone(decode(stem + b"1,1,1,1,0,2")[1])

    def test_control_header_date_and_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "control.csv"
            data = b"2024.01.17 00:00:00,1.1,1.1,1.1,1.1,0\n"
            hdr = b"Time (UTC),Open,High,Low,Close,Volume\n"
            p.write_bytes(hdr + data)
            self.assertEqual(read_control(p, "2024-01-17")[1]["rows"], 1)
            for raw in (hdr + data + data, hdr + data.replace(b"01.17", b"01.18"),
                        hdr.replace(b"UTC", b"EET") + data):
                p.write_bytes(raw)
                with self.assertRaises(ValueError):
                    read_control(p, "2024-01-17")

    def test_original_hash_and_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "source.csv"
            raw = a1.HEADER + b"\n2024.01.17 02:00:00,1,18436,1,1845,1,18436,1,18437,528,1\n"
            p.write_bytes(raw)
            targets = {datetime(2024, 1, 17, 2)}
            rows, sha = read_original(p, targets, digest(p))
            self.assertEqual(len(rows), 1)
            self.assertEqual(sha, hashlib.sha256(raw).hexdigest())
            self.assertEqual(p.read_bytes(), raw)
            with self.assertRaises(ValueError):
                read_original(p, targets, "0" * 64)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--source", type=Path)
    p.add_argument("--controls", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.self_test:
        return 0 if unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    if not all((args.source, args.controls, args.output)):
        p.error("--source, --controls, --output required")
    source, controls, output = (x.resolve() for x in (args.source, args.controls, args.output))
    if output.exists() or output.is_relative_to(source) or output.is_relative_to(controls):
        p.error("Choose a new report path outside the original and control directories")
    try:
        report = run(source, controls)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            f.write("\n")
    except (ValueError, OSError, KeyError) as e:
        p.error(str(e))
    print(json.dumps({k: report[k] for k in ("stage", "gate", "exact_fits", "certification")}, indent=2))
    print(f"Informe: {output}")
    return 0 if report["gate"] == "SIX_DATE_UNIQUE_ZERO_SHIFT_MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
