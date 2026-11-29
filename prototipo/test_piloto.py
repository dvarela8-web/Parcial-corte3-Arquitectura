import unittest
from piloto_laboratorios import rule_evidence,retrieve_sections
class AuditRules(unittest.TestCase):
    def setUp(self):
        self.record={'cie10_facturado':'J18.9','valor_cop':100}
        self.text='DIAGNÓSTICO\nNeumonía J18.9.\nPROCEDIMIENTOS Y SOPORTES\nOrden, nota y resultado completos.\nPLAN\nControl.'
    def test_agreement(self):
        causes,_,complete=rule_evidence(self.record,self.text,{'valor_cop':100})
        self.assertTrue(complete);self.assertEqual(causes,[])
    def test_mismatch(self):
        self.record['cie10_facturado']='I10'
        self.assertIn('cie10_no_coincide',rule_evidence(self.record,self.text,{'valor_cop':100})[0])
    def test_support_and_price(self):
        text=self.text.replace('Orden, nota y resultado completos.','No se anexa resultado ni autorización.')
        self.assertEqual(rule_evidence(self.record,text,{'valor_cop':80})[0],['falta_soporte','tarifa_contrato'])
    def test_incomplete_evidence(self):
        self.assertFalse(rule_evidence(self.record,'Sin diagnóstico ni soporte',None)[2])
    def test_retrieval_boundary(self):
        text='MOTIVO DE CONSULTA\nTos.\nDIAGNÓSTICO\nJ18.9.\nPROCEDIMIENTOS Y SOPORTES\nCompleto.\nPLAN\nControl.\nEVOLUCIÓN\nTexto ulterior.'
        retrieved=retrieve_sections(text)
        self.assertIn('J18.9',retrieved);self.assertNotIn('Texto ulterior',retrieved)
if __name__=='__main__':unittest.main()
