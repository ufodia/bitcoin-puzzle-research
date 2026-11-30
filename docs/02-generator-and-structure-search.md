# 02. Generator search and wallet tracing

## Question

If the creator used a weak generator in 2015, the generator's state space may be much smaller than
`2^70`, and the puzzle would collapse. Alternatively, if the creator's wallet could be traced, could
that reveal key 71?

## What the creator said

A single post from the account that created the puzzle (Bitcointalk, topic 1306983, April 2017)
says, as we read it, that the keys are consecutive keys of a deterministic wallet, with the high bits
masked to a fixed `000...0001` prefix. We could not prove who wrote it, but the description matches
every measurement below. (CITED, paraphrased.)

## Generator families excluded (MEASURED)

Each test was first shown to work by planting a generator of that kind in synthetic data
(positive control), then run on the 83 verified keys (see 01 for the data).
Some rows group several sub-families; the internal count was 13.

| Family | Coverage | Result |
|---|---|---|
| Prefix / suffix nesting | all pairs | dies at puzzle 4 |
| Differences, multiples, gcd, Hamming relations | 946 pairs of the 44 widest keys | 0 hits |
| LCG modulo `2^t` | `t = 8..32`, **all** `(a, c)` | no solution |
| `java.util.Random` | 3.27 × 10^8 seeds × 4,984 alignments | none |
| glibc lagged Fibonacci | 46 relations | best 0 |
| Linear recurrence modulo `2^t` | degree 1..12 | none |
| Mersenne Twister | 1.545 × 10^8 seeds, 4 mappings | none |
| Named hash constructions | 2,330 | none |
| Keyed hash seeds | 2.68 × 10^8 | none |
| Weak BIP32 / BIP39 wallets | 2.02 × 10^7 masked children | none |

Statistics of the bit stream (83 keys, 3,767 free bits in total):

- Berlekamp-Massey linear complexity: **1208 over 2415 bits**, which is exactly what a random
  sequence gives.
- Monobit `z = 0.59`. The stream does not compress with zlib or lzma.
- Position uniformity: KS `D = 0.0747` against a critical value of 0.1493.

A weak generator with a small state would have shown up in at least one of these.

## Why tracing the creator's wallet is worse than brute force (DERIVED)

The mask keeps only the low bits: `key_71 = d - q·2^70 + 2^70` with `q = floor(d / 2^70)`. For a
256-bit child key `d`, `q` has **186 unknown bits**.

Even if you knew the creator's complete public side (master public key and chain code, so every child
public key `D_n = d_n·G`), recovering `key_71` means solving a 186-bit discrete logarithm: about
`2^93` group operations, against `2^70` for direct search. That is **2^23, about 8 million times,
worse**. Only the master *private* key would help, and finding it is a search of at least `2^128`.

So any proposal of the form "watch the creator's wallet" can be rejected with that number.

## Publicly proposed alternatives (CITED / CLAIMED)

We reviewed a third-party research note (dated 2026-09-08) on address-only discrete-log targets and
checked it against our own scanner. Its conclusion matches ours: no verified general method with
square-root cost exists for a uniform key behind a full HASH160.

| Idea | Status |
|---|---|
| SAT/SMT over the whole chain (curve + SHA-256 + RIPEMD-160) | No demonstrated gain. Best published preimage work is on reduced-round SHA-256 (around 19 rounds, per the note) and reduced-step RIPEMD-160 (about 34-35 of 80 steps). Not transferable to the full composite. |
| Hash-internal meet-in-the-middle, biclique, differential | Same: reduced rounds only. Also, any preimage found must also be a valid curve point and lie in the range. |
| "Find a random pubkey first" (`pub2rmd`-style) | Searches `2^160`, not the known `2^70`. Worse. |
| AI / Bayesian prediction of the hash | No preimage in a week of trials; "output looked similar" does not imply nearby keys. |
| Neural "high-fitness region" predictors in public repos | CLAIMED. We found no training data, metrics or hit rates. |
| "A 19.31689 % segment" and similar region tutorials | CLAIMED. The source itself calls it an assumption. |

One experiment that remains legitimately open as a research question: compare a SAT approach with
GPU scanning on synthetic targets with 8, 12, 16, 20 unknown bits, and look for SAT cost growing
*more slowly* than scan cost. No such signal exists in the literature we found.
