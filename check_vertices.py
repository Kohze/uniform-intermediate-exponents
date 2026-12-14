"""Independent exact checks of the equality faces in (3) and counts in Proposition 9.
Usage: python check_vertices.py
"""
from itertools import combinations, product, combinations_with_replacement
from fractions import Fraction as F
from collections import Counter

from local_test import classify
from spectrum import decide


def det(a, b, c):
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )


def vertex(rows, n):
    # Each row has form a.x + b <= 0 after using sum x_i = 1.
    # Return integer numerators followed by common positive denominator.
    if n == 1:
        a, b = rows[0]
        if not a:
            return
        v = (-b, a)
    elif n == 2:
        (a, b, c), (d, e, f) = rows
        v = (b * f - c * e, c * d - a * f, a * e - b * d)
    elif n == 3:
        a, b, c, d = zip(*rows)
        v = (-det(d, b, c), -det(a, d, c), -det(a, b, d), det(a, b, c))
    else:
        raise ValueError(n)
    if not v[-1]:
        return
    return v if v[-1] > 0 else tuple(-t for t in v)


def faces(p):
    """Enumerate all vertices independently of the scalar tests.

    After eliminating x_k, the k-dimensional list has k-1 free entries.
    Every vertex is the intersection of at least k-1 independent active
    rows. Every nonempty contact face of this compact polytope contains
    a vertex, including when the polytope itself has smaller dimension.
    """
    k = len(p)
    eye = [[int(j == i) for j in range(k)] for i in range(k)]
    constraints = [([-v for v in eye[0]], 0)]
    for i in range(1, k):
        constraints.append(([a - b for a, b in zip(eye[i - 1], eye[i])], 0))
    for i, h in enumerate(p):
        a, b = h.numerator, h.denominator
        constraints.append(
            ([(b if j <= i else 0) - a * int(j == i) for j in range(k)], a)
        )
    rows = [tuple(c - a[-1] for c in a[:-1]) + (a[-1] - b,) for a, b in constraints]
    first = [k] * k
    for basis in combinations(rows, k - 1):
        v = vertex(basis, k - 1)
        if not v:
            continue
        vals = []
        for row in rows:
            val = sum(t * z for t, z in zip(row, v))
            if val > 0:
                break
            vals.append(val)
        else:
            # At any vertex the last entry must be positive.
            first_positive = next(i for i, t in enumerate(v) if t)
            for i, t in enumerate(vals[k:]):
                if t == 0:
                    first[i] = min(first_positive, first[i])
    if max(first) == k:
        return None
    # Positive x_(m+1) is equivalent to some vertex with that property.
    # A previous zero p_m disallows exactly m infinities by Proposition 9.
    return next((m for m in range(max(first), k) if m == 0 or p[m - 1] > 0), k)


def run():
    totals = Counter()
    for k in (2, 3, 4):
        cases = set(product([F(i, 6) for i in range(7)], repeat=k))
        profiles = set()
        for x in combinations_with_replacement(range(13), k):
            if sum(x) == 12:
                profiles.add(tuple(F(sum(x[: i + 1]), 12 + x[i]) for i in range(k)))
        cases.update(
            tuple(max(a, b) for a, b in zip(x, y)) for x in profiles for y in profiles
        )
        cases.update(combinations_with_replacement([F(i, 12) for i in range(13)], k))
        for p in sorted(cases):
            expected = faces(p)
            computed = classify(p)[0]
            assert expected == computed, (p, expected, computed)
            assert all(decide(p)) == (expected is not None), p
            totals[expected] += 1
        print("dimension", k, "checked", len(cases), "distinct profiles", flush=True)
    print(
        "minimum count including infeasible",
        dict(
            sorted(totals.items(), key=lambda pair: -1 if pair[0] is None else pair[0])
        ),
    )
    print("Exact vertex checks passed for", sum(totals.values()), "profiles.")


if __name__ == "__main__":
    run()
