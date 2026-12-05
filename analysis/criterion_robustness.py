"""How much masking survives? Robustness of the log-detector to wrappers.

We take a pure logarithm L in field 0x11D and wrap it in various ways, then ask
whether the field-scan detector still fires (recovers field 0x11D, generator 0x02,
large gap). This delimits the exact class the design criterion covers:

  "an S-box that is a discrete log, up to the wrappers the detector survives,
   has extended-differential uniformity 2^{n-1}-1 and is detectable."
"""
import os
import random
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from field_scan import irreducible_degree8, detector_a0, pure_log  # noqa: E402

N = 256
FIELDS = irreducible_degree8()


def scan(S):
    sc = sorted(((detector_a0(S, m)[0], m, detector_a0(S, m)[1]) for m in FIELDS),
                reverse=True)
    return sc[0], sc[1]


def rand_linear(seed):
    rng = random.Random(seed)
    while True:
        cols = [rng.randrange(1, N) for _ in range(8)]
        span = {0}
        ok = True
        for v in cols:
            if v in span:
                ok = False
                break
            span = {s ^ w for s in span for w in (0, v)}
        if ok and len(span) == N:
            return lambda x, cols=cols: _apply(cols, x)


def _apply(cols, x):
    r = 0
    for i in range(8):
        if (x >> i) & 1:
            r ^= cols[i]
    return r


def verdict(S, expect_field=0x11D):
    top, second = scan(S)
    gap = top[0] - second[0]
    fired = gap >= 4 and top[1] == expect_field
    return fired, top, gap


def main():
    L = pure_log(0x11D, 0x02)
    Lout_lin = rand_linear(7)
    Lin_lin = rand_linear(11)

    cases = [
        ("bare log L", L),
        ("output XOR const (L^0x5A)", [L[x] ^ 0x5A for x in range(N)]),
        ("input XOR const (L[x^0x3C])", [L[x ^ 0x3C] for x in range(N)]),
        ("output invertible-linear", [Lout_lin(L[x]) for x in range(N)]),
        ("output affine (lin + const)", [Lout_lin(L[x]) ^ 0x5A for x in range(N)]),
        ("input XOR + output linear", [Lout_lin(L[x ^ 0x3C]) for x in range(N)]),
        ("input invertible-linear (hard)", [L[Lin_lin(x)] for x in range(N)]),
    ]

    print("Detector robustness (target field 0x11D, g=0x02):\n")
    print(f"{'wrapper':34s} {'fires?':>7} {'field':>8} {'D':>5} {'c':>5} {'gap':>5}")
    print("-" * 70)
    for name, S in cases:
        fired, top, gap = verdict(S)
        print(f"{name:34s} {('YES' if fired else 'no'):>7} "
              f"{('0x%X'%top[1]):>8} {top[0]:>5} {('0x%02X'%top[2]):>5} {gap:>5}")

    print("\nReading: output-linear/affine and input-XOR wrappers are survived")
    print("(fires, recovers 0x11D & g=0x02). Only a general input invertible-linear")
    print("map defeats it (would need searching the 8x8 linear group).")


if __name__ == "__main__":
    main()
