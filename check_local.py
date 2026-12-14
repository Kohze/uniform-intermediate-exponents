"""Independent finite tests for the local classification and the infinity criterion."""
from fractions import Fraction as F
from random import Random
from itertools import product
import numpy as np
from scipy.optimize import linprog
from local_test import classify
from spectrum import image, decide, normalize
from check import triangle, cases

rng = Random(150431)


def ordered(n, length, low=0):
    if length==1:
        if n>=low:
            yield (n,)
        return
    for i in range(low,n//length+1):
        for rest in ordered(n-i,length-1,i):
            yield (i,)+rest


def direct(p):
    # For each contact, maximize x[m] independently subject to the ORIGINAL
    # simplex constraints. Its first positive maximum is the fewest zeros.
    k=len(p)
    eye=np.eye(k)
    A=np.vstack([np.tri(k)-np.diag(list(map(float,p))),eye[:-1]-eye[1:]])
    b=np.array(list(map(float,p))+[0.]*(k-1))
    goal=0
    for i in range(k):
        for m in range(k):
            res=linprog(-eye[m], A_ub=A,b_ub=b,
                        A_eq=np.vstack([np.ones(k),A[i]]),b_eq=[1,b[i]],method='highs',
                        options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
            assert res.status in (0,2),res.message
            if res.status==2:
                return None
            if -res.fun>1e-8:
                goal=max(goal,m)
                break
        else:
            raise AssertionError("no positive coordinate")
    for m in range(goal,k):
        if not m or p[m-1]:
            return m
    return k


def check():
    total=count=0
    for k in range(2,10):
        for a in ordered(24,k+1):
            p=tuple(F(sum(a[:j]),24) for j in range(1,k+1))
            proposed=classify(p)[0]
            assert (proposed is not None)==all(decide(p)),(p,proposed)
            count+=int(proposed is not None)
            total+=1
    print("Rational convex grid:",total,"profiles,",count,"feasible.")
    grid=0
    for a,b,z in product(range(4,13),range(6,43),range(5)):
        aa,bb,zz=F(a,12),F(b,6),F(z,12)
        p=normalize((aa,bb,1/zz if zz else None))
        assert (classify(p)[0] is not None)==triangle(aa,bb,zz),p
        grid+=1
    print("Exact three-dimensional comparison:",grid,"tuples.")
    trials=list(p for p,_ in cases())
    for k in range(2,9):
        for v in ordered(12,k):
            trials.append(image(tuple(F(x,12) for x in v)))
        for r in range(25):
            vectors=[]
            for j in range(1+rng.randrange(k)):
                vals=sorted(rng.randrange(9) for _ in range(k))
                vals[-1]+=1
                vectors.append(image(tuple(F(x,sum(vals)) for x in vals)))
            trials.append(tuple(map(max,zip(*vectors))))
    counts={}
    for p in trials:
        test=classify(p)[0]
        other=direct(p)
        assert test==other,(p,test,other)
        counts[test]=counts.get(test,0)+1
    print("LP with separate coordinates:",len(trials),"trials. Minimum m histogram",counts)
    for w,m in [((F(3,5),F(8,3),10),None),((F(1,2),2,5),1),
                ((F(1,2),F(8,5),5),0),((1,None,None),3),
                ((F(1,2),2,None),2),((1,),0)]:
        assert classify(normalize(w))[0]==m,(w,m)
    print("Boundary controls passed.")


if __name__=="__main__":
    check()
