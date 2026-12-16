"""Synthetic fixtures only; no access to market inputs."""
import hashlib
import io
import json
import tempfile
import subprocess
import unittest
from datetime import date,datetime,timedelta
from pathlib import Path
from caracterizacion.calendario_c02 import cargar_zonas,UTC,MIN
from caracterizacion.lector_c023 import leer_acotado,copiar_prefijo,validar_manifiesto,sello_utc,ohlc
from caracterizacion.integracion_c023 import fecha_tablas,iterar_fechas
from caracterizacion.estadistica_c023 import cuantil7,observaciones,indices_bloques

HEADER="Time (EET),Open,High,Low,Close,Volume"
def fixture(rows,ini="2019-03-18",fin="2019-03-19",dialecto="LEGACY_COMA_4_PARES_VOL_ENTERO"):
    raw=(HEADER+"\n"+"\n".join(rows)+("\n" if rows else "")).encode()
    return raw,dict(permiso="C02.3_SINTETICO",tipo="SINTETICO",zona="Europe/Helsinki",
        sello="inicio",reloj_confirmado=False,recepcion_historica_confirmada=False,
        identidad="fixture",procedencia="inventada",cabecera=HEADER,registro_final_integro=True,dialecto=dialecto,
        bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),inicio=ini,fin_exclusivo=fin)
def row(h,price="1,10000,1,10010,1,09990,1,10005,0"):
    return h+","+price
class Guard(io.BytesIO):
    def __init__(self,raw,B):
        super().__init__(raw);self.B=B;self.maximo=0;self.calls=[]
    def read(self,n=-1):
        self.calls.append((self.tell(),n))
        if n<0 or self.tell()+n>self.B:raise AssertionError("Lectura fuera del corte")
        r=super().read(n);self.maximo=max(self.maximo,self.tell());return r
class C023Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z,_=cargar_zonas()
    def parse(self,rows,ini="2019-03-18",fin="2019-03-19"):
        raw,m=fixture(rows,ini,fin)
        return dict(leer_acotado("artificial",m,self.z["Europe/Helsinki"],lambda *a,**k:Guard(raw,len(raw))))
    def test_t09_bounded(self):
        raw,m=fixture([row("2019.03.18 02:00:00")]);g=Guard(raw+b"CENTINELA",len(raw))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"copy"
            copiar_prefijo("fake",p,m,lambda *a,**k:g)
            self.assertEqual(p.read_bytes(),raw);self.assertEqual(g.maximo,len(raw))
            for j,bad in enumerate([dict(m,sha256="0"*64),dict(m,bytes=len(raw)+10),
                dict(m,bytes=len(raw)-1,sha256=hashlib.sha256(raw[:-1]).hexdigest())]):
                with self.assertRaises(ValueError):
                    copiar_prefijo("fake",Path(d)/str(j),bad,lambda *a,**k:io.BytesIO(raw))
            def no_open(*a,**k):raise AssertionError("No debe abrir")
            for bad in [None,{},dict(m,tipo="HISTORICO"),dict(m,fin_exclusivo="2025-01-01"),dict(m,dialecto="AUTO"),{k:v for k,v in m.items() if k!="dialecto"}]:
                with self.assertRaises(ValueError):copiar_prefijo("fake",Path(d)/"x",bad,no_open)
    def test_t10_utc_boundary(self):
        last=row("2020.01.01 01:59:00");nextrow=row("2020.01.01 02:00:00")
        raw,m=fixture([last],"2019-12-31","2020-01-01")
        g=Guard(raw+nextrow.encode()+b"\n",len(raw))
        r=list(leer_acotado("fake",m,self.z["Europe/Helsinki"],lambda *a,**k:g))
        self.assertEqual(r[0][0],datetime(2019,12,31,23,59,tzinfo=UTC))
        self.assertEqual(g.maximo,len(raw))
        with self.assertRaises(ValueError):self.parse([last,nextrow],"2019-12-31","2020-01-01")
    def test_t11_duplicates_and_invalid(self):
        a=row("2019.03.18 02:00:00");b=row("2019.03.18 02:00:00","1,10001,1,10010,1,09990,1,10005,0")
        r=next(iter(self.parse([a,a]).values()))
        self.assertEqual(r["duplicados"],1);self.assertEqual(r["barra"],(110000,110010,109990,110005))
        for seq in ([a,b],[b,a]):
            r=next(iter(self.parse(seq).values()));self.assertIsNone(r["barra"]);self.assertIn("DUPLICADO_CONFLICTIVO",r["motivos"])
        for prices in ("x,1.2,1.1,1.15,0","0,1.2,1.1,1.15,0","1.123456,1.2,1.1,1.15,0","1.1,1.11,1.0,1.2,0"):
            q=row("2019.03.18 02:00:00",prices)
            for seq in ([a,q],[q,a]):
                self.assertIsNone(next(iter(self.parse(seq).values()))["barra"])
        for seq in ([row("bad")],[row("2019.03.18 02:00:03")],[row("2019.03.18 02:01:00"),a]):
            with self.assertRaises(ValueError):self.parse(seq)
        for s in ("2019.03.31 03:00:00","2019.10.27 03:00:00"):
            with self.assertRaises(ValueError):sello_utc(s,self.z["Europe/Helsinki"])
    def test_t12_masks_and_aliases(self):
        d=date(2019,3,18);t=datetime(2019,3,18,tzinfo=UTC)
        valid=dict(barra=(110000,110010,109990,110005),filas=1,duplicados=0,motivos=[])
        r={t+i*MIN:valid for i in range(1260)}
        del r[t+30*MIN];del r[t+8*60*MIN]
        r[t+12*60*MIN]=dict(barra=None,filas=2,duplicados=1,motivos=["DUPLICADO_CONFLICTIVO"])
        out=fecha_tablas(d,self.z,r);v={(x["escenario"],x["sujeto"],x["funcion"]):x for x in out["vinculo"]}
        iv={x["intervalo_id"]:x for x in out["intervalo"]}
        def status(p,f,esc="BASE"):return iv[v[esc,p,f]["intervalo_id"]]["estado"]
        self.assertEqual(status("TK","C30"),"COMPLETA");self.assertEqual(status("TK","COMPLETA"),"INCOMPLETA")
        self.assertEqual(status("LD","COMPLETA"),"INCOMPLETA");self.assertEqual(status("NY","COMPLETA"),"INCOMPLETA")
        k=v["BASE","NY","PARCIAL"]["intervalo_id"]
        self.assertEqual(k,v["BASE","LD+NY","INTERSECCION"]["intervalo_id"]);self.assertEqual(k,v["BASE","LD+NY","FASE_04"]["intervalo_id"])
        self.assertEqual(v["BASE","TK","C30"]["intervalo_id"],v["LD16","TK","C30"]["intervalo_id"])
        self.assertEqual(sum(x["intervalo_id"]==k for x in out["intervalo"]),1)
        self.assertEqual(sum(x["motivo"]=="DUPLICADO_CONFLICTIVO" for x in out["incidencia"]),1)
        empty=fecha_tablas(date(2019,3,22),self.z,{})
        self.assertEqual(len(empty["jornada"]),6);self.assertTrue(all(x["estado"]=="SIN_FILAS" for x in empty["intervalo"]))
        self.assertEqual(len(empty["metrica"]),0)
        self.assertEqual(fecha_tablas(date(2019,3,23),self.z,{})["jornada"],[])
        self.assertTrue(all(x["festivo"] is None for x in empty["jornada"]))
    def test_t13_atomic_typed(self):
        from caracterizacion.publicacion_c023 import publicar_sintetico,verificar_publicacion
        revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
        import pyarrow.parquet as pq
        raw,m=fixture([row("2019.03.18 %02d:%02d:00"%(2+i//60,i%60),"1.10000,1.10000,1.10000,1.10000,0") for i in range(30)],dialecto="CSV_PUNTO_VOL_ENTERO")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src=p/"fake.csv";src.write_bytes(raw)
            a=publicar_sintetico(src,m,p/"a",revision)
            b=publicar_sintetico(src,m,p/"b",revision)
            self.assertEqual(a,b);self.assertEqual(verificar_publicacion(p/"a"),a)
            t=pq.read_table(p/"a/2019/metrica.parquet")
            self.assertEqual(t.num_rows,1);r=t.to_pylist()[0];self.assertEqual(r["O"],110000);self.assertIsNone(r["ef"]);self.assertEqual(json.loads(r["nulos"])["F"],"SIN_SIGNO")
            with self.assertRaises(FileExistsError):publicar_sintetico(src,m,p/"a",revision)
            def broken(*args):
                yield from iterar_fechas(*args)
                raise RuntimeError("Interrupción")
            with self.assertRaises(RuntimeError):publicar_sintetico(src,m,p/"c",revision,iterador=broken)
            self.assertFalse((p/"c").exists());self.assertFalse(any(x.name.startswith(".c") for x in p.iterdir()))
            f=p/"b/2019/metrica.parquet";f.write_bytes(f.read_bytes()+b"corrupt")
            with self.assertRaises(ValueError):verificar_publicacion(p/"b")
    def test_t14_quantiles_and_blocks(self):
        self.assertIsNone(cuantil7([],0.5));self.assertEqual(cuantil7([7],.9),7)
        self.assertEqual(cuantil7([0,10],.25),2.5);self.assertEqual(cuantil7([1,1,5,5],.5),3)
        d=date(2019,3,18);dates=[d+i*timedelta(days=1) for i in range(5)]
        a,h=indices_bloques(dates,2,12,42,inicio=d,fin_exclusivo=d+timedelta(days=5));b,g=indices_bloques(dates,2,12,42,inicio=d,fin_exclusivo=d+timedelta(days=5))
        self.assertEqual(h,g);self.assertTrue((a==b).all())
        values=[(i,None if i%2 else i,2*i) for i in range(5)]
        for ix in a:
            selected=[values[int(i)] for i in ix]
            self.assertTrue(all(c==2*x and (y is None)==bool(x%2) for x,y,c in selected))
        v=dict(D=d,escenario="BASE",sujeto="TK",funcion="C30",intervalo_id="a")
        self.assertEqual(observaciones([v],[dict(intervalo_id="a",d=5)],"BASE","TK","C30","d",inicio=d,fin_exclusivo=d+timedelta(days=1)),{d:5})
        with self.assertRaises(ValueError):observaciones([v,v],[],"BASE","TK","C30","d",inicio=d,fin_exclusivo=d+timedelta(days=1))
        with self.assertRaises(ValueError):observaciones([v,dict(v,D=dates[1])],[],"BASE","TK","C30","d",inicio=d,fin_exclusivo=d+timedelta(days=1))
