import unittest
from check import decode
from design import DIGITS, MODES


class BeamTest(unittest.TestCase):
    def setUp(self):
        self.table = {(x,y): (-4., -1., -1., -1., -1., .01)
                      for x in range(-1,10) for y in DIGITS}

    def test_ties(self):
        for mode in MODES:
            self.assertEqual(decode(self.table,mode), (0,0))

    def test_pruning(self):
        self.table[3,7] = (-1., -1., -1., -1., -1., .01)
        self.assertEqual(decode(self.table,'raw'), (0,0))
        self.assertEqual(decode(self.table,'raw',10), (3,7))

    def test_distinct_signals(self):
        self.table[0,1] = (-4., -1., -2., -1., -1., .01)
        self.table[0,2] = (-4., -1., -1., -1., -3., .01)
        self.table[0,3] = (-4., -1., -1., -1., -1., .3)
        self.assertEqual([decode(self.table,m)[1] for m in MODES], [0,3,1,3,2,2])


if __name__ == '__main__':
    unittest.main()
