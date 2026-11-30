"""Render the README banner (SVG) and the 1280x640 social-preview image (PNG).

    python scripts/make_banner.py

The picture is a field of 2^70 candidate keys drawn as a small grid, with one square lit: the
point of the whole project in one image.
"""
from __future__ import annotations

import random
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle   # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / 'docs' / 'img'
plt.rcParams.update({'svg.fonttype': 'path', 'svg.hashsalt': 'bitcoin-puzzle-research',
                     'font.family': ['Segoe UI', 'DejaVu Sans']})

BG, TILE_A, TILE_B = '#0d1117', '#151b23', '#1d2530'
INK, MUTED, ACCENT = '#f0f6fc', '#8b949e', '#eb6834'


def draw(w_in: float, h_in: float):
    fig = plt.figure(figsize=(w_in, h_in))
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_in)
    ax.set_ylim(0, h_in)
    ax.axis('off')

    rnd = random.Random(70)
    cols, rows = 24, 11 if h_in < 4 else 15
    size = 0.205 if h_in < 4 else 0.2
    gap = 0.045
    gw = cols * (size + gap)
    gh = rows * (size + gap)
    x0 = w_in - gw - 0.55
    y0 = (h_in - gh) / 2 + 0.12
    lit = (16, rows // 2)
    for c in range(cols):
        for r in range(rows):
            tone = TILE_A if rnd.random() < 0.55 else TILE_B
            ax.add_patch(FancyBboxPatch((x0 + c * (size + gap), y0 + r * (size + gap)), size, size,
                                        boxstyle='round,pad=0,rounding_size=0.03', fc=tone, ec='none'))
    cx, cy = x0 + lit[0] * (size + gap), y0 + lit[1] * (size + gap)
    for pad, alpha in ((0.18, 0.08), (0.10, 0.16), (0.04, 0.30)):
        ax.add_patch(FancyBboxPatch((cx - pad, cy - pad), size + 2 * pad, size + 2 * pad,
                                    boxstyle='round,pad=0,rounding_size=0.06', fc=ACCENT, ec='none', alpha=alpha))
    ax.add_patch(FancyBboxPatch((cx, cy), size, size, boxstyle='round,pad=0,rounding_size=0.03', fc=ACCENT, ec='none'))
    ax.text(x0 + gw, y0 - 0.2, 'one key in 2⁷⁰', ha='right', va='top', color=MUTED, fontsize=10)

    small = h_in < 4
    ax.add_patch(Rectangle((0.5, h_in * (0.88 if small else 0.80)), 0.55, 0.045, fc=ACCENT, ec='none'))
    ax.text(0.5, h_in * (0.80 if small else 0.70), 'Bitcoin Puzzle\nResearch', color=INK,
            fontsize=34 if small else 46, fontweight='bold', va='top', linespacing=1.05)
    ax.text(0.5, h_in * (0.425 if small else 0.40),
            'Measured negative results, methods and honest\narithmetic for puzzle #71',
            color=MUTED, fontsize=13.5 if small else 17, va='top', linespacing=1.4)
    ax.text(0.5, 0.40 if small else h_in * 0.14,
            '83 solved keys re-derived   ·   ~70,000 tests   ·   0 usable structure',
            color='#c9d1d9', fontsize=10.5 if h_in < 4 else 13, va='top')
    return fig


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    fig = draw(12.8, 3.4)
    fig.savefig(IMG / 'banner.svg', facecolor=BG, metadata={'Date': None})
    plt.close(fig)
    fig = draw(12.8, 6.4)
    fig.savefig(IMG / 'social-preview.png', dpi=100, facecolor=BG)
    plt.close(fig)
    print('wrote docs/img/banner.svg and docs/img/social-preview.png')


if __name__ == '__main__':
    main()
