"""Finite integer and rational controls for the construction in Proposition 9.
No simulated trace can establish an infinite limsup or properness.
"""
from fractions import Fraction as F
from local_test import classify
from spectrum import image

def exercise(k,m,z,rounds=5):
    # Witness with z zeros, and another one with m zeros. Both have a flat
    # positive tail. A fixed small eta meets all strict buffer constraints.
    def flat(l):
        return [F(0)]*l+[F(1,k-l)]*(k-l)
    w=[flat(z),flat(m)]
    p=tuple(map(max,zip(*(image(x) for x in w))))
    assert classify(p)[0] <= m
    eta=F(1,100*k*k)
    R=200*k**4
    def buffer(l):
        return [F(0)]*l+[eta]*(k-l-1)+[1-(k-l-1)*eta]
    assert 2*k*eta < min(p[z:-1]) and 1/(2-2*k*eta)<p[-1]
    B=list(range(2,2*k+1,2))
    a=1
    c=2*(k+1)
    runs=0
    history=[]
    switches=0
    last=None
    def leg(start,end,frozen):
        nonlocal runs,switches,last
        assert start<end
        ordered=sorted(frozen+[start])
        if last:
            state,old=last
            assert ordered==state
            new=sum(v<=start for v in frozen)
            if new>old:
                assert ordered[old]==ordered[new]
            switches+=1
        # A growing entry crosses frozen values continuously at equality.
        last=sorted(frozen+[end]),sum(v<end for v in frozen)
        runs+=1
    def step(Y,refresh=False):
        nonlocal B,a,c
        l=Y.count(0)
        assert B==sorted(B) and a<=c and B[-1]<=c
        D=[R*c*v for v in Y]
        leg(a,D[-1],B)
        for t in range(k-1,l,-1):
            leg(B[t],D[t-1],B[:t]+D[t:])
        if refresh:
            assert l==z
            B,a=B[1:l+1]+D[l:],B[0]
        else:
            B,a=B[:l]+D[l:],B[l]
        c*=R
        assert sorted(B+[a])==last[0]
        assert B[m]>=eta*c and sorted(B+[a])[m]>=eta*c/R
        assert sum(B)+a<=(k+1)*c
    for n in range(1,rounds+1):
        for Y in w:
            l=Y.count(0)
            for _ in range(n):
                step(buffer(l))
            step(Y)
            assert max(abs(v/sum(B)-t) for v,t in zip(B,Y)) <= F(k,R**n)
            step(buffer(z))
        before=c
        for _ in range(n+1):
            step(buffer(m))
        assert sum(B[:m])<=m*before
        step(buffer(z),True)
        history.append(before)
        if len(history)>=z+1:
            assert min(B+[a])>=eta*history[-1-z]
    return runs,switches

if __name__=="__main__":
    total=legs=switches=0
    for k in range(2,9):
        for m in range(1,k):
            for z in range(m):
                a,b=exercise(k,m,z)
                legs+=a
                switches+=b
                total+=1
    print("Finite construction:",total,"(k,m,z) cases,",legs,"moving segments,",switches,"joins.")
    tested=0
    for k in range(2,31):
        for m in range(k-1):
            delta=F(1,10*k*k)
            x=[F(0)]*m+[F(1,k-m)]*(k-m)
            e=[delta]*(k-1)+[1-(k-1)*delta]
            p=tuple(map(max,zip(image(x),image(e))))
            assert classify(p)[0]==m
            tested+=1
    print("Sharp finite tuples of Corollary 10:",tested,"cases, k from 2 to 30.")
