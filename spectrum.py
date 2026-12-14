"""Exact decision for the normalized uniform spectrum. Python 3 standard library."""
from fractions import Fraction as F
import sys


def normalize(exponents):
    """Use None for infinity. Return p_i in increasing prefix order."""
    return tuple(F(0) if w is None else 1 / (1 + F(w)) for w in reversed(exponents))


def image(x):
    """Compute every normalized prefix in one pass, including for integer input."""
    total = F(0)
    result = []
    for value in x:
        total += value
        result.append(total / (1 + value))
    return tuple(result)


def witness(p, i):
    """One exact witness for cut i, or None. i starts at one."""
    k = len(p)
    assert 1 <= i <= k
    p = (None,) + tuple(map(F, p))
    lo, hi = F(0), F(1)

    def slacks(t):
        L = p[i] * (1+t)
        yield L-t
        yield i*t-L
        yield 1-L-(k-i)*t
        if i == k:
            yield L-1
        for j in range(1, k):
            A = L+(j-i)*t
            yield p[j]*(1+t)-A
            yield p[j]-(1-p[j])*A
        yield p[k]*(2-L-(k-1-i)*t)-1

    for a, end in zip(slacks(F(0)), slacks(F(1))):
        b = end-a
        if b == 0:
            if a < 0:
                return None
        elif b > 0:
            lo = max(lo, -a/b)
        else:
            hi = min(hi, -a/b)
    if lo > hi:
        return None
    t = (lo+hi)/2
    L = p[i]*(1+t)
    S = [F(0)] + [max(F(0), L+(j-i)*t) for j in range(1, k)] + [F(1)]
    x = tuple(v-u for u, v in zip(S, S[1:]))
    assert x[0] >= 0 and list(x) == sorted(x) and sum(x) == 1
    h = image(x)
    assert h[i-1] == p[i] and all(a <= b for a, b in zip(h, p[1:]))
    return x


def decide(p):
    """Return all equality witnesses. An empty slot certifies infeasibility."""
    if not p or any(not 0 <= v <= 1 for v in p):
        raise ValueError("p must be a nonempty vector in [0,1]")
    return tuple(witness(p, i) for i in range(1, len(p)+1))


if __name__ == "__main__":
    args = sys.argv[1:] or ["1/2", "4/3", "5"]
    p = normalize([None if a.lower() in ("inf", "infinity") else F(a) for a in args])
    cert = decide(p)
    print("FEASIBLE" if all(cert) else "INFEASIBLE")
    for i, x in enumerate(cert, 1):
        print("cut", i, " ".join(map(str, x)) if x else "empty")
