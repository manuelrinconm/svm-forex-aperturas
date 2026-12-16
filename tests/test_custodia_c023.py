"""R04–R06: synthetic custody and cleanup regression."""
import io
import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import timezone
from caracterizacion import lector_c023 as le
from caracterizacion import publicacion_c023 as pu
from caracterizacion.calendario_c02 import cargar_zonas
from test_integracion_c023 import fixture,Guard,row

class CustodiaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=cargar_zonas()[0]["Europe/Helsinki"]
    def test_r04_consumed_copy(self):
        raw,m=fixture([row("2019.03.18 02:00:00")])
        original=le.copiar_prefijo
        def changed(*args,**kw):
            original(*args,**kw)
            p=Path(args[1]);p.write_bytes(p.read_bytes().replace(b"10000",b"00000",1))
        with patch.object(le,"copiar_prefijo",changed):
            with self.assertRaisesRegex(ValueError,"Copia consumida"):
                list(le.leer_acotado("fake",m,self.z,lambda *a,**k:io.BytesIO(raw)))
    def test_r04_multiblock(self):
        raw,m=fixture([row("2019.03.18 02:00:00")]*40000)
        self.assertGreater(len(raw),2*le.BLOQUE)
        g=Guard(raw+b"RESERVA",len(raw))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"copy";le.copiar_prefijo("fake",p,m,lambda *a,**k:g)
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),m["sha256"])
            self.assertEqual(g.maximo,len(raw));self.assertGreaterEqual(len(g.calls),3)
    def test_r05_no_open_bad_manifest_or_zone(self):
        raw,m=fixture([])
        def no_open(*a,**k):raise AssertionError("No debe abrir")
        for bad in (dict(m,reloj_confirmado=0),dict(m,recepcion_historica_confirmada=0),dict(m,marca_privada="centinela"),dict(m,inicio=None)):
            with self.assertRaises(ValueError):list(le.leer_acotado("fake",bad,self.z,no_open))
        with self.assertRaises(ValueError):list(le.leer_acotado("fake",m,timezone.utc,no_open))
    def test_r05_revision(self):
        raw,m=fixture([])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            with self.assertRaises(ValueError):pu.publicar_sintetico(p/"no-existe",m,p/"out","0"*40)
            self.assertFalse((p/"out").exists())
            self.assertEqual(pu.revision_verificada(subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()),subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip())
    def test_r06_copy_cleanup_and_existing(self):
        raw,m=fixture([])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"copy"
            with self.assertRaises(ValueError):le.copiar_prefijo("fake",p,dict(m,sha256="0"*64),lambda *a,**k:io.BytesIO(raw))
            self.assertFalse(p.exists())
            p.write_bytes(b"preservar")
            with self.assertRaises(FileExistsError):le.copiar_prefijo("fake",p,m,lambda *a,**k:io.BytesIO(raw))
            self.assertEqual(p.read_bytes(),b"preservar")
    def test_r06_writer_failures(self):
        import pyarrow.parquet as pq
        raw,m=fixture([row("2019.03.18 02:00:00")])
        rev=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
        real=pq.ParquetWriter;closed=[]
        class Fault:
            def __init__(self,path,*args,**kw):
                self.w=real(path,*args,**kw);self.name=Path(path).name
            def write_table(self,t):self.w.write_table(t)
            def close(self):
                closed.append(self.name);self.w.close()
                if self.name in ("jornada.parquet","intervalo.parquet"):raise OSError("Fallo "+self.name)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src=p/"fake.csv";src.write_bytes(raw)
            with patch.object(pq,"ParquetWriter",Fault):
                with self.assertRaisesRegex(OSError,"Fallo jornada"):pu.publicar_sintetico(src,m,p/"out",rev)
            self.assertEqual(len(closed),7)
            self.assertEqual(sorted(x.name for x in p.iterdir()),["fake.csv"])
            self.assertTrue(pu.publicar_sintetico(src,m,p/"out",rev)["salidas"])
