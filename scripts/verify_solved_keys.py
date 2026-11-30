"""Re-derive every solved key in data/solved_keys.txt and check it.

For each row: the key must lie in [2^(n-1), 2^n) and its compressed-address hash160 must
equal the listed value. Exit status 1 if any row fails.

    python scripts/verify_solved_keys.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from puzzlelab.hashing import hash160            # noqa: E402
from puzzlelab.secp256k1 import public_key       # noqa: E402

DATA = ROOT / 'data' / 'solved_keys.txt'


def load(path: Path = DATA) -> list[dict]:
    rows = []
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        bits, key, digest, date = line.split()
        rows.append({'n': int(bits), 'k': int(key, 16), 'hash160': digest, 'date': date})
    return rows


def verify(rows: list[dict]) -> list[tuple[int, str]]:
    bad = []
    for r in rows:
        n, k = r['n'], r['k']
        if not (1 << (n - 1)) <= k < (1 << n):
            bad.append((n, 'range'))
        elif hash160(public_key(k, compressed=True)).hex() != r['hash160']:
            bad.append((n, 'hash160'))
    return bad


def main() -> int:
    rows = load()
    bad = verify(rows)
    print(f'{len(rows)} keys checked, {len(bad)} failures')
    for n, why in bad:
        print(f'  puzzle {n}: {why}')
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main())
