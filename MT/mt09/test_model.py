"""Numerical, causal and structural checks for the four MT-09 arms."""
import unittest
from bench09 import Mixer, METHODS, prior, np, torch, F, score


class TestModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train = np.random.default_rng(42).integers(0,91,12000,dtype=np.uint8)
        cls.nets = {m:Mixer(cls.train,m,70) for m in METHODS}

    def test_matched(self):
        ref = self.nets['spectral']
        for net in self.nets.values():
            self.assertEqual(sum(p.numel() for p in net.parameters()),45473)
            for x,y in zip(ref.parameters(),net.parameters()):
                self.assertTrue(torch.equal(x,y))
            self.assertTrue(torch.equal(net.lookup,ref.lookup))
            self.assertTrue(torch.equal(net.base,ref.base))
            self.assertEqual(net.delta.shape,ref.base.shape)
            self.assertTrue(torch.equal(net.delta[0],torch.zeros(256)))

    def test_mixture(self):
        a,b = prior(self.train,'spectral',70)
        x = torch.tensor([[42,18,0,10,7,90,241]])
        ix = a[256*x[:,:-1]+x[:,1:]]
        for m in ('spectral','global'):
            net = self.nets[m]
            logits,w = net(x,1)
            torch.testing.assert_close(w,torch.full_like(w,.5))
            torch.testing.assert_close(logits,(net.base[ix]+b[ix])/2)

    def test_frequency(self):
        net = self.nets['frequency']
        p = (net.base+net.delta).exp().numpy()
        data = self.train
        uni = (np.bincount(data,minlength=256)+1/256)/(len(data)+1)
        for i in range(10):
            a,b = map(int,data[i:i+2])
            counts = np.bincount(data[1:][data[:-1]==b],minlength=256)
            bi = (counts+10*uni)/(counts.sum()+10)
            pairs = (data[:-2]==a)&(data[1:-1]==b)
            tri = np.bincount(data[2:][pairs],minlength=256)
            np.testing.assert_allclose(p[net.lookup[256*a+b]],(tri+bi)/(pairs.sum()+1),rtol=2e-6)

    def test_gate_gradient(self):
        x = torch.as_tensor(self.train[:128].astype(np.int64)).reshape(4,32)
        for name,net in self.nets.items():
            net.zero_grad(set_to_none=True)
            out,_ = net(x,1)
            F.cross_entropy(out[:,:-1].flatten(0,1),x[:,2:].flatten()).backward()
            self.assertEqual(bool(net.gate.weight.grad.abs().sum()),name in ('spectral','frequency'))
            self.assertEqual(bool(net.gate.bias.grad.abs().sum()),name!='single')

    def test_alignment(self):
        data = self.train[:93]
        net = Mixer(self.train,'spectral',70)
        with torch.no_grad():
            net.gate.weight.normal_()
            net.net.head.weight.normal_(std=.01)
            bits = 0.
            for t in range(32,len(data)):
                history = torch.tensor(data[t-17-(t-32)%16:t],dtype=torch.long)
                logits,_ = net(history[None,:],1)
                bits += F.cross_entropy(logits[:,-1],torch.tensor([int(data[t])])).item()/np.log(2)
            self.assertAlmostEqual(bits,score(net,data,32)[0],places=4)


if __name__ == '__main__':
    unittest.main()
