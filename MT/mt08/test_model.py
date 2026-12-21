"""Small independent checks on the transfer and alignment."""
import unittest
from bench08 import torch,np,mt,Residual,prior,score,F


class TestModel(unittest.TestCase):
    def setUp(self):
        self.data = np.random.default_rng(42).integers(0,91,12000,dtype=np.uint8)
        self.uni = (np.bincount(self.data,minlength=256)+1/256)/(len(self.data)+1)

    def test_spectral(self):
        lookup,logits = prior(self.data,'spectral',70)
        x = self.data
        _,p,_,_ = next(mt.probabilities(mt.fit(x,64),x,self.uni,[2]))
        actual = logits.exp().numpy()[lookup[mt.codes(x,2)[6:-1]].numpy(),x[8:]]
        np.testing.assert_allclose(actual,.99*p+.01*self.uni[x[8:]],rtol=2e-6)

    def test_trigram(self):
        lookup,logits = prior(self.data,'trigram',70)
        x = self.data
        p = mt.baselines(x,x,self.uni)['tri']
        actual = logits.exp().numpy()[lookup[mt.codes(x,2)[6:-1]].numpy(),x[8:]]
        np.testing.assert_allclose(actual,p,rtol=2e-6)

    def test_unknown_and_alignment(self):
        net = Residual(self.data,'random',70)
        data = np.arange(60,121,dtype=np.uint8)
        x = torch.from_numpy(data).long()
        out = net(x[:32][None,:],1)[0].softmax(-1)
        np.testing.assert_allclose(out[-1].detach().numpy(),self.uni,rtol=2e-6)
        self.assertEqual(net.lookup[90*256+91],0)
        expected = 0.
        for t in range(32,len(x)):
            q = net(x[t-17-(t-32)%16:t][None,:],1)[:,-1]
            expected += F.cross_entropy(q,x[t:t+1]).item()/np.log(2)
        self.assertAlmostEqual(expected,score(net,data,32),places=4)

    def test_same_weights(self):
        a,b = (Residual(self.data,k,71) for k in ('random','trigram'))
        for p,q in zip(a.net.parameters(),b.net.parameters()):
            self.assertTrue(torch.equal(p,q))


if __name__ == '__main__':
    unittest.main()
