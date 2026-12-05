# s-box — extended differentials of logarithmic S-boxes

[![CI](https://github.com/plmr-tech/s-box/actions/workflows/ci.yml/badge.svg)](https://github.com/plmr-tech/s-box/actions/workflows/ci.yml)

A symmetric-cryptography research project with an original result and fully
reproducible scripts.

## Main result

**The extended differential of a logarithmic S-box is the differential of
modular addition.** Concretely, for `L(x) = log_g(x)` with multiplication
taken in the field where the logarithm lives,

```
δ_{g^k}(L) = A(k) := max_b #{ t ∈ Z/M : ((t + k) mod M) ⊕ t = b },   M = 2ⁿ − 1.
```

Consequences:

- **Spectrum shape.** Every value is `2ʲ` or `2ʲ − 1` — the Lipmaa–Moriai
  signature of modular-addition differentials.
- **Closed-form maximum.** `max_k A(k) = 2ⁿ⁻¹ − 1`, attained *exactly* when
  `k` or `M − k` is a power of two. Proved from three symmetries: a base case,
  a rotation symmetry `A(2k) = A(k)`, and an inversion symmetry
  `A(k) = A(M − k)` (our lemma `δ_c = δ_{c⁻¹}`).
- **A clean dichotomy.** **Kuznyechik `π` is logarithmic (TKlog) → weak**
  under the extended differential (up to 120), while **BelT `H` is exponential
  → immune** (`δ_c ≤ 10` in every field tested), even though both descend from
  finite-field power maps. Ordinary differential cryptanalysis is blind to the
  difference: both are 8-uniform.

Preprint: [`paper/main.tex`](paper/main.tex).
Write-ups: [`docs/log_vs_exp_finding.md`](docs/log_vs_exp_finding.md),
[`docs/closed_form_A.md`](docs/closed_form_A.md).
Novelty check: [`docs/novelty_check.md`](docs/novelty_check.md).

> **Scope, honestly.** The extended-differential tool and the fact that `π` is
> weak under it are due to Stănică–Dutta–Mandal (arXiv:2507.02181). The
> TKlog / exponential decompositions are due to Perrin–Udovenko. **Ours** is
> the bridge to modular addition, the spectrum/maximum theorems, and the BelT
> counterexample. **No cipher is broken here**: BelT is immune, and for
> Kuznyechik we only re-explain a known weakness. A full novelty assessment is
> a job for expert review; arXiv:2507.02181 is itself a preprint.

> The folder name `dilithium` is a leftover working title and is unrelated to
> the post-quantum ML-DSA scheme.

## Foundation (reproduced and verified)

1. A from-scratch implementation of **Kuznyechik** (GOST R 34.12-2015) that
   passes every RFC 7801 test vector.
2. **Bit-for-bit reconstruction** of the Kuznyechik `π` (TKlog, Perrin) and the
   BelT `H` (exponential, Perrin–Udovenko) from their algebraic cores.
3. The full extended-differential spectrum, the inversion lemma
   `δ_c = δ_{c⁻¹}`, and the log ↔ exp dichotomy.

## Layout

```
s-box/
├── README.md              this file
├── PLAN.md                staged plan (followed strictly, changed deliberately)
├── PROGRESS.md            log of what was done and why
├── SOURCES.md             links to third-party material (not redistributed)
├── paper/main.tex         the preprint
├── src/dilithium/         cipher + S-box implementations
│   ├── gf.py              GF(2⁸) arithmetic (Kuznyechik field 0x1C3)
│   ├── sbox.py            Kuznyechik π and its inverse (RFC 7801)
│   ├── kuznyechik.py      X / S / L / key schedule / encrypt / decrypt
│   └── belt_sbox.py       BelT S-box H (cross-checked against two sources)
├── analysis/              the analysis scripts (see below)
├── tests/                 reproducibility + theorem tests (run in CI)
├── docs/                  write-ups of each finding
└── results/              numeric dumps the scripts produce
```

## Quick start

```bash
pip install pytest
pytest -q tests/                          # RFC 7801 vectors, reconstructions, theorems

python -I analysis/tklog_reproduce.py     # π rebuilt from TKlog, bit for bit
python -I analysis/belt_exp_reproduce.py  # BelT H rebuilt from the exponential, bit for bit
python -I analysis/log_vs_exp.py          # the dichotomy on pure log/exp cores
python -I analysis/robustness_sweep.py    # dichotomy across 16 fields + linear wrapping
python -I analysis/log_spectrum_theory.py # δ_{g^k}(log) = A(k) for all k
```

## Key scripts

| Script | What it shows |
|---|---|
| `analysis/tklog_reproduce.py` | `π` = TKlog(log in field 0x11D), 256/256 match |
| `analysis/belt_exp_reproduce.py` | `H` = linear ∘ exp (field 0x163), 256/256 match |
| `analysis/cdiff_spectrum.py` | full `δ_c` spectrum of `π`; confirms 64/33/21 of the 2025 paper |
| `analysis/verify_symmetry.py` | `∇_c(a,b) = ∇_{c⁻¹}(c⁻¹a, b)` for all `c` |
| `analysis/log_vs_exp.py` | pure log → 127, pure exp → ~10 (same ordinary DDT = 8) |
| `analysis/crossfield_matrix.py` | real `π` vs `H` across fields |
| `analysis/log_spectrum_theory.py` | `δ_{g^k}(log) = A(k)` = modular-addition differential |

## Reproducibility

Every numerical claim is backed by a script and a test; CI runs the suite and
builds the preprint PDF on every push. Third-party standards, RFCs, papers and
reference implementations are **not** redistributed here — see
[`SOURCES.md`](SOURCES.md) for links.

## License

Code under the [MIT License](LICENSE). Third-party material is not included.
