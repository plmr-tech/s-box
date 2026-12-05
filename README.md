# s-box 🔐

[![CI](https://github.com/plmr-tech/s-box/actions/workflows/ci.yml/badge.svg)](https://github.com/plmr-tech/s-box/actions/workflows/ci.yml)

The extended differential of a **logarithmic** S-box is the differential of **modular addition**.

So Kuznyechik `π` (log) is weak. 📉

BelT `H` (exp) is immune. 🛡️

Both look identical to ordinary differential cryptanalysis.

---

## 🧩 The result

For `L(x) = log_g(x)`:

```
δ_{g^k}(L) = A(k) = max_b #{ t : ((t+k) mod M) ⊕ t = b },   M = 2ⁿ − 1
```

🔹 Every value is `2ʲ` or `2ʲ − 1`. (Lipmaa–Moriai signature.)

🔹 Max is `2ⁿ⁻¹ − 1`, exactly when `k` or `M − k` is a power of two.

🔹 Proved by 3 symmetries — base case, rotation `A(2k)=A(k)`, inversion `A(k)=A(M−k)`.

The log linearises input multiplication into addition. 🔁

The exp does not. ❌

That is the whole story.

📄 Preprint: [`paper/main.tex`](paper/main.tex)

📝 Write-ups: [`docs/log_vs_exp_finding.md`](docs/log_vs_exp_finding.md) · [`docs/closed_form_A.md`](docs/closed_form_A.md)

🔎 Novelty check: [`docs/novelty_check.md`](docs/novelty_check.md)

---

## 🔍 Bonus: a reverse-engineering signal

Scan every GF(2⁸) field for the one that makes the extended differential explode.

For Kuznyechik `π` it pinpoints the hidden field `0x11D` and the generator `0x02`. 🎯

From the lookup table alone. In ~6 seconds. No decomposition search.

Catches the Streebog/Kuznyechik shape (log → linear). Not exp, not input-wrapped. ⚠️

Specific, not just sensitive: AES, the bare inverse, and random S-boxes stay flat. 🚫🎭

📝 [`docs/detector.md`](docs/detector.md)

---

## 🚫 A design criterion (no-go)

Don't build an S-box as a discrete logarithm. Ever.

Up to an output-affine map and an input XOR, its extended-differential uniformity is `2ⁿ⁻¹−1` — catastrophic. 💥

Proved invariant under those wrappers; broken only by a full input-linear mask. 🔒

So "is my S-box a disguised logarithm?" becomes a concrete, checkable question.

📝 [`docs/criterion.md`](docs/criterion.md)

---

## ⚖️ Honest scope

The extended-differential tool and π's weakness are from Stănică–Dutta–Mandal (arXiv:2507.02181).

The TKlog / exponential decompositions are from Perrin–Udovenko.

Ours: the bridge to modular addition, the spectrum + maximum theorems, and the BelT counterexample.

No cipher is broken here. 🙅

BelT is immune; for Kuznyechik we only re-explain a known weakness.

---

## ✅ Verified foundation

🔹 Kuznyechik (GOST R 34.12-2015) from scratch — passes every RFC 7801 vector.

🔹 `π` and BelT `H` rebuilt from their algebraic cores, bit for bit.

🔹 Full `δ_c` spectrum, the lemma `δ_c = δ_{c⁻¹}`, the log↔exp dichotomy.

---

## 🚀 Run it

```bash
pip install pytest
pytest -q tests/                          # RFC 7801 vectors + theorems
python -I analysis/log_vs_exp.py          # pure log → 127, pure exp → ~10
python -I analysis/log_spectrum_theory.py # δ_{g^k}(log) = A(k)
```

---

## 📂 Layout

```
src/sbox/     cipher + S-box implementations
analysis/     the analysis scripts
tests/        reproducibility + theorem tests (CI)
docs/         write-ups of each finding
paper/        the preprint
```

Third-party standards, RFCs and papers are not redistributed — see [`SOURCES.md`](SOURCES.md).

---

## 📜 License

Code under [MIT](LICENSE).

🤖 Built with [Claude Code](https://claude.com/claude-code).
