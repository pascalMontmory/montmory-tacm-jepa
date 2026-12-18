"""Compile each standalone Lean snapshot, auditing every named theorem."""
import hashlib, json, os, re, subprocess, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[2]
project=Path(os.environ['LEAN_PROJECT']).resolve()
def command(*args,cwd=project,**kw):
    return subprocess.check_output(args,cwd=cwd,text=True,stderr=subprocess.STDOUT,**kw).strip()
env=dict(os.environ,LEAN_PATH=command('lake','env','printenv','LEAN_PATH'))
version=command('lean','--version')
mathlib=command('git','-C','.lake/packages/mathlib','rev-parse','HEAD')
files=sorted(p for folder in ('experiments','mathematical_audit') for p in (root/folder).rglob('*.lean'))
def audit(path):
    txt=path.read_text()
    stack=[]
    th=[]
    for line in txt.splitlines():
        if line.startswith('namespace '): stack.append(line.split()[1])
        if line.startswith('end ') and stack and line.split()[1]==stack[-1]: stack.pop()
        m=re.match(r'^(?:theorem|lemma)\s+(\S+)',line)
        if m: th.append('.'.join([*stack,m[1]]))
    assert th and not stack
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'Snapshot.lean'
        f.write_text(txt+'\n'+''.join('#print axioms '+n+'\n' for n in th))
        obj=f.with_suffix('.olean')
        try:
            log=command('lean','-j','2','--root='+t,'-o',str(obj),str(f),env=env)
        except subprocess.CalledProcessError as e:
            print(e.output,flush=True)
            raise
        assert obj.stat().st_size>0 and 'sorryAx' not in log and 'warning:' not in log, log
        found={name:sorted(ax.split(', ')) for name,ax in re.findall(r"'([^']+)' depends on axioms: \[(.*?)\]",log)}
        for name in re.findall(r"'([^']+)' does not depend on any axioms",log):
            found[name]=[]
        assert set(th)==set(found), (th,found)
        assert all(set(a)<={'propext','Quot.sound','Classical.choice'} for a in found.values())
        print(path.name,len(found),'OK',flush=True)
        return {'file':str(path.relative_to(root)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'axioms':found}
with ThreadPoolExecutor(2) as ex:
    reports=list(ex.map(audit,files))
unique={k for r in reports for k in r['axioms']}
summary=dict(lean=version,mathlib=mathlib,files=len(files),distinct_names=len(unique),occurrences=sum(len(r['axioms']) for r in reports),reports=reports)
Path(__file__).with_name('audit.json').write_text(json.dumps(summary,indent=2)+'\n')
print(len(files),'files',len(unique),'distinct names',summary['occurrences'],'occurrences')
