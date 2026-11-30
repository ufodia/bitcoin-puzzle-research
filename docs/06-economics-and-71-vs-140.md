# 06. Economics, and why #71 beats #140 for a small fleet

All formulas are given so you can substitute your own numbers. BTC price used where a price is
needed: **60,000 USD** (scale linearly).

## 1. What a key costs

Unit: **Tkey = 10^12 keys**. A fleet of 10 G keys/s produces 36 Tkey/hour, 315,600 Tkey/year.

**Expected return per Tkey** on puzzle 71:

```
EV per Tkey = prize / (N / 10^12) = 7.1 BTC / 1.18 × 10^9 ≈ 0.00036 USD  (at 60,000 USD/BTC)
```

Break-even is therefore a cost of **about 0.00036 USD per Tkey**.

## 2. What we measured paying (MEASURED)

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/cost-vs-breakeven-dark.svg">
  <img alt="Measured cost per Tkey against the break-even price" src="img/cost-vs-breakeven-light.svg" width="860">
</picture>
</p>

| Source | USD per Tkey | Note |
|---|---|---|
| GPU marketplace (interruptible/on-demand), Oct 2026 | 0.0127 | |
| Same, 30 Oct to 5 Nov 2026 | 0.01765 | On-demand medians rose 38 to 62 % |
| Same, September replay, wide GPU list | 0.00594 (predicted) | Realised came out about 5x worse than predicted once dead and short-lived rentals were counted |
| Preemptible cloud tier, RTX 3060 Ti / 3070 / 3080, 24 to 28 h windows | 0.0104 to 0.0113 | Billed for the first window (0.0112-0.0113); list price times wall clock, an upper bound, for the 3080 window (0.0105) |

Lessons:

- **Cheap machines beat dear ones per key, not just per hour.** Across about 320 real rentals (266.9
  machine-hours), the 0.06-0.12 USD/h band realised 0.00862 USD/Tkey against 0.157 for machines above
  0.30 USD/h. A dear offer is a contested machine and contested machines get paused.
- **A narrow GPU whitelist cost 44 % of throughput** (4 machines, 23.4 G/s against 10 machines, 33.6
  G/s at the same spend). Rank offers by predicted cost per key and let bad-value models lose.
- Judge any change by realised cost per key (price x hours joined to credited coverage), never by
  predicted.
- Multi-class container groups on a preemptible tier changed card ten times in 20 hours and tripped
  safety freezes; keep one GPU class per group.
- Interruptible bidding was closed: 60 to 68 % of instance-polls were paused at a 1.15 bid margin.
  Prepaid or reserved discounts were closed too: no on-demand contract in the sample ever reached 30 days.
- A cheaper "batch" priority tier is listed about 35 % below the "low" tier but allocated no machine in
  a six-hour attempt.

**Bottom line.** At about 0.0105 USD/Tkey the expected return on spend is about **3 to 4 cents per
dollar**. Break-even needs compute roughly **30x cheaper** at this BTC price. This is a lottery ticket
and should be priced like one.

## 3. #71 against #140 (DERIVED)

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/ev-71-vs-140-dark.svg">
  <img alt="Expected value against accumulated work for puzzle 71 and puzzle 140" src="img/ev-71-vs-140-light.svg" width="900">
</picture>
</p>

**#71:** address only, uniform range `N = 2^70`, prize 7.1 BTC. Success probability after work `W` is
linear: `P71 = W / N`.

**#140:** public key exposed, range `2^139`, prize 14 BTC. Pollard kangaroo with the best published
constant `K = 1.15` (the RCKangaroo author's claim; classic is 2.1, four-kangaroo 1.661) needs about

```
E140 = 1.15 · 2^69.5 ≈ 9.6 × 10^20 group operations.
```

For a kangaroo search the probability of success grows roughly with the **square** of accumulated
work at first (two walks must collide). A Rayleigh model is a good approximation:

```
P140(W) ≈ 1 - exp(-(W / W0)^2),   W0 = E140 / 0.886 ≈ 1.13 · E140
```

Take the same operation rate `r` for both (the best kangaroo software claims modestly faster per-card
rates than scanners, a factor of about 1.2 that does not change the conclusion).

For a fleet of 10 G ops/s over one year (`W = 3.156 × 10^17`):

| | Expected value per year (small `W`) |
|---|---|
| #71 | `7.1 × 2.67e-4 ≈ 1.9 × 10^-3 BTC` |
| #140 (solo) | `14 × (W/(1.13·E140))^2 ≈ 1.2 × 10^-6 BTC` |

So **#71 is about 1,600x better in expected value per year for a small solo fleet.** The two curves
cross only after about `5.8 × 10^20` operations of accumulated work, roughly 1,800 years at 10 G ops/s
(exact model: `scripts/ev_model.py`; `python scripts/ev_model.py` reprints every number on this page).

**The only way #140 works is collectively.** In a pool where reward is shared in proportion to
contributed distinguished points, expected value is *linear* in your contribution, but conditional on
the pool completing:

```
EV per year ≈ 14 BTC × (3.156e17 / 9.6e20) × 0.95 (a 5 % fee) × P(finish) ≈ 4.4 × 10^-3 BTC × P(finish)
```

That beats #71's 1.9 × 10^-3 BTC only if `P(finish)` exceeds about **43 %**. It also requires trusting
the operator: at least one public pool describes itself as the "sole solver" of the key, which means the
operator sees every distinguished point and can recover the key. (CLAIMED; we read the site, we did
not audit it, and its live counters showed zero workers on the day we looked.)

Context: the puzzle #135 sweep on 2026-07-28 is reported (CITED, a Russian-language article) to have
taken about 200 high-end GPUs for about five months using unpublished fast kernels. #140 is about 5.7x
more work. That is the scale at which #140 is rational; a fleet of tens of G ops/s is under 1 % of it.

Assumptions and caveats: equal per-card operation rates; the Rayleigh approximation; no allowance for
distinguished-point storage and bandwidth overhead; pool completion probability is unknown; prices as
stated.

## 4. What would change our mind

1. **A public key for #71 appearing on chain.** Then kangaroo applies and `2^70` work becomes about
   `2^35.5`; every plan above is moot and you switch within hours. This is the one on-chain signal
   worth watching.
2. **A real measurement of rivals' coverage** (a pool publishing assigned-range logs). Even then the
   ceiling is `1/(1 - a)`.
3. **An out-of-sample statistical finding** with family-wise `p < 0.01` and a point estimate of 1.25x
   or better, replicated on keys not used to find it.
4. **Compute under about 0.00036 USD/Tkey** (at 60,000 USD/BTC), or a higher prize.
5. A verified, honest pool for #140 that has reached a substantial share of `E140`.
