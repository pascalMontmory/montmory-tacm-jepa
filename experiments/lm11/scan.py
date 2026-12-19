"""Reproducible lexical shortlist of potential links, not a proof search."""
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])/'PRNG'
families = {
    'Stabilité des moyennes': {'expectation','tv'},
    'Changement de loi': {'expectation','bind'},
    'Dispersion': {'variance','expectation'},
    'Encadrement': {'expectation','≤'},
}
sources = ['FiniteLaw','FiniteKernel','LawOperations','ConditionalAveraging',
           'CertifiedControl','MeanSquareSampling','MomentReduction','Allocation']
count = 0
hits = []
for name in sources:
    text = (root/(name+'.lean')).read_text()
    for m in re.finditer(r'^theorem (\w+)\b(.*?)(?=:=)',text,re.M|re.S):
        count += 1
        tokens = set(re.findall(r'\w+|≤',m[2]))
        for label, terms in families.items():
            if terms <= tokens:
                hits.append(f'| {label} | {name} | `{m[1]}` |')
print('# Correspondances candidates dans PRNG\n')
print(f'{count} énoncés parcourus dans huit modules choisis, {len(hits)} correspondances.')
print('Filtre lexical de [scan.py](scan.py) entre le nom du théorème et le premier `:=`.')
print('Un énoncé peut apparaître dans plusieurs catégories. Chaque transfert exige une preuve.\n')
print('| Recherche | Module | Théorème |\n|---|---|---|')
print(*sorted(hits),sep='\n')
