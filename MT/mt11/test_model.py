import unittest
from mixture import np,em,fit,features,lengths,routes,models


class TestModel(unittest.TestCase):
    def test_positions(self):
        raw = 'Un été!'.encode()
        self.assertEqual(list(lengths(raw)),[0,1,2,0,0,1,2,2,3])
        self.assertEqual(routes(4,6,4),59)
        self.assertEqual(routes(0,0,0),0)
        self.assertEqual(routes(3,2,1),40)

    def test_em(self):
        p = np.array([[.9,.1],[.8,.2],[.1,.9]])
        group = np.array([0,0,1])
        prior = np.array([.5,.5])
        w = em(p,group,3,prior,1)
        self.assertGreater(w[0,0],.5)
        self.assertLess(w[1,0],.5)
        np.testing.assert_allclose(w[2],prior)
        np.testing.assert_allclose(w.sum(axis=1),1)
        np.testing.assert_allclose(em(p[:,::-1],group,3,prior,1)[:,::-1],w)
        fixed,local = fit(p,group,3)
        np.testing.assert_allclose(local[2],fixed[0])

    def test_no_test_fit(self):
        rng = np.random.default_rng(42)
        p = rng.random((300,9))+.00001
        group = rng.integers(60,size=300)
        def weights(values):
            return {m:w for m,_,w,_ in models(values,values,group//12,group,200)}
        ref = weights(p)
        p[200:] = rng.random((100,9))
        for name,w in weights(p).items():
            np.testing.assert_array_equal(w,ref[name])
        np.testing.assert_array_equal(ref['hard'].argmax(axis=1),ref['spectral_local'].argmax(axis=1))

    def test_future_changes(self):
        train = ('Une pomme. Été très doux. '*5).encode()
        prefix = train + 'Une pomme. Ét'.encode()
        a,b = [features(np.frombuffer(prefix+ending,dtype=np.uint8),len(train))
               for ending in (b'a!a',b'qqq')]
        for x,y in zip(a,b):
            stop = len(prefix)-len(train)+int(x.ndim==1)
            np.testing.assert_allclose(x[:stop],y[:stop])
        np.testing.assert_array_equal(a[0][:,:5],a[1][:,:5])


if __name__ == '__main__':
    unittest.main()
