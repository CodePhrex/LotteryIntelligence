"""Era-aware Powerball research; descriptive statistics, not predictions."""
from collections import Counter
from datetime import date
from itertools import combinations
from math import comb, expm1, log1p
import random

ERAS = {
    "59/39": (59, 39),
    "59/35": (59, 35),
    "69/26": (69, 26),
}

def era(day):
    if day < date(2012, 1, 18):
        return "59/39"
    if day < date(2015, 10, 7):
        return "59/35"
    return "69/26"

def parse_rows(rows):
    """Validate the supplied draw_date,n1..n6,multiplier CSV schema."""
    result, seen = [], set()
    for index, row in enumerate(rows, 2):
        try:
            day = date.fromisoformat(str(row["draw_date"]).strip())
            balls = tuple(int(row[f"n{i}"]) for i in range(1, 7))
            white, red = tuple(sorted(balls[:5])), balls[5]
            n, m = ERAS[era(day)]
            if day in seen:
                raise ValueError("duplicate drawing date")
            if len(set(white)) != 5 or not all(1 <= b <= n for b in white) or not 1 <= red <= m:
                raise ValueError("invalid ball values for drawing era")
            seen.add(day)
            result.append((day, white, red))
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"CSV row {index}: {exc}") from exc
    if not result:
        raise ValueError("No drawings supplied")
    return sorted(result)

def match_probability(white_matches, red_condition="yes", rules="69/26"):
    n, m = ERAS[rules]
    if not 0 <= white_matches <= 5 or red_condition not in ("yes", "no", "any"):
        raise ValueError("Invalid match condition")
    p = comb(5, white_matches)*comb(n-5, 5-white_matches)/comb(n, 5)
    return p * {"yes": 1/m, "no": (m-1)/m, "any": 1}[red_condition]

def repeated_probability(p, draws):
    if not 0 <= p <= 1 or not isinstance(draws, int) or draws < 1:
        raise ValueError("Invalid probability or drawing count")
    return 1.0 if p == 1 else -expm1(draws*log1p(-p))

def frequencies(rows, rules):
    n, m = ERAS[rules]
    if any(era(day) != rules for day, _, _ in rows):
        raise ValueError("Select a single drawing era")
    white = Counter(b for _, balls, _ in rows for b in balls)
    red = Counter(b for _, _, b in rows)
    return ({b: white[b] for b in range(1,n+1)}, {b: red[b] for b in range(1,m+1)})

def patterns(rows):
    odds = Counter(sum(b%2 for b in balls) for _, balls, _ in rows)
    pairs = Counter(pair for _, balls, _ in rows for pair in combinations(balls,2))
    sums = [sum(balls) for _, balls, _ in rows]
    return odds, pairs, sums

def goodness_of_fit(rows, rules, ball_type, simulations=500, seed=42):
    """Monte Carlo global frequency statistic under the correct sampling model."""
    if not rows or ball_type not in ("white", "red") or not 1 <= simulations <= 3000:
        raise ValueError("Invalid simulation settings")
    n,m = ERAS[rules]
    observed = frequencies(rows,rules)[0 if ball_type=="white" else 1]
    pool, picks = (n,5) if ball_type=="white" else (m,1)
    expected = len(rows)*picks/pool
    def statistic(counts):
        return sum((counts.get(i,0)-expected)**2/expected for i in range(1,pool+1))
    actual = statistic(observed)
    rng=random.Random(seed)
    exceed=0
    for _ in range(simulations):
        counts=Counter()
        for _ in rows:
            counts.update(rng.sample(range(1,pool+1),picks))
        exceed += statistic(counts) >= actual
    return actual, (exceed+1)/(simulations+1)

def audit_ticket(rows, white, red, rules):
    n,m=ERAS[rules]
    white=set(white)
    if len(white)!=5 or not all(1<=b<=n for b in white) or not 1<=red<=m:
        raise ValueError("Choose five distinct eligible white balls and one Powerball")
    if any(era(day)!=rules for day,_,_ in rows):
        raise ValueError("Select a single drawing era")
    return Counter((len(white.intersection(balls)), red==bonus) for _,balls,bonus in rows)
