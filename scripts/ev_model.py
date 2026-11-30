"""Expected value of searching puzzle 71 (brute force) against puzzle 140 (Pollard kangaroo).

Every assumption is a named constant at the top so you can change it and re-run.

    python scripts/ev_model.py            # prints a summary, writes results/ev-model.json

Model
-----
* #71: address only, uniform key in a range of N = 2^70. After W tested keys the success
  probability is exactly W / N.
* #140: public key known, range 2^139. A kangaroo search needs about E140 = K * 2^69.5 group
  operations on average, with K = 1.15 (the best published constant, claimed by the RCKangaroo
  author; classic kangaroo is about 2.1). Success probability grows with the square of the work
  at first, which a Rayleigh curve approximates: P = 1 - exp(-(W / W0)^2) with mean E140 =
  W0 * sqrt(pi) / 2.
* Both searches run at the same operation rate (a per-card kangaroo step is somewhat cheaper
  than a brute-force candidate, a factor of about 1.2 that does not change the conclusion).
* Pool mode for #140: reward is shared in proportion to contributed distinguished points, so the
  expected value is linear in your contribution but only pays if the pool finishes.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'ev-model.json'

N71 = 2.0 ** 70
PRIZE_71_BTC = 7.1
PRIZE_140_BTC = 14.0
K = 1.15
E140 = K * 2.0 ** 69.5
W0 = E140 / (math.sqrt(math.pi) / 2)
RATE = 10e9                       # operations per second for the "small fleet" (10 G/s)
YEAR = 365.25 * 86400
POOL_FEE = 0.05
BTC_USD = 60_000.0                # assumption: scale linearly


def p71(w: float) -> float:
    return min(1.0, w / N71)


def p140(w: float) -> float:
    return 1.0 - math.exp(-((w / W0) ** 2))


def ev71(w: float) -> float:
    return PRIZE_71_BTC * p71(w)


def ev140(w: float) -> float:
    return PRIZE_140_BTC * p140(w)


def crossover() -> float:
    """Accumulated work at which the two expected values are equal (bisection)."""
    lo, hi = 1e18, 1e21
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if ev71(mid) > ev140(mid) else (lo, mid)
    return math.sqrt(lo * hi)


def sweep(points: int = 240, lo: float = 1e16, hi: float = 1e22):
    out = []
    for i in range(points):
        w = lo * (hi / lo) ** (i / (points - 1))
        out.append({'work': w, 'p71': p71(w), 'p140': p140(w), 'ev71': ev71(w), 'ev140': ev140(w)})
    return out


def main(out: Path = OUT):
    w1 = RATE * YEAR
    w_cross = crossover()
    ev_pool_if_finish = PRIZE_140_BTC * (1 - POOL_FEE) * w1 / E140
    result = {
        'assumptions': {'N71': N71, 'K': K, 'E140_ops': E140, 'rate_ops_per_s': RATE,
                        'prize_71_btc': PRIZE_71_BTC, 'prize_140_btc': PRIZE_140_BTC,
                        'pool_fee': POOL_FEE, 'btc_usd': BTC_USD},
        'one_year_at_10_gops': {
            'work': w1,
            'share_of_71_range': w1 / N71,
            'ev71_btc': ev71(w1),
            'ev140_solo_btc': ev140(w1),
            'ratio_71_over_140': ev71(w1) / ev140(w1),
            'ev140_pool_btc_if_pool_finishes': ev_pool_if_finish,
            'pool_break_even_probability_of_finishing': ev71(w1) / ev_pool_if_finish,
        },
        'crossover': {'work_ops': w_cross, 'years_at_10_gops': w_cross / w1,
                      'p71_at_crossover': p71(w_cross), 'p140_at_crossover': p140(w_cross)},
        'break_even_cost_usd_per_tkey': PRIZE_71_BTC * BTC_USD / (N71 / 1e12),
        'expected_work_71': N71 / 2,
    }
    out.write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8')
    y = result['one_year_at_10_gops']
    print(f"one year at 10 G ops/s: EV #71 {y['ev71_btc']:.2e} BTC, EV #140 solo {y['ev140_solo_btc']:.2e} BTC "
          f"-> #71 is {y['ratio_71_over_140']:,.0f}x better")
    print(f"pool mode: #140 pays {y['ev140_pool_btc_if_pool_finishes']:.2e} BTC/yr if the pool finishes; "
          f"break-even P(finish) = {y['pool_break_even_probability_of_finishing']:.0%}")
    print(f"crossover at {w_cross:.2e} ops = {w_cross / w1:,.0f} years at 10 G ops/s")
    print(f"break-even cost: {result['break_even_cost_usd_per_tkey']:.5f} USD per Tkey at {BTC_USD:,.0f} USD/BTC")
    print(f'wrote {out}')
    return result


if __name__ == '__main__':
    main()
