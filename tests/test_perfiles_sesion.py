import hashlib
import tempfile
import unittest
from pathlib import Path
import numpy as np
from caracterizacion.perfiles_sesion import ventanas, aislar_prefijo, fracciones_retroceso

def barras(x):
    return [(110000+a,110000+max(a,b),110000+min(a,b),110000+b)
            for a,b in zip(x,x[1:])]

class PerfilesTests(unittest.TestCase):
    def test_ejemplos_informe(self):
        for x,d,m,kden in [
            ([0,30,60,90,120],120,0,3600),
            ([0,0,120,120,120],120,0,14400),
            ([0,60,30,90,120],120,30,5400),
            ([0,60,120,60,0],0,-1,0)]:
            v=ventanas(barras(x),4)[0]
            self.assertEqual(tuple(v[:3]),(d,m,kden))
        v=ventanas(barras([0,60,120,60,0]),2)
        self.assertEqual(v[:,0].tolist(),[120,0,120])
        self.assertEqual(v[:,3].tolist(),[1,0,-1])

    def test_cotas(self):
        v=ventanas([(110000,110040,109990,110030)],1)[0]
        self.assertEqual(tuple(v),(30,0,900,1,30,70,10,50))
        v=ventanas([(110000,110010,109960,109970)],1)[0]
        self.assertEqual(tuple(v),(30,0,900,-1,30,70,10,50))

    def test_fracciones_cotas(self):
        # Vela del informe: m_cierres=0, m_inf=10, m_sup=50.
        v=ventanas([(110000,110040,109990,110030)],1)
        d,m,_,_,_,_,mi,ms=v.T
        mask=d>0
        for b,esperado in [(0,(1.,0.,0.)),(10,(1.,0.,1.)),(50,(1.,1.,1.))]:
            self.assertEqual(fracciones_retroceso(mask,m,mi,ms,b),esperado)
        self.assertEqual(fracciones_retroceso(~mask,m,mi,ms,50),(0.,0.,0.))

    def test_hueco(self):
        b=[(110000,110010,110000,110010),(110030,110040,110030,110040)]
        v=ventanas(b,1)
        self.assertEqual(v[:,0].tolist(),[10,30])
        self.assertEqual(v[:,5].tolist(),[10,30])

    def test_reflejo_traslacion(self):
        b=np.array(barras([0,20,-10,50,20,80]))
        r=ventanas(b,3)
        self.assertTrue(np.array_equal(r,ventanas(b+500,3)))
        q=ventanas(-b[:,[0,2,1,3]],3)
        q[:,3]*=-1
        self.assertTrue(np.array_equal(r,q))

    def test_conteo_y_plano(self):
        b=barras([0]*541)
        for h in (5,10,15,30,60,120,540):
            r=ventanas(b,h)
            self.assertEqual(len(r),541-h)
            self.assertTrue(np.all(r[:,0]==0))
            self.assertTrue(np.all(r[:,1]==-1))
            self.assertTrue(np.all(r[:,4:6]==0))

    def test_contraste_escalar(self):
        rng=np.random.default_rng(3)
        x=np.r_[0,np.cumsum(rng.integers(-25,26,size=80))]
        for h in (1,5,10,30):
            r=ventanas(barras(x),h)
            for i,row in enumerate(r):
                y=x[i:i+h+1]-x[i]
                d=abs(int(y[-1]))
                self.assertEqual(row[0],d)
                if not d: continue
                z=y*np.sign(y[-1]);p=0;m=0;g=[]
                for a in z[1:]:
                    old=p;p=max(p,a);m=max(m,p-a)
                    g.append(min(d,p)-min(d,old))
                self.assertEqual(row[1],m)
                self.assertEqual(row[2],sum(a*a for a in g))

    def test_prefijo_aislado(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"origen";q=Path(tmp)/"prefijo"
            data=b"prefijo permitido\n"
            p.write_bytes(data+b"RESERVA")
            m=dict(inicio="2016-01-01",fin="2024-12-31",bytes_prefijo=len(data),
                   sha256_prefijo=hashlib.sha256(data).hexdigest())
            aislar_prefijo(p,q,m)
            self.assertEqual(q.read_bytes(),data)
            m["sha256_prefijo"]="incorrecto"
            with self.assertRaises(ValueError): aislar_prefijo(p,q,m)

if __name__=="__main__":
    unittest.main()
