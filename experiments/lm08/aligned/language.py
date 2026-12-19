"""Flag language metadata inversions without using model scores."""
import csv
import hashlib
import re
import sys
from pathlib import Path


def vote(rows, lang):
    s = ' '.join(r[1][lang] for r in rows).lower()
    return (len(re.findall(r'\b(the|and|of|to|is|it|he|she|for|that|was)\b',s)) -
            len(re.findall(r'\b(le|la|les|et|de|du|un|une|il|elle|que)\b',s)))


if __name__ == '__main__':
    import duckdb
    from compare import SHA
    path = Path(sys.argv[1])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA
    rows = duckdb.read_parquet(str(path)).order('cast(id as integer)').fetchall()
    with open(sys.argv[2]) as source:
        counts = {int(r['start']):int(r['lines']) for r in csv.DictReader(source)}
    with open(sys.argv[3],'x') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(['start','offset','en','fr'])
        for i,k in counts.items():
            for offset in range(-1024,1,128):
                segment = rows[i+offset:i+offset+(128 if offset else k)]
                writer.writerow([i,offset,vote(segment,'en'),vote(segment,'fr')])
