"""Tests for the helpers and for end-to-end reproducibility of the committed results.

    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))

from puzzlelab.hashing import hash160, ripemd160_pure             # noqa: E402
from puzzlelab.secp256k1 import G, N, multiply, public_key         # noqa: E402
from puzzlelab.stats import (expected_runs, longest_run,           # noqa: E402
                             observed_runs, run_distribution, tail)
import verify_solved_keys                                          # noqa: E402


class Hashing(unittest.TestCase):
    # Test vectors from the RIPEMD-160 specification (Dobbertin, Bosselaers, Preneel).
    VECTORS = {
        b"": "9c1185a5c5e9fc54612808977ee8f548b2258d31",
        b"a": "0bdc9d2d256b3ee9daae347be6f4dc835a467ffe",
        b"abc": "8eb208f7e05d987a9b044a8e98c6b087f15a0bfc",
        b"message digest": "5d0689ef49d2fae572b881b123a85ffa21595f36",
        b"abcdefghijklmnopqrstuvwxyz": "f71c27109c692c1b56bbdceb5b9d2865b3708dbc",
        b"1234567890" * 8: "9b752e45573d4b39f4dbd3323cab82bf63326bfb",
    }

    def test_ripemd160_vectors(self):
        for message, digest in self.VECTORS.items():
            self.assertEqual(ripemd160_pure(message).hex(), digest, message)

    def test_hash160_of_generator(self):
        # puzzle 1: private key 1, compressed public key = G
        self.assertEqual(hash160(public_key(1)).hex(), '751e76e8199196d454941c45d1b3a323f1433bd6')


class Curve(unittest.TestCase):
    def test_known_multiples(self):
        x, y = multiply(2)
        self.assertEqual(x, 0xC6047F9441ED7D6D3045406E95C07CD85C778E4B8CEF3CA7ABAC09B95C709EE5)
        self.assertEqual(y, 0x1AE168FEA63DC339A3C58419466CEAEEF7F632653266D0E1236431A950CFE52A)

    def test_negation(self):
        x, y = multiply(N - 1)                       # (n-1)G = -G
        self.assertEqual(x, G[0])
        self.assertEqual((y + G[1]) % (2**256 - 2**32 - 977), 0)


class RunStatistics(unittest.TestCase):
    def test_distribution_is_a_distribution(self):
        for length, match in ((8, 0.5), (18, 1 / 16), (71, 0.5)):
            self.assertAlmostEqual(sum(run_distribution(length, match).values()), 1.0, places=9)

    def test_binary_length_two(self):
        d = run_distribution(2, 0.5)
        self.assertAlmostEqual(d[1], 0.5)
        self.assertAlmostEqual(d[2], 0.5)

    def test_tail_matches_enumeration(self):
        # enumerate all 12-bit strings and compare with the dynamic programme
        counts = {}
        for v in range(1 << 12):
            run = longest_run(format(v, '012b'))
            counts[run] = counts.get(run, 0) + 1
        exact = {k: c / 4096 for k, c in counts.items()}
        # the first bit is fixed in the model, so compare P(longest >= L) with the first bit free
        for L in (3, 5, 8):
            self.assertAlmostEqual(tail(run_distribution(12, 0.5), L), sum(p for k, p in exact.items() if k >= L))

    def test_expected_runs_by_enumeration(self):
        # the model fixes the first bit and leaves the other n-1 uniform
        n, L = 10, 4
        strings = [format((1 << (n - 1)) | v, f'0{n}b') for v in range(1 << (n - 1))]
        mean = sum(observed_runs(s, L) for s in strings) / len(strings)
        self.assertAlmostEqual(mean, expected_runs(n, L), places=9)


class SolvedKeys(unittest.TestCase):
    def test_all_83_rows_verify(self):
        rows = verify_solved_keys.load()
        self.assertEqual(len(rows), 83)
        self.assertEqual(verify_solved_keys.verify(rows), [])

    def test_a_corrupted_row_is_caught(self):
        rows = verify_solved_keys.load()
        rows[10]['k'] += 1
        self.assertTrue(verify_solved_keys.verify(rows))


class Reproducibility(unittest.TestCase):
    """The committed JSON must be exactly what the scripts produce."""

    def test_heuristics_and_followup(self):
        import search_space_heuristics as h
        import binary_runs_followup as f
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            h.RNG.seed(20261130)           # same stream as the committed run
            fresh = _quietly(h.main, tmp / 'h.json')
            committed = json.loads((ROOT / 'results' / 'search-space-heuristics.json').read_text())
            self.assertEqual(fresh, committed)
            f.SRC = tmp / 'h.json'
            fresh2 = _quietly(f.main, tmp / 'f.json')
            committed2 = json.loads((ROOT / 'results' / 'binary-runs-followup.json').read_text())
            self.assertEqual(fresh2, committed2)


def _quietly(fn, *args):
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        result = fn(*args)
    # round-trip through JSON so tuples/lists compare like the file does
    return json.loads(json.dumps(result))


if __name__ == '__main__':
    unittest.main()
