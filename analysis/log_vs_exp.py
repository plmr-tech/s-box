"""Decisive test of the mechanism: log S-boxes explode under the extended
differential, exponential ones do not.

Hypothesis (from the crossfield_matrix data): a huge extended-differential
uniformity delta_c is a property of LOGARITHMIC S-boxes (like Kuznyechik/Streebog
pi via TKlog), not exponential ones (like the BelT H). Reason: log turns input
multiplication c*x into addition of exponents, and the multiplicative differential
resonates with the structure; exp does not (the input is an integer exponent).

We test on PURE constructions in a single field, without linear wrappers:
  E(x) = g^x  (exp),   L(x) = log_g(x)  (log),   E(0)=L(0)=0.
If max_c delta_c(L) >> max_c delta_c(E), the mechanism is isolated.
"""
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

N = 256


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


def log_exp_tables(mod, g=0x02):
    fmul = make_mul(mod)
    exp = [0] * 256          # E(x)=g^x, E(0)=0
    log = [0] * 256          # L(x)=log_g(x), L(0)=0
    v = 1
    seen = {}
    for e in range(255):
        seen[v] = e
        v = fmul(v, g)
    assert len(seen) == 255, f"g=0x{g:02X} is not a generator of field 0x{mod:X}"
    for x in range(1, 256):
        exp[x] = pow_g(fmul, g, x)
        log[x] = seen[x]
    return exp, log


def pow_g(fmul, g, e):
    r = 1
    base = g
    while e:
        if e & 1:
            r = fmul(r, base)
        base = fmul(base, base)
        e >>= 1
    return r


def max_delta_c(S, mod):
    Sm = bytes(S)
    fmul = make_mul(mod)
    overall, arg = 0, None
    for c in range(2, N):
        cx = [fmul(c, x) for x in range(N)]
        for a in range(N):
            counts = [0] * N
            for x in range(N):
                counts[Sm[cx[x] ^ a] ^ Sm[x]] += 1
            m = max(counts)
            if m > overall:
                overall, arg = m, (c, a, counts.index(m))
    return overall, arg


def ddt_uniformity(S):
    best = 0
    for a in range(1, N):
        r = [0] * N
        for x in range(N):
            r[S[x] ^ S[x ^ a]] += 1
        best = max(best, max(r))
    return best


def main():
    print("Pure log/exp S-boxes: extended differential vs ordinary DDT")
    print("=" * 66)
    for mod in (0x11D, 0x163, 0x11B):
        g = 0x02
        try:
            exp, log = log_exp_tables(mod, g)
        except AssertionError:
            g = 0x03
            exp, log = log_exp_tables(mod, g)
        de, ae = max_delta_c(exp, mod)
        dl, al = max_delta_c(log, mod)
        print(f"\nfield 0x{mod:X}, generator g=0x{g:02X}:")
        print(f"  EXP  E(x)=g^x : ordinary DDT={ddt_uniformity(exp):3d}, "
              f"max_c delta_c = {de:3d}")
        print(f"  LOG  L(x)=log x: ordinary DDT={ddt_uniformity(log):3d}, "
              f"max_c delta_c = {dl:3d}   (at c=0x{al[0]:02X})")

    print("\nConclusion: if LOG's max_c delta_c is far larger than EXP's, the")
    print("mechanism is confirmed: the extended differential hits logarithmic")
    print("S-boxes. Kuznyechik pi is logarithmic, BelT H is exponential.")


if __name__ == "__main__":
    main()
