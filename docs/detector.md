# A reverse-engineering signal: detecting a hidden log S-box by a field scan

Script: `analysis/field_scan.py`.

## Idea
A logarithmic S-box explodes under the extended differential only in the field
where its logarithm lives. So, given only the lookup table, scan every GF(2^8)
field and look for the field that makes max_c delta_c blow up. That field, and
the peak c, reveal the hidden field and the generator.

Detector (cheap a=0 slice): `D_field(S) = max_c max_b #{x: S(c*x) XOR S(x) = b}`,
with `c*x` in each candidate field. Scan all 30 irreducible degree-8 fields.

## Result (from the table alone, ~6 s)

| S-box | top field | detector | gap to 2nd | verdict |
|---|---|---|---|---|
| Kuznyechik pi | **0x11D** | 120 | 62 | LOG; field 0x11D, generator c*=0x02 |
| BelT H | 0x1F9 | 8 | 0 | flat — not caught |
| pure log (0x11D) | 0x11D | 127 | 59 | LOG (control) |
| pure exp (0x11D) | — | 10 | 0 | flat (control) |

For pi the scan recovers all three at once: that it is log-structured, its hidden
field 0x11D, and the generator 0x02 — with a huge gap (62) to the next field. No
decomposition search; just the extended differential.

## What it catches, and what it does not (honest)

The detector assumes the logarithm is applied to the input, then wrapped by a
linear map on the OUTPUT — the Streebog/Kuznyechik `pi` shape (log then linear).
Output-side linear wrapping preserves the resonance, so pi is caught cleanly.

It does NOT catch:
- exponential S-boxes (BelT H): the input is an integer exponent, no resonance;
- input-side linear wrapping: `H^{-1} = log ∘ linear` is flat too, because a
  linear map before the log does not commute with field multiplication;
- `pi^{-1}` (= exp shape): flat, as expected.

Extending to input-wrapped logs would require searching the 8x8 invertible linear
group (~2^62), which brute force cannot do. So this is a signal for the
output-wrapped-log shape, not a universal test.

## Specificity: no false positives

`analysis/battery_scan.py` runs the detector on a battery of 8-bit S-boxes
generated from their definitions (no transcription risk):

| S-box | top field | D | gap | verdict |
|---|---|---|---|---|
| Kuznyechik/Streebog π | 0x11D | 120 | 62 | LOG → field 0x11D, g=0x02 |
| AES S-box | 0x1BD | 11 | 2 | flat |
| bare inverse x²⁵⁴ (0x11B) | 0x1BD | 11 | 2 | flat |
| random permutation | 0x169 | 10 | 1 | flat |
| pure log (0x11D) | 0x11D | 127 | 59 | LOG (control) |
| pure exp (0x11D) | — | 10 | 0 | flat (control) |

Only the log→linear shape (π, and Streebog which shares π) lights up, with a huge
margin. Independently designed S-boxes (AES, the bare inverse power map, a random
permutation) stay flat. So the signal is specific, not just sensitive.

## Statistical calibration (threshold + false-positive rate)

`analysis/battery_max.py` characterises the detector rigorously. Over 400 random
8-bit permutations the cross-field gap is: median 0, p99 = 2, **max = 3**. So a
gap `≥ 4` is the false-positive threshold — random permutations essentially never
reach it.

| S-box | top field | D | gap | verdict (threshold gap ≥ 4) |
|---|---|---|---|---|
| Kuznyechik/Streebog π | 0x11D | 120 | **62** | LOG → 0x11D, g=0x02 |
| pure log 0x11D | 0x11D | 127 | 59 | LOG |
| pure log 0x163 | 0x163 | 127 | 57 | LOG |
| BelT H | — | 8 | 0 | flat |
| pure exp 0x11D | — | 10 | 0 | flat |
| AES S-box | — | 11 | 2 | flat |
| bare inverse x²⁵⁴ | — | 11 | 2 | flat |

π's gap (62) is ~15× the threshold. No independently designed S-box in the
battery reaches it. The detector is specific with a characterised, ~0
false-positive rate — not just anecdotal.

Honest: no previously-unsuspected log S-box turned up (expected — the
finite-field-structured S-boxes in the open literature are π/Streebog and the
BelT family). Finding a new one would require scanning exotic/less-standard
S-box tables beyond the inverse-based mainstream.

## Hunt at scale: 52 real S-boxes

`analysis/hunt.py` runs the detector over the public "Big Fat SBox List"
(`8bit.yaml`): 52 distinct bijective 8-bit S-boxes from real ciphers. Result
(`results/hunt_52_sboxes.txt`): **only STREEBOG and KUZNYECHIK light up** (the
same π, gap 62, field 0x11D, g=0x02). All 50 others — AES, ARIA.S2, E2, ZUC.S0,
ZUC.S1, Zorro, Whirlpool, Twofish.P0/P1, Turing, … — are flat (gap ≤ 2). So on a
large real-world corpus the detector has zero false positives and flags only the
known family; no previously-unsuspected logarithmic S-box exists there.

## Why it matters
Perrin reverse-engineered `pi` via its LAT and algebraic decomposition. This is a
different, cheap, independent signal that pinpoints the same hidden field (0x11D)
and the generator directly from the extended differential — a new entry point for
recognising discrete-log S-boxes of the Streebog/Kuznyechik type.

Reproduce: `python -I analysis/field_scan.py`.
