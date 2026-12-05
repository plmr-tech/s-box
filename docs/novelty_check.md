# Novelty check (2026-12-05)

We checked three of our claims against the literature: web search + a direct read
of the nearest neighbour (arXiv:2507.02181, the 2025 paper).

## Our claims
1. **Bridge:** the extended differential of a logarithmic S-box ≡ the differential
   of cyclic modular addition (δ_{g^k}(log) = A(k), values 2ʲ/2ʲ−1).
2. **Full spectrum** of the extended differential of the log construction (not
   just 3 points).
3. **BelT:** its H is exponential ⇒ extended-differential immune; the log↔exp
   dichotomy explains π (weak) vs H (immune) on two standards.

## What the search showed
- Web search (several queries, extended mode): c-differential work targets POWER
  functions; logarithmic / "pseudo-exponential" permutations are not treated in
  the c-differential context. No log↔addition bridge found. No value of BelT's
  c-differential uniformity or any "immunity" statement anywhere.
- Direct grep of the 2025 paper text (nearest neighbour):
  - `lipmaa`=0, `moriai`=0, `modular addition`=0, `carry`=0, `zech`=0;
  - `full spectrum`=0, `all c`=0; only the values 64/33/21 (3 points) are given;
  - `belt`=1 (in passing, no analysis);
  - "addition" appears only as "key additions" / linear-layer XOR, NOT modular
    addition. Their explanation is cross-field transfer + pseudo-exponential
    structure — a different frame from our bridge to the addition differential.

## Verdict (cautious)
Our three claims are absent from the literature we searched and from the nearest
neighbour. Encouraging, with caveats:
- "π is weak under the extended differential" is NOT ours (it is the 2025 paper);
  ours is the framing (the bridge to addition), the full spectrum, and the BelT
  contrast;
- "not found" ≠ "definitely new": the c-differential literature is large, and the
  log↔addition idea is natural enough to be folklore in ARX circles; a full
  novelty assessment is a reviewer's / expert's job, not six searches;
- the 2025 paper is an arXiv preprint (peer-review status unknown).

## Recommendation
The novelty looks sufficient to write a SHORT NOTE and post a preprint (with an
honest split: what is from the 2025 paper, what is ours). This is the move "toward
the goal": an unpublished result is not yet a result.
