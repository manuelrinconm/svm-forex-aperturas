#!/usr/bin/env python3
"""Pruebas sin datos del mercado y sin entrenamiento."""
import tempfile, unittest, json, subprocess, sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
import auditar_R19_0 as r
import preapertura_R18_0 as pre

class Tests(unittest.TestCase):
    def test_pips(self):
        for p in r.PAIRS:
            o=150.0 if p=="USDJPY" else 1.10000
            high=o+(.400 if p=="USDJPY" else .00400)
            ok,b=r.integer_bid([[o,high,o,o]],p)
            self.assertTrue(ok[0]); self.assertEqual((b[0,1]-b[0,2])/10,40)
        self.assertTrue(r.integer_bid([[np.nan]*4],"USDCHF")[0].size==1)

    def test_bad_grammar(self):
        for x in ([[1.1,1.2,np.nan,1.1]],[[np.inf]*4],[[1.1,1.0,1.0,1.1]],
                  [[1.100001]*4],[[0]*4]):
            with self.assertRaises(ValueError):r.integer_bid(x,"EURUSD")
        with self.assertRaises(ValueError):r.integer_bid([[150.0001]*4],"USDJPY")

    def test_calendar(self):
        z=pre.schedule(2006,2024)
        self.assertEqual(len(z),24785)
        self.assertEqual((z.year>=2020).sum(),6525)
        self.assertEqual(len(r.prefix_ids(z,np.ones(len(z),bool))),7)
        days=("2024-03-08","2024-03-11","2024-04-01","2024-10-28","2024-11-04")
        expected=([0,8,9,13,17,22],[0,8,9,12,17,21],[0,7,9,12,16,21],[0,8,9,12,17,21],[0,8,9,13,17,22])
        for d,e in zip(days,expected):
            self.assertEqual([pd.Timestamp(x,unit="ns",tz="UTC").hour for x in r.src.bounds(pd.Timestamp(d))],e)
        with self.assertRaises(ValueError):pre.schedule(2024,2025)

    def test_crossyear(self):
        for y in (2007,2008,2010):
            z=pre.schedule(y,y).iloc[:1]
            c=int(z.start.iloc[0])-r.M
            t=np.arange(c-60*r.M,c,r.M)
            self.assertTrue(r.windows60(t,z,1)[0]);self.assertTrue(pd.to_datetime(t,utc=True).year.max()==y-1)
            self.assertFalse(r.windows60(np.delete(t,5),z,1)[0])

    def fixture(self,root):
        parts=[];counts={p+"_bid":0 for p in r.PAIRS}
        for y in r.YEARS:
            name=f"panel_{y}.csv.gz";f=root/name
            a={"timestamp_utc":[f"{y}-01-02 00:00:00Z",f"{y}-01-02 00:01:00Z"]}
            for p in r.PAIRS:
                o=150.001 if p=="USDJPY" else 1.11111
                for k in r.FIELDS:a[f"{p}_bid_{k}"]=[o,np.nan if p=="USDCHF" else o]
                counts[p+"_bid"]+=1 if p=="USDCHF" else 2
            a["AUDUSD_ask_open"]=[1.11110,1.11112];a["AUDUSD_ask_close"]=[1.11112,1.11110]
            pd.DataFrame(a).to_csv(f,index=False,compression="gzip")
            parts.append(dict(file=name,sha256=r.sha(f),bytes=f.stat().st_size,minutes=2))
        d=dict(status="COMPLETE_PROVISIONAL",timezone="EET_CIVIL_EU_PROVISIONAL",partitions=parts,
            union_minutes=38,overall=dict(feeds_present=counts,ask_lt_bid_open={"AUDUSD":19},ask_lt_bid_close={"AUDUSD":19}))
        f=root/"informe_A4P.json";f.write_text(json.dumps(d))
        return d,f

    def test_panel_and_holdout(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);spool=root/"spool";spool.mkdir()
            d,f=self.fixture(root)
            # No se debe abrir esta fuente ni aunque exista junto al panel.
            (root/"panel_2025.csv.gz").write_bytes(b"NO LEER")
            u,mask,total,inv,cross=r.read_panel(root,spool,r.sha(f))
            self.assertEqual(len(inv),19);self.assertEqual(total["USDCHF"],19)
            self.assertEqual(total["USDJPY"],38);self.assertEqual((mask==127).sum(),19)
            self.assertEqual(np.fromfile(spool/"USDJPY.bin","<i8").reshape(-1,5)[0,1],150001)
            d["partitions"].append(dict(file="panel_2025.csv.gz"));f.write_text(json.dumps(d))
            with self.assertRaisesRegex(ValueError,"Inventario"):r.manifest(root,r.sha(f))
            d["partitions"].pop();f.write_text(json.dumps(d))
            with (root/"panel_2006.csv.gz").open("ab") as a:a.write(b"BAD")
            with self.assertRaisesRegex(ValueError,"Huella"):r.read_panel(root,spool,r.sha(f))

    def test_full_prefix_and_future(self):
        z=pre.schedule(2020,2020).iloc[:245]
        t=np.arange(int(z.start.iloc[0])-480*r.M,int(z.end.iloc[-1]),r.M,dtype=np.int64)
        rng=np.random.default_rng(67);v=150000+np.cumsum(rng.integers(-2,3,size=len(t)))
        b=np.column_stack([v,v+3,v-2,v])
        # Quitar un minuto de una fase y un minuto previo a una apertura.
        bad=[np.searchsorted(t,z.start.iloc[10]+r.M),np.searchsorted(t,z.start.iloc[200]-10*r.M)]
        t=np.delete(t,bad);b=np.delete(b,bad,axis=0)
        names=pre.canonical_names()
        for delay in (1,2):
            X,S=pre.features(t,b,z,names,delay)
            self.assertFalse(S["observed"][10])
            self.assertEqual(r.independent_checks(t,z,X,S,names,delay)["rows_checked"],245)
            self.assertTrue(r.check_prefix(t,b,z,names,X,S,230,delay,alter=True)["future_altered"])
            v1=X.copy();v1[230,names.index("ref_n")]+=1
            with self.assertRaises(ValueError):r.independent_checks(t,z,v1,S,names,delay)

    def test_coverage_distinct_from_observation(self):
        z=pre.schedule(2020,2024);n=len(z);a=np.ones((n,7),bool);o=a.copy();o[0,2]=False
        rows,g,s=r.coverage(z,a,o,a)
        self.assertEqual(s["all7_ready"],6525);self.assertEqual(s["all7_ready_and_observed"],6524)
        self.assertTrue(s["pass_gates"])
        a[z.year==2022,6]=False
        self.assertFalse(r.coverage(z,a,o,a)[2]["pass_gates"])
        self.assertFalse(r.eq(np.zeros((2,1)),np.zeros(1)))

    def test_denies_training(self):
        run=subprocess.run([sys.executable,str(Path(r.__file__)),"--execute"],capture_output=True,text=True)
        self.assertNotEqual(run.returncode,0)

if __name__=="__main__":unittest.main(verbosity=2)
