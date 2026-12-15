import unittest
from fractions import Fraction
from caracterizacion.preparar_p061 import agenda,ticks,quantile,features,outcomes

class PrepararTests(unittest.TestCase):
    def test_scope(self):
        a=agenda()
        self.assertEqual(len(a),3129)
        self.assertEqual(a[0][0][0],"2016-01-01")
        self.assertEqual(a[-1][0][0],"2019-12-31")
    def test_exact_quantile(self):
        self.assertEqual(quantile([Fraction(7),Fraction(8)],Fraction(2,3)),Fraction(23,3))
        self.assertEqual(ticks("7.6"),76)
        with self.assertRaises(ValueError):
            ticks("7.5333")
    def test_no_future_in_features(self):
        c={"pre30_validos":30,"pre30_invalidos":0,"pre30_ausentes":0,"pre60_validos":60,"pre60_invalidos":0,"pre60_ausentes":0}
        x={"pre30_rango_vela_medio_pips":"1","pre60_rango_vela_medio_pips":"2","pre30_eficiencia":".5","pre30_posicion_cierre":".6"}
        self.assertEqual(features(c,x),features({**c,"post30_validos":0,"elegible":0},{**x,"Y_inf":1}))
    def test_outcomes(self):
        c={"post30_validos":30,"post30_invalidos":0,"post30_ausentes":0}
        y={"d_pips":"5.5","m_inf_pips":"4.6","m_sup_pips":"4.7","u_inf":str(55/102),"u_sup":str(55/101)}
        r=outcomes(c,y,"Tokio")
        self.assertEqual((r["Y_inf"],r["Y_sup"]),(0,1))
        with self.assertRaises(ValueError):
            outcomes(c,{**y,"u_inf":"0"},"Tokio")
        r=outcomes({"post30_validos":29,"post30_invalidos":0,"post30_ausentes":1},dict.fromkeys(y,""),"Tokio")
        self.assertIsNone(r["Y_inf"])
