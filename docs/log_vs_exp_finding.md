# Finding: the extended differential hits logarithmic S-boxes, not exponential ones

This is the first observation in the project that looks like ours (with the
caveat "probably known in pieces" — see "Honest novelty"). Everything is
reproducible by the scripts in `analysis/`.

## What was compared

Extended differential (Stănică et al., 2025): δ_c = max_{a,b} #{x: S(c·x⊕a)⊕S(x)=b},
with c·x in GF(2⁸). For c = 1 this is the ordinary differential uniformity.

Two families of S-boxes built from finite-field powers:
- **EXP**: E(x) = g^x (exponential). This is the shape of the BelT H (H = linear ∘ exp).
- **LOG**: L(x) = log_g(x) (logarithm). This is the shape of the Kuznyechik/Streebog
  π (TKlog uses the discrete logarithm of the input).

## Result (controlled, three fields: 0x11D, 0x163, 0x11B)

| S-box | ordinary DDT (c=1) | max_c δ_c |
|---|---|---|
| EXP  E(x)=g^x        | 8 | **9–11** |
| LOG  L(x)=log_g(x)   | 8 | **127** (always at c = g) |

Key point: **both have the same ordinary differential uniformity (8)** — ordinary
differential cryptanalysis cannot see the difference. Yet the extended
differential separates them by an order of magnitude: logarithmic S-boxes have
δ_c ≈ N/2, exponential ones stay near the baseline.

This matches the real S-boxes (`analysis/crossfield_matrix.py`):
- π in its field 0x11D: max δ_c = **120** (close to the pure log 127);
- BelT H in its field 0x163: max δ_c = **9** (like the pure exp).

Linear wrappings (TKlog around π, γ around H) shift the numbers slightly from the
pure 127/10, but the nature (log vs exp) fixes the order of magnitude.

## Why exactly c = g

For L(x)=log_g(x) and c=g we have (checked for all x≠0): L(g·x) = L(x) + 1 (mod M).
Multiplying the input by the base g shifts the log output by a constant — that is
the resonance of the multiplicative differential with the logarithm structure.
For the exponential the input plays the role of an integer exponent, and field
multiplication c·x gives no such shift.

## Deeper: the whole log spectrum is a modular-addition differential

For c = g^k we have L(g^k·x) = L(x) + k (mod M), M = 2ⁿ − 1. The a = 0 slice gives
    ∇_{g^k}(0,b) = #{ t ∈ Z/M : ((t+k) mod M) ⊕ t = b }.
Write A(k) = max_b of this count.

**Theorem (verified for all k, n = 8).** δ_{g^k}(L) = A(k) for all k = 1..254.
So the full extended-differential spectrum of a logarithmic S-box equals the
spectrum of (t+k)⊕t — the **differential of cyclic modular addition** modulo
2ⁿ − 1.

Corollary (value shape). Every δ_c of the log lies in {2ʲ, 2ʲ − 1}: in GF(2⁸) the
values observed are exactly 15, 16, 31, 32, 63, 64, 127. This is the classic
shape of addition differential probabilities (Lipmaa–Moriai): they are always
powers of two. A logarithmic S-box inherits the differential weakness of addition.

This is the deep cause of the dichotomy:
- **log** linearises input multiplication into addition of exponents ⇒ its
  extended differential is the addition differential (strong biases, powers of 2);
- **exp** keeps the input as an integer exponent ⇒ no such reduction ⇒ a flat
  spectrum.

The bridge: the extended differential of a GOST-style log S-box (Kuznyechik/
Streebog π) reduces to the theory of ARX addition differentials. The building
blocks are classical (log↔addition, Lipmaa–Moriai), but the link in this context
is ours. Scripts: `analysis/log_spectrum_theory.py`, data: `results/log_spectrum.csv`.

## Theorem (proved): why exactly 127 = 2⁷ − 1

Generality sweep (`analysis/robustness_sweep.py`): across 16 fields GF(2⁸) the
pure log gives max δ_c = **exactly 127**, always at c = g; the pure exp gives
9–11. Output linear wrapping preserves the dichotomy. The exact 127 = 2⁷ − 1 is
not an accident.

**Proposition.** Let L be the logarithmic S-box on GF(2ⁿ) for a generator g:
L(0)=0, L(x)=log_g(x) ∈ {0,…,2ⁿ−2} for x≠0. Then for multiplier c=g and input
difference a=0,
    ∇_g(0, 1) = 2ⁿ⁻¹ − 1,
so δ_g(L) ≥ 2ⁿ⁻¹ − 1 (for n=8 this is 127).

**Proof.** For x≠0, g·x≠0 and L(g·x) = (L(x)+1) mod (2ⁿ−1), since multiplying by
the generator shifts the logarithm by 1. As x runs over GF(2ⁿ)*, t=L(x) runs over
all {0,…,2ⁿ−2} exactly once. Hence
    ∇_g(0,b) = #{ t ∈ {0,…,2ⁿ−2} : ((t+1) mod (2ⁿ−1)) ⊕ t = b }  (+ the x=0 term at b=0).
For even t in 0 ≤ t ≤ 2ⁿ−3 the carry does not leave the low bit: (t+1)⊕t = 1.
There are (2ⁿ−2)/2 = 2ⁿ⁻¹ − 1 such t (the value t=2ⁿ−2 is even but is the wrap
point: (2ⁿ−2)+1 ≡ 0, and 0 ⊕ (2ⁿ−2) = 2ⁿ−2 ≠ 1). So ∇_g(0,1) = 2ⁿ⁻¹ − 1. ∎

Empirically this is the maximum (δ_g(L)=127 for n=8). The exponential is immune
because E(g·x) = g^{(g·x)} has a *field product* in the exponent — no additive
shift as for the log, so no accumulation at a single b.

**The real π confirms the mechanism:** in field 0x11D its maximum δ_c = 120 is
attained exactly at (c = g = 0x02, a = 0), b = 0x12. Same point (c = g, a = 0) as
the pure log; the TKlog linear layer only shifts b (1 → 0x12) and lowers 127 to
120. So π's extended-differential weakness is this logarithm resonance.

## Honest novelty

- That δ_c of a pure log is ≈ N/2 at c = g is elementary and may be noted
  somewhere in the c-differential literature (inverse/log are classical objects).
  We do not claim the bare fact as a discovery.
- What looks like ours: the comparative **log-vs-exp** framing as the explanation
  of why π is weak and BelT H is not, with a controlled experiment on two real
  standards and the mechanism isolated (equal ordinary DDT = 8, difference only in
  the extended differential). This is short-note material.
- This is **not** a break of any cipher. BelT is immune; for Kuznyechik we only
  explain a known weakness more sharply.

## Reproduce
```
python -I analysis/log_vs_exp.py        # pure log/exp in three fields
python -I analysis/crossfield_matrix.py # real π and H across fields
python -I analysis/belt_exp_reproduce.py# BelT H = exp, bit for bit
```
