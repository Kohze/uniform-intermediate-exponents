"""Checks of the finite arithmetic, not a proof of Roy's theorem or of limits."""
from fractions import Fraction as F
from random import Random
from itertools import product
from spectrum import image, decide, normalize
import numpy as np
from scipy.optimize import linprog

rng = Random(14122026)


def direct(p):
    # Independent optimization on the ordered simplex, in floating point.
    k = len(p)
    eye = np.eye(k)
    A = np.vstack([np.tri(k)-np.diag(list(map(float, p))), eye[:-1]-eye[1:]])
    b = np.array(list(map(float, p))+[0.]*(k-1))
    out = []
    for i in range(k):
        res = linprog(-A[i], A_ub=A, b_ub=b, A_eq=np.ones((1, k)), b_eq=[1],
                      method="highs", options={"primal_feasibility_tolerance":1e-9,
                                              "dual_feasibility_tolerance":1e-9})
        assert res.status in (0, 2), res.message
        out.append(res.success and abs(b[i]+res.fun) < 1e-8)
    return tuple(out)


def triangle(alpha, beta, z):
    # Use cross products. beta is finite here.
    A = max(0, 1-2*alpha)
    return (3*alpha >= 1 and alpha <= 1 and 0 <= 3*z <= 1 and A <= z
            and alpha <= 1-2*z and 1-z <= beta*(1-alpha) <= 1-A
            and 2*z*beta <= 1-z)


def G(x):
    return max(sum(x[-j:])/(j+1) for j in range(1, len(x)+1))


def cases():
    for k in range(1, 10):
        for repeat in range(40):
            lists = []
            for _ in range(1+rng.randrange(k)):
                vec = sorted(rng.randrange(9) for _ in range(k))
                vec[-1] += 1
                lists.append(tuple(F(t, sum(vec)) for t in vec))
            p = list(map(max, zip(*(image(x) for x in lists))))
            if repeat % 2:
                p[rng.randrange(k)] = F(rng.randrange(13), 12)
            yield p, not repeat % 2


def check():
    total = passed = cuts = 0
    for p, must_pass in cases():
        cand = tuple(map(bool, decide(p)))
        assert cand == direct(p), (p, cand, direct(p))
        if must_pass:
            assert all(cand)
        passed += int(all(cand))
        total += 1
        cuts += len(cand)
    print("LP cross-check:", total, "tuples,", cuts, "cuts,", passed, "feasible.")
    grid = 0
    for a,b,z in product(range(4,13), range(6,43), range(5)):
        aa,bb,zz = F(a,12),F(b,6),F(z,12)
        p = normalize((aa, bb, 1/zz if zz else None))
        assert all(decide(p)) == triangle(aa,bb,zz), p
        grid += 1
    print("Exact three-dimensional comparison:", grid, "tuples.")
    assert not all(decide(normalize((F(1,2),F(4,3),5))))
    assert all(decide(normalize((F(1,2),2,5))))
    assert all(decide(normalize((1,None,None))))
    assert not all(decide(normalize((F(1,2),None,None))))
    print("Boundary controls passed.")

    # Compute extrema directly at the breakpoints of a periodic four-system.
    # Frozen vectors are copied between successive resets. Each transition
    # moves the largest of the old remaining entries except the very first.
    for step in range(121):
        t = F(1,7)+F(step,120)*(F(1,5)-F(1,7))
        A = (F(1,7),F(3,7),F(3,7))
        B = (F(1,5),F(1,5),F(3,5))
        C = (t,F(1,2)-t,F(1,2))
        D = (F(1,7),F(1,7),F(5,7))
        cycle = [A,B,C,D,D]
        ratios, frozen = [], []
        for i,x in enumerate(cycle):
            y = tuple(49*v for v in cycle[(i+1)%5])
            w = cycle[i-1][0]/49
            for j in range(3):
                fixed = x[:3-j]+y[3-j:]
                stop = y[2-j]
                assert w <= stop and sorted(fixed) == list(fixed)
                frozen.append(tuple(v/sum(fixed) for v in fixed))
                for u in (w, stop)+tuple(v for v in fixed if w <= v <= stop):
                    P = sorted(fixed+(u,))
                    ratios.append(tuple(sum(P[-h:])/sum(P[:-h]) for h in range(1,4)))
                w = x[2-j]
        assert tuple(map(max,zip(*ratios))) == (35,147,343)
        assert tuple(map(min,zip(*ratios))) == (F(3,7),F(3,2),5)
        assert min(map(G,frozen)) == (1-t)/3
    print("Exact systems:", step+1, "parameter values, including both endpoints.")


if __name__ == "__main__":
    check()
