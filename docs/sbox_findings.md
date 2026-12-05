# S-box π analysis: what was computed (Stage 2)

Script: `analysis/sbox_structure.py`. Numeric dump: `results/sbox_metrics.txt`.
All values come from our π in `src/dilithium/sbox.py`.

## Computed properties of π

| Metric | π (Kuznyechik) | AES (reference) | Random 8→8 (300) |
|---|---|---|---|
| Differential uniformity (DDT max) | **8** | 4 | min 10, mean 11.3, max 16 |
| Linearity (Walsh max) | **56** | 32 | min 64, mean 71.1, max 96 |
| Algebraic degree | 7 | 7 | 7 |
| Fixed points | 0 | — | — |
| Involution | no | no | — |

(Linearity 56 ⇔ nonlinearity 100, which matches the value known in the literature
for Kuznyechik — a good indirect check of our computation. AES nonlinearity 112.)

## What follows — honestly

**Main observation: π is too good to be random.**

The designers (TC 26) claimed π came from a pseudo-random process. But:
- none of 300 random permutations reach differential uniformity ≤ 8 (all ≥ 10)
  or linearity ≤ 56 (all ≥ 64);
- π beats the best random result on both at once.

To stumble on such a permutation by random search you would have to examine
astronomically many candidates. This is direct numeric evidence that π is
**deliberately constructed**, not "random". This reproduces the *motivation* of
the Biryukov–Perrin–Udovenko work: the pseudo-randomness claim is statistically
untenable, so π has hidden structure worth looking for.

This is **not** proof of a backdoor. It reproduces the motive, not an exploit.

## Reproducing the structure (TKlog) — DONE

`analysis/tklog_reproduce.py` builds π from Perrin's TKlog construction (Appendix E
of the 2019 paper, SAGE rewritten in pure Python). `tests/test_tklog.py` confirms
it matches the official π **bit for bit (256/256)**.

The whole of π is given by a handful of parameters: the field GF(2⁸)/0x11D with
generator α=0x02; 15 numbers s; 4 vectors λ and a constant 0xFC; and a rule built
on the discrete logarithm. So 256 "random-looking" bytes come from ~20 constants
plus a discrete log — a short exact description that a genuinely random
permutation cannot have.

### The interesting hook — a field mismatch
π's structure lives in GF(2⁸)/0x11D, while the cipher itself (its linear layer L)
works in GF(2⁸)/0x1C3. The fields differ. The 2025 paper
(`papers/ExtendedDifferential_2025.pdf`) builds on this mismatch — the lead for
Stage 3.

## One subtlety in the reconstruction
At x = 1 we take the discrete log of unity as 255, not 0 (since α²⁵⁵ = α⁰ = 1).
Without this exactly one value, π(1), disagrees. This is not fudging: Perrin's
SAGE `_log_repr()` behaves the same; the other 255 values matched immediately.
