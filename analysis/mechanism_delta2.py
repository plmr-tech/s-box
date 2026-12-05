"""Mechanism of delta_2=64: the cross-field disagreement operator M_C xor M_H (rank 1),
a* = XOR of the field moduli, and halving of the 128-coset. See docs/why_delta2_is_64.md.

NOTE: this reproduces the main result of the 2025 paper (disagreement rank), not a
new result. The script is a check of understanding.
"""
import os, sys
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from dilithium.sbox import PI
from dilithium.gf import gf_mul            # cipher field 0x1C3
from tklog_reproduce import LOG as LOG_H   # hidden field 0x11D

N = 256; PIm = bytes(PI)
MOD_C, MOD_H = 0x1C3, 0x11D

def mul(a, b, mod):
    r = 0
    while b:
        if b & 1: r ^= a
        b >>= 1; a <<= 1
        if a & 0x100: a ^= mod
    return r & 0xFF

def disagreement_cols(c):
    return [mul(c, 1 << i, MOD_C) ^ mul(c, 1 << i, MOD_H) for i in range(8)]

def apply_op(cols, x):
    r = 0
    for i in range(8):
        if (x >> i) & 1: r ^= cols[i]
    return r

def report():
    import math
    print("a* = modulus_C XOR modulus_H =",
          f"0x{(MOD_C & 0xFF) ^ (MOD_H & 0xFF):02X}",
          "(expected 0xDE)")
    assert (MOD_C & 0xFF) ^ (MOD_H & 0xFF) == 0xDE
    # (M_C xor M_H)(x) == bit7(x)*0xDE
    assert all(apply_op(disagreement_cols(2), x) == (0xDE if (x >> 7) & 1 else 0)
               for x in range(N))
    print("(M_C xor M_H)(x) = bit7(x)*0xDE for all x: OK (rank 1)")
    # relation of rank and delta for generator powers
    a, b = 0xDE, 0x12
    S = [x for x in range(N) if PIm[gf_mul(2, x) ^ a] ^ PIm[x] == b]
    assert len(S) == 64 and all(x >= 0x80 for x in S)
    assert all((LOG_H[gf_mul(2, x) ^ a] - LOG_H[x]) % 255 == 1 for x in S)
    print(f"64 solutions subset of coset {{bit7=1}} (128), on them 2(x)_C xor a = 2(x)_H: OK")
    for c in (2, 4, 8):
        ker = [x for x in range(N) if apply_op(disagreement_cols(c), x) == 0]
        print(f"  c=0x{c:02X}: dim ker (M_C xor M_H) = {round(math.log2(len(ker)))}")

if __name__ == "__main__":
    report()
    print("\nMechanism check passed. (This is the 2025 paper's result, not ours.)")
