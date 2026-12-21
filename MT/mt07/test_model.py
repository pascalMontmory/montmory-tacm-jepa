import unittest
from bench import Model,score,torch,F,np


class TestModel(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(7)

    def test_strict_causality(self):
        x = torch.randint(256,(2,32))
        y = x.clone()
        y[:,11:] = (x[:,11:]+1)%256
        net = Model('transformer')
        torch.testing.assert_close(net.encoder(x)[:,:11],net.encoder(y)[:,:11])

    def test_probe_detached(self):
        x = torch.randint(256,(2,32))
        y = (x+1)%256
        net = Model('jepa')
        net.loss(x,y).backward()
        first = net.encoder.token.weight.grad.clone()
        self.assertGreater(float(first.norm()),0.)
        self.assertGreater(float(net.head.weight.grad.norm()),0.)
        self.assertTrue(all(p.grad is None for p in net.teacher.parameters()))
        net.zero_grad(set_to_none=True)
        with torch.no_grad():
            net.head.weight.zero_()
        net.loss(x,y).backward()
        torch.testing.assert_close(first,net.encoder.token.weight.grad)
        before = net.teacher.token.weight.clone()
        with torch.no_grad():
            net.encoder.token.weight.add_(1.)
        net.update_teacher()
        torch.testing.assert_close(net.teacher.token.weight,before+.01)

    def test_block_alignment(self):
        net = Model('transformer').eval()
        data = np.arange(93,dtype=np.uint8)
        start = 32
        bits = 0.
        with torch.no_grad():
            for i in range(start,len(data)):
                history = torch.tensor(data[i-17-(i-start)%16:i],dtype=torch.long)
                logits = net.head(net.encoder(history[None,:])[:,-1])
                bits += F.cross_entropy(logits,torch.tensor([i])).item()/np.log(2)
        self.assertAlmostEqual(score(net,data,start),bits,places=4)


if __name__ == '__main__':
    unittest.main()
