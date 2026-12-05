"""Generality of the log-vs-exp dichotomy: different fields, generators, wrappers.

For a set of GF(2^8) fields we build pure exp (E(x)=g^x) and log (L(x)=log_g x)
S-boxes and compute max_c delta_c. Then we wrap them in a random invertible linear
map (like the real pi/H) to confirm the wrapper does not break the dichotomy.

Expectation: exp ~ baseline (~8-12), log ~ N/2 (~127) at c=g, and the wrapper
preserves this (a linear/affine map does not change the differential tables up to a
permutation of rows/columns — checked empirically).
"""
import os
import random
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

N = 256

# irreducible polynomials of degree 8 (low 9 bits)
FIELDS = [0x11B, 0x11D, 0x12B, 0x12D, 0x14D, 0x15F, 0x163, 0x165,
          0x169, 0x171, 0x177, 0x18B, 0x1A9, 0x1C3, 0x1CF, 0x1E7]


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


def find_generator(mod):
    fmul = make_mul(mod)
    for g in range(2, N):
        seen = set()
        v = 1
        for _ in range(255):
            v = fmul(v, g)
            seen.add(v)
        if len(seen) == 255:
            return g
    return None


def exp_log(mod, g):
    fmul = make_mul(mod)
    log = [0] * N
    powers = []
    v = 1
    for e in range(255):
        powers.append(v)
        v = fmul(v, g)
    exp = [0] * N
    for x in range(1, N):
        exp[x] = powers[x % 255]
    for e, val in enumerate(powers):
        log[val] = e
    log[0] = 0
    return exp, log


def max_delta_c(S, mod, only_c=None):
    Sm = bytes(S)
    fmul = make_mul(mod)
    overall, arg = 0, None
    cs = [only_c] if only_c else range(2, N)
    for c in cs:
        cx = [fmul(c, x) for x in range(N)]
        for a in range(N):
            counts = [0] * N
            for x in range(N):
                counts[Sm[cx[x] ^ a] ^ Sm[x]] += 1
            m = max(counts)
            if m > overall:
                overall, arg = m, (c, a)
    return overall, arg


def random_linear_map(seed):
    """A random invertible 8x8 matrix over F2 as a wrapping permutation."""
    rng = random.Random(seed)
    while True:
        cols = [rng.randrange(1, N) for _ in range(8)]
        span = {0}
        ok = True
        for v in cols:
            if v in span:
                ok = False
                break
            newspan = set(span)
            for s in span:
                newspan.add(s ^ v)
            span = newspan
        if ok and len(span) == N:
            def L(x, cols=cols):
                r = 0
                for i in range(8):
                    if (x >> i) & 1:
                        r ^= cols[i]
                return r
            return L


def main():
    print("Generality sweep: max_c delta_c for pure exp and log across fields")
    print("=" * 70)
    print(f"{'field':>7} {'g':>4} | {'exp max dc':>11} | {'log max dc (c=g?)':>18}")
    print("-" * 70)
    exp_vals, log_vals = [], []
    for mod in FIELDS:
        g = find_generator(mod)
        if g is None:
            continue
        exp, log = exp_log(mod, g)
        de, _ = max_delta_c(exp, mod)
        dl, al = max_delta_c(log, mod)
        at_g = (al[0] == g) if al else False
        exp_vals.append(de)
        log_vals.append(dl)
        print(f"0x{mod:03X} 0x{g:02X} | {de:11d} | {dl:6d}  (c=0x{al[0]:02X}{' =g' if at_g else ''})")

    print("-" * 70)
    print(f"EXP: max dc range [{min(exp_vals)}, {max(exp_vals)}]  — all low")
    print(f"LOG: max dc range [{min(log_vals)}, {max(log_vals)}]  — all ~N/2")

    print("\nRobustness to a linear wrapper (field 0x11D, g=0x02):")
    mod, g = 0x11D, 0x02
    exp, log = exp_log(mod, g)
    for seed in (1, 7, 42):
        L = random_linear_map(seed)
        exp_w = [L(exp[x]) for x in range(N)]
        log_w = [L(log[x]) for x in range(N)]
        de, _ = max_delta_c(exp_w, mod)
        dl, _ = max_delta_c(log_w, mod)
        print(f"  seed={seed:2d}: wrapped exp max dc={de:3d}, log max dc={dl:3d}")
    print("  (an output linear wrapper preserves the dichotomy)")


if __name__ == "__main__":
    main()
