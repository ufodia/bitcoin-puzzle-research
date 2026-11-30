<div align="center">

<img src="docs/img/banner.svg" alt="Bitcoin Puzzle Research" width="100%">

<br>

[![License: MIT](https://img.shields.io/badge/code-MIT-2a78d6?style=flat-square)](LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-1baf7a?style=flat-square)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-eda100?style=flat-square&logo=python&logoColor=white)](#reproduce-it-in-60-seconds)
[![No dependencies](https://img.shields.io/badge/dependencies-none-6250d6?style=flat-square)](#reproduce-it-in-60-seconds)
[![Tests](https://img.shields.io/badge/tests-11%20passing-0ca30c?style=flat-square)](tests/test_core.py)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-ufodia-FFDD00?style=flat-square&logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/ufodia)

**What a serious search for Bitcoin puzzle #71 has measured, derived and ruled out,<br>with the arithmetic, the data and the scripts to check every claim.**

[Findings](#findings) · [Reproduce](#reproduce-it-in-60-seconds) · [Docs](docs/) · [Limits](#limits-read-this-first) · [Support](#support-this-work)

</div>

<br>

| **83** | **~70,000** | **0** | **13** | **~30×** |
|:---:|:---:|:---:|:---:|:---:|
| solved keys re-derived locally | hypothesis tests run on them | structures that survived correction | generator families excluded | rental cost over the break-even price |

Puzzle #71 is the lowest unsolved address-only puzzle of the 2015 "1000 BTC" transaction: one private key
in `[2^70, 2^71)` and a prize of 7.1 BTC. There is no public key on chain, so the clever shortcuts that crack
the bigger puzzles (kangaroo, rho, baby-step giant-step) do not apply. Everyone hunting it is either scanning
2^70 keys or hoping for a trick.

This repository is what we learned while scanning, written down so you do not have to repeat it. It is
mostly **negative results**, which are the useful kind here: each one closes a road with a number, a
control experiment, and a script.

> **Short version:** no pattern in the 83 solved keys narrows the search, the popular "skip" rules are
> contradicted by real keys, no known algorithm beats brute force for an address-only target, scan order does
> not change your odds, and at today's rental prices the expected return is a few cents per dollar.

<br>

## Findings

### 1. The solved keys hold no usable pattern

About 70,000 hypothesis tests across eight families, each family checked with a planted-signal control.
**Zero survivors after correction.** The control experiments matter: one of our own tests *failed* its control
and had to be rewritten, which is exactly why the final zero can be trusted.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/positions-dark.svg">
  <img alt="Scatter of the relative position of 83 solved keys inside their ranges" src="docs/img/positions-light.svg" width="860">
</picture>
</p>

→ [docs/01 · solved keys and skip rules](docs/01-solved-keys-and-skip-rules.md)

### 2. The popular "skip" rules fail on real keys

"Skip the first and last 1 %", "skip repeated characters", "skip unlikely regions": each rule that removes a
meaningful share of the space is contradicted by keys that were actually found. Puzzle #69's key sits at
**0.72 %** of its range; the "skip the first 1 %" rule would have missed it.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/skip-rules-dark.svg">
  <img alt="Share of puzzle 71 each skip rule removes against the solved keys it would have missed" src="docs/img/skip-rules-light.svg" width="860">
</picture>
</p>

One weak signal (fewer long runs of equal bits than expected, 6 observed against 13.15) does not survive
multiple-test correction. It is **pre-registered** for an out-of-sample check on every newly solved key.

### 3. Every shortcut idea dies by a stated factor

Time-memory trade-offs, multi-target tricks, endomorphism symmetry, meet-in-the-middle through the hash,
quantum search, and tracing the creator's wallet: each loses to plain brute force by a factor you can compute.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/dead-ends-dark.svg">
  <img alt="How much worse than brute force each idea is, on a log axis" src="docs/img/dead-ends-light.svg" width="860">
</picture>
</p>

<details>
<summary><b>The idea graveyard as a flow chart</b></summary>

```mermaid
flowchart LR
  A(["Find key 71<br/>2^70 candidates"]) --> B{"Public key<br/>on chain?"}
  B -- yes --> K["Kangaroo<br/>about 2^35 work"]
  B -- no --> C["Brute force only"]
  C --> S["Shrink the space"]
  C --> F["Go faster"]
  S --> S1["Skip rules"] --> X1["Contradicted by<br/>83 real keys"]
  S --> S2["Weak generator"] --> X2["13 families excluded<br/>with controls"]
  S --> S3["Trace creator wallet"] --> X3["2^23 times worse<br/>than brute force"]
  S --> S4["Time-memory tables"] --> X4["1.8x to 2^84.7x worse"]
  S --> S5["Group symmetry"] --> X5["Zero images<br/>inside the range"]
  S --> S6["Quantum Grover"] --> X6["8.7x slower than<br/>one RTX 5090"]
  F --> F1["Kernel tuning"] --> Y1["No lever of 10 percent<br/>or more left"]
  F --> F2["Host-side pipelining"] --> Y2["Up to about 1.5x<br/>at high latency"]
  F --> F3["Cheaper compute"] --> Y3["Largest remaining lever"]
  classDef dead fill:#fde8e8,stroke:#d03b3b,color:#111;
  classDef live fill:#e6f4ea,stroke:#0c8f0c,color:#111;
  class X1,X2,X3,X4,X5,X6,Y1 dead;
  class Y2,Y3,K live;
```

</details>

→ [docs/02 · generators and wallet tracing](docs/02-generator-and-structure-search.md) ·
[docs/03 · algorithmic dead ends](docs/03-algorithmic-dead-ends.md)

### 4. Scan order does not change your odds, and avoiding rivals has a ceiling

For a uniform key and any order that does not depend on the key, the chance of having tested it by time `T` is
`r·T / N`. Order is not in the formula. Racing a competitor by steering away from them can never gain more than
`1/(1 − a)` where `a` is the share you avoid: about **+5 %** in the best realistic case.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/avoidance-ceiling-dark.svg">
  <img alt="Maximum gain from avoiding rivals against the share of keyspace avoided" src="docs/img/avoidance-ceiling-light.svg" width="860">
</picture>
</p>

→ [docs/04 · order, the race and claiming](docs/04-order-race-and-claim.md)

### 5. The GPU is near its ceiling; the host loop was not

Hashing is about 58 % of a candidate's time and the integer pipe is the binding resource. Most clever kernel
ideas *lose*. The one big, general win was on the host side: launch the next batch before committing the last.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/time-budget-dark.svg">
  <img alt="Where the GPU time goes in an address-only scan" src="docs/img/time-budget-light.svg" width="860">
</picture>
</p>

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pipelining-dark.svg">
  <img alt="GPU duty cycle before and after pipelining the commit" src="docs/img/pipelining-light.svg" width="860">
</picture>
</p>

→ [docs/05 · GPU measurements](docs/05-gpu-measurements.md)

### 6. The money: about 30× too expensive, and #71 beats #140 for a small fleet

At measured rental prices the expected prize pays back a few cents per dollar. And the tempting jump to
puzzle #140 (14 BTC, public key known) loses by roughly **1,600×** for a small solo fleet, because kangaroo
success grows with the *square* of the work while brute force grows linearly.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/cost-vs-breakeven-dark.svg">
  <img alt="Measured cost per Tkey against the break-even price" src="docs/img/cost-vs-breakeven-light.svg" width="860">
</picture>
</p>

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/ev-71-vs-140-dark.svg">
  <img alt="Expected value against accumulated work for puzzle 71 and puzzle 140" src="docs/img/ev-71-vs-140-light.svg" width="900">
</picture>
</p>

→ [docs/06 · economics and #71 vs #140](docs/06-economics-and-71-vs-140.md). Change any assumption in
[`scripts/ev_model.py`](scripts/ev_model.py) and re-run it.

<br>

## Reproduce it in 60 seconds

Python 3.10+, **standard library only** for everything except the figures.

```bash
git clone https://github.com/ufodia/bitcoin-puzzle-research && cd bitcoin-puzzle-research

python scripts/verify_solved_keys.py          # 83 keys checked, 0 failures
python scripts/search_space_heuristics.py     # edge and run tables, rule shares for #71
python scripts/binary_runs_followup.py        # Holm correction, run-length ratio
python scripts/ev_model.py                    # #71 vs #140, break-even price
python -m unittest discover -s tests          # 11 tests, incl. exact reproduction of results/
```

The committed files in [`results/`](results/) are exactly what these scripts print, and a test fails if they
ever drift. To rebuild the figures: `pip install -r requirements-dev.txt && python scripts/make_figures.py`.

| Script | What it does | Output |
|---|---|---|
| [`verify_solved_keys.py`](scripts/verify_solved_keys.py) | Re-derives each solved key to its address | exit code |
| [`search_space_heuristics.py`](scripts/search_space_heuristics.py) | Edge, repeat and run tests against exact null distributions | `results/search-space-heuristics.json` |
| [`binary_runs_followup.py`](scripts/binary_runs_followup.py) | Holm correction, split halves, ratio with exact interval | `results/binary-runs-followup.json` |
| [`ev_model.py`](scripts/ev_model.py) | Expected value of #71 vs #140, pool mode, break-even | `results/ev-model.json` |
| [`make_figures.py`](scripts/make_figures.py) | Renders every chart, light and dark | `docs/img/*.svg` |

## Repository map

```text
├── docs/            six write-ups, one per question (start at 01)
│   └── img/         figures (light and dark SVG), banner, donation QR
├── data/            the 83 solved keys, public, with a verification recipe
├── results/         machine-readable outputs of the scripts
├── puzzlelab/       tiny pure-Python helpers: secp256k1, RIPEMD-160, run statistics
├── scripts/         the analyses and the figure renderers
└── tests/           unit tests and an exact-reproduction check
```

## How to read the labels

| Tag | Meaning |
|---|---|
| **MEASURED** | We ran it and have the output. |
| **DERIVED** | Arithmetic from stated assumptions or published estimates. Re-check the inputs. |
| **CITED** | Taken from a third party. We did not verify it. |
| **CLAIMED** | A third party says so, without data we could examine. |

## Limits: read this first

- We tested for effects large enough to matter for a search (about a 1.25× speed-up or more). With 83 keys a
  1.10× effect is invisible (power about 0.11), so the honest wording is **"not seen"**, not "absent".
- Several figures are snapshots of live pages taken on 2026-12-01 and will drift. Quantum and roadmap
  numbers are derived from published estimates and should be re-checked before you cite them.
- This is an independent, unreviewed effort. Publishing it is how it gets checked.
- It is **not** a method for finding the key, not financial advice, and not a recommendation to rent GPUs.

## What would change our mind

1. A public key for #71 appearing on chain: kangaroo then applies and every plan here is moot.
2. A real measurement of rivals' coverage, such as a pool publishing assigned-range logs.
3. An out-of-sample finding with family-wise `p < 0.01` and a 1.25× effect or better.
4. Compute cheaper than roughly 0.00036 USD per Tkey (at 60,000 USD per BTC), or a higher prize.
5. A verified, honest shared pool for #140 that has reached a large share of its expected work.

<br>

## Support this work

This took a lot of evenings and a fair amount of compute. If it saved you from repeating an experiment, you
can help keep it going. It is entirely optional.

<div align="center">

<table>
<tr>
<td align="center" valign="top" width="50%">

**Buy Me a Coffee**<br><br>
<a href="https://www.buymeacoffee.com/ufodia"><img src="https://img.shields.io/badge/Buy%20Me%20a%20Coffee-ufodia-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee"></a>

</td>
<td align="center" valign="top" width="50%">

**Bitcoin**<br><br>
<img src="docs/img/donate-btc.svg" alt="QR code for the Bitcoin donation address" width="150"><br>
<code>1GZdNtQYa2DN4b3hLekrYErv9c8WLqbBTm</code>

</td>
</tr>
</table>

</div>

Donations are gifts. They buy no influence over the results and no share of any prize.

## Contributing

Corrections are the most valuable contribution. If you have a solved key, a pool's range log, or a
measurement that contradicts a page here, open an issue with the data. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License and citation

Code is MIT ([LICENSE](LICENSE)). Text and figures are CC BY 4.0. If you cite this, see
[CITATION.cff](CITATION.cff).

<sub>Last updated 2026-12-01.</sub>
