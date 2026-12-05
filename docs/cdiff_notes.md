# Stage 3: the extended-differential spectrum δ_c and the inversion symmetry

Object (Stănică, Dutta, Mandal, 2025, eq. 4):
∇_c(a,b) = #{ x ∈ F₂₈ : π(c·x ⊕ a) ⊕ π(x) = b }, with c·x in the cipher field
GF(2⁸)/0x1C3. Uniformity δ_c = max_{a,b} ∇_c(a,b).

Scripts: `analysis/cdiff_spectrum.py`, `cdiff_structure.py`, `verify_symmetry.py`.
Data: `results/cdiff_spectrum.csv`, `cdiff_structure.txt`.

## What we did and what is honestly new

### 1. Independent check of the paper — DONE
Our δ_c for c = 02, 04, 03 are 64, 33, 21 — exactly as in the paper. Since our
cipher is independently verified against RFC 7801, this is a strong cross-check of
both our implementation and the paper's numbers.

### 2. Full spectrum δ_c (not in the paper)
Computed δ_c for all c = 1..255. Summary:
- min = 6, max = 64, mean ≈ 9.16;
- distribution: δ=6 for 2 values of c; δ=7 for 70; δ=8 for 103; δ=9 for 36; then
  a tail to 14, and three outliers 21, 33, 64 (each for a pair of c);
- the extreme classes are the pairs {02,E1}=64, {04,91}=33, {03,BE}=21.

Useful as a reference table: only 3 points were published before.

### 3. Inversion symmetry δ_c = δ_{c⁻¹} — proved and verified
The numbers showed the extremes come in {c, c⁻¹} pairs. Not a coincidence.

**Lemma.** For a permutation π on F_q and any c ≠ 0,
    ∇_c(a, b) = ∇_{c⁻¹}(c⁻¹·a, b)   for all a, b.
Hence δ_c = δ_{c⁻¹}.

**Proof.** In ∇_c(a,b) = #{x : π(cx⊕a)⊕π(x)=b} substitute u = cx (a bijection
since c≠0, x = c⁻¹u):
    ∇_c(a,b) = #{u : π(u⊕a) ⊕ π(c⁻¹u) = b}.
XOR is commutative; substitute w = u⊕a (a bijection, u = w⊕a):
    = #{w : π(c⁻¹(w⊕a)) ⊕ π(w) = b} = #{w : π(c⁻¹w ⊕ c⁻¹a) ⊕ π(w) = b} = ∇_{c⁻¹}(c⁻¹a, b).
Since a ↦ c⁻¹a is a bijection of F_q, the value multisets of ∇_c and ∇_{c⁻¹}
coincide, so their maxima are equal: δ_c = δ_{c⁻¹}. ∎

Verified numerically on the FULL tables for all c = 2..255
(`analysis/verify_symmetry.py`): the identity holds everywhere, not just at the
maxima. The only self-inverse multiplier is c = 1 (ordinary DDT, δ = 8).

### 4. Multipliers that improve uniformity
There exist c with δ_c < 8 (72 of them): input multiplication makes the
differential *more* uniform than native. The minimum δ_c = 6 is attained exactly
at the pair {0x6D, 0x6E} (mutually inverse, consistent with the lemma).

## Honest novelty assessment
- Item 1 is a check, not novelty (but important: the foundation is solid).
- Item 2 is a new reference table, but a "computation" in itself.
- Item 3 is a clean and probably folklore lemma: the paper has the phrase "tables
  related by inversion", but this identity with the explicit row permutation c⁻¹·a
  and the conclusion δ_c = δ_{c⁻¹} across the family we wrote and proved ourselves.
- Item 4: δ < δ₁ occurs in c-differential theory; not a sensation on its own, but
  the pair {6D,6E} as the global minimum is concrete.

**Verdict, no hype.** This is "short note / independent verification with a small
structural observation", not a breakthrough. The lemma is a useful brick: it halves
the multiplier space worth searching in attacks (one representative per {c, c⁻¹}).

## Where this led
This pass led to the log-vs-exp finding (`docs/log_vs_exp_finding.md`): the
extreme δ_c of π is the logarithm resonance, and the whole spectrum is a
modular-addition differential.
