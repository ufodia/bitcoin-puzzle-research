"""Do the solved puzzle keys avoid "unlikely-looking" places?

Proposal under test: skip keys with long runs of the same character, skip statistically
unlikely places, skip the first and last 1 % of the range. This script

  1. re-verifies every solved key locally (range [2^(n-1), 2^n) and key -> compressed hash160);
  2. tests the concrete hypotheses on the 83 solved keys against exact null distributions
     (keys of puzzle n are 2^(n-1) + uniform, per the creator's "consecutive deterministic-wallet
     keys, masked" statement);
  3. measures, for puzzle 71, how much of the range each proposed rule would remove.

    python scripts/search_space_heuristics.py     # writes results/search-space-heuristics.json

Deterministic: the only randomness (decimal-run sampling, randomised PIT values) uses a fixed seed.
"""
from __future__ import annotations

import json
import math
import random
import statistics
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from puzzlelab.stats import (count_test, hex_digits, longest_run,   # noqa: E402
                             run_distribution, tail)
from verify_solved_keys import load, verify                          # noqa: E402

OUT = ROOT / 'results' / 'search-space-heuristics.json'
RNG = random.Random(20261130)


def decimal_run_tail(n, samples=20000):
    lo = 1 << (n - 1)
    return [longest_run(str(lo + RNG.randrange(lo))) for _ in range(samples)]


def main(out: Path = OUT):
    rows = load()
    bad = verify(rows)
    result = {'keys': len(rows), 'verification_failures': bad}

    # ---- edges: first and last 1% (and 2%, 5%) of each puzzle's range, exact discrete odds
    edge = {}
    for share in (0.01, 0.02, 0.05):
        first_p, last_p, first_hit, last_hit, names = [], [], [], [], []
        for r in rows:
            n, k = r['n'], r['k']
            size = 1 << (n - 1)
            f = k - size
            cut_lo = math.ceil(share * size)            # f < cut_lo  <=> u < share
            cut_hi = math.ceil((1 - share) * size)      # f >= cut_hi <=> u >= 1-share
            first_p.append(cut_lo / size)
            last_p.append((size - cut_hi) / size)
            first_hit.append(f < cut_lo)
            last_hit.append(f >= cut_hi)
            if f < cut_lo or f >= cut_hi:
                names.append({'n': n, 'u': round(f / size, 5), 'side': 'first' if f < cut_lo else 'last'})
        big = [i for i, r in enumerate(rows) if r['n'] >= 11]   # >= 1024 keys: no small-range artefact
        edge[str(share)] = {
            'all_keys_first': count_test('first', first_hit, first_p),
            'all_keys_last': count_test('last', last_hit, last_p),
            'n_ge_11_both': count_test('both', [first_hit[i] or last_hit[i] for i in big],
                                       [first_p[i] + last_p[i] for i in big]),
            'keys_in_band': names}
    result['edges'] = edge
    result['positions'] = [{'n': r['n'], 'u': round((r['k'] - (1 << (r['n'] - 1))) / (1 << (r['n'] - 1)), 5)}
                           for r in rows]

    # ---- runs of the same character: hex, binary, decimal
    runs = {}
    hex_dists = {}
    for r in rows:
        n = r['n']
        hex_dists.setdefault(n, run_distribution(hex_digits(n), Fraction(1, 16)))
    bin_dists = {n: run_distribution(n, Fraction(1, 2)) for n in {r['n'] for r in rows}}
    per_key = []
    pits = {'hex': [], 'bin': [], 'dec': []}
    dec_cache = {}
    for r in rows:
        n, k = r['n'], r['k']
        text_hex, text_bin, text_dec = format(k, 'x'), format(k, 'b'), str(k)
        Lh, Lb, Ld = longest_run(text_hex), longest_run(text_bin), longest_run(text_dec)
        if n not in dec_cache:
            dec_cache[n] = decimal_run_tail(n)
        dec = dec_cache[n]
        entry = {'n': n, 'hex': text_hex, 'hex_run': Lh, 'bin_run': Lb, 'dec_run': Ld,
                 'p_hex_run_at_least': round(tail(hex_dists[n], Lh), 4),
                 'p_bin_run_at_least': round(tail(bin_dists[n], Lb), 4),
                 'p_dec_run_at_least': round(sum(1 for x in dec if x >= Ld) / len(dec), 4)}
        per_key.append(entry)
        for name, dist, L in (('hex', hex_dists[n], Lh), ('bin', bin_dists[n], Lb)):
            below = float(sum(p for x, p in dist.items() if x < L))
            equal = float(dist.get(L, 0))
            pits[name].append(below + RNG.random() * equal)
        below = sum(1 for x in dec if x < Ld) / len(dec)
        equal = sum(1 for x in dec if x == Ld) / len(dec)
        pits['dec'].append(below + RNG.random() * equal)
    runs['per_key'] = per_key
    runs['pit_mean'] = {name: round(statistics.fmean(v), 4) for name, v in pits.items()}
    runs['pit_mean_z'] = {name: round((statistics.fmean(v) - 0.5) / math.sqrt(1 / 12 / len(v)), 2)
                          for name, v in pits.items()}
    counts = []
    for at_least in (2, 3, 4):
        counts.append(count_test(f'hex run >= {at_least}', [e['hex_run'] >= at_least for e in per_key],
                                 [tail(hex_dists[e['n']], at_least) for e in per_key]))
    for at_least in (6, 8, 10):
        counts.append(count_test(f'bin run >= {at_least}', [e['bin_run'] >= at_least for e in per_key],
                                 [tail(bin_dists[e['n']], at_least) for e in per_key]))
    for at_least in (3, 4):
        counts.append(count_test(f'dec run >= {at_least}', [e['dec_run'] >= at_least for e in per_key],
                                 [sum(1 for x in dec_cache[e['n']] if x >= at_least) / len(dec_cache[e['n']])
                                  for e in per_key]))
    runs['counts'] = counts
    runs['longest_examples'] = sorted(per_key, key=lambda e: (e['p_hex_run_at_least'], -e['n']))[:6]
    result['runs'] = runs

    # ---- puzzle 71: what each rule would remove
    hex71 = run_distribution(hex_digits(71), Fraction(1, 16))
    bin71 = run_distribution(71, Fraction(1, 2))
    lo = 1 << 70
    dec71 = [longest_run(str(lo + RNG.randrange(lo))) for _ in range(200000)]
    rules = [{'rule': 'first and last 1%', 'removed': 0.02}]
    for at_least in (3, 4, 5, 6):
        rules.append({'rule': f'hex run >= {at_least} (18 hex digits)', 'removed': tail(hex71, at_least)})
    for at_least in (8, 10, 12, 16, 20):
        rules.append({'rule': f'binary run >= {at_least} (71 bits)', 'removed': tail(bin71, at_least)})
    for at_least in (3, 4, 5):
        rules.append({'rule': f'decimal run >= {at_least} (22 digits)',
                      'removed': sum(1 for x in dec71 if x >= at_least) / len(dec71)})
    for rule in rules:
        f = rule['removed']
        rule['removed'] = round(f, 6)
        rule['gain_if_rule_were_certain'] = round(1 / (1 - f) - 1, 6) if f < 1 else None
    result['puzzle71_rules'] = rules
    out.write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8')
    print(f'{len(rows)} keys, {len(bad)} verification failures')
    for c in counts:
        print(f"  {c['test']:<16} observed {c['observed']:>2}  expected {c['expected']:>7}")
    print(f'wrote {out}')
    return result


if __name__ == '__main__':
    main()
