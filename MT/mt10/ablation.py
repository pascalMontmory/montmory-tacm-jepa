"""Exploratory removal of level two; the original search is not repeated."""
from hierarchy import Path,mt06,np,index_keys,observations,projected,csv,sys


def run(root,out):
    with out.open('x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['book','method','stage','test','targets'])
        for name in mt06.DIGEST:
            data = mt06.book(root/name)
            cut,end = 8*len(data)//10,9*len(data)//10
            train = data[:cut]
            uni = (np.bincount(train,minlength=256)+1/256)/(cut+1)
            base = mt06.baselines(train,data[end-8:],uni)['five']
            current = {'frequency':base,'spectral':base}
            for level in (0,2,3):
                codes,size = index_keys(data.tobytes(),cut,level,False)
                query = codes[end:]
                reduced = np.concatenate((codes[:cut],query))
                x,n,direct = observations(np.concatenate((train,data[end:])),cut,reduced,size)
                valid,spec = next((v,p) for r,v,p in projected(x,query,data[end:]) if r==64)
                for method,p,weight in [('frequency',direct,n),('spectral',spec,n*valid)]:
                    current[method] = (weight*p+10*current[method])/(weight+10)
                    writer.writerow([name[:-4],method,level+1,
                                     mt06.losses(current[method]).mean(),len(base)])
            print(name,flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
