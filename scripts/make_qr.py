"""Render the donation QR code (docs/img/donate-btc.svg).

    pip install segno
    python scripts/make_qr.py [address]
"""
from __future__ import annotations

import sys
from pathlib import Path

import segno

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = '1GZdNtQYa2DN4b3hLekrYErv9c8WLqbBTm'


def main():
    address = sys.argv[1] if len(sys.argv) > 1 else ADDRESS
    qr = segno.make(f'bitcoin:{address}', error='m')
    out = ROOT / 'docs' / 'img' / 'donate-btc.svg'
    qr.save(out, scale=6, border=3, dark='#0b0b0b', light='#ffffff')
    print(f'wrote {out}')


if __name__ == '__main__':
    main()
