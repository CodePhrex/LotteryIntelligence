"""Temporal research on complete sequences of fair Powerball drawings."""
from collections import Counter
from datetime import date, timedelta
from math import comb
from random import Random
from powerball_research import ERAS, era
from powerball_associations import binomial_pvalues

MONDAY_START=date(2021,8,23)

def scheduled(day):
    return day.weekday() in ((0,2,5) if day>=MONDAY_START else (2,5))

def next_draw(day):
    day+=timedelta(days=1)
    while not scheduled(day):
        day+=timedelta(days=1)
    return day

def temporal_summary(rows,rules):
    """Only use transitions between scheduled consecutive draws."""
    if not rows or any(era(d)!=rules for d,_,_ in rows):
        raise ValueError("Select a nonempty single-era window")
    ordered=sorted(rows)
    if len({r[0] for r in ordered})!=len(ordered):
        raise ValueError("Duplicate dates")
    n,m=ERAS[rules]
    overlaps=Counter()
    red_repeats=0
    missing=0
    invalid=sum(not scheduled(d) for d,_,_ in ordered)
    segments=[]
    segment=[]
    for i,row in enumerate(ordered):
        d,w,r=row
        if not scheduled(d):
            if segment: segments.append(segment)
            segment=[]
            continue
        if segment and next_draw(segment[-1][0])!=d:
            segments.append(segment)
            segment=[]
        if segment:
            _,pw,pr=segment[-1]
            overlaps[len(set(w)&set(pw))]+=1
            red_repeats+=r==pr
        segment.append(row)
    if segment: segments.append(segment)
    observed_dates={r[0] for r in ordered}
    d=ordered[0][0]
    while d<=ordered[-1][0]:
        if scheduled(d) and d not in observed_dates: missing+=1
        d+=timedelta(days=1)
    transitions=sum(overlaps.values())
    expected=[transitions*comb(5,k)*comb(n-5,5-k)/comb(n,5) for k in range(6)]
    red_p=binomial_pvalues(transitions,1/m)[red_repeats] if transitions else None
    return dict(overlap=[overlaps[k] for k in range(6)],expected=expected,
                transitions=transitions,red_repeats=red_repeats,red_expected=transitions/m,
                red_p=red_p,missing=missing,off_schedule=invalid,segments=segments)

def recurrence(rows,rules,kind,ball):
    n,m=ERAS[rules]
    if kind not in ("white","red") or not 1<=ball<=(n if kind=="white" else m):
        raise ValueError("Invalid ball")
    summary=temporal_summary(rows,rules)
    gaps=[]
    for segment in summary["segments"]:
        appearances=[i for i,(_,w,r) in enumerate(segment) if (ball in w if kind=="white" else ball==r)]
        gaps.extend(b-a for a,b in zip(appearances,appearances[1:]))
    p=5/n if kind=="white" else 1/m
    return dict(gaps=gaps,expected_mean=1/p,observed_mean=sum(gaps)/len(gaps) if gaps else None,
                probability=p,missing=summary["missing"],off_schedule=summary["off_schedule"])

def overlap_test(rows,rules,simulations=500,seed=42):
    if not isinstance(simulations,int) or not 1<=simulations<=3000:
        raise ValueError("Invalid simulation count")
    s=temporal_summary(rows,rules)
    if not s["transitions"]:
        raise ValueError("At least one consecutive drawing transition required")
    n,_=ERAS[rules]
    expected=s["expected"]
    def statistic(counts):
        return sum((a-b)**2/b for a,b in zip(counts,expected) if b>0)
    observed=statistic(s["overlap"])
    rng=Random(seed)
    exceed=0
    # Simulate full segments to preserve shared-draw structure.
    lengths=[len(segment) for segment in s["segments"]]
    pool=range(1,n+1)
    for _ in range(simulations):
        counts=[0]*6
        for length in lengths:
            if length<2: continue
            prev=set(rng.sample(pool,5))
            for _ in range(length-1):
                current=set(rng.sample(pool,5))
                counts[len(prev&current)]+=1
                prev=current
        exceed+=statistic(counts)>=observed
    return observed,(exceed+1)/(simulations+1)
