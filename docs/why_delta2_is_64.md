# Why δ₂ = 64: the mechanism, and an honest comparison with the 2025 paper

The maximum ∇_2(a,b) = 64 is attained at a = 0xDE, b = 0x12. Mechanism:

1. **Constant log difference.** For all 64 solutions x, logH(2x⊕a) − logH(x) = 1
   in the hidden field 0x11D. On them, 2⊗_C x ⊕ a = 2⊙_H x (left: multiply by 2
   in the cipher field 0x1C3; right: in the hidden field 0x11D).
2. **An F₂-linear cross-field condition.** M_C (×2 in 0x1C3) and M_H (×2 in 0x11D)
   are F₂-linear operators. Their difference is
   (M_C ⊕ M_H)(x) = bit₇(x) · 0xDE  (checked for all x), an operator of **rank 1**.
   The condition (M_C⊕M_H)x = a reduces to bit₇(x)=1 ⇒ a coset of 128 elements.
3. **A pretty fact about a.** The optimal difference
   a* = 0xDE = 0xC3 ⊕ 0x1D is the XOR of the low bytes of the two field moduli
   (0x1C3 and 0x11D). The "field mismatch" materialises as a single number.
4. **Halving.** On the 128-element coset the left S-box input is 2⊙_H x; by the
   TKlog structure π(2⊙_H x)⊕π(x) equals b on exactly half of them ⇒ 64.

Ranks for powers of two: c=2 → rank 1 (kernel 128, δ=64), c=4 → rank 2 (kernel
64, δ=33), c=8 → rank 3 (kernel 32, δ=13).

## Honest comparison: this is the paper's theorem, not ours

The 2025 abstract says plainly: "the disagreement rank between multiplication maps
in the hidden and Kuznyechik fields equals the degree of the multiplier
polynomial, yielding structural lower bounds 60, 30, 16."

"Disagreement rank between multiplication maps in the hidden and Kuznyechik
fields" is exactly our rank of M_C⊕M_H. So the central mechanism we rediscovered
overnight **is already the main structural result of the paper**. We reproduced
and instantiated it — a good check of understanding, but **not a new result**.

What is perhaps slightly more concrete than their statements (and still elementary
inside their frame):
- the explicit a* = modulus_C ⊕ modulus_H = 0xDE;
- the exact value 64 (their lower bound is 60) as "half of the 128-coset".

## Honest loose end
c=3 has the same disagreement rank 1 and a coset of 128, but δ=21, not 64. So the
simple "half the coset" story describes only generator-power multipliers (2,4,8,…);
for c=3 something weaker applies. The paper also gives 03 a separate (smaller)
bound of 16. No closed description of δ_c for arbitrary c follows from this picture.

## Conclusion, no illusions
Path A led straight into the centre of an already-published theorem. We
rediscovered and verified it — valuable as evidence of understanding and as
independent verification, but **no novelty here**. The genuinely-ours work came
later: the full spectrum δ_c, the lemma δ_c = δ_{c⁻¹}, and (above all) the
log-vs-exp finding.
