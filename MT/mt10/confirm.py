"""Fixed settings on the four additional LM-07 texts."""
from hierarchy import Path,mt06,np,index_keys,observations,projected,csv,sys
import hashlib


def confirm(root,out):
    with out.open('x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['book','targets','five','bytes','frequency','spectral'])
        for line in Path(__file__).with_name('extra.sha256').read_text().splitlines():
            sha,name = line.split()
            raw = (root/name).read_bytes()
            assert hashlib.sha256(raw).hexdigest()==sha
            raw = raw.replace(b'\r\n',b'\n')
            if name!='tacm-lm01.txt':
                raw = raw.split(b'*** START OF',1)[1].split(b'\n',1)[1].split(b'*** END OF',1)[0]
            data = np.frombuffer(raw,dtype=np.uint8)
            cut,end = 8*len(raw)//10,9*len(raw)//10
            train = data[:cut]
            uni = (np.bincount(train,minlength=256)+1/256)/(cut+1)
            five = mt06.baselines(train,data[end-8:],uni)['five']
            byte = freq = spec = five
            reduced = np.concatenate((train,data[end:]))
            for is_byte in (True,False):
                for level in (range(4) if is_byte else (0,2,3)):
                    ids,size = index_keys(raw,cut,level,is_byte)
                    query = ids[end:]
                    x,n,p = observations(reduced,cut,np.concatenate((ids[:cut],query)),size)
                    if is_byte:
                        byte = (n*p+30*byte)/(n+30)
                    else:
                        freq = (n*p+10*freq)/(n+10)
                        valid,q = next((v,p) for r,v,p in projected(x,query,data[end:]) if r==64)
                        w = valid*n
                        spec = (w*q+10*spec)/(w+10)
            writer.writerow([name,len(five),*(mt06.losses(v).mean() for v in (five,byte,freq,spec))])
            f.flush()
            print(name,flush=True)


if __name__ == '__main__':
    confirm(Path(sys.argv[1]),Path(sys.argv[2]))
