"""Is the deficit of long binary runs a property of the puzzle keys, or the smallest of ~20 p-values?

  * Holm correction over every test search_space_heuristics.py ran;
  * split halves (n <= 45, n > 45) and a second threshold family (all maximal runs counted);
  * the rate ratio rho (observed / expected) with an exact Poisson interval;
  * what an allocator could actually skip: only runs inside the cell index (top 29 bits of a
    71-bit key, cells are 2^42 keys) are cell-aligned; runs in the low 42 bits sit inside cells.

Run search_space_heuristics.py first.

    python scripts/binary_runs_followup.py        # writes results/binary-runs-followup.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from puzzlelab.stats import (expected_runs, observed_runs, poisson_interval,  # noqa: E402
                             run_distribution, tail)
from verify_solved_keys import load                                            # noqa: E402

SRC = ROOT / 'results' / 'search-space-heuristics.json'
OUT = ROOT / 'results' / 'binary-runs-followup.json'


def main(out: Path = OUT):
    result = json.loads(SRC.read_text(encoding='utf-8'))
    rows = load()

    # ---------------------------------------------------------------- 1. multiplicity
    pvals = []
    for share, block in result['edges'].items():
        for name in ('all_keys_first', 'all_keys_last', 'n_ge_11_both'):
            t = block[name]
            pvals.append((f'edge {share} {name}',
                          min(1.0, 2 * min(t['p_at_most_observed'], t['p_at_least_observed']))))
    for t in result['runs']['counts']:
        pvals.append((t['test'], min(1.0, 2 * min(t['p_at_most_observed'], t['p_at_least_observed']))))
    for name, z in result['runs']['pit_mean_z'].items():
        pvals.append((f'PIT mean {name}', math.erfc(abs(z) / math.sqrt(2))))
    pvals.sort(key=lambda x: x[1])
    m = len(pvals)
    holm, running = [], 0.0
    for i, (name, p) in enumerate(pvals):
        running = max(running, min(1.0, (m - i) * p))
        holm.append({'test': name, 'p_two_sided': round(p, 4), 'holm': round(running, 4)})

    # ---------------------------------------------------------------- 2. all maximal runs >= L
    runs_all = []
    for L in (6, 8, 10):
        for label, subset in (('all', rows), ('n<=45', [r for r in rows if r['n'] <= 45]),
                              ('n>45', [r for r in rows if r['n'] > 45])):
            obs = sum(observed_runs(format(r['k'], 'b'), L) for r in subset)
            exp = sum(expected_runs(r['n'], L) for r in subset)
            lo, hi = poisson_interval(obs)
            runs_all.append({'L': L, 'keys': label, 'observed_runs': obs, 'expected_runs': round(exp, 2),
                             'rho': round(obs / exp, 3), 'rho_95': [round(lo / exp, 3), round(hi / exp, 3)]})

    # ---------------------------------------------------------------- 3. cell-aligned share for #71
    cell_bits = 42
    index_bits = 71 - cell_bits                     # 29 bits: top bit fixed + 28 free
    index_dist = run_distribution(index_bits, 0.5)
    cell_share = tail(index_dist, 8)

    res = {'holm': holm, 'all_maximal_runs': runs_all,
           'puzzle71_cell_aligned_share_binary_run_ge8': round(cell_share, 5),
           'gain_if_cells_with_run_ge8_had_half_density': round(1 / (1 - cell_share * 0.5) - 1, 4),
           'gain_if_cells_with_run_ge8_never_hold_the_key': round(1 / (1 - cell_share) - 1, 4)}
    out.write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8')
    print(f"smallest Holm-adjusted p over {m} tests: {min(h['holm'] for h in holm)}")
    for r in runs_all:
        if r['L'] == 8:
            print(f"  runs>=8 {r['keys']:<6} observed {r['observed_runs']:>2} expected {r['expected_runs']:>6} "
                  f"rho {r['rho']} {r['rho_95']}")
    print(f'wrote {out}')
    return res


if __name__ == '__main__':
    main()
