# Stage 3C: BCT of π — an honest negative result

Scripts: `analysis/bct.py`, `analysis/bct_structure.py`.
Data: `results/bct_summary.txt`, `results/bct_structure.txt`.

## Question
Does the "field mismatch" (0x1C3 vs 0x11D) that governs the DIFFERENTIALS of π
also imprint on the Boomerang Connectivity Table (BCT)?

## What we computed
- **Boomerang uniformity of π = 16** (exactly 2× the differential uniformity 8).
  The maximum is reached in 9 cells (a,b).
- The BCT distribution is smooth: values 0, 2, 4, …, 16 with a fast-decaying tail.

## Hypotheses tested — all missed
For the 9 maximal cells (a,b):
- no simple invariant is constant: not logC(b)−logC(a), not logH(b)−logH(a), not
  a⊕b, not logC(a)+logC(b), not a·b (all give 9 distinct values);
- the solution sets x are **not** affine subspaces over F₂ (in the differential
  case they were);
- the BCT is **not symmetric**: the transposed cells (b,a) have values 0–4;
- the a of the maximal cells have DDT row-max 6 (8 of 9), i.e. these are NOT the
  differentially-worst directions.

## Conclusion (honest, negative)
The hidden field structure that so transparently governs π's differential
behaviour (and which the 2025 paper exploits) does **not** show up in the
boomerang table under natural field-based invariants. The boomerang uniformity 16
is itself probably already known and is not obviously tied to TKlog.

This is a legitimate negative result (the structure is differential-specific), but
not a "finding": there is no new positive statement here.

## What it says about strategy
Two Stage-3 passes (extended differential and BCT) show a pattern: on Kuznyechik
we either rediscover known theorems or hit zeros. The cipher is densely studied.
To find something NEW one needs either a new technique/question not yet applied to
it, or a less-studied target — random probing converges to "known or zero". (This
is what sent us to BelT, where the log-vs-exp finding appeared.)
