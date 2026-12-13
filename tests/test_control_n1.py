import csv
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

import numpy as np

from caracterizacion.control_n1 import reflejar_dia, preparar, dm, conteos, emitir
from caracterizacion.perfiles_sesion import ventanas


class ControlN1Tests(unittest.TestCase):
    def test_dm_exhaustivo(self):
        rng=np.random.default_rng(81)
        x=np.column_stack((np.zeros(7,dtype=np.int64),
            np.cumsum(rng.integers(-30,31,size=(7,540)),axis=1)))
        tabla=preparar(x)
        for h in (1,2,5,10,15,30,60,120,540):
            d,m=dm(x,h,tabla)
            for j,z in enumerate(x):
                b=[(a,max(a,c),min(a,c),c) for a,c in zip(z,z[1:])]
                v=ventanas(b,h)
                np.testing.assert_array_equal(d[j],v[:,0])
                np.testing.assert_array_equal(m[j],v[:,1])

    def test_reflejo_global_y_plano(self):
        x=np.array([[0,6,12,6,0],[0,0,0,0,0],[0,-4,5,3,-2]])
        for h in (1,2,4):
            d,m=dm(x,h)
            D,M=dm(-x,h)
            np.testing.assert_array_equal(d,D)
            np.testing.assert_array_equal(m,M)
            self.assertTrue(np.all(m[1]==-1))

    def test_calendario_comun_y_huecos(self):
        t=datetime(2016,1,4,tzinfo=timezone.utc)
        b={t+timedelta(minutes=i):v for i,v in [
            (0,(100,106,99,104)),(1,(108,110,102,103)),
            (2,(101,110,99,109)),(4,(500,508,498,505)),
            (5,(505,510,502,502))]}
        ts,O,C=reflejar_dia(b,15,np.random.default_rng(1))
        np.testing.assert_array_equal(C[0],[4,3,9,5,2])
        np.testing.assert_array_equal(O[0],[0,8,1,0,5])
        for i in (0,1,3):
            x=np.column_stack((O[:,i],C[:,i:i+2]))
            d,m=dm(x,1)
            np.testing.assert_array_equal(d[:,0],np.abs(O[:,i]-C[:,i]))
            # El inicio de la sesión cambia el origen, no el minuto compartido.
            if i==0:
                np.testing.assert_array_equal(d[:,1],np.ones(len(O),dtype=int))
            if i==1:
                np.testing.assert_array_equal(d[:,1],np.full(len(O),6))
        self.assertTrue(np.all(O[:,3]==0))
        self.assertEqual(len(ts),5)

    def test_conteos(self):
        d=np.array([[0,3,5,10],[0,2,7,12]])
        m=np.array([[-1,1,2,4],[-1,1,5,0]])
        r=conteos(d,m,[3,5],[1,4])
        np.testing.assert_array_equal(r[0],[[1,3,3],[0,2,2]])
        np.testing.assert_array_equal(r[1],[[1,1,2],[1,1,2]])

    def test_emitir_y_validar_referencia(self):
        with tempfile.TemporaryDirectory() as folder:
            tmp=Path(folder);ref=tmp/"ref.csv"
            # h=540: un inicio por sesión. Dos sesiones por periodo.
            # observado: una cumple y ambas alcanzan la magnitud.
            r=np.array([[[1,2]],[[0,1]],[[2,2]]],dtype=np.int64)
            acum={(2016,"Tokio",540):r}
            ns={(2016,"Tokio",540):2}
            rej={"540":{"d_ticks":[50],"m_ticks":[20],"k":[1]}}
            with ref.open("w",newline="",encoding="utf-8") as f:
                w=csv.writer(f)
                w.writerow(["periodo","sesion","h","a_pips","b_pips","r","n","media_fraccion"])
                w.writerow(["2016–2019","Tokio",540,5,2,1,2,0.5])
            self.assertEqual(emitir(tmp,acum,ns,rej,2,ref),1)
            with (tmp/"control_n1.csv").open(encoding="utf-8") as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),2)
            self.assertEqual(float(rows[0]["real_condicional"]),.5)
            self.assertEqual(float(rows[0]["nulo_media_condicional"]),.5)
            self.assertEqual(float(rows[0]["diferencia_pp"]),0.)
            with ref.open("a",encoding="utf-8") as f:
                f.write("2020–2024,Tokio,540,5,2,1,2,0.5\n")
            with self.assertRaises(ValueError):
                emitir(tmp,acum,ns,rej,2,ref)


if __name__=="__main__":
    unittest.main()
