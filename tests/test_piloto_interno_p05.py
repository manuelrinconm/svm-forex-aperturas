import unittest
import numpy as np
from caracterizacion.piloto_interno_p05 import resolver,proyectar,base_tercil,ajustar,hac,piloto

class TestPilotoP05(unittest.TestCase):
    def test_mediana(self):
        a=np.ones((5,1))
        y=np.array([0.,1.,2.,3.,10.])
        for l in (0.,.01,.1):
            b,m=resolver(a,y,l)
            self.assertAlmostEqual(b[0],2.,places=4)
            self.assertLessEqual(m["gap"],1e-6)
    def test_pendiente_penalizada(self):
        a=np.column_stack([np.ones(11),np.arange(-5,6)])
        y=2+a[:,1]*.5
        b,m=resolver(a,y,.01)
        self.assertAlmostEqual(b[0],2.,places=4)
        self.assertAlmostEqual(b[1],.5,places=4)
    def test_proyeccion(self):
        z=proyectar([[-1.,.8,.2],[3.,-.2,1.3]])
        np.testing.assert_allclose(z,[[0,.5,.5],[3,0,1]])
    def test_fallback(self):
        a=np.ones((12,4)); y=np.arange(36).reshape(12,3)
        p,n=base_tercil(a,y,a[:3])
        self.assertEqual(n,3)
        np.testing.assert_allclose(p,np.tile(np.median(y,axis=0),(3,1)))
    def test_sin_ajuste_en_predictores_futuros(self):
        x=np.arange(80,dtype=float).reshape(20,4)/80
        y=np.arange(20,dtype=float)
        a,m=ajustar(x,y,x[:3],"M2",.01)
        b,n=ajustar(x,y,np.vstack([x[:3],np.ones((5,4))*999]),"M2",.01)
        np.testing.assert_allclose(a,b[:3])
        self.assertEqual(m,n)
    def test_hac_constante(self):
        self.assertEqual(hac([1,1,1,1],9),0)
