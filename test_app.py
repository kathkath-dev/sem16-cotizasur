import unittest
from app import calcular
class Contrato(unittest.TestCase):
    def test_valores(self):
        for n,p,total in [('3','10','30.00'),('3','0.10','0.30'),('1','1.005','1.01'),('100','10000','1000000.00'),('1','0','0.00')]:
            with self.subTest(n=n,p=p): self.assertEqual(calcular(n,p),total)
    def test_invalidos(self):
        for n,p in [('0','10'),('101','1'),('1.5','1'),('x','1'),('1','NaN'),('1','Infinity'),('1','-1'),('1','10001'),(True,'1')]:
            with self.subTest(n=n,p=p):
                with self.assertRaises(ValueError): calcular(n,p)
if __name__ == '__main__': unittest.main()
