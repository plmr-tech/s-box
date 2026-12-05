"""Controlled experiment: the extended-differential explosion and the field.

We compute max_c delta_c for each S-box in several multiplication fields, for two
independently designed S-boxes:
  - Kuznyechik pi  — hidden field 0x11D (TKlog), cipher field 0x1C3;
  - BelT H         — hidden field 0x163 (exponential).

The result (see docs/log_vs_exp_finding.md) is that pi (logarithmic) is large in
every field, with its own hidden field the largest, while H (exponential) stays
flat everywhere — the operative property is log vs exp, not the field itself.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from dilithium.sbox import PI          # noqa: E402
from dilithium.belt_sbox import H      # noqa: E402

N = 256

# candidate irreducible polynomials (low 9 bits), with labels
FIELDS = {
    0x11B: "0x11B (AES)",
    0x11D: "0x11D (pi hidden field)",
    0x163: "0x163 (BelT H hidden field)",
    0x1C3: "0x1C3 (Kuznyechik cipher field)",
}


def make_mul(mod):
    def fmul(a, b):
        r = 0
        while b:
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a & 0x100:
                a ^= mod
        return r & 0xFF
    return fmul


def max_delta_c(S, mod):
    Sm = bytes(S)
    fmul = make_mul(mod)
    overall = 0
    for c in range(2, N):              # c=1 is the ordinary DDT, skip
        cx = [fmul(c, x) for x in range(N)]
        best = 0
        for a in range(N):
            counts = [0] * N
            for x in range(N):
                counts[Sm[cx[x] ^ a] ^ Sm[x]] += 1
            m = max(counts)
            if m > best:
                best = m
        if best > overall:
            overall = best
    return overall


def main():
    print("max_c delta_c (c=2..255) for each S-box in different multiplication fields")
    print("=" * 70)
    sboxes = [("pi Kuznyechik (hidden 0x11D)", list(PI), 0x11D),
              ("H BelT        (hidden 0x163)", list(H), 0x163)]

    header = "S-box \\ field".ljust(30) + "".join(
        f"{FIELDS[m].split()[0]:>8}" for m in FIELDS)
    print(header)
    results = {}
    for name, S, hidden in sboxes:
        row = name.ljust(30)
        for mod in FIELDS:
            v = max_delta_c(S, mod)
            results[(name, mod)] = v
            mark = "*" if mod == hidden else " "
            row += f"{str(v)+mark:>8}"
        print(row)
    print("\n(* = the S-box's own hidden field)")

    print("\nInterpretation:")
    for name, S, hidden in sboxes:
        own = results[(name, hidden)]
        others = [results[(name, m)] for m in FIELDS if m != hidden]
        print(f"  {name.strip()}: own field max delta_c = {own}, "
              f"other fields = {others}")

    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "crossfield_matrix.txt")
    with open(path, "w", encoding="utf-8") as f:
        for (name, mod), v in results.items():
            f.write(f"{name} | field 0x{mod:X} | max_delta_c={v}\n")
    print(f"\n[saved to results/crossfield_matrix.txt]")


if __name__ == "__main__":
    main()
