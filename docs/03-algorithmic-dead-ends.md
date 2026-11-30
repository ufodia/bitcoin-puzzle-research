# 03. Algorithmic dead ends (with the arithmetic)

Notation: `N = 2^70 = 1.1806 × 10^21` keys in `[2^70, 2^71)`. Expected work for an unstructured
search is `N/2 = 2^69 = 5.903 × 10^20` candidates.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/dead-ends-dark.svg">
  <img alt="How much worse than brute force each idea is, on a log axis" src="img/dead-ends-light.svg" width="860">
</picture>
</p>

## 0. Why kangaroo, rho and BSGS do not apply (MEASURED on chain, as of 2026-09-09)

Puzzle 71's address had been funded 58 times and never spent (`spent_txo_count = 0`), so no public
key is on chain. All of kangaroo, rho and BSGS need the point `Q = kG`. That is the `2^70` against
`2^35` gap, and engineering does not close it. **Please re-check this yourself**: if the address is
ever spent the situation changes completely.

Of the unsolved puzzles, only 140, 145, 150, 155 and 160 had exposed public keys when we checked
(puzzle 135, which also had one, was swept on 2026-07-28 per a third-party article).

## 1. Generic lower bound (DERIVED)

`Pr[success after q queries] = q/N + q·2^-160`. At `q = 2^65` the false-positive term is `2.5e-29`,
so the bound is clean. `E[queries] = 2^69`. With one RTX 5090 at a measured **8.5 G keys/s**, that is
**about 2,200 GPU-years**.

## 2. Time-memory trade-offs

- **Single-target rainbow/Hellman (DERIVED, Oechslin coverage iterated by hand).** One table with
  `m·t = N` has success probability 0.5556 and costs `1.00·N` to build, against `0.556·N` for direct
  search over the same coverage: **1.80x worse**. Reaching 90 % with three tables costs
  `3.54 × 10^21`. Precomputation eats itself on a single target.
- **Multi-target (DERIVED).** The 77 unsolved targets have *disjoint* ranges; their union is `2^160`.
  Expected work to hit any one is `2^160 / 77 = 2^153.7`, against `2^69` for puzzle 71 alone:
  **`2^84.7` times worse**. Having many targets gains nothing.
- **Parallel collision search, van Oorschot-Wiener (DERIVED).** Finds a collision among `2^70` points
  in about `2^35.3` steps, which is `2^33.7` times cheaper than a preimage search, and worthless: the
  birthday speed-up counts *pairs*, and a fixed `h` has a single preimage in the range.

## 3. Group structure

- **Endomorphism and negation (MEASURED by lattice reduction).** For every `λ`, the lattice
  `{(k, a·k mod n)}` has shortest vector `λ1 = 2^127.87`, against a box of side `2^70`. The number of
  images falling in the range is `2^-116` by a heuristic and **exactly zero** by explicit
  computation. Negation maps `k` to `n - k`, far outside the range.
  *Note:* this is about a contiguous range of private keys. Tools that report 2x from the
  endomorphism are measuring a different workload (public-key based or scattered keys).
- **Claimed "16-fold symmetry" from 16th roots of unity (CLAIMED).** We found a public README that
  asserts it with no derivation or test. Multiplying `k` by a root of unity gives a key whose address
  has no cheap relation to the original, so a fixed address is not reduced. We consider it unsupported.

## 4. Meet-in-the-middle through the hash (DERIVED)

`k = a + b` needs the left side `Q - a·G`, which needs `Q`. We have only `h`. Recovering `Q` from `h`:
about `2^96` values of `x` have `HASH160(02||x) = h`, so finding one costs `2^160`. The hash is not a
weak link; it is the wall.

## 5. Quantum (DERIVED from published resource estimates; re-check before citing)

- Grover iterations for `N = 2^70`: `(π/4)·2^35 = 2.7 × 10^10`.
- One oracle call, optimistic windowed arithmetic (Litinski 2023): `8.4 × 10^7` Toffoli, of which
  **99.79 % is the elliptic curve** and 0.21 % the hash. Total about `2.27 × 10^18` Toffoli.
- The square-root gain (`3.4 × 10^10`) is smaller than the constant factor of a reversible oracle
  (`3.8 × 10^11`). **Grover is about 8.7x *slower* than a single RTX 5090 for this problem**, and
  Grover parallelises only as the square root of the machine count, so adding machines does not rescue
  it.
- Roadmaps (CITED, IBM): around 200 logical qubits and `10^8` operations (2029), around 2,000 logical
  qubits and `10^9` operations (2033). The optimistic Grover run needs about 5,000 logical qubits and
  `2.27 × 10^18` gates: 2.5x short in qubits and nine orders short in gates.
- Annealing and "quantum-inspired" claims: embedding the circuit in an Ising model needs about
  `7 × 10^7` AND gates, each with extra spins and couplings. Dequantisation is ruled out by the BBBV
  1997 lower bound.
- **The real quantum exposure is elsewhere.** The five exposed-pubkey puzzles fall to Shor at roughly
  `1.1 × 10^8` Toffoli and about `7 × 10^6` physical qubits for under a minute, about `2 × 10^10`
  times cheaper than Grover on 71. On a quantum machine those addresses fall first.

## 6. Importing a competitor's coverage (MEASURED, dead)

At the time we checked, the largest public pool published a percentage scanned (0.94 % then), not
the ranges. There was nothing to import, and even honest data would be worth `f/(1-f)` = 0.94 %.

## 7. Index

Closed with arithmetic and not to be reopened without new evidence: generator and seed search, tracing
the creator's wallet, rainbow and Hellman tables, multi-target TMTO, van Oorschot-Wiener,
endomorphism and negation symmetry, meet-in-the-middle through the hash, Grover and annealing,
importing competitor coverage, and (at small scale) switching to puzzle 140 (see 06).
