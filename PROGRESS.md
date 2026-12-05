# Progress log

Format: what was done, what the numbers showed, what is next. Kept honest.

## 2026-12-05 — single long session

### Stage 1 — Kuznyechik implementation — DONE
- Project layout, git, README, PLAN.
- GF(2⁸) (modulus 0x1C3), π and π⁻¹, X/S/L (via R¹⁶), key schedule, encrypt/decrypt.
- Found and fixed my own ordering bug in decryption (RFC §4.5.2 text vs the §5.6
  worked example disagree; the example is authoritative: L⁻¹ then S⁻¹).
- `tests/test_rfc7801.py`: all 7 RFC 7801 vectors pass byte for byte.

### Stage 2 — S-box analysis — DONE
- `analysis/sbox_structure.py`: π has DDT max 8, linearity 56, degree 7, 0 fixed
  points; none of 300 random permutations reach those → π is deliberately built.
  Our nonlinearity (100) matches the literature.
- `analysis/tklog_reproduce.py`: π rebuilt from Perrin's TKlog construction,
  256/256 match (`tests/test_tklog.py`). Hidden field 0x11D ≠ cipher field 0x1C3.

### Stage 3 — research
- Path A (why δ₂ = 64): mechanism is the cross-field "disagreement rank" — the
  central theorem of the 2025 paper, independently rediscovered, not new.
- BCT of π: honest negative result (`docs/bct_notes.md`).
- New target BelT: H cross-checked and rebuilt from the exponential
  (`analysis/belt_exp_reproduce.py`, `tests/test_belt.py`).
- **Finding** (`docs/log_vs_exp_finding.md`): at equal ordinary DDT = 8, the
  extended differential gives δ_c ≈ 127 (at c = g) for logarithmic S-boxes and
  ≈ 10 for exponential ones. Explains π (log) weak vs BelT H (exp) immune.
  Mechanism: for a log, L(g·x) = L(x) + 1.
- `analysis/log_spectrum_theory.py`: δ_{g^k}(log) = A(k) = the differential of
  cyclic modular addition; values are 2ʲ or 2ʲ − 1 (Lipmaa–Moriai).
- `docs/closed_form_A.md`: structure theorem + closed-form maximum
  (2ⁿ⁻¹ − 1, maximisers = {k or M−k a power of two}), proved via base case +
  rotation symmetry + the inversion lemma δ_c = δ_{c⁻¹}.
- `docs/novelty_check.md`: web search + direct grep of the 2025 paper; none of
  our three claims appear there. Cautious verdict: enough for a short note.

### Stage 4 — write-up and publication
- `paper/main.tex`: preprint with an honest split of contributions.
- Public repo https://github.com/plmr-tech/s-box, MIT license, CI (tests + PDF).
- Next (needs the author's accounts): post to arXiv / IACR ePrint.

### Honest assessment
A coherent, by-all-checks-new, partly rigorously-proved result stands on a
verified foundation. The core "π is extended-differentially weak" is from the
2025 paper; ours is the modular-addition framing, the spectrum/maximum theorems,
and the BelT counterexample. No cipher is broken. Final novelty is for expert
review.
