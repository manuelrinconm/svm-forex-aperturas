"""T01–T04: independent C01 calendar reference; no market data."""
import csv
import hashlib
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from caracterizacion.calendario_c02 import (
    cargar_zonas, construir_fecha, instante, minutos, interseccion, parcial, MIN
)

REF=Path("docs/caracterizacion_integral_c01/ANEXOS/calendario_2016_2019.csv")
class CalendarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z,cls.hashes=cargar_zonas()
    def test_t01_all_dates(self):
        raw=REF.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),"c970496d455c28dcf186155bd3a8349e872cfadc6311cdf7a36bd578ec2fd389")
        rows=list(csv.DictReader(raw.decode().splitlines()))
        self.assertEqual(len(rows),1043)
        total=shared=principal=fases=positivas=vacias=desfase=0
        dates=[]
        for r in rows:
            d=date.fromisoformat(r["fecha"]); dates.append(d)
            b=construir_fecha(d,self.z,"BASE")
            a=construir_fecha(d,self.z,"LD16")
            self.assertEqual(len(b["jornadas"]),3)
            j={v["plaza"]:v for v in b["jornadas"]}
            v={(x["sujeto"],x["funcion"]):x for x in b["vinculos"]}
            av={(x["sujeto"],x["funcion"]):x for x in a["vinculos"]}
            self.assertEqual(d.isoweekday(),int(r["dia_iso"]))
            for p in ("TK","LD","NY"):
                k=p.lower()
                self.assertEqual(j[p]["T"].strftime("%H:%M"),r[k+"_utc"])
                self.assertEqual(j[p]["E"].strftime("%H:%M"),r[k+"_fin_utc"])
                self.assertEqual(j[p]["offset_inicio_min"],int(r[k+"_offset_min"]))
                self.assertEqual(j[p]["offset_fin_min"],int(r[k+"_offset_min"]))
                self.assertEqual(v[p,"PARCIAL"]["n"],int(r[k+"_par_min"]))
                self.assertEqual(v[p,"COMPLETA"]["n"],540)
                self.assertEqual(v[p,"P100"]["intervalo"],v[p,"COMPLETA"]["intervalo"])
                self.assertEqual([v[p,k]["n"] for k in ("C30","P25","P50","P75")],[30,135,270,405])
            for par,k in (("TK+LD","tk_ld_min"),("LD+NY","ld_ny_min"),("TK+NY","tk_ny_min")):
                x=v[par,"INTERSECCION"];self.assertEqual(x["n"],int(r[k]))
                positivas+=x["n"]>0;vacias+=x["n"]==0;shared+=x["n"]
            f=[x for x in b["vinculos"] if x["funcion"].startswith("FASE_")]
            self.assertEqual([x["sujeto"] for x in f],["TK","TK+LD","LD","LD+NY","NY"])
            self.assertTrue(all(x["intervalo"][1]==y["intervalo"][0] for x,y in zip(f,f[1:])))
            self.assertEqual(sum(x["n"] for x in f),int(r["union_min"]))
            self.assertEqual(v["NY","PARCIAL"]["intervalo"],v["LD+NY","INTERSECCION"]["intervalo"])
            self.assertEqual(v["NY","PARCIAL"]["intervalo"],v["LD+NY","FASE_04"]["intervalo"])
            self.assertEqual(len(b["intervalos"]),len(set(b["intervalos"])))
            self.assertEqual(set(b["intervalos"]),{x["intervalo"] for x in b["vinculos"] if x["intervalo"] is not None})
            self.assertEqual(av["NY","PARCIAL"]["n"],int(r["ny_par_ld16_min"]))
            self.assertEqual(av["LD","COMPLETA"]["n"],480)
            for p,k in (("TK","COMPLETA"),("NY","COMPLETA"),("TK","PARCIAL"),("LD","PARCIAL")):
                self.assertEqual(av[p,k]["intervalo"],v[p,k]["intervalo"])
            self.assertEqual(av["NY","FASE_05"]["n"],v["NY","FASE_05"]["n"]+60)
            self.assertEqual(sum(x["n"] for x in a["vinculos"] if x["funcion"].startswith("FASE_")),int(r["union_min"]))
            total+=sum(x["n"] for x in f); fases+=len(f)
            principal+=sum(x["funcion"] in ("COMPLETA","PARCIAL") for x in b["vinculos"])
            desfase+=v["LD+NY","INTERSECCION"]["n"]==300
        expected=[date(2016,1,1)+timedelta(days=i) for i in range(1461)]
        self.assertEqual(dates,[d for d in expected if d.weekday()<5])
        self.assertEqual((total,shared,principal,fases,positivas,vacias,desfase),(1335960,353700,6258,5215,2086,1043,65))
        print("T01: 1043 fechas, 3129 anclas, 6258 vinculos principales, 5215 fases, 2086 traslapes, 1043 vacios, 65 desfases, 1335960 minutos unicos, 353700 compartidos; LD16 contrastado")
    def test_t02_dst(self):
        for day,n in (("2019-03-08",240),("2019-03-11",300),("2019-03-29",300),("2019-04-01",240),("2019-10-25",240),("2019-10-28",300),("2019-11-04",240)):
            b=construir_fecha(date.fromisoformat(day),self.z)
            self.assertEqual(next(x["n"] for x in b["vinculos"] if x["sujeto"]=="LD+NY" and x["funcion"]=="INTERSECCION"),n)
    def test_t03_invalid_times_and_domain(self):
        for d in (date(2019,3,31),date(2019,10,27)):
            with self.assertRaises(ValueError):instante(d,1,self.z["Europe/London"])
        self.assertEqual(instante(date(2016,2,29),9,self.z["Asia/Tokyo"]).hour,0)
        self.assertEqual(len(construir_fecha(date(2016,2,29),self.z)["jornadas"]),3)
        self.assertEqual(construir_fecha(date(2019,1,5),self.z)["intervalos"],[])
        for d in (date(2015,12,31),date(2020,1,1),date(2025,1,1)):
            with self.assertRaises(ValueError):construir_fecha(d,{}, "BASE")
        with self.assertRaises(ValueError):construir_fecha(date(2019,1,1),self.z,"OTRO")
    def test_t04_boundaries(self):
        t=instante(date(2019,1,4),9,self.z["Asia/Tokyo"]); e=t+60*MIN
        self.assertEqual(minutos(t,e),60)
        self.assertEqual(list(t+i*MIN for i in range(minutos(t,e)))[-1],e-MIN)
        for h in (t-MIN,t,e,e+MIN):self.assertIsNone(parcial((t,e),h))
        self.assertEqual(parcial((t,e),t+MIN),(t,t+MIN))
        self.assertIsNone(interseccion((t,e),(e,e+MIN)))
        self.assertEqual(interseccion((t,e),(t+MIN,e+MIN)),(t+MIN,e))
