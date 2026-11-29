"""Pair association analysis under the independent fair-draw null."""
from collections import Counter
from itertools import combinations, product
from math import exp, lgamma, log, log1p, sqrt
from powerball_research import ERAS, era

def binomial_pvalues(draws, probability):
    """Probability-ordered exact two-sided binomial p-values for all counts."""
    if draws < 1 or not 0 < probability < 1:
        raise ValueError("Invalid binomial parameters")
    logs = [lgamma(draws+1)-lgamma(k+1)-lgamma(draws-k+1)
            + k*log(probability)+(draws-k)*log1p(-probability)
            for k in range(draws+1)]
    weights = [exp(v) for v in logs]
    total = sum(weights)
    ordered = sorted(range(draws+1), key=logs.__getitem__)
    values = [0.0]*(draws+1)
    cumulative = 0.0
    i=0
    while i<len(ordered):
        j=i+1
        while j<len(ordered) and logs[ordered[j]]-logs[ordered[i]]<=1e-10:
            j+=1
        cumulative += sum(weights[k] for k in ordered[i:j])
        for k in ordered[i:j]:
            values[k]=min(1.0,cumulative/total)
        i=j
    return values

def holm_adjust(pvalues):
    """Holm family-wise error correction; valid for dependent tests."""
    result=[0.0]*len(pvalues)
    previous=0.0
    for rank,i in enumerate(sorted(range(len(pvalues)),key=pvalues.__getitem__)):
        previous=max(previous,min(1.0,(len(pvalues)-rank)*pvalues[i]))
        result[i]=previous
    return result

def associations(rows, rules, kind="white-white"):
    if not rows or any(era(day)!=rules for day,_,_ in rows):
        raise ValueError("Select nonempty data from one drawing era")
    n,m=ERAS[rules]
    if kind=="white-white":
        pairs=list(combinations(range(1,n+1),2))
        p=5*4/(n*(n-1))
    elif kind=="white-red":
        pairs=list(product(range(1,n+1),range(1,m+1)))
        p=5/(n*m)
    else:
        raise ValueError("Unknown pair family")
    count=len(rows)
    expected=count*p
    std=sqrt(count*p*(1-p))
    observed=Counter()
    white=Counter()
    red=Counter()
    for _,balls,bonus in rows:
        white.update(balls)
        red[bonus]+=1
        observed.update(combinations(sorted(balls),2) if kind=="white-white"
                        else ((b,bonus) for b in balls))
    exact=binomial_pvalues(count,p)
    adjusted=holm_adjust([exact[observed[pair]] for pair in pairs])
    output=[]
    for (a,b),adj in zip(pairs,adjusted):
        both=observed[a,b]
        ca=white[a]
        cb=(white if kind=="white-white" else red)[b]
        denom=sqrt(ca*(count-ca)*cb*(count-cb))
        phi=(count*both-ca*cb)/denom if denom else None
        output.append({"first":a,"second":b,"observed":both,"expected":expected,
                       "z":(both-expected)/std,"phi":phi,"p":exact[both],"holm_p":adj})
    return output
