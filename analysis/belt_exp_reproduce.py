"""Reconstruct the BelT S-box H from its exponential construction.

Source: Perrin & Udovenko, "Exponential S-Boxes: a Link Between the S-Boxes of
BelT and Kuznyechik/Streebog", ToSC 2016(2), Appendix A (SAGE script). Rewritten
in pure Python and checked against the H table in src/dilithium/belt_sbox.py.

Construction: H = omega_H o exp_{lambda,10}, where
  - the field is GF(2^8) with modulus x^8+x^6+x^5+x+1 = 0x163;
  - the base is g = 0x4A; the "exponential" x->g^x with a zero inserted at index 10;
  - omega_H is an 8x8 F2-linear matrix gamma.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from dilithium.belt_sbox import H as H_OFFICIAL  # noqa: E402

BELT_MOD = 0x163      # x^8 + x^6 + x^5 + x + 1
G = 0x4A              # exponential base (from the paper's SAGE script)

# matrix gamma (omega_H) from Appendix A, by rows
GAMMA = [
    [1, 1, 1, 0, 1, 1, 1, 0],
    [1, 1, 0, 1, 1, 1, 0, 0],
    [1, 0, 1, 1, 1, 0, 0, 0],
    [0, 1, 1, 1, 0, 0, 0, 1],
    [1, 1, 1, 0, 0, 0, 1, 1],
    [1, 1, 0, 0, 0, 1, 1, 1],
    [1, 0, 0, 0, 1, 1, 1, 0],
    [0, 0, 0, 1, 1, 1, 0, 1],
]


def fmul(a, b, mod=BELT_MOD):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r & 0xFF


def applymat(x, mat=GAMMA):
    """Exactly like applymat in SAGE: vector [b7..b0], multiply over F2, reverse."""
    bits = [(x >> i) & 1 for i in range(8)][::-1]        # [b7,b6,...,b0]
    y = []
    for row in mat:
        y.append(sum(row[c] & bits[c] for c in range(8)) & 1)
    yr = y[::-1]
    return sum((1 << i) for i in range(8) if yr[i])


def belt_H():
    # exp: g^x for x=1..255 (255 values), then insert 0 at index 10
    pre = []
    val = 1
    for _ in range(1, 256):
        val = fmul(val, G)
        pre.append(val)          # pre[k] = g^(k+1)
    pre.insert(10, 0)            # length 256, pre[10]=0
    # the linear layer omega_H
    return [applymat(pre[x]) for x in range(256)]


def main():
    built = belt_H()
    official = list(H_OFFICIAL)
    match = built == official
    diffs = [x for x in range(256) if built[x] != official[x]]
    print("Reconstructing the BelT S-box H from the exponential construction")
    print(f"field GF(2^8)/0x{BELT_MOD:X}, base g=0x{G:02X}, 8x8 linear layer gamma")
    print(f"match with the official H table: {'YES, bit for bit' if match else 'NO'}")
    if not match:
        print(f"  mismatches: {len(diffs)} at positions {diffs[:8]}")
        for x in diffs[:4]:
            print(f"    x={x:02X}: built {built[x]:02X}, official {official[x]:02X}")
    else:
        print("  H is fully determined by an exponential in field 0x163 and a linear map.")
        print("  Like Kuznyechik, the BelT S-box has a hidden finite-field structure.")
    return 0 if match else 1


if __name__ == "__main__":
    sys.exit(main())
