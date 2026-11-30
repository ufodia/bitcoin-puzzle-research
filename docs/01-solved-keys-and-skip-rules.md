# 01. Solved keys: structure tests and "skip" rules

## Question

Can the 83 publicly solved keys of the 2015 transaction tell us where *not* to look in `[2^70, 2^71)`?
Popular suggestions include skipping the first and last 1 %, skipping keys with repeated characters,
and skipping regions that "look improbable".

## Data

- **Source (CITED).** The `boha` crate, version 0.19.0, file `data/b1000.jsonc`. It lists puzzles
  1–70, the multiples of five from 75 to 130, and 135 (solved 2026-07-28): 83 keys.
- **Verification (MEASURED).** Every row was re-derived locally: the key must lie in
  `[2^(n-1), 2^n)` and its compressed-address hash160 must equal the listed value. **0 failures in
  83 rows.** The source is trusted only for which puzzle a row belongs to.
- **Null hypothesis.** Puzzle `n` has key `2^(n-1) + r`, with `r` uniform. This matches the
  creator's own description (see 02).

## Why "improbable-looking" is the wrong frame

Under a uniform key every value has probability exactly `2^-70`. `0x4AAAAAAAAAAAAAAAAA` is as likely
as any other. A pattern does not describe one key, it describes a **set**, and the set's probability
is exactly its share of the space.

Skipping a set `R`:

| True key distribution | Effect of skipping `R` |
|---|---|
| Uniform (the creator's method) | **Zero.** No gain, no loss within any realistic horizon. |
| Keys avoid `R` | Gain of at most `1/(1 - share(R))`. |
| Keys are denser in `R` | Loss. |

So the only real question is empirical: *do the solved keys avoid `R`?*

## Position prior: eight families, no survivors

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/positions-dark.svg">
  <img alt="Scatter of the relative position of 83 solved keys" src="img/positions-light.svg" width="860">
</picture>
</p>

**MEASURED.** Eight families (uniformity, bit structure, index relations, arithmetic relations,
decimal structure, top-bit collisions, small subspaces, external linkage), about **70,000**
p-valued tests and about 1.2 × 10^9 coefficient combinations in the arithmetic family.

- Expected raw `p < 0.05` hits by chance: about 3,500. **Survivors after family-wise correction: 0.**
- **Positive controls (all passed).** Arithmetic family: 9 of 9, including a planted
  `k63 = k62 + k61` found with 48 hits. External-linkage family: structure planted in only the top
  8 bits was caught at Bonferroni `p = 1.9e-49`. Small-subspace family: the first version of the
  polynomial test *missed* a planted signal, which is why it was rewritten; the rewritten test finds it.
- **Strongest surviving claim, and why it does not help.** Mann-Kendall trend of position against
  puzzle number: `S = 313`, `p = 0.105`. Even taken at face value it narrows the standard deviation by
  1.8 % (0.2792 to 0.2742), and the fitted interval for puzzle 71's relative position is
  `[0.062, 1.137]`, covering about 94 % of the unit interval. It *weakens* when restricted to
  `n >= 10` (rho 0.181 to 0.093), which is the signature of the mechanical bias
  `E[u_n] = 0.5 - 2^-n` from discrete small ranges, not of a real drift.
- Periodicity (Fisher `g = 0.1709`, `p = 0.143`) and uniformity (KS `D = 0.0747` against a critical
  value of 0.1493, `p = 0.715`) show nothing.
- **Power limit.** Deviations giving a 1.25x speed-up or more are excluded. A 1.10x effect is
  invisible at this sample size (power 0.11). For periodicity, a 0.15-amplitude sinusoid is detected
  only 30 % of the time. The correct reading is "not seen".

## Edge and repeat rules, tested directly

Expected counts are computed exactly (integer bands for small puzzles, dynamic programming for run
lengths, 20,000 samples for decimal runs).

**Edges (MEASURED).**

| Test | Observed | Expected under uniform | Note |
|---|---|---|---|
| First 1 %, all 83 keys | **4** (#1, #4, #10, #69) | 2.75 | Excess, `p(>=4) = 0.24` |
| Last 1 %, all 83 keys | 0 | 0.75 | `p(0) = 0.47` |
| Both ends, `n >= 11` | 1 (#69) | 1.46 | As expected |
| 5 % ends, `n >= 11` | 5 | 7.30 | `p = 0.25` |

Puzzle #69's key (`0x101d83275fb2bc7e0c`) lies at 0.721 % of its range. A "skip the first 1 %"
rule would have missed it.

**Repeated characters (MEASURED).**

| Representation | Run length | Keys with a run | Expected | Two-sided p |
|---|---|---|---|---|
| hex | >= 2 | 37 | 37.09 | 1.0 |
| hex | >= 3 | 2 (#110 `...2444`, #115 `...deee...`) | 3.00 | 0.83 |
| hex | >= 4 | 0 | 0.17 | no power |
| decimal | >= 3 | 8 | 8.82 | 0.94 |
| decimal | >= 4 | 1 | 0.87 | 1.0 |
| binary | >= 6 | 33 | 37.24 | 0.34 |
| binary | >= 8 | **6** | 11.91 | **0.06** |
| binary | >= 10 | 1 | 3.07 | 0.36 |

Holm correction over the 20 tests in this family: **every adjusted p is 1.0.**

## What each rule would remove from #71

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/skip-rules-dark.svg">
  <img alt="Share of puzzle 71 each skip rule removes versus the solved keys it would miss" src="img/skip-rules-light.svg" width="860">
</picture>
</p>

| Rule | Share of #71 removed | Gain if the rule were exactly true | Solved keys it would have missed |
|---|---|---|---|
| First and last 1 % | 2.00 % | +2.04 % | #1, #4, #10, **#69** |
| hex run >= 3 | 5.76 % | +6.11 % | #110, #115 |
| hex run >= 4 | 0.34 % | +0.35 % | none (0.17 expected) |
| decimal run >= 3 | 16.8 % | +20.1 % | 8 keys |
| decimal run >= 4 | 1.65 % | +1.68 % | 1 key |
| binary run >= 8 | 23.0 % | +29.9 % | #26, #51, #53, #56, #90, #125 |
| binary run >= 10 | 6.02 % | +6.40 % | #56 |
| binary run >= 16 | 0.09 % | +0.09 % | none |

The pattern: every rule that removes a meaningful share is contradicted by real solved keys. The
rules that no solved key contradicts remove well under 1 % of the space, and surviving them is
exactly what uniform keys would also do, so it is not evidence.

## One weak, open signal (binary runs)

Maximal runs of 8 or more equal bits are scarcer than expected: **6 observed against 13.15
expected**, ratio `rho = 0.46`, 95 % interval `[0.17, 0.99]`. Neither half of the data is significant
alone, runs of 6 or more show no deficit (`rho = 0.93`), there is no mechanism (keys come from a
deterministic wallet, nobody chose them), and after multiple-test correction it is 1.0. The most
honest reading is chance.

**Pre-registered follow-up.** Every newly solved key will have its maximal binary runs of length 8 or
more counted. The question is reopened only if the upper 95 % bound of `rho` stays below 1 out of
sample.

**How we use it.** Only as an *ordering* of work, never as an exclusion: the cells holding about 8.8 %
of puzzle 71 (the part a cell-aligned rule can reach) are scanned last. Under uniform keys this
costs nothing within any realistic horizon. If the effect is real the gain is about +4.6 % at half
density and +9.7 % if such keys never occur. If the out-of-sample test fails, the ordering is
removed.

## Reproduce

```bash
python scripts/verify_solved_keys.py          # 83 keys checked, 0 failures
python scripts/search_space_heuristics.py     # edge and run tables, rule shares for #71
python scripts/binary_runs_followup.py        # Holm correction, run-length ratio, cell-aligned share
```

## The "71 is overdue" fallacy

Search order does not move the odds: for a uniform key and any key-independent order,
`P(tested by time T) = r·T/N`. The only legitimate conditioning is on *your own proven coverage*,
which for a small fleet is a factor like 1.0000016. Competitors' coverage cannot be conditioned on,
because failed searches leave no trace on chain.
