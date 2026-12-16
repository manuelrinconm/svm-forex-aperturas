"""R02/R03 regressions against Astra D05, P04–P06; synthetic only."""
import copy
import hashlib
import json
import subprocess
import tempfile
import unittest
from datetime import date,datetime,timedelta
from pathlib import Path
from unittest.mock import patch
from caracterizacion import publicacion_c023 as pu
from caracterizacion import integracion_c023 as it
from caracterizacion.calendario_c02 import cargar_zonas,UTC,MIN
from test_integracion_c023 import fixture,row

class IntegridadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=cargar_zonas()[0]
        cls.rev=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    def test_r02_d05_tablas_mutiladas(self):
        d=date(2019,3,18);t=datetime(2019,3,18,tzinfo=UTC)
        regs={}
        for i in range(30):
            c=110005 if i%2==0 else 110000
            regs[t+i*MIN]=dict(barra=(110000,110010,109990,c),filas=1,duplicados=0,motivos=[])
        tab=it.fecha_tablas(d,self.z,regs)
        self.assertTrue(tab["episodio"])
        variantes=[
            lambda a:a["jornada"].clear(),
            lambda a:a["vinculo"].remove(next(r for r in a["vinculo"] if r["funcion"]=="P100")),
            lambda a:a["intervalo"][0].update(validos=-1),
            lambda a:a["intervalo"][0].update(inicio_utc=t+MIN),
            lambda a:a["episodio"].clear(),
            lambda a:a["metrica"][0].update(pos=None,nulos={"pos":"SIN_CAUSA"}),
            lambda a:a["jornada"][0].update(D=d+timedelta(days=1)),
        ]
        for i,op in enumerate(variantes):
            with self.subTest(i=i):
                a=copy.deepcopy(tab);op(a)
                with self.assertRaises(ValueError):it.validar_tablas(a,d,self.z)
    def fuente(self,p):
        raw,m=fixture([row("2018.12.31 02:%02d:00"%i) for i in range(30)],"2018-12-31","2019-01-03")
        src=p/"fake.csv";src.write_bytes(raw);return src,m
    def test_r02_p04_agenda_global(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src,m=self.fuente(p)
            for modo in ("repetir","omitir","desorden","fuera","vacio"):
                def mal(*args):
                    dias=list(it.iterar_fechas(*args))
                    if modo=="repetir":dias.insert(1,dias[0])
                    elif modo=="omitir":dias.pop()
                    elif modo=="desorden":dias[1],dias[2]=dias[2],dias[1]
                    elif modo=="fuera":dias.append((date(2019,1,3),it.fecha_tablas(date(2019,1,3),self.z,{})))
                    else:dias.clear()
                    yield from dias
                with self.subTest(modo=modo):
                    with self.assertRaises(ValueError):pu.publicar_sintetico(src,m,p/modo,self.rev,iterador=mal)
                    self.assertEqual(sorted(x.name for x in p.iterdir()),["fake.csv"])
            a=pu.publicar_sintetico(src,m,p/"bien",self.rev)
            self.assertEqual(a["conteos"]["jornada"],18)
            self.assertEqual(len(a["salidas"]),14)
            self.assertEqual(pu.verificar_publicacion(p/"bien"),a)
    def test_r03_p05_manifiesto_alterado(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src,m=self.fuente(p);dest=p/"bien"
            a=pu.publicar_sintetico(src,m,dest,self.rev)
            mf=dest/"manifiesto.json";original=mf.read_bytes()
            digest=hashlib.sha256(original).hexdigest()
            self.assertEqual(pu.recibo(dest).read_text().strip(),digest)
            for campo in ("conteos","run_id","tzif","entrada","revision","resultado_id"):
                mm=copy.deepcopy(a)
                if campo=="conteos":mm[campo]["metrica"]=999
                elif campo=="entrada":mm[campo]["fin_exclusivo"]="2019-01-01"
                else:mm[campo]="simulado"
                mf.write_text(json.dumps(mm))
                with self.subTest(campo=campo):
                    with self.assertRaises(ValueError):pu.verificar_publicacion(dest,huella_esperada=digest)
                    # Even if an attacker rewrites the local receipt, check identities.
                    forged=hashlib.sha256(mf.read_bytes()).hexdigest()
                    with self.assertRaises(ValueError):pu.verificar_publicacion(dest,huella_esperada=forged)
            mf.write_bytes(original);self.assertEqual(pu.verificar_publicacion(dest),a)
    def test_r03_p06_perdida_o_mutacion_mismo_conteo(self):
        import pyarrow as pa
        import pyarrow.parquet as pq
        real=pq.ParquetWriter
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src,m=self.fuente(p)
            for modo in ("perdida","mutacion"):
                class Fault:
                    def __init__(self,path,*args,**kw):
                        self.w=real(path,*args,**kw);self.name=Path(path).name
                    def write_table(self,t):
                        if self.name=="metrica.parquet":
                            if modo=="perdida":return
                            idx=t.schema.get_field_index("RV_log")
                            t=t.set_column(idx,t.schema.field(idx),pa.array([0.5]*t.num_rows,type=pa.float64()))
                        self.w.write_table(t)
                    def close(self):self.w.close()
                with patch.object(pq,"ParquetWriter",Fault):
                    with self.assertRaises(ValueError):pu.publicar_sintetico(src,m,p/modo,self.rev)
                self.assertEqual(sorted(x.name for x in p.iterdir()),["fake.csv"])
    def test_r03_fin_de_semana_y_recibo_existente(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);raw,m=fixture([],"2019-03-23","2019-03-25")
            src=p/"fake.csv";src.write_bytes(raw);dest=p/"bien"
            a=pu.publicar_sintetico(src,m,dest,self.rev)
            self.assertTrue(all(v==0 for v in a["conteos"].values()))
            self.assertEqual(len(a["salidas"]),7)
            self.assertEqual(pu.verificar_publicacion(dest),a)
            with self.assertRaises(FileExistsError):pu.publicar_sintetico(src,m,dest,self.rev)
