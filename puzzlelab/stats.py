"""Exact null distributions and small statistical helpers used by the analyses."""
from __future__ import annotations

import math

RUN_CAP = 48   # longer runs have probability < 2^-48 here; they are folded into the cap


def longest_run(text: str) -> int:
    """Length of the longest run of one repeated character."""
    best = run = 1
    for a, b in zip(text, text[1:]):
        run = run + 1 if a == b else 1
        best = max(best, run)
    return best


def run_distribution(length: int, match) -> dict[int, float]:
    """P(longest run == L) for a string whose every symbol after the first equals its
    predecessor with probability `match`, independently: exact for uniform digits after the
    first, whatever the first one is. Dynamic programme over (current run, longest so far);
    runs above RUN_CAP are folded into it."""
    match = float(match)
    states = {(1, 1): 1.0}
    for _ in range(length - 1):
        nxt: dict[tuple[int, int], float] = {}
        for (run, best), p in states.items():
            r1 = min(run + 1, RUN_CAP)
            key = (r1, max(best, r1))
            nxt[key] = nxt.get(key, 0.0) + p * match
            key = (1, best)
            nxt[key] = nxt.get(key, 0.0) + p * (1 - match)
        states = nxt
    dist: dict[int, float] = {}
    for (_, best), p in states.items():
        dist[best] = dist.get(best, 0) + p
    return dist


def tail(dist: dict[int, float], at_least: int) -> float:
    return float(sum(p for L, p in dist.items() if L >= at_least))


def hex_digits(n: int) -> int:
    return math.ceil(n / 4)


def poisson_binomial(probabilities) -> list[float]:
    dist = [1.0]
    for p in probabilities:
        new = [0.0] * (len(dist) + 1)
        for c, q in enumerate(dist):
            new[c] += q * (1 - p)
            new[c + 1] += q * p
        dist = new
    return dist


def count_test(name: str, observed_flags, probabilities) -> dict:
    """Exact test of 'how many keys have property X' when each key has its own probability."""
    dist = poisson_binomial(probabilities)
    observed = sum(observed_flags)
    expected = sum(probabilities)
    return {'test': name, 'observed': observed, 'expected': round(expected, 3),
            'p_at_most_observed': round(sum(dist[:observed + 1]), 4),
            'p_at_least_observed': round(sum(dist[observed:]), 4)}


def expected_runs(n: int, L: int) -> float:
    """E[number of maximal runs of length >= L] in an n-bit string, first bit fixed, rest uniform."""
    if n < L:
        return 0.0
    return 2.0 ** -(L - 1) + (n - L) * 2.0 ** -L


def observed_runs(text: str, L: int) -> int:
    count, run = 0, 1
    for a, b in zip(text, text[1:]):
        if a == b:
            run += 1
        else:
            count += run >= L
            run = 1
    return count + (run >= L)


def poisson_interval(k: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact (Garwood) interval for a Poisson mean, via bisection on the CDF."""
    def cdf(x, lam):
        return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(x + 1))

    def solve(f, lo, hi):
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
        return (lo + hi) / 2
    lower = 0.0 if k == 0 else solve(lambda lam: alpha / 2 - (1 - cdf(k - 1, lam)), 0, 10 * k + 10)
    upper = solve(lambda lam: cdf(k, lam) - alpha / 2, 0, 10 * k + 20)
    return lower, upper
