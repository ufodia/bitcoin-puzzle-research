# 05. GPU measurements: what did not help, and what did (host side)

This page lists **negative** kernel results and **host-side** lessons. It does not describe what
made the production kernel fast. Measuring each architecture yourself is part of the lesson.

## Workload and method

- Address-only scan: sequential keys with paired +/- batch inversion, compressed public key only,
  SHA-256 then RIPEMD-160, match against a handful of targets.
- Comparisons are **paired A/B**: alternate arms in the same session, 8 to 30 rounds, results as a
  ratio of keys/s, a correctness canary on every round (a planted key must be found).
- Cards used: consumer Ampere, Ada and Blackwell parts (3060 to 5090), rented and local.

## Where the time goes (MEASURED, calibration on a laptop 4070, 10 paired rounds)

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/time-budget-dark.svg">
  <img alt="Stacked bar of GPU time: 58 percent hashing, 16 percent field multiplications, 26 percent other" src="img/time-budget-light.svg" width="860">
</picture>
</p>

- Hashing a candidate's word twice costs a ratio of 0.634x, so **the hash is about 58 % of the time.**
- Two extra dependent field multiplications cost 0.934x, so one multiplication is about 3.5 % and the
  4.5 per candidate about 16 %.
- The binding resource is the integer/ALU pipe (`IADD3`, `LOP3`, `SHF`, `LEA`): roughly 79 % utilised
  at about 2,370 instructions per candidate. An independent NVIDIA forum thread on the same workload
  on a 4090 measured 80.65 % ALU and 11.6 % FMA (CITED).
- There is no kernel lever of 10 % or more left; speed scales with GPU count.

## Things that did not help (MEASURED, paired)

| Idea | Result |
|---|---|
| Step table in `__constant__` memory | 0.9998x |
| `cuFuncSetCacheConfig(PREFER_L1)` | 1.000x |
| Two-way interleaved hashing | 0.966x to 0.986x |
| Moving SHA rotations to `IMAD.WIDE` by powers of two | 0.85x to 0.955x (static ALU count fell 1,873 to 1,573, yet slower) |
| Moving RIPEMD rotate-and-add to `IMAD.WIDE` | Dead on arrival: the compiler already folds rotate+add into one `LEA.HI` |
| Negation-free point subtraction | 0.97x, and the local frame grew 192 to 352 B |
| Splitting curve work and hashing into two kernels | Ceiling at most 5 %, eaten by at least 66 B/candidate of extra memory traffic |
| Lazy reduction in the field multiply | Worth nothing: the canonical step runs rarely |
| "Blackwell 2x INT32" | Not seen in practice |
| Forcing LOP3 for RIPEMD boolean functions | About 1 to 2 % regression, matching a separate report on the NVIDIA forum (CITED) |

Rules of thumb that came out of this:

- Every roughly 100 `IMAD.WIDE` instructions added cost about 2.5 %. Moving work from the integer
  pipe to the FMA pipe only pays as 1:1 32-bit `IMAD`.
- Fewer instructions is not the same as faster. The compiler merges `OR` into adds and rotates into
  `IMAD`, so counting `LOP3` alone misleads.
- **Architecture-specific effects are real.** One change measured **+11.75 % on a Blackwell consumer
  part (30 paired rounds, three sessions) and 0.998x on Ada**, because it relieves register pressure on
  one part and not the other. Never carry an A/B result across architectures.
- A simple wave-quantisation model predicted a 6 % loss for one occupancy change; the measured result
  was a gain. Do not use that model to veto occupancy changes without measuring.

## Host-side lessons (MEASURED)

**Pipeline the commit.** Launching batch `N+1` before committing batch `N`:

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/pipelining-dark.svg">
  <img alt="GPU duty cycle before and after pipelining the commit, at three round-trip times" src="img/pipelining-light.svg" width="860">
</picture>
</p>

| Round trip to coordinator | Duty cycle before | After |
|---|---|---|
| 0 ms | 92.4 % | 97.4 % |
| 50 ms | 72.2 % | 92.9 % |
| 150 ms | 50.7 % | 84.5 % |

In production a freshly rented 5090 with the pipelined worker measured 7.50 G keys/s where older
workers at a comparable distance measured 5.2 to 5.6.

**Lease length matters.** With many concurrent active chunks, each lease lasted about 22 s and the GPU
idled at each boundary (final commit, register, next lease): 2 to 4 % loss, all of it network.
Fewer active chunks gave leases of roughly 55 s and brought the in-lease versus wall-clock loss to
0.3 to 0.7 % per worker. A simulation predicted +1 to 2.5 %; the live measurement agreed.

**`gpu_util` is not evidence of idleness.** A rental platform's reported utilisation read 99.999 % on a
coordinator's own instance, and 1 % or less on rented 5090s that were committing 4 to 5 G keys/s. An
idle-reaper that trusted it destroyed a healthy machine mid-lease. Use your own progress counter.

## Other public tools (CITED / CLAIMED)

- An open-source CUDA scanner reports 8.4 to 8.6 G keys/s on a 5090; we measure 8.5 G on the same
  class with our kernel at 500 W. Parity, not a gap.
- A closed-source binary claims 9.52 G keys/s on a 5090 (power unknown). We have not run it.
- Public scanners that implement batch inversion and the endomorphism trick for *public-key* targets
  do not transfer: see 03.
