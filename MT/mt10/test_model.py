import unittest
from hierarchy import contexts,index_keys,observations,projected,csr_matrix,np


class TestModel(unittest.TestCase):
    def test_unicode(self):
        raw = 'Un été, très doux!'.encode()
        i = raw.index(b'doux')+2
        seen = list(contexts(raw))
        self.assertEqual([x[0] for x in seen[i]],['rès do',' do','très do','été, très do'])
        self.assertEqual(seen[4][0],('Un ',b'\xc3'))
        self.assertEqual(seen[5][0],('Un é',b''))

    def test_causal(self):
        raw = 'Été doux. Un autre été!'.encode()
        expected = list(contexts(raw))
        for i in range(len(raw)):
            # Use a valid completion at every UTF-8 boundary; only read before consuming it.
            alternate = contexts(raw[:i]+b'x')
            for _ in range(i):
                next(alternate)
            self.assertEqual(next(alternate),expected[i])

    def test_counts(self):
        raw = b'tea tea tee tea tea xxx'
        data = np.frombuffer(raw,dtype=np.uint8)
        cut = 12
        full = list(contexts(raw))
        for level in range(4):
            codes,size = index_keys(raw,cut,level,False)
            x,n,p = observations(data,cut,codes,size)
            self.assertEqual(x.sum(),cut)
            self.assertEqual(x[-1].sum(),0)
            for i in range(cut,len(raw)):
                y = [raw[j] for j in range(cut) if full[i][level]==full[j][level]]
                self.assertEqual(n[i-cut],len(y))
                self.assertAlmostEqual(p[i-cut],y.count(raw[i])/len(y) if y else 0)

    def test_svd(self):
        rng = np.random.default_rng(23)
        counts = rng.integers(0,20,(105,97)).astype(float)
        counts[-1] = 0
        query = np.repeat(np.arange(105),97)
        target = np.tile(np.arange(97),105)
        u,d,vt = np.linalg.svd(np.sqrt(counts),full_matrices=False)
        for r,v,p in projected(csr_matrix(counts),query,target):
            approx = ((u[:,:r]*d[:r]) @ vt[:r])**2
            q = approx[:-1]/approx[:-1].sum(axis=1,keepdims=True)
            np.testing.assert_allclose(p.reshape(105,97)[:-1],q,atol=1e-10)
            self.assertFalse(v[-1])


if __name__ == '__main__':
    unittest.main()
