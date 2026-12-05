"""Detector of hidden logarithmic structure in an S-box via a field scan.

Idea: for a logarithmic S-box the extended differential explodes only when the
multiplication c*x is taken in the field where the logarithm lives. So, given
only the S-box table, scan every GF(2^8) field: the field that makes
max_c delta_c explode reveals (a) that the S-box is log-structured and (b) its
hidden field; the peak c reveals the generator g.

We use the cheap a=0 slice as the detector:
    D_field(S) = max_c max_b #{ x : S(c*x) XOR S(x) = b },  c*x in that field.
(For the pure log and for pi the overall max is attained at a=0.)
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from sbox import PI, H  # noqa: E402

N = 256


def irreducible_degree8():
    """All irreducible degree-8 polynomials over GF(2), as 9-bit moduli."""
    def reduces_to_zero_poly_test(m):
        # m is irreducible over GF(2) iff x^(2^8) == x (mod m) and
        # gcd(x^(2^d) - x, m) == 1 for the maximal proper divisors d|8 (d=4).
        def polymulmod(a, b, mod):
            r = 0
            while b:
                if b & 1:
                    r ^= a
                b >>= 1
                a <<= 1
                if a & 0x100:
                    a ^= mod
            return r & 0xFF

        def xpow2k(k, mod):      # x^(2^k) mod m, as a byte
            r = 0x02             # x
            for _ in range(k):
                r = polymulmod(r, r, mod)
            return r

        def gcd_with_m(val_minus_x, mod):
            # polynomial gcd over GF(2) of (val_minus_x as <=8 deg poly) and m (deg 8)
            a, b = mod, val_minus_x
            while b:
                a, b = b, _polymod(a, b)
            return a

        x256 = xpow2k(8, m)
        if x256 != 0x02:                      # x^(2^8) must equal x
            return False
        x16 = xpow2k(4, m) ^ 0x02             # x^(2^4) - x
        return gcd_with_m(x16, m) == 1

    def _polymod(a, b):
        # remainder of a mod b, polynomials over GF(2) (a,b small ints)
        if b == 0:
            return a
        db = b.bit_length() - 1
        while a.bit_length() - 1 >= db and a:
            a ^= b << (a.bit_length() - 1 - db)
        return a

    out = []
    for m in range(0x101, 0x200, 2):          # bit8 set, constant term 1 (odd)
        if reduces_to_zero_poly_test(m):
            out.append(m)
    return out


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


def detector_a0(S, mod):
    """max over c of the a=0 slice; returns (value, c*)."""
    Sm = bytes(S)
    fmul = make_mul(mod)
    best = (0, 0)
    for c in range(2, N):
        counts = [0] * N
        for x in range(N):
            counts[Sm[fmul(c, x)] ^ Sm[x]] += 1
        m = max(counts)
        if m > best[0]:
            best = (m, c)
    return best


def pure_log(mod, g=0x02):
    fmul = make_mul(mod)
    log = [0] * N
    v = 1
    for e in range(255):
        log[v] = e
        v = fmul(v, g)
    return log


def pure_exp(mod, g=0x02):
    fmul = make_mul(mod)
    powers = []
    v = 1
    for _ in range(255):
        powers.append(v)
        v = fmul(v, g)
    exp = [0] * N
    for x in range(1, N):
        exp[x] = powers[x % 255]
    return exp


def main():
    fields = irreducible_degree8()
    print(f"irreducible GF(2^8) fields found: {len(fields)}")
    print("scanning... (detector = max_c of the a=0 slice, per field)\n")

    targets = [
        ("Kuznyechik pi", list(PI)),
        ("BelT H", list(H)),
        ("control: pure log in 0x11D", pure_log(0x11D)),
        ("control: pure exp in 0x11D", pure_exp(0x11D)),
    ]

    for name, S in targets:
        scores = []
        for mod in fields:
            val, c = detector_a0(S, mod)
            scores.append((val, mod, c))
        scores.sort(reverse=True)
        top = scores[0]
        second = scores[1]
        gap = top[0] - second[0]
        verdict = ("LOG-structured" if gap >= 8 else
                   "no clear log field (flat)")
        print(f"{name}:")
        print(f"   top field 0x{top[1]:X}: detector={top[0]} (c*=0x{top[2]:02X})")
        print(f"   2nd field 0x{second[1]:X}: detector={second[0]}   gap={gap}")
        print(f"   verdict: {verdict}")
        print()


if __name__ == "__main__":
    main()
