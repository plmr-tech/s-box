# A design criterion: avoid logarithmic S-boxes

Scripts: `analysis/criterion_full.py` (invariance in the hidden field),
`analysis/criterion_robustness.py` (detector robustness).

## The criterion
An (n,n) S-box that equals a discrete logarithm **up to an output affine map and
an input translation** has extended-differential uniformity `2ⁿ⁻¹ − 1`
(catastrophic, ≈ N/2), regardless of field or generator. Avoid such S-boxes
wherever multiplicative / commutative differential cryptanalysis is in scope.

This turns the finding from "π is weird" into a general, actionable design rule
plus a cheap test (the field-scan detector).

## Invariance (why the wrappers do not help)

**Proposition.** For a logarithmic `L`, input translation `T_e(x)=x⊕e`, and output
affine `A(y)=M(y)⊕d` (M invertible linear), the S-box `A∘L∘T_e` has the same
extended-differential uniformity `δ*` as `L`.

**Proof.** In `S(c·x⊕a) ⊕ S(x)` the output constant `d` cancels and the linear
`M` factors out, so the output-difference multiset is the `M`-image of
`L∘T_e`'s — multiplicities preserved. For `L∘T_e`, substitute `y=x⊕e`:
`L(c·y ⊕ (c·e⊕a)) ⊕ L(y)` — `L`'s table with `a ↦ c·e⊕a`, a bijection per `c`.
So `δ*` is unchanged. ∎

## Verified (field 0x11D, n=8, δ*=127)

| wrapper | δ* | invariant? |
|---|---|---|
| bare log L | 127 | — |
| output XOR constant | 127 | yes |
| input XOR constant | 127 | yes |
| output invertible-linear | 127 | yes |
| output affine (linear+const) | 127 | yes |
| input XOR + output linear | 127 | yes |
| **input invertible-linear** | **10** | **no (destroyed)** |

Only a general input invertible-linear map hides the weakness — and it does not
commute with field multiplication, so the resonance disappears. That is also the
one mask the field-scan detector cannot see through (it would need searching the
~2⁶² invertible 8×8 linear maps).

## Consequence
- Streebog/Kuznyechik `π` = logarithm + output-linear → in the forbidden class,
  hence weak; the detector recovers its field and generator.
- BelT `H` = exponential → not of this form → immune.
- For designers: "is my S-box a disguised logarithm?" is now a concrete,
  checkable question, not a vague worry.
