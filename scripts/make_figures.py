"""Render every figure used in the README and docs, in a light and a dark variant.

    pip install -r requirements-dev.txt
    python scripts/make_figures.py              # writes docs/img/<name>-light.svg and -dark.svg
    python scripts/make_figures.py <dir>        # also writes PNG previews into <dir>

All numbers come from results/*.json (produced by the other scripts) or from constants quoted in
the docs, noted per figure. Colours are the validated categorical slots of the dataviz reference
palette; text always wears neutral ink, never the series colour.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.patches import FancyBboxPatch        # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ev_model as ev                                # noqa: E402

IMG = ROOT / 'docs' / 'img'
PREVIEW = Path(sys.argv[1]) if len(sys.argv) > 1 else None

plt.rcParams.update({
    'svg.fonttype': 'path', 'svg.hashsalt': 'bitcoin-puzzle-research',
    'font.family': ['Segoe UI', 'DejaVu Sans'], 'axes.unicode_minus': False,
})

THEMES = {
    'light': dict(surface='#fcfcfb', ink='#0b0b0b', ink2='#52514e', muted='#898781', grid='#e1e0d9',
                  axis='#c3c2b7', border=(0.043, 0.043, 0.043, 0.10),
                  s=['#2a78d6', '#eb6834', '#1baf7a', '#eda100']),
    'dark': dict(surface='#1a1a19', ink='#f0efec', ink2='#c3c2b7', muted='#898781', grid='#2c2c2a',
                 axis='#383835', border=(1, 1, 1, 0.10),
                 s=['#3987e5', '#d95926', '#199e70', '#c98500']),
}


# --------------------------------------------------------------------------------- helpers
def canvas(t, title, subtitle, note='', size=(9.2, 4.9)):
    w, h = size
    fig = plt.figure(figsize=size)
    fig.patch.set_alpha(0)
    card = FancyBboxPatch((0.004, 0.006), 0.992, 0.988, transform=fig.transFigure,
                          boxstyle='round,pad=0,rounding_size=0.02', mutation_aspect=w / h,
                          fc=t['surface'], ec=t['border'], lw=1, zorder=0)
    fig.add_artist(card)
    fig.text(0.04, 1 - 0.30 / h, title, color=t['ink'], fontsize=14, fontweight='bold', va='top')
    fig.text(0.04, 1 - 0.66 / h, subtitle, color=t['ink2'], fontsize=9.4, va='top')
    if note:
        fig.text(0.04, 0.035, note, color=t['muted'], fontsize=7.8, va='bottom')
    return fig


def style(ax, t, grid=None):
    ax.set_facecolor('none')
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(t['axis'])
    ax.tick_params(colors=t['muted'], labelsize=8.8, length=3, width=0.8, color=t['axis'])
    if grid:
        ax.grid(axis=grid, color=t['grid'], lw=0.8)
    ax.set_axisbelow(True)
    return ax


def legend(ax, t, **kw):
    leg = ax.legend(frameon=False, fontsize=8.8, **kw)
    for text in leg.get_texts():
        text.set_color(t['ink2'])
    return leg


def load(name):
    return json.loads((ROOT / 'results' / name).read_text(encoding='utf-8'))


# --------------------------------------------------------------------------------- figures
def positions(t):
    d = load('search-space-heuristics.json')['positions']
    fig = canvas(t, '83 solved keys land everywhere in their range',
                 'Relative position of each solved key inside its own puzzle range (0 = bottom, 1 = top). '
                 'Nothing clusters and nothing is avoided.',
                 'Source: results/search-space-heuristics.json, data/solved_keys.txt')
    ax = style(fig.add_axes([0.075, 0.14, 0.895, 0.63]), t, grid='y')
    low = [p for p in d if p['u'] < 0.01]
    rest = [p for p in d if p['u'] >= 0.01]
    ax.axhspan(0, 0.01, color=t['s'][1], alpha=0.30, lw=0, zorder=1)
    ax.axhline(0.5, color=t['axis'], lw=1, ls=(0, (4, 4)), zorder=1)
    ax.scatter([p['n'] for p in rest], [p['u'] for p in rest], s=30, color=t['s'][0], zorder=3,
               edgecolor=t['surface'], linewidth=1.2, label='solved key')
    ax.scatter([p['n'] for p in low], [p['u'] for p in low], s=46, color=t['s'][1], zorder=4,
               edgecolor=t['surface'], linewidth=1.2, label='in the first 1 % of its range (#1, #4, #10, #69)')
    ax.annotate('#69 sits at 0.72 %\n"skip the first 1 %" would have missed it', xy=(69, 0.0072),
                xytext=(79, 0.17), color=t['ink2'], fontsize=8.8,
                arrowprops=dict(arrowstyle='-', color=t['muted'], lw=1))
    ax.set_xlim(-2, 138)
    ax.set_ylim(-0.035, 1.035)
    ax.set_xlabel('puzzle number', color=t['muted'], fontsize=9)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    legend(ax, t, loc='lower center', bbox_to_anchor=(0.5, 1.01), ncol=2)
    return fig


def skip_rules(t):
    res = load('search-space-heuristics.json')
    per = res['runs']['per_key']
    removed = {r['rule']: r['removed'] for r in res['puzzle71_rules']}
    rules = [
        ('Binary run ≥ 8', 'binary run >= 8 (71 bits)', sum(e['bin_run'] >= 8 for e in per)),
        ('Decimal run ≥ 3', 'decimal run >= 3 (22 digits)', sum(e['dec_run'] >= 3 for e in per)),
        ('Binary run ≥ 10', 'binary run >= 10 (71 bits)', sum(e['bin_run'] >= 10 for e in per)),
        ('Hex run ≥ 3', 'hex run >= 3 (18 hex digits)', sum(e['hex_run'] >= 3 for e in per)),
        ('First and last 1 %', 'first and last 1%', len(res['edges']['0.01']['keys_in_band'])),
        ('Decimal run ≥ 4', 'decimal run >= 4 (22 digits)', sum(e['dec_run'] >= 4 for e in per)),
        ('Hex run ≥ 4', 'hex run >= 4 (18 hex digits)', sum(e['hex_run'] >= 4 for e in per)),
        ('Binary run ≥ 16', 'binary run >= 16 (71 bits)', sum(e['bin_run'] >= 16 for e in per)),
    ]
    labels = [r[0] for r in rules][::-1]
    share = [removed[r[1]] * 100 for r in rules][::-1]
    missed = [r[2] for r in rules][::-1]
    fig = canvas(t, 'Every rule that removes real space is contradicted by real keys',
                 'Left: how much of puzzle 71 the rule would skip. Right: how many of the 83 solved keys '
                 'it would have skipped.',
                 'Source: results/search-space-heuristics.json. Run lengths counted in the key written in that base.')
    a1 = style(fig.add_axes([0.235, 0.14, 0.33, 0.63]), t, grid='x')
    a2 = style(fig.add_axes([0.665, 0.14, 0.30, 0.63]), t, grid='x')
    y = range(len(labels))
    a1.barh(y, share, color=t['s'][0], height=0.62, zorder=3)
    a2.barh(y, missed, color=t['s'][1], height=0.62, zorder=3)
    a1.set_yticks(list(y))
    a1.set_yticklabels(labels, color=t['ink2'], fontsize=9.2)
    a2.set_yticks(list(y))
    a2.set_yticklabels([])
    a2.tick_params(left=False)
    for yi, v in zip(y, share):
        a1.text(v + 0.5, yi, f'{v:.2f} %', va='center', color=t['ink2'], fontsize=8.6)
    for yi, v in zip(y, missed):
        a2.text(v + 0.15, yi, str(v), va='center', color=t['ink2'], fontsize=8.6)
    a1.set_xlim(0, 30)
    a2.set_xlim(0, 10)
    a1.set_title('share of puzzle 71 skipped', loc='left', color=t['ink2'], fontsize=9.4, pad=8)
    a2.set_title('solved keys it would have missed', loc='left', color=t['ink2'], fontsize=9.4, pad=8)
    return fig


def avoidance(t):
    fig = canvas(t, 'Steering around rivals can never gain more than 1/(1 − a)',
                 'a is the share of the keyspace you avoid. For a small searcher the best realistic case is about +5 %.',
                 'Derived: docs/04-order-race-and-claim.md. Computed points assume 90 % of rival effort sits in the avoided region.')
    ax = style(fig.add_axes([0.085, 0.15, 0.875, 0.62]), t, grid='y')
    a = [i / 400 for i in range(0, 121)]
    ax.plot(a, [(1 / (1 - x) - 1) * 100 for x in a], color=t['s'][0], lw=2.2, label='ceiling, 1/(1 − a) − 1')
    ax.scatter([0.05, 0.20], [4.7, 24.14], s=60, color=t['s'][1], zorder=4, edgecolor=t['surface'],
               linewidth=1.5, label='computed gain (90 % of rival effort in the region)')
    ax.annotate('+5.3 % at most', xy=(0.05, 5.26), xytext=(0.062, 13.5), color=t['ink2'], fontsize=9,
                arrowprops=dict(arrowstyle='-', color=t['muted'], lw=1))
    ax.annotate('+25 % needs a fifth of the space avoided\nand knowing exactly where rivals are', xy=(0.20, 25),
                xytext=(0.088, 36), color=t['ink2'], fontsize=9,
                arrowprops=dict(arrowstyle='-', color=t['muted'], lw=1))
    ax.set_xlim(0, 0.3)
    ax.set_ylim(0, 44)
    ax.set_xlabel('share of the keyspace avoided (a)', color=t['muted'], fontsize=9)
    ax.set_ylabel('maximum gain in finding chance (%)', color=t['muted'], fontsize=9)
    ax.set_xticks([0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3])
    ax.set_xticklabels(['0', '5 %', '10 %', '15 %', '20 %', '25 %', '30 %'])
    legend(ax, t, loc='lower right')
    return fig


def dead_ends(t):
    items = [
        ('Rainbow table, single target', 1.80, '1.8×'),
        ('Grover vs one RTX 5090', 8.7, '8.7×'),
        ("Trace the creator's wallet", 2.0 ** 23, '2²³ ≈ 8 million ×'),
        ('Multi-target time-memory trade-off', 2.0 ** 84.7, '2⁸⁴·⁷ ≈ 3 × 10²⁵ ×'),
        ('Meet-in-the-middle through the hash', 2.0 ** 90, '2⁹⁰ ≈ 1 × 10²⁷ ×'),
    ]
    fig = canvas(t, 'How much worse than plain brute force each idea turns out',
                 'Cost relative to a direct scan of 2⁷⁰ keys. Everything to the right of 1× loses; the axis is logarithmic.',
                 'Derived with the arithmetic in docs/03-algorithmic-dead-ends.md. Grover figure uses published resource estimates.')
    ax = style(fig.add_axes([0.30, 0.14, 0.66, 0.62]), t, grid='x')
    y = range(len(items))
    ax.barh(list(y), [math.log10(v) for _, v, _ in items], color=t['s'][0], height=0.58, zorder=3)
    ax.set_yticks(list(y))
    ax.set_yticklabels([n for n, _, _ in items], color=t['ink2'], fontsize=9.2)
    for yi, (_, v, label) in zip(y, items):
        ax.text(math.log10(v) + 0.5, yi, label, va='center', color=t['ink2'], fontsize=9)
    ax.set_xlim(0, 36)
    ticks = [0, 5, 10, 15, 20, 25, 30]
    ax.set_xticks(ticks)
    sup = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
    ax.set_xticklabels([('10' + str(x).translate(sup)) if x else '1×' for x in ticks])
    ax.invert_yaxis()
    return fig


def ev_curves(t):
    sw = ev.sweep(160)
    w = [p['work'] for p in sw]
    one_year = ev.RATE * ev.YEAR
    cross = ev.crossover()
    fig = canvas(t, 'Expected value of the work done: puzzle 71 vs puzzle 140',
                 'Same operation rate for both, prizes 7.1 and 14 BTC, kangaroo constant K = 1.15. '
                 'The curves only meet after ~6 × 10²⁰ operations.',
                 'Derived: scripts/ev_model.py (assumptions are constants at the top of that file).', size=(9.2, 5.2))
    ax = style(fig.add_axes([0.095, 0.15, 0.865, 0.58]), t, grid='y')
    ax.plot(w, [p['ev71'] for p in sw], color=t['s'][0], lw=2.4, label='#71 brute force (address only)')
    ax.plot(w, [p['ev140'] for p in sw], color=t['s'][1], lw=2.4, label='#140 solo kangaroo (public key known)')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlim(1e16, 1e22)
    ax.set_ylim(1e-9, 30)
    ax.axvline(cross, color=t['axis'], lw=1, ls=(0, (4, 4)))
    ax.text(cross * 1.12, 2e-8, 'cross at ~6 × 10²⁰', color=t['ink2'], fontsize=8.8)
    ax.axvline(one_year, color=t['axis'], lw=1, ls=(0, (4, 4)))
    ax.text(one_year * 1.2, 5e-9, '10 G/s for 1 year', color=t['ink2'], fontsize=8.8)
    ax.scatter([one_year, one_year], [ev.ev71(one_year), ev.ev140(one_year)], s=44, color=[t['s'][0], t['s'][1]],
               zorder=4, edgecolor=t['surface'], linewidth=1.4)
    ax.text(one_year * 1.5, ev.ev71(one_year) * 1.5, f'{ev.ev71(one_year):.1e} BTC', color=t['ink2'], fontsize=8.8)
    ax.text(one_year * 1.5, ev.ev140(one_year) * 1.6,
            f'{ev.ev140(one_year):.1e} BTC  ({ev.ev71(one_year) / ev.ev140(one_year):,.0f}× less)',
            color=t['ink2'], fontsize=8.8)
    ax.set_xlabel('accumulated work (keys tested / group operations)', color=t['muted'], fontsize=9)
    ax.set_ylabel('expected value (BTC)', color=t['muted'], fontsize=9)
    legend(ax, t, loc='upper left')
    top = ax.secondary_xaxis('top', functions=(lambda x: x / one_year, lambda y: y * one_year))
    top.set_xlabel('years at 10 G keys/s', color=t['muted'], fontsize=8.8)
    top.tick_params(colors=t['muted'], labelsize=8.4, length=3, color=t['axis'])
    top.spines['top'].set_color(t['axis'])
    return fig


def cost(t):
    items = [
        ('Marketplace rental, early Oct 2026', 0.0127),
        ('Marketplace rental, 30 Oct – 5 Nov', 0.01765),
        ('Preemptible tier, RTX 3060 Ti / 3070 (billed)', 0.0112),
        ('Preemptible tier, RTX 3080 (list × wall clock)', 0.01048),
    ]
    be = ev.PRIZE_71_BTC * ev.BTC_USD / (ev.N71 / 1e12)
    fig = canvas(t, 'Compute costs about 30× the break-even price per key',
                 'Measured cost per Tkey (10¹² keys) against the price at which the expected prize pays for the keys.',
                 'Measured: fleet logs, Sept to Nov 2026. Break-even = prize / (2⁷⁰ / 10¹² keys) at 60,000 USD per BTC.')
    ax = style(fig.add_axes([0.37, 0.15, 0.59, 0.60]), t, grid='x')
    y = list(range(len(items) + 1))
    names = [n for n, _ in items] + ['Break-even for puzzle 71']
    vals = [v for _, v in items] + [be]
    colors = [t['s'][0]] * len(items) + [t['s'][1]]
    ax.hlines(y, 1e-4, vals, color=t['grid'], lw=1.2, zorder=2)
    ax.scatter(vals, y, s=90, color=colors, zorder=4, edgecolor=t['surface'], linewidth=1.6)
    for yi, v in zip(y, vals):
        ax.text(v * 1.35, yi, f'{v:.5f}'.rstrip('0') + ' USD', va='center', color=t['ink2'], fontsize=9)
    ax.annotate('', xy=(be, 3.5), xytext=(0.0105, 3.5),
                arrowprops=dict(arrowstyle='<->', color=t['muted'], lw=1.2), zorder=3)
    ax.text(math.sqrt(be * 0.0105), 3.28, '≈ 30× too expensive', ha='center', va='bottom', color=t['ink'],
            fontsize=9.4, fontweight='bold')
    ax.set_xscale('log')
    ax.set_xlim(1e-4, 0.2)
    ax.set_yticks(y)
    ax.set_yticklabels(names, color=t['ink2'], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel('USD per Tkey', color=t['muted'], fontsize=9)
    return fig


def time_budget(t):
    parts = [('Hashing (SHA-256 + RIPEMD-160)', 58, t['s'][0]),
             ('Field multiplications', 16, t['s'][1]),
             ('Everything else (derived)', 26, t['s'][2])]
    fig = canvas(t, 'Where the GPU time goes in an address-only scan',
                 'Measured by ablation on a laptop RTX 4070: hashing twice per candidate ran at 0.634×, two extra '
                 'multiplications at 0.934×.',
                 'Source: docs/05-gpu-measurements.md. The remainder is 100 − 58 − 16.', size=(9.2, 3.0))
    ax = fig.add_axes([0.04, 0.26, 0.92, 0.38])
    ax.axis('off')
    left = 0
    for name, v, c in parts:
        ax.barh(0, v - 0.5, left=left + 0.25, height=0.8, color=c)
        ax.text(left + v / 2, 0, f'{v} %', ha='center', va='center', color='#ffffff', fontsize=13, fontweight='bold')
        ax.text(left + v / 2, -0.78, name, ha='center', va='center', color=t['ink2'], fontsize=8.6)
        left += v
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.1, 0.6)
    return fig


def pipelining(t):
    rtt = ['0 ms', '50 ms', '150 ms']
    before = [92.4, 72.2, 50.7]
    after = [97.4, 92.9, 84.5]
    fig = canvas(t, 'Launching the next batch before committing the last',
                 'GPU duty cycle against the round-trip time to the coordinator, before and after pipelining the commit.',
                 'Measured: RTX 4070, enforcing ledger, interleaved arms (docs/05-gpu-measurements.md).')
    ax = style(fig.add_axes([0.085, 0.15, 0.875, 0.60]), t, grid='y')
    x = range(3)
    wd = 0.34
    b1 = ax.bar([i - wd / 2 - 0.01 for i in x], before, wd, color=t['s'][0], zorder=3, label='commit, then launch')
    b2 = ax.bar([i + wd / 2 + 0.01 for i in x], after, wd, color=t['s'][1], zorder=3, label='launch next, then commit')
    for bars in (b1, b2):
        for r in bars:
            ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 1.3, f'{r.get_height():.1f} %', ha='center',
                    color=t['ink2'], fontsize=9)
    ax.set_xticks(list(x))
    ax.set_xticklabels([f'round trip {r}' for r in rtt], color=t['ink2'], fontsize=9.2)
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(['0', '25', '50', '75', '100 %'])
    legend(ax, t, loc='lower center', bbox_to_anchor=(0.5, 1.02), ncol=2)
    return fig


FIGURES = {'positions': positions, 'skip-rules': skip_rules, 'avoidance-ceiling': avoidance,
           'dead-ends': dead_ends, 'ev-71-vs-140': ev_curves, 'cost-vs-breakeven': cost,
           'time-budget': time_budget, 'pipelining': pipelining}


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    if PREVIEW:
        PREVIEW.mkdir(parents=True, exist_ok=True)
    for name, fn in FIGURES.items():
        for mode, t in THEMES.items():
            fig = fn(t)
            fig.savefig(IMG / f'{name}-{mode}.svg', transparent=True, metadata={'Date': None})
            if PREVIEW:
                fig.savefig(PREVIEW / f'{name}-{mode}.png', dpi=100, transparent=False, facecolor=t['surface'])
            plt.close(fig)
        print('rendered', name)


if __name__ == '__main__':
    main()
