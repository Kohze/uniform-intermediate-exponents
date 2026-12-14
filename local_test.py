"""Exact local membership and all patterns of infinite ordinary exponents.
Usage: python local_test.py 1/2 2 5
Input order is simultaneous through dual. A cut i corresponds to omega_(k-i).
The decision takes O(k) exact arithmetic operations; bit costs depend on inputs.
"""
from fractions import Fraction as F
import sys


def classify(p):
    """p is in prefix order. Return (minimum m, diagnostics), or (None, reasons)."""
    k = len(p)
    if not k:
        raise ValueError("Empty profile")
    p = (F(0),) + tuple(map(F, p)) + (F(1),)
    if k == 1:
        return (0, []) if p[1] == F(1,2) else (None, ["p1 must equal 1/2"])
    d = (F(0),) + tuple(p[i]-p[i-1] for i in range(1, k+2))
    if d[1] < 0 or p[k] < F(1,2):
        return None, ["Need p1 >= 0 and pk >= 1/2"]
    failed = [f"Convexity at {i}" for i in range(1,k+1) if d[i] > d[i+1]]
    if failed:
        return None, failed
    z = max(i for i in range(k+1) if p[i] == 0)
    minimum = z+1 if z else 0
    notes = [f"Last zero at {z}"] if z else []
    c = 2-1/p[k]
    if c*(1-d[k-1])-p[k-1] < 0:
        failed.append("Endpoint A")
    for i in range(2,k+1):
        a,b = p[i-1],p[i]
        D = (1-2*a)*d[i+1]-(1-a)*b+a
        if D < 0:
            failed.append(f"D at {i}")
        if D == 0 and i >= 3:
            notes.append(f"Tight D at {i}")
            minimum = max(minimum,i-2)
    a,b = p[k-2],p[k-1]
    B = c*(1-a)*(1-b)-(1-2*a)*b
    if B < 0:
        failed.append("Endpoint B")
    if B == 0 and k >= 4:
        notes.append(f"Tight B at {k-1}")
        minimum = max(minimum,k-3)
    return (None, failed) if failed else (minimum, notes)


def main(args):
    if not args:
        args = ["1/2","2","5"]
    w = [None if s.lower() in ("inf","infinity") else F(s) for s in args]
    if any(v is not None and v < 0 for v in w):
        raise SystemExit("Exponents must be nonnegative")
    p = [F(0) if v is None else 1/(1+v) for v in reversed(w)]
    m, info = classify(p)
    print("Normalized p =", " ".join(map(str,p)))
    if m is None:
        print("INFEASIBLE")
    else:
        print("FEASIBLE")
        print("Possible numbers of infinite ordinary exponents:", *range(m,len(w)+1))
        if m:
            print("Every realization has omega_j infinite for j >=",len(w)-m)
        else:
            print("There is a realization with every ordinary exponent finite.")
    for reason in info:
        print(reason)


if __name__ == "__main__":
    main(sys.argv[1:])
