# 04. Scan order, the race, and claiming

Three different questions get mixed up. Keep them apart.

1. *Where is the key?* (Section 01: no usable information.)
2. *Does scan order change my chance of testing the key by time T?* (No.)
3. *Who finds it first?* (Only weakly influenced by order; see below.)

## 1. Order-invariance (DERIVED)

For a uniform key and any scan order that does not depend on the key:

```
P(key tested by time T) = r·T / N
```

`r` is your scan rate. Order does not appear. The same holds for the variance of the outcome
(`sd/E = 2/sqrt(12) = 0.577`) and for "found in the first 10 %", which is exactly 0.10.

At `r = 10 G keys/s`, one year covers `3.156 × 10^17` keys, which is `2.67 × 10^-4` of the range
(about 1 in 3,700). The figure is the same for sequential, random, bottom-up or block scans.

**Consequence.** Any rule that rearranges the scan on the strength of an unmeasured intuition cannot
raise your probability of testing the key. At most it changes who you overlap with.

## 2. The first-finder race (DERIVED)

Model: your density `rho(x) = r_you·g(x)`, a competitor density `phi(x) = r_them·f(x)`.

```
P(you first) = ∫ rho / (rho + phi) dx
```

The optimal allocation `rho*(x) = max(0, sqrt(phi/mu) - phi)` peaks at *parity*: the rule is not
"go where nobody is" but "go to the emptiest place where you can reach parity".

**Ceiling.** The gain from avoiding competitors never exceeds `1/(1 - a)`, where `a` is the *measure*
of the region avoided, not the crowd's density.

| Scenario | Computed gain | Ceiling |
|---|---|---|
| `a = 0.05`, 90 % of rival effort there | 1.047x to 1.052x | 1.0526 |
| `a = 0.05`, 99 % there | 1.0525x | 1.0526 |
| `a = 0.20`, 90 % there | 1.2414x | 1.2500 |

So the best case for a small searcher is about +5 %, and only if the rivals' distribution is known.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/avoidance-ceiling-dark.svg">
  <img alt="Maximum gain from avoiding rivals against the share of keyspace avoided" src="img/avoidance-ceiling-light.svg" width="860">
</picture>
</p>

## 3. What we measured about rivals (MEASURED, Sept 2026 sample)

The largest public pool at the time (135.5 G keys/s, 49 workers, 0.94 % scanned) assigned ranges
**uniformly**: chi-square 0.75 on 3 degrees of freedom (`p ≈ 0.86`) over the last 32 challenge
prefixes; mean 30.72 against 31.5 expected (`z = -0.24`). Under a uniform rival density any
concentration of your own effort *loses* (concavity plus Jensen).

A fresh snapshot of the same pool (2026-12-01, CITED, read from its public page) again describes
random range assignment and states about 115 G keys/s now, 155 G keys/s over 24 hours, 1.06 %
scanned. We have not re-run the chi-square test.

## 4. Random allocation is minimax

With a random assignment of cells, the **expected overlap with any competitor equals the competitor's
covered fraction `p`, whatever strategy the competitor follows** (bottom-up, top-down, blocks,
random). Sequential allocation is either 0 % or 100 % overlap, and if rivals already swept the bottom,
your first year of sequential scanning has zero chance of being the first to test the key. We keep
random allocation and do not rely on any model of rival behaviour.

Cell size for a coordinator is a separate engineering decision: a ledger of completed ranges that
never merges must have a ceiling, and a ceiling reached silently stops all allocation while the fleet
keeps billing. Size it for years, and alarm on it.

## 5. Claiming a found key (CHAIN OBSERVATIONS, Sept 2026, re-verify before relying)

Spending from an address that has never been spent reveals the public key in the mempool. Once the
key is public, anyone can compute the private key faster than you can confirm. We observed in chain
data that earlier solutions paid very different fees: sweeps of already-exposed addresses paid
10 to 100 sat/vB, sweeps of hidden-key addresses paid 50 to 2,515 sat/vB, and in a known case of
a puzzle without a public key, a bot replaced the finder's transaction with a higher-fee one.
We counted 2 of 4 known recent cases as races.

Practical conclusions (our plan, not advice):

- Never broadcast the claim to the public mempool at a normal fee.
- Use a private submission path to a miner and an unusually high fee.
- Pin the destination address ahead of time and refuse any other, so a compromised worker cannot
  redirect the sweep.
- Keep any found key out of every report and log. A scanner that refuses to publish a file containing
  a key that derives to a live target is cheap insurance.
