"""Structure of the maximal BCT cells: is there a hidden-field trace in the boomerang?

For each of the 9 cells (a,b) with BCT=16 we find the set of x-solutions and look at:
  - the logarithms of a,b in the cipher field 0x1C3 and the hidden field 0x11D;
  - whether the solutions form an affine subspace over F2 (as in the differential case);
  - whether log differences are constant on the solutions (a sign of cross-field coupling).
"""
import os
import sys
import math

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from dilithium.sbox import PI, PI_INV            # noqa: E402
from dilithium.gf import gf_mul                  # cipher field 0x1C3
from tklog_reproduce import LOG as LOG_H         # hidden field 0x11D

N = 256
P = bytes(PI)
Pi = bytes(PI_INV)

MAXCELLS = [(0x01, 0x2C), (0x06, 0x89), (0x26, 0xDB), (0x73, 0xE0),
            (0x8B, 0xD8), (0x8F, 0x21), (0xBF, 0x06), (0xC1, 0xE8), (0xC7, 0x66)]


def clog_tables():
    exp = [0] * 255
    log = [None] * 256
    v = 1
    for e in range(255):
        exp[e] = v
        log[v] = e
        v = gf_mul(v, 0x02)
    return log
CLOG = clog_tables()


def bct_solutions(a, b):
    return [x for x in range(N)
            if Pi[P[x] ^ b] ^ Pi[P[x ^ a] ^ b] == a]


def affine_dim(S):
    s0 = S[0]
    V = sorted(set(v ^ s0 for v in S))
    setV = set(V)
    if 0 not in setV:
        return None
    for p in V:
        for q in V:
            if p ^ q not in setV:
                return None
    return round(math.log2(len(setV)))


def main():
    print("Structure of the 9 maximal BCT cells (value 16):\n")
    print(" a  / b   logC(a) logC(b) logH(a) logH(b)  |S| affine? a^b  logC(a^b)")
    for a, b in MAXCELLS:
        S = bct_solutions(a, b)
        dim = affine_dim(S)
        affine = f"2^{dim}" if dim is not None else "no"
        print(f" {a:02X} / {b:02X}   {CLOG[a]:4d}   {CLOG[b]:4d}   "
              f"{LOG_H[a]:4d}   {LOG_H[b]:4d}   {len(S):3d}  {affine:>5}  "
              f"{a^b:02X}   {CLOG[a^b]:4d}")

    print("\nTesting hypotheses about invariants of the maximal cells:")
    for name, fn in [
        ("logC(b)-logC(a) mod255", lambda a, b: (CLOG[b]-CLOG[a]) % 255),
        ("logH(b)-logH(a) mod255", lambda a, b: (LOG_H[b]-LOG_H[a]) % 255),
        ("a^b", lambda a, b: a ^ b),
        ("logC(a)+logC(b) mod255", lambda a, b: (CLOG[a]+CLOG[b]) % 255),
        ("gf_mul(a,b) in 0x1C3", lambda a, b: gf_mul(a, b)),
    ]:
        vals = {fn(a, b) for a, b in MAXCELLS}
        flag = "CONSTANT" if len(vals) == 1 else f"{len(vals)} distinct"
        print(f"   {name:28s}: {flag}  {sorted(vals) if len(vals)<=9 else ''}")

    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "bct_structure.txt")
    with open(path, "w", encoding="utf-8") as f:
        for a, b in MAXCELLS:
            S = bct_solutions(a, b)
            f.write(f"{a:02X}/{b:02X} |S|={len(S)} S={[f'{x:02X}' for x in S]}\n")
    print(f"\n[saved to results/bct_structure.txt]")


if __name__ == "__main__":
    main()
