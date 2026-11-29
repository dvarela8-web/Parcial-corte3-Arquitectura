import unittest
from unittest.mock import patch
import clinica

class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.items=[{'id':i} for i in range(1,301)]
        self.preds=[{'id':i,'riesgo':'bajo','tokens_entrada':100,'tokens_salida':20} for i in range(1,301)]
    def test_complete_batch(self):
        with patch.object(clinica.json,'loads',return_value=self.items),patch.object(clinica.Path,'read_text',return_value='[]'):
            clinica.validate(self.preds)
    def test_missing_history(self):
        with self.assertRaises(ValueError):clinica.validate(self.preds[:-1])
    def test_duplicate_id(self):
        self.preds[-1]['id']=1
        with self.assertRaises(ValueError):clinica.validate(self.preds)
    def test_negative_usage(self):
        self.preds[0]['tokens_entrada']=-1
        with patch.object(clinica.json,'loads',return_value=self.items),patch.object(clinica.Path,'read_text',return_value='[]'):
            with self.assertRaises(ValueError):clinica.validate(self.preds)
    def test_wrong_history_ids(self):
        self.preds[-1]['id']=999
        with patch.object(clinica.json,'loads',return_value=self.items),patch.object(clinica.Path,'read_text',return_value='[]'):
            with self.assertRaises(ValueError):clinica.validate(self.preds)

if __name__=='__main__':unittest.main()
