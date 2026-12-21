import unittest
from measure import hankel, fit, probabilities, baselines, np
from audit import scalar


class TestModel(unittest.TestCase):
    def setUp(self):
        self.raw = b'aaaaabcabcabcbcacbcaaaa'
        self.train = np.frombuffer(self.raw,dtype=np.uint8)
        self.uni = (np.bincount(self.train,minlength=256)+1/256)/(len(self.raw)+1)
        self.segment = np.frombuffer(b'cabcaaabaZbaccaaca',dtype=np.uint8)

    def test_blocks(self):
        alphabet,h,shift = hankel(self.train)
        basis = [b'']+[bytes([v]) for v in alphabet]
        for i,p in enumerate(basis):
            for j,s in enumerate(basis):
                for block,mid in zip([h,*shift],basis):
                    occurrence = sum(self.raw.startswith(p+mid+s,k) for k in range(len(self.raw)+1))
                    self.assertEqual(block[i,j],occurrence)

    def test_baselines(self):
        observed = baselines(self.train,self.segment,self.uni)
        for t in range(8,len(self.segment)):
            p = self.uni[self.segment[t]]
            for n in range(1,5):
                h = self.segment[t-n:t].tobytes()
                successors = [self.raw[i+n] for i in range(len(self.raw)-n) if self.raw.startswith(h,i)]
                p = (successors.count(self.segment[t])+10*p)/(len(successors)+10)
                if n!=3:
                    self.assertAlmostEqual(p,observed[{1:'bi',2:'tri',4:'five'}[n]][t-8])

    def test_causal(self):
        model = fit(self.train,3)
        for depth,p,_,fallback in probabilities(model,self.segment,self.uni,[2,4,8]):
            self.assertGreaterEqual(fallback,depth)
            for i,v in enumerate(p):
                target = i+8
                q = scalar(model,self.segment[target-depth:target],self.uni)
                self.assertAlmostEqual(sum(q),1)
                self.assertAlmostEqual(v,q[self.segment[target]])


if __name__ == '__main__':
    unittest.main()
