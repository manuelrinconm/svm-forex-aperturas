import unittest
import numpy as np
from caracterizacion.calificar_sesiones import medir, percentil

class CalificacionTests(unittest.TestCase):
    def test_medidas(self):
        v=np.array([[10,1,50,1,12,14,2,3], [10,4,100,-1,18,20,4,5], [4,0,8,1,4,6,1,2], [0,-1,0,0,8,10,-1,-1]])
        r=medir(v,10,2,1.5,4,4)
        self.assertEqual((r['n_magnitud'],r['n_conjunto']),(2,1))
        self.assertEqual((r['magnitud'],r['retroceso'],r['continuidad'],r['frecuencia']),(.5,.5,.5,.25))
        self.assertEqual((r['frecuencia_cota_inf'],r['frecuencia_cota_sup']),(0,.25))
        self.assertEqual((r['frecuencia_a50'],r['frecuencia_b50']),(.5,.5))
    def test_sin_magnitud(self):
        r=medir(np.array([[0,-1,0,0,0,0,-1,-1]]),10,2,2,4,4)
        self.assertIsNone(r['retroceso']);self.assertIsNone(r['continuidad'])
        self.assertEqual(r['frecuencia'],0)
    def test_percentil(self):
        b=np.array([0,0,1,2])
        self.assertEqual(percentil(0,b),25)
        self.assertEqual(percentil(1,b),62.5)
        self.assertEqual(percentil(3,b),100)
        self.assertIsNone(percentil(None,b))
if __name__=='__main__': unittest.main()
