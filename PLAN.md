# Project plan

Principle: proceed stage by stage; when we hit a wall or find a better route,
change the plan deliberately and record the change in `PROGRESS.md`. Honesty
over a nice-looking report: a dead end is called a dead end.

Realistic framing: stages 1–2 are almost certainly reachable and useful on their
own (skill + a reproduced result). Stage 3 is research: most attempts there yield
nothing new, and that is normal. "Fame" is a possible by-product of a genuine
result, not a goal to bend the work toward.

---

## Stage 1. A correct Kuznyechik implementation — DONE

- [x] Pull π, π⁻¹, the L coefficients, and the test vectors from RFC 7801.
- [x] `gf.py`, `sbox.py`, `kuznyechik.py` (X, S, L via R¹⁶, key schedule, E/D).
- [x] `tests/test_rfc7801.py`: every RFC 7801 vector passes byte for byte.

## Stage 2. Reproducing the S-box analysis — DONE

- [x] Basic properties of π (DDT max 8, linearity 56, degree 7) and comparison
      with random permutations: none of 300 randoms are as good.
- [x] TKlog reconstruction (Perrin 2019): π rebuilt from the construction,
      matches the official table bit for bit (`tests/test_tklog.py`).
- [x] Note with numbers and the "different fields" observation (`docs/sbox_findings.md`).

## Stage 3. Research — an own result

Several passes:
- Path A (why δ₂ = 64): rediscovered the "disagreement rank" — this is the
  theorem of the 2025 paper, not novelty.
- BCT of π: an honest negative result.
- New target BelT (STB 34.101.31): H reconstructed from the exponential.
- **Finding** (`docs/log_vs_exp_finding.md`): the extended differential splits
  logarithmic S-boxes (δ_c ≈ 127 at c = g) from exponential ones (≈ 10) at equal
  ordinary DDT = 8. Explains π (log) weak vs BelT H (exp) immune.
- Closed form of the maximum and the spectrum shape, proved by symmetries
  (`docs/closed_form_A.md`).
- Novelty check against the literature and the 2025 paper (`docs/novelty_check.md`).

## Stage 4. Write-up and publication — IN PROGRESS

- [x] LaTeX preprint (`paper/main.tex`), with an honest split of contributions.
- [x] Public repository + CI (tests + PDF build).
- [ ] Post the PDF to arXiv / IACR ePrint for community feedback (needs the
      author's accounts).

---

## Decisions and assumptions

- Language: Python 3 (readability over speed).
- Correctness reference: RFC 7801 (informative rendering of GOST R 34.12-2015).
- Kuznyechik field: GF(2⁸) mod x⁸+x⁷+x⁶+x+1 = 0x1C3.
- π hidden field (TKlog): 0x11D. BelT H hidden field (exponential): 0x163.
