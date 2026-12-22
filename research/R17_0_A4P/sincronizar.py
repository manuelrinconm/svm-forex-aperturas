#!/usr/bin/env python3
"""R17.0-A4P: provisional, lossless outer alignment of the 14 UTC feeds."""
import argparse
import gzip
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import ExitStack
from decimal import Decimal
from pathlib import Path

A2_SHA = "3b0c6031681eb855d1e6e4642625d426814ca117d662f50b47dea3f4143cdd3b"
A3_SHA = "499a55d8ffb609c06772f27e60c5d60f624a33e2489b6a6bc992fb1b0c98b9e6"
PAIRS = ("AUDUSD","EURUSD","GBPUSD","NZDUSD","USDCAD","USDCHF","USDJPY")
FEEDS = tuple((p,s) for p in PAIRS for s in ("Ask","Bid"))
NAMES = tuple(f"{p}_1 Min_{s}_2006.01.01_2026.12.21.csv" for p,s in FEEDS)
HEADER = b"timestamp_utc,timestamp_eet,source_line,open,high,low,close,volume"
EMPTY = b",,,,"
TOTAL = 99544843


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def stamp(p):
    s=p.stat()
    return s.st_size,s.st_mtime_ns,s.st_ino


def read_json(p):
    raw=p.read_bytes()
    return json.loads(raw),hashlib.sha256(raw).hexdigest()


def load_inputs(a3_path,a2_path):
    a2,h2=read_json(a2_path)
    a3,h3=read_json(a3_path)
    if h2!=A2_SHA:
        raise ValueError("A2 report SHA mismatch")
    expected={"written":TOTAL,"a2_quarantine":81691,"holdout_not_materialized":10302922}
    diag=a3["diagnostic"]
    if (a3["stage"],a3["status"],a3["certification"],a3["rule"],a3["a2_report_sha256"],a3["script_sha256"],a3["totals"])!=(
        "R17.0-A3P","COMPLETE_PROVISIONAL","NOT_CERTIFIED","EET_CIVIL_EU",A2_SHA,A3_SHA,expected):
        raise ValueError("A3P receipt does not match completed conversion")
    if diag["weekend_candidates"]!=987 or diag["both_endpoints_within_5m"]!={
            "FIXED_2":384,"EET_CIVIL_EU":984,"EET_US_DST":884} or diag["selected_rule"]!="EET_CIVIL_EU":
        raise ValueError("A3P diagnostic differs from submitted terminal")
    original={x["file"]:x for x in a2["files"]}
    rms={x["source"]:x for x in a3["files"]}
    if set(original)!=set(NAMES) or set(rms)!=set(NAMES) or len(a3["files"])!=14:
        raise ValueError("feed inventory mismatch")
    inputs=[]
    for n in NAMES:
        r=rms[n]; old=original[n]
        want=sum(c.get("unique_ohlcv",0) for y,c in old["states_by_local_year"].items() if y.isdigit() and int(y)<2025)
        hold=old["states"].get("unique_ohlcv",0)-want
        q=old["quarantine_rows"]
        states={k:v for k,v in r["states"].items() if v}
        wanted={k:v for k,v in {"written":want,"a2_quarantine":q,"holdout_not_materialized":hold}.items() if v}
        if r["source_sha256"]!=old["observed_sha256"] or r["rows"]!=old["rows"] or states!=wanted:
            raise ValueError("per-feed A3P reconciliation mismatch: "+n)
        expected_name=Path(n).stem+"__UTC_PROVISIONAL_2006_2024.csv.gz"
        if r["output"]!=expected_name:
            raise ValueError("unexpected derived filename")
        inputs.append(r)
    if sum(r["states"]["written"] for r in inputs)!=TOTAL:
        raise ValueError("written reconciliation mismatch")
    return inputs,h3


class Feed:
    def __init__(self,root,r,stack):
        self.r=r
        self.path=root/r["output"]
        self.signature=stamp(self.path)
        if self.signature[0]!=r["output_bytes"] or sha(self.path)!=r["output_sha256"]:
            raise ValueError("derived file SHA or size mismatch: "+self.path.name)
        self.f=stack.enter_context(gzip.open(self.path,"rb"))
        if self.f.readline().rstrip(b"\r\n")!=HEADER:
            raise ValueError("derived header mismatch")
        self.count=0
        self.prev=None
        self.first=None
        self.source_line=1
        self.next=None
        self.advance()

    def advance(self):
        raw=self.f.readline()
        if not raw:
            self.next=None
            return
        fields=raw.rstrip(b"\r\n").split(b",")
        if len(fields)!=8:
            raise ValueError("derived row width mismatch")
        utc,eet,src,*nums=fields
        if (len(utc)!=20 or utc[-4:]!=b":00Z" or not b"2006"<=utc[:4]<b"2025"
                or len(eet)!=19 or not b"2006"<=eet[:4]<b"2025"):
            raise ValueError("timestamp outside provisional 2006-2024 contract")
        line=int(src)
        if line<=self.source_line or (self.prev is not None and utc<=self.prev):
            raise ValueError("source row or UTC timestamp not strictly ascending")
        self.source_line=line
        self.first=self.first or utc
        self.prev=utc
        self.count+=1
        self.next=(utc,eet,b",".join(nums),nums[0],nums[3])

    def finish(self):
        def canon(t):
            return t.replace("T"," ").encode()
        r=self.r
        if (self.count!=r["states"]["written"] or stamp(self.path)!=self.signature
                or self.first!=canon(r["first_written_utc"]) or self.prev!=canon(r["last_written_utc"])):
            raise ValueError("derived source changed or receipt mismatch: "+self.path.name)


def panel_header():
    return b"timestamp_utc,timestamp_eet,"+b",".join(
        f"{p}_{s.lower()}_{v}".encode() for p,s in FEEDS
        for v in ("open","high","low","close","volume"))+b"\n"


def by_year_stats():
    return {"union":0,"complete_14":0,"feeds_present":[0]*14,
            "pairs_matched":[0]*7,"ask_lt_bid_open":[0]*7,"ask_lt_bid_close":[0]*7}


def serialize(stats):
    return {**{k:stats[k] for k in ("union","complete_14")},
        "feeds_present":{f"{p}_{s.lower()}":v for (p,s),v in zip(FEEDS,stats["feeds_present"])},
        **{k:dict(zip(PAIRS,stats[k])) for k in ("pairs_matched","ask_lt_bid_open","ask_lt_bid_close")}}


def add_row(stats,rows):
    stats["union"]+=1
    stats["complete_14"]+=all(x is not None for x in rows)
    for i,row in enumerate(rows):
        stats["feeds_present"][i]+=row is not None
    for j in range(7):
        ask,bid=rows[2*j:2*j+2]
        if ask is not None and bid is not None:
            stats["pairs_matched"][j]+=1
            # Same-minute endpoint diagnostics only; not executable tick spread.
            stats["ask_lt_bid_open"][j]+=Decimal(ask[3].decode())<Decimal(bid[3].decode())
            stats["ask_lt_bid_close"][j]+=Decimal(ask[4].decode())<Decimal(bid[4].decode())


def merge(feeds,out,progress=500000):
    recorded={}
    stat=None
    output=None
    total=0
    year=None
    batch=[]
    partitions=[]
    with ExitStack() as outer:
        while any(f.next is not None for f in feeds):
            t=min(f.next[0] for f in feeds if f.next is not None)
            rows=[f.next if f.next is not None and f.next[0]==t else None for f in feeds]
            eets={x[1] for x in rows if x is not None}
            if len(eets)!=1:
                raise ValueError("equal UTC with conflicting EET timestamp")
            y=t[:4].decode()
            if y!=year:
                if output is not None:
                    output.write(b"".join(batch)); batch.clear(); output.close()
                year=y
                stat=by_year_stats()
                recorded[y]=stat
                dest=out/f"panel_{y}.csv.gz"
                partitions.append(dest)
                fileobj=outer.enter_context(dest.open("xb"))
                output=outer.enter_context(gzip.GzipFile(fileobj=fileobj,mode="wb",compresslevel=1,mtime=0))
                output.write(panel_header())
            add_row(stat,rows)
            batch.append(t+b","+next(iter(eets))+b","+b",".join(x[2] if x is not None else EMPTY for x in rows)+b"\n")
            if len(batch)>=8192:
                output.write(b"".join(batch)); batch.clear()
            total+=1
            for f,r in zip(feeds,rows):
                if r is not None:
                    f.advance()
            if progress and total%progress==0:
                print(f"Minutos de unión: {total:,}; año {year}",flush=True)
        if output is not None:
            output.write(b"".join(batch)); output.close()
    for f in feeds:
        f.finish()
    for i,f in enumerate(feeds):
        if sum(y["feeds_present"][i] for y in recorded.values())!=f.count:
            raise ValueError("outer join lost feed rows")
    if total!=sum(y["union"] for y in recorded.values()):
        raise ValueError("union reconciliation")
    overall=by_year_stats()
    for y in recorded.values():
        for k in ("union","complete_14"):
            overall[k]+=y[k]
        for k in ("feeds_present","pairs_matched","ask_lt_bid_open","ask_lt_bid_close"):
            overall[k]=[a+b for a,b in zip(overall[k],y[k])]
    return {"union_minutes":total,"complete_14_minutes":overall["complete_14"],
            "observations_reconciled":sum(overall["feeds_present"]),
            "overall":serialize(overall),"by_utc_year":{y:serialize(c) for y,c in recorded.items()},
            "partitions":[{"file":p.name,"bytes":p.stat().st_size,"sha256":sha(p),
                           "minutes":recorded[p.name[6:10]]["union"]} for p in partitions]}


def report(out,data):
    tmp=out/"informe_A4P.json.tmp"
    tmp.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    tmp.replace(out/"informe_A4P.json")


def run(src,a2,out):
    inputs,h3=load_inputs(src/"informe_A3P.json",a2)
    if out.exists() or out.is_relative_to(src) or src.is_relative_to(out):
        raise ValueError("new output directory required outside A3P")
    out.parent.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(out.parent).free<6*1024**3:
        raise ValueError("6 GiB free required for provisional panel")
    out.mkdir()
    result={"stage":"R17.0-A4P","status":"INCOMPLETE","certification":"NOT_CERTIFIED",
            "timezone":"EET_CIVIL_EU_PROVISIONAL","timestamp_convention":"UNVERIFIED",
            "source_a3p_sha256":h3,"source_a2_sha256":A2_SHA,"script_sha256":sha(Path(__file__)),
            "scope":"TECHNICAL_SYNCHRONIZATION_2006_2024_ONLY"}
    report(out,result)
    try:
        with ExitStack() as stack:
            feeds=[]
            for r in inputs:
                print("Verificando",r["output"],flush=True)
                feeds.append(Feed(src,r,stack))
            result.update(merge(feeds,out))
        if result["observations_reconciled"]!=TOTAL or len(result["partitions"])!=19:
            raise ValueError("full panel reconciliation mismatch")
        result["status"]="COMPLETE_PROVISIONAL"
        report(out,result)
        print(json.dumps({k:result[k] for k in ("status","union_minutes","complete_14_minutes",
                         "observations_reconciled","overall")},indent=2))
    except (OSError,ValueError,KeyError) as e:
        result["status"]="BLOCKED_PARTIAL"
        result["error"]=str(e)
        report(out,result)
        raise
    finally:
        print("Informe:",out/"informe_A4P.json",flush=True)


class Tests(unittest.TestCase):
    def fixture(self,root,i,times):
        p=root/f"f{i}.gz"
        with gzip.open(p,"wb") as f:
            f.write(HEADER+b"\n")
            for j,t in enumerate(times):
                f.write(t+b",2024.01.01 02:00:00,"+str(j+2).encode()+b",1,2,1,2,0\n")
        return {"output":p.name,"output_bytes":p.stat().st_size,"output_sha256":sha(p),
                "states":{"written":len(times)},"first_written_utc":times[0].decode(),"last_written_utc":times[-1].decode()}

    def test_missing_and_complete(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);out=root/"out";out.mkdir()
            a=b"2024-01-01 00:00:00Z";b=b"2024-01-01 00:01:00Z"
            with ExitStack() as stack:
                feeds=[Feed(root,self.fixture(root,i,[a,b] if i else [b]),stack) for i in range(14)]
                r=merge(feeds,out,0)
            self.assertEqual(r["union_minutes"],2)
            self.assertEqual(r["complete_14_minutes"],1)
            self.assertEqual(r["observations_reconciled"],27)
            self.assertEqual(r["overall"]["pairs_matched"]["AUDUSD"],1)
            lines=gzip.decompress((out/"panel_2024.csv.gz").read_bytes()).splitlines()
            self.assertEqual(len(lines),3)
            self.assertEqual(len(lines[1].split(b",")),72)
            self.assertEqual(lines[1].split(b",")[2:7],[b""]*5)
            self.assertEqual(lines[2].split(b",")[2:7],[b"1",b"2",b"1",b"2",b"0"])

    def test_duplicate_block(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);a=b"2024-01-01 00:00:00Z"
            with ExitStack() as stack:
                f=Feed(root,self.fixture(root,0,[a,a]),stack)
                with self.assertRaises(ValueError): f.advance()

    def test_hash_block(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);a=b"2024-01-01 00:00:00Z"
            r=self.fixture(root,0,[a]);r["output_sha256"]="0"*64
            with ExitStack() as stack:
                with self.assertRaises(ValueError): Feed(root,r,stack)

    def test_negative_endpoint(self):
        s=by_year_stats()
        a=(b"t",b"e",b"",b"1.01",b"1.03")
        b=(b"t",b"e",b"",b"1.02",b"1.02")
        add_row(s,[a,b]+[None]*12)
        self.assertEqual(s["ask_lt_bid_open"][0],1)
        self.assertEqual(s["ask_lt_bid_close"][0],0)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--source",type=Path)
    p.add_argument("--a2-report",type=Path)
    p.add_argument("--output-dir",type=Path)
    args=p.parse_args()
    if args.self_test:
        return 0 if unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    if not all((args.source,args.a2_report,args.output_dir)):
        p.error("required input paths")
    try:
        run(args.source.resolve(),args.a2_report.resolve(),args.output_dir.resolve())
    except (OSError,ValueError,KeyError) as e:
        p.error(str(e))
    return 0


if __name__=="__main__":
    sys.exit(main())
