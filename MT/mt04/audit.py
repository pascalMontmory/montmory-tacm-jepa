"""Numerical check of every reachable class against a reference automaton."""
from measure import Memory, SUFFIX, observation, orders
import numpy as np


def advance(t,q,bit):
    return ((2*q if t.startswith('binary') else q)+int(bit)) % int(t[-1])


def accept(t,q,s):
    for bit in s:
        q = advance(t,q,bit)
    return int(q==0)


def verify():
    worst = 0.
    for seq in orders():
        memory = Memory(len(SUFFIX))
        for phase,t in enumerate(seq,1):
            memory.add(observation(t)[0])
            initials,trans,read = memory.model()
            # Recover coordinates via the learned basis in the same eigensystem.
            basis = np.linalg.eigh(memory.products[0])[1][:,-len(read):]
            for j,task in enumerate(seq[:phase]):
                states = range(int(task[-1]))
                signature = np.array([[accept(task,q,s) for s in SUFFIX] for q in states])
                z = signature @ basis
                errors = [initials[j]-z[0], z @ read-np.eye(len(states))[0],
                          z @ basis.T-signature]
                for b in (0,1):
                    errors.append(z @ trans[b]-z[[advance(task,q,b) for q in states]])
                for e in errors:
                    assert np.isfinite(e).all()
                    worst = max(worst,float(np.abs(e).max()))
    print('Worst absolute residual',worst)
    assert worst<1e-10


if __name__ == '__main__':
    verify()
