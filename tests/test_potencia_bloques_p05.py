import unittest
import numpy as np
from caracterizacion.potencia_bloques_p05 import blocks,simulate,fechas,contrasts,wilson

class TestPotenciaBloques(unittest.TestCase):
    def test_circular(self):
        a=np.arange(4)[:,None]
        np.testing.assert_array_equal(blocks(a,3).ravel(),[3,6,5,4])
    def test_mascara_y_denominador(self):
        v=np.array([[2.],[0.],[2.]])
        m=np.array([[1],[0],[1]])
        r=simulate([(v,m)],2,np.random.default_rng(123),n=30,sizes=(7,8))
        np.testing.assert_allclose(r,2.)
    def test_igualdad_contrastes_y_semilla(self):
        v=np.tile(np.array([-1.,0.,1.,0.])[:,None],(1,2))
        m=np.ones(v.shape,dtype=int)
        a=simulate([(v,m)],2,np.random.default_rng(10),n=40,sizes=(5,6))
        b=simulate([(v,m)],2,np.random.default_rng(10),n=40,sizes=(5,6))
        np.testing.assert_array_equal(a,b)
        np.testing.assert_array_equal(a[:,0],a[:,1])
    def test_ausencia(self):
        a=simulate([(np.zeros((3,1)),np.zeros((3,1),dtype=int))],2,np.random.default_rng(2),n=3,sizes=(3,))
        self.assertTrue(np.isnan(a).all())
    def test_agenda_y_familia(self):
        self.assertEqual([len(fechas(y)) for y in range(2020,2025)],[262,261,260,260,262])
        self.assertEqual(len(set(contrasts())),42)
        lo,hi=wilson(80,100)
        self.assertLess(lo,.8)
        self.assertGreater(hi,.8)
