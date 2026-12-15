import unittest
from datetime import date,datetime,timedelta,timezone
from fractions import Fraction
from caracterizacion.contrato_p06 import (
    ANCHORS,anchor,label,prewindow,inputs,ordered,Selector,evaluate,metrics,MIN,UTC)

class ContractTests(unittest.TestCase):
    def test_zero_and_missing(self):
        self.assertEqual(label("Tokio",0,None,None),(0,0))
        self.assertIsNone(label("Tokio",None,None,None,False))
        with self.assertRaises(ValueError):
            label("Tokio",0,0,0)

    def test_exact_boundaries(self):
        self.assertEqual(label("Tokio",55,46,46),(1,1))
        self.assertEqual(label("Tokio",54,0,0),(0,0))
        self.assertEqual(label("Tokio",55,46,47),(0,1))
        self.assertEqual(label("Tokio",55,47,48),(0,0))
        self.assertEqual(label("Nueva York",75,0,0),(0,0))
        self.assertEqual(label("Nueva York",76,77,77),(1,1))
        with self.assertRaises(ValueError):
            label("Londres",100,86,85)

    def test_clock(self):
        t,c,end=anchor(date(2018,1,2),"Tokio")
        self.assertEqual(t.hour,0)
        self.assertEqual(c.date(),date(2018,1,1))
        self.assertEqual(end-t,30*MIN)
        self.assertEqual(anchor(date(2018,3,12),"Londres")[0].hour,8)
        self.assertEqual(anchor(date(2018,3,12),"Nueva York")[0].hour,12)
        self.assertEqual(anchor(date(2018,4,2),"Londres")[0].hour,7)
        with self.assertRaises(ValueError):
            anchor(date(2025,1,2),"Tokio")

    def test_window(self):
        t,c,_=anchor(date(2018,1,2),"Tokio")
        bars=[(c-i*MIN,True,c-(i-1)*MIN) for i in range(1,61)]
        self.assertTrue(prewindow(t,bars,True))
        self.assertFalse(prewindow(t,bars[:-1]))
        late=list(bars); late[0]=(c-MIN,True,c+MIN)
        self.assertTrue(prewindow(t,late))
        self.assertFalse(prewindow(t,late,True))
        with self.assertRaises(ValueError):
            prewindow(t,bars+[bars[0]])
        with self.assertRaises(ValueError):
            prewindow(t,bars+[(c,True,c+MIN)])

    def test_features_probabilities(self):
        self.assertEqual(inputs(0,0,0,.5),dict(A30=0,R=0,E30=0,X30=0))
        self.assertEqual(ordered(.7,.3),(.7,.7))
        with self.assertRaises(ValueError):
            ordered(-.1,.7)

    def test_memory_ties_and_year_boundary(self):
        s=Selector()
        f=inputs(1,1,.5,.5)
        days=[date(2018,10,1)+timedelta(days=i) for i in range(105)]
        days=[d for d in days if d.weekday()<5]
        out=[]
        for d in days:
            t,_,_=anchor(d,"Tokio")
            out.append(s.emit("Tokio","P2",t,.5,.6,datetime(2017,12,29,tzinfo=UTC),f))
        self.assertTrue(all(r["state"]=="warmup" for r in out[:60]))
        self.assertEqual(out[60]["prior"],60)
        self.assertEqual(len(s.history[("Tokio","P2")]),60)
        self.assertNotEqual(out[-1]["state"],"warmup")
        with self.assertRaises(ValueError):
            s.emit("Tokio","P2",t,.5,.6,t-MIN,f)

    def test_future_and_common_support(self):
        s=Selector()
        t,c,end=anchor(date(2018,1,2),"Londres")
        f=inputs(1,2,.3,.8)
        a=s.emit("Londres","P2",t,.2,.4,c,f)
        b=s.emit("Londres","P3",t,.3,.5,c,f)
        first=evaluate(a,b,(1,1),end)
        second=evaluate(a,b,(0,0),end)
        self.assertEqual(first["p3"],second["p3"])
        self.assertFalse(first["selection_support"])
        self.assertTrue(first["probability_support"])
        self.assertEqual(metrics([first])["n_probability"],1)
        self.assertIsNone(metrics([first])["prevalence"])
        self.assertFalse(evaluate(a,b,None,end)["probability_support"])
        with self.assertRaises(ValueError):
            evaluate(a,b,(1,1),end-MIN)
        with self.assertRaises(ValueError):
            evaluate({**a,"p_inf":.9},b,(1,1),end)
        with self.assertRaises(ValueError):
            s.emit("Londres","P1",t,.3,.4,c,{**f,"Y_inf":1})

    def test_empty_and_abstention(self):
        self.assertIsNone(metrics([])["brier3"])
        r=dict(probability_support=True,selection_support=True,outcome=(1,1),
               selected2=False,selected3=False,p2=.3,p3=.4)
        m=metrics([r])
        self.assertIsNone(m["ppv3"])
        self.assertEqual(m["prevalence"],1)
        self.assertAlmostEqual(m["brier3"],.36)
