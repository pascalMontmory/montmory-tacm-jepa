"""Pack, decode and verify every retained key and count, without saving books."""
from memory import np,csr_matrix,fit,read,NAMES,Path,csv,sys
import io


def pack(counts,levels):
    stream = io.BytesIO()
    def write(x,dtype):
        stream.write(np.asarray(x,dtype=dtype).tobytes())
    write([len(levels)],'<u4')
    write(counts,'<u4')
    for keys,x,keep in levels:
        one = np.diff(x.indptr)==1
        single = x[keep & one]
        multi = x[keep & ~one]
        write([single.shape[0],multi.shape[0],multi.nnz],'<u4')
        stream.write(keys[keep & one].tobytes())
        write(single.indices,'u1')
        write(single.data,'<u4')
        stream.write(keys[keep & ~one].tobytes())
        write(multi.indptr,'<u4')
        write(multi.indices,'u1')
        write(multi.data,'<u4')
    return stream.getvalue()


def unpack(blob):
    source = io.BytesIO(blob)
    def take(n,dtype='<u4'):
        return np.frombuffer(source.read(int(n)*np.dtype(dtype).itemsize),dtype=dtype,count=int(n))
    depth = int(take(1)[0])
    counts = take(256)
    levels = []
    singles = 0
    for d in range(1,depth+1):
        a,b,c = map(int,take(3))
        singles += a
        first = take(a,f'V{d}')
        col = take(a,'u1')
        values = take(a)
        rest = take(b,f'V{d}')
        ptr = take(b+1)
        cols = take(c,'u1')
        data = take(c)
        keys = np.concatenate((first,rest))
        x = csr_matrix((np.r_[values,data],np.r_[col,cols],np.r_[np.arange(a),ptr+a]),
                       shape=(a+b,256))
        order = np.argsort(keys)
        levels.append((keys[order],x[order]))
    assert source.read()==b''
    return counts,levels,singles


def verify(counts,levels):
    blob = pack(counts,levels)
    decoded,recovered,singles = unpack(blob)
    assert np.array_equal(counts,decoded) and len(levels)==len(recovered)
    for (keys,x,keep),(restored,y) in zip(levels,recovered):
        assert np.array_equal(keys[keep],restored)
        assert (x[keep]!=y).nnz==0
    return singles,len(blob)


if __name__ == '__main__':
    with Path(sys.argv[3]).open('x') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(['book','single','bytes'])
        for name in NAMES:
            data = read(Path(sys.argv[1]),Path(sys.argv[2]),name)
            writer.writerow([name[:-4],*verify(*fit(data[:len(data)*8//10]))])
            out.flush()
