"""Numerical check of the exact table identity (not just the maxima):

    nabla_c(a,b) = nabla_{c^{-1}}(c^{-1}*a, b)   for all a,b and all c != 0,

from which delta_c = delta_{c^{-1}} follows immediately. Proof by the substitution
x -> c^{-1} x (detailed in docs/cdiff_notes.md). Here we confirm it for all c on
the full tables.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from dilithium.sbox import PI       # noqa: E402
from dilithium.gf import gf_mul     # cipher field 0x1C3

N = 256
PIm = bytes(PI)


def nabla_table(c: int):
    """Full table nabla_c(a,b), size 256x256 (list of lists)."""
    cx = [gf_mul(c, x) for x in range(N)]
    T = [[0] * N for _ in range(N)]
    for a in range(N):
        Ta = T[a]
        for x in range(N):
            Ta[PIm[cx[x] ^ a] ^ PIm[x]] += 1
    return T


def cipher_inverse():
    exp = [0] * 255
    log = [None] * 256
    v = 1
    for e in range(255):
        exp[e] = v
        log[v] = e
        v = gf_mul(v, 0x02)
    inv = [0] * N
    for c in range(1, N):
        inv[c] = exp[(255 - log[c]) % 255]
    return inv


def main():
    inv = cipher_inverse()
    print("Checking the identity nabla_c(a,b) = nabla_{c^{-1}}(c^{-1}a, b) for all c...")
    bad = 0
    checked = 0
    for c in range(2, N):              # c=1 is trivial
        ci = inv[c]
        Tc = nabla_table(c)
        Tci = nabla_table(ci)
        # c^{-1}*a is a permutation of the rows
        for a in range(N):
            ra = gf_mul(ci, a)
            if Tc[a] != Tci[ra]:
                bad += 1
                break
        checked += 1
    if bad == 0:
        print(f"    the identity HOLDS for all {checked} values of c (c=2..255).")
        print("    => delta_c = delta_{c^{-1}} is proved and numerically confirmed.")
    else:
        print(f"    VIOLATED for {bad} values of c — the proof is wrong, investigate.")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
