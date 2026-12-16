"""R07–R11: synthetic regression tests; no market files."""
import copy
import unittest
from datetime import date,datetime,timedelta
from decimal import Decimal,localcontext
from caracterizacion.calendario_c02 import cargar_zonas,UTC,MIN
from caracterizacion.integracion_c023 import fecha_tablas,validar_tablas
from caracterizacion.medicion_c02 import medir_intervalo
from caracterizacion.estadistica_c023 import agenda_exacta,indices_bloques,observaciones,vista_estados,cuantil7

class ComplementariasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=cargar_zonas()[0]
    def test_r07_fronteras_reconciliacion(self):
        d=date(2019,3,18);t=datetime(2019,3,18,tzinfo=UTC)
        for salto in (-10,0,10):
            for cuerpo in (-3,0,3):
                b=[(100,100,100,100)]*1260
                o=100+salto;c=o+cuerpo
                b[480]=(o,max(o,c),min(o,c),c)
                regs={t+i*MIN:dict(barra=r,filas=1,duplicados=0,motivos=[]) for i,r in enumerate(b)}
                tab=fecha_tablas(d,self.z,regs)
                met={r["intervalo_id"]:r for r in tab["metrica"]}
                self.assertEqual(len(tab["frontera"]),8)
                for esc in ("BASE","LD16"):
                    f=[r for r in tab["frontera"] if r["escenario"]==esc]
                    self.assertEqual((f[0]["salto"],f[0]["cuerpo_inicial"]),(salto,cuerpo))
                    self.assertEqual(f[0]["ajuste_V"],abs(salto+cuerpo)-abs(cuerpo))
                    self.assertEqual(f[0]["ajuste_Q"],(salto+cuerpo)**2-cuerpo**2)
                    fases=[met[v["intervalo_id"]] for v in tab["vinculo"] if v["escenario"]==esc and v["funcion"].startswith("FASE_")]
                    total=medir_intervalo(b)["metrica"]
                    self.assertEqual(sum(x["delta"] for x in fases)+sum(x["salto"] for x in f),total["delta"])
                    self.assertEqual(sum(x["V"] for x in fases)+sum(x["ajuste_V"] for x in f),total["V"])
                    self.assertEqual(sum(x["Q"] for x in fases)+sum(x["ajuste_Q"] for x in f),total["Q"])
        # Missing phase prevents a certified reconciliation, even if other phases are complete.
        del regs[t+480*MIN]
        tab=fecha_tablas(d,self.z,regs)
        f=next(r for r in tab["frontera"] if r["escenario"]=="BASE")
        self.assertEqual(f["motivo"],"DERECHA_INCOMPLETA")
        self.assertTrue(all(f[k] is None for k in ("salto","cuerpo_inicial","ajuste_V","ajuste_Q")))
        bad=copy.deepcopy(tab);bad["frontera"].pop()
        with self.assertRaises(ValueError):validar_tablas(bad,d,self.z)
    def test_r08_agenda_completa(self):
        a=date(2016,1,1);b=date(2020,1,1);ds=agenda_exacta(a,b)
        self.assertEqual(len(ds),1043)
        for bad in (ds[1:],ds[:-1],ds[:10]+ds[11:]):
            with self.assertRaises(ValueError):indices_bloques(bad,5,2,7,inicio=a,fin_exclusivo=b)
        referencia={5:'587b7599d6149efc97c8ad28938acdeaacc4efc9cd7d53508dfe15719c87aad3',10:'b24e96bdca35504d9eedd6a10f9417f3663b2ff5776dea08ea7e2d7eabb2451e',20:'18866d9ac801602554dede995f33b3fee2b0322b0d0297fbca46ec6ae63d84a3'}
        for L in (5,10,20):
            x,h=indices_bloques(ds,L,2000,20261215+L,inicio=a,fin_exclusivo=b)
            y,g=indices_bloques(ds,L,2000,20261215+L,inicio=a,fin_exclusivo=b)
            self.assertEqual(h,referencia[L]);self.assertEqual(h,g);self.assertTrue((x==y).all())
            print("R08 L=%d sha256=%s"%(L,h))
        v=dict(D="incorrecta",escenario="BASE",sujeto="TK",funcion="C30",intervalo_id="a")
        with self.assertRaises(ValueError):observaciones([v],[],"BASE","TK","C30","d",inicio=a,fin_exclusivo=b)
    def test_r09_distingue_ausencias(self):
        a=date(2019,3,18);b=a+timedelta(days=5)
        vs=[];iv=[];ms=[]
        for i,d in enumerate(agenda_exacta(a,b)):
            k=None if i==0 else str(i)
            vs.append(dict(D=d,escenario="BASE",sujeto="TK",funcion="C30",intervalo_id=k,estado="NO_APLICA" if k is None else "APLICA",motivo="HITO_NO_INTERIOR" if k is None else None))
            if k is not None:iv.append(dict(intervalo_id=k,estado=["","SIN_FILAS","INCOMPLETA","COMPLETA","COMPLETA"][i]))
            if i>=3:ms.append(dict(intervalo_id=k,ef=None if i==3 else .5,nulos={"ef":"DENOMINADOR_CERO"} if i==3 else {}))
        out=vista_estados(vs,iv,ms,"BASE","TK","C30","ef",inicio=a,fin_exclusivo=b)
        self.assertEqual([r["motivo"] for r in out.values()],["HITO_NO_INTERIOR","SIN_FILAS","INCOMPLETA","DENOMINADOR_CERO",None])
        self.assertEqual([r["valor"] for r in out.values()],[None,None,None,None,.5])
    def test_r10_log_estable(self):
        p=10**16
        a=medir_intervalo([(p,p+1,p,p+1)])["metrica"]["RV_log"]
        with localcontext() as ctx:
            ctx.prec=55;esperado=float((Decimal(p+1)/Decimal(p)).ln()**2)
        self.assertGreater(a,0);self.assertAlmostEqual(a/esperado,1,places=14)
        for o,c in ((100000,100002),(100002,100000),(100000,200000),(200000,100000)):
            x=medir_intervalo([(o,max(o,c),min(o,c),c)])["metrica"]["RV_log"]
            with localcontext() as ctx:
                ctx.prec=55;y=float((Decimal(c)/Decimal(o)).ln()**2)
            self.assertAlmostEqual(x/y,1,places=13)
    def test_r11_cuantil_extremo(self):
        self.assertEqual(cuantil7([-1e308,1e308],.5),0)
        self.assertEqual(cuantil7([0,10],.25),2.5)
        for v in (float("inf"),float("nan")):
            with self.assertRaises(ValueError):cuantil7([1,v],.5)
