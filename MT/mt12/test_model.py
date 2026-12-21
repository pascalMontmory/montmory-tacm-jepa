"""Small independent checks on growth, removal, reconstruction and causality."""
from collections import Counter,defaultdict
import math
import unittest
from memory import fit,construct,predict,merge,csr_matrix,np
from compact import verify


def direct(data,limit):
    counts = Counter(data)
    back = [(counts[t]-1+1/256)/len(data) for t in data]
    for depth in range(1,limit+1):
        contexts = defaultdict(list)
        for i in range(depth,len(data)):
            contexts[data[i-depth:i]].append(i)
        result = {}
        for key,positions in contexts.items():
            if len(positions)<4:
                continue
            candidates = {}
            for i in positions:
                hist = Counter(data[j] for j in positions if j!=i)
                d = len(hist)
                candidates[i] = (hist[data[i]]+d*back[i])/(len(positions)-1+d)
            keep = sum(math.log2(p/back[i]) for i,p in candidates.items())>1
            if keep:
                for i,p in candidates.items():
                    back[i] = p
            result[key] = (Counter(data[i] for i in positions),keep)
        if result:
            yield result


class Tests(unittest.TestCase):
    def setUp(self):
        self.raw = b'\x00aba\x00abb\xffaac\x00aba\x00abbaa'*13
        self.train = np.frombuffer(self.raw,dtype=np.uint8)
        self.counts,self.levels = fit(self.train,8)

    def test_removal(self):
        expected = list(direct(self.raw,8))
        self.assertEqual(len(expected),len(self.levels))
        for ref,(keys,x,keep) in zip(expected,self.levels):
            observed = {}
            for i,key in enumerate(keys):
                hist = dict(zip(x[i].indices,x[i].data))
                observed[key.tobytes()] = (hist,bool(keep[i]))
            self.assertEqual(observed,ref)

    def test_merging(self):
        x = csr_matrix([[0,2,4],[0,3,6],[1,0,0],[0,3,5]])
        ids,proto = merge(x)
        np.testing.assert_array_equal(ids,[0,0,1,2])
        np.testing.assert_array_equal(proto.toarray(),[[0,1,2],[1,0,0],[0,3,5]])

    def test_compact(self):
        self.assertGreater(verify(self.counts,self.levels)[0],0)

    def test_prediction(self):
        model = construct(self.levels,'merged')
        data = self.raw+b'aba\x00abbaa\xffaca'
        result = dict(predict(model,self.counts,np.frombuffer(data,dtype=np.uint8),len(self.raw),'merged'))
        rules = list(direct(self.raw,8))
        for i in range(len(self.raw),len(data)):
            p = (self.raw.count(data[i])+1/256)/(len(self.raw)+1)
            for d,table in enumerate(rules,1):
                key = data[i-d:i]
                if key in table and table[key][1]:
                    hist = table[key][0]
                    p = (hist[data[i]]+len(hist)*p)/(sum(hist.values())+len(hist))
                if d in result:
                    self.assertAlmostEqual(result[d][i-len(self.raw)],p,places=13)


if __name__ == '__main__':
    unittest.main()
