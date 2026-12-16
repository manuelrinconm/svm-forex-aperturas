import itertools
import unittest
from caracterizacion.medicion_c02 import medir_intervalo

def cuerpo(x):
    return [(100000+a,100000+max(a,b),100000+min(a,b),100000+b) for a,b in zip(x,x[1:])]
def m(b):return medir_intervalo(b)["metrica"]

class MedicionTests(unittest.TestCase):
    def test_t05_examples(self):
        for x,expected in (([0,12,3,16,11],(9,9,13,39,419)),([0,3,12,16,11],(5,5,9,21,131))):
            a=m(cuerpo(x));self.assertEqual(tuple(a[k] for k in ("D_c","D_inf","D_sup","V","Q")),expected)
            self.assertEqual((a["d"],a["A"],a["B"],a["G"],a["conservacion"]),(11,16,0,5,11/16))
        a=m([(100000,100040,99990,100030)])
        self.assertEqual(tuple(a[k] for k in ("D_c","D_inf","D_sup","U_inf","U_sup","V","Vmin")),(0,10,50,40,50,30,70))
        a=m(cuerpo([0,7,0]))
        self.assertEqual((a["d"],a["R"],a["D_c"],a["U_c"],a["ef"]),(0,7,7,7,0))
        self.assertIsNone(a["conservacion"])
        a=m(cuerpo([0,0,0,0,0]))
        self.assertEqual((a["iH1"],a["iH2"],a["nH"],a["nL"]),(1,4,4,4))
        self.assertIsNone(a["ef"]);self.assertIsNone(a["pos"])
        a=m([(100,110,90,100)])
        self.assertEqual(a["V"],0);self.assertEqual(a["Vmin"],40)
        self.assertIsNone(a["ef"]);self.assertEqual(a["ef_max"],0)
        z=medir_intervalo(cuerpo([0,5,3,2,5,4]))
        e=[e for e in z["episodios"] if e["sentido"]=="D"]
        self.assertEqual([(v["inicio"],v["ultimo"],v["recuperacion"],v["profundidad_indice"],v["profundidad_ticks"],v["duracion"]) for v in e],[(2,3,4,3,3,2),(5,5,None,5,1,1)])
    def test_t06_t07_symmetry(self):
        b=[(100,110,98,108),(107,113,104,106),(109,115,105,112)]
        a=m(b);t=m([tuple(v+20 for v in r) for r in b])
        for k in a:
            if k in ("O","H","L","Z"):self.assertEqual(t[k],a[k]+20)
            elif k!="RV_log":self.assertEqual(t[k],a[k],k)
        r=m([(300-o,300-l,300-h,300-c) for o,h,l,c in b])
        for k in ("d","R","V","Vmin","Q","ef","ef_max","conservacion","F","C_op","M_c","M_inf","M_sup","G","n_saltos","salto_abs","vol","vol_m1","cruces"):
            self.assertEqual(a[k],r[k],k)
        for k,j in (("A","B"),("GH","GL"),("D_c","U_c"),("D_inf","U_inf"),("D_sup","U_sup"),("iH1","iL1"),("iH2","iL2"),("nH","nL"),("arriba","abajo"),("n_ep_D","n_ep_U")):
            self.assertEqual(a[k],r[j]);self.assertEqual(a[j],r[k])
        for k in ("delta","s","balance","vel_neta","cuerpo_inicial"):self.assertEqual(a[k],-r[k])
        self.assertAlmostEqual(a["pos"],1-r["pos"])
    def test_t08_gap_and_prefix(self):
        b=[(100,105,100,105),(110,115,110,115)]
        a=m(b);self.assertEqual((a["V"],a["Q"],a["n_saltos"],a["salto_abs"]),(15,125,1,5))
        self.assertEqual((m(b[1:])["V"],m(b[1:])["Q"]),(5,25))
        self.assertEqual(m(b[:1]),m((b[:1]+[(200,210,190,200)])[:1]))
    def test_exhaustive_bounds(self):
        b=[(o,h,l,c) for o,h,l,c in itertools.product((1,2,3),repeat=4) if l<=min(o,c)<=max(o,c)<=h]
        count=0
        for n in (1,2,3):
            for seq in itertools.product(b,repeat=n):
                a=m(seq);ds=[];us=[];vs=[]
                for order in itertools.product((0,1),repeat=n):
                    path=[v for (o,h,l,c),z in zip(seq,order) for v in ((o,h,l,c) if z else (o,l,h,c))]
                    ds.append(max(max(path[:i+1])-v for i,v in enumerate(path)))
                    us.append(max(v-min(path[:i+1]) for i,v in enumerate(path)))
                    vs.append(sum(abs(x-y) for x,y in zip(path,path[1:])))
                self.assertEqual((a["D_inf"],a["D_sup"],a["U_inf"],a["U_sup"],a["Vmin"]),(min(ds),max(ds),min(us),max(us),min(vs)))
                count+=1
        self.assertEqual(count,8420)
        print("C02.2: 8420 secuencias OHLC enumeradas")
    def test_invalid(self):
        for b in ([],[(0,1,0,1)],[(1,1,1,2)],[(1.0,2,1,2)],[(True,2,1,2)]):
            with self.assertRaises(ValueError):m(b)
        with self.assertRaises(OverflowError):m([(1,2**63-1,1,2**63-1)])
    def test_t15_legacy(self):
        from caracterizacion.perfiles_sesion import ventanas
        from caracterizacion.preparar_aperturas import objetivo
        ntest=0
        for n in (1,30,60,120,135,180,240,270,300,405,420,480,540):
            for k in range(12):
                seq=[]
                for i in range(n):
                    o=100000+(i*(k+3))%17;c=o+(i+2*k)%7-3
                    if k==0:o=c=100000
                    elif i==n-1:c=100000+(k%3-1)*13
                    seq.append((o,max(o,c)+k%4,min(o,c)-k%3,c))
                a=m(seq);v=ventanas(seq,n)[0];s=a["s"]
                self.assertEqual(tuple(v[[0,1,3,4,5,6,7]]),(a["d"],a["M_c"] if s else -1,s,a["V"],a["Vmin"],a["M_inf"] if s else -1,a["M_sup"] if s else -1))
                if n==30:
                    y=objetivo(seq)
                    self.assertEqual(y["d_pips"],a["d"]/10)
                    for k in ("inf","sup"):
                        self.assertEqual(y["m_"+k+"_pips"],a["M_"+k]/10 if s else None)
                    self.assertEqual(y["u_inf"],a["d"]/(a["d"]+a["M_sup"]) if s else 0)
                    self.assertEqual(y["u_sup"],a["d"]/(a["d"]+a["M_inf"]) if s else 0)
                ntest+=1
        self.assertEqual(ntest,156)
