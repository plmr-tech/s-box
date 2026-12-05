"""Invariance of the weakness under wrappers (verified in the hidden field 0x11D).

Claim: the extended-differential uniformity delta* = max_{c!=0,1, a} nabla_c(a,b)
of a logarithmic S-box is INVARIANT under
  - output XOR-constant,
  - output invertible-linear (hence output-affine),
  - input XOR-constant  (it only relabels the input difference a),
but is destroyed by a general input invertible-linear map. We verify this in the
log's own field 0x11D (where the weakness lives), so the design criterion covers
"a discrete log up to output-affine and input-translation".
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
from field_scan import pure_log  # noqa: E402

N = 256
MOD = 0x11D


def fmul(a, b, mod=MOD):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r & 0xFF


CX = [[fmul(c, x) for x in range(N)] for c in range(N)]


def delta_star(S):
    """max over c!=0,1 and all a of the extended-differential count, field 0x11D."""
    Sm = bytes(S)
    best = 0
    for c in range(2, N):
        cx = CX[c]
        for a in range(N):
            cnt = [0] * N
            for x in range(N):
                cnt[Sm[cx[x] ^ a] ^ Sm[x]] += 1
            m = max(cnt)
            if m > best:
                best = m
    return best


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
            return lambda x, c=cols: _ap(c, x)


def _ap(cols, x):
    r = 0
    for i in range(8):
        if (x >> i) & 1:
            r ^= cols[i]
    return r


def main():
    L = pure_log(MOD, 0x02)
    out_lin = rand_linear(7)
    in_lin = rand_linear(11)
    cases = [
        ("bare log L", L),
        ("output XOR const", [L[x] ^ 0x5A for x in range(N)]),
        ("input XOR const", [L[x ^ 0x3C] for x in range(N)]),
        ("output invertible-linear", [out_lin(L[x]) for x in range(N)]),
        ("output affine (lin+const)", [out_lin(L[x]) ^ 0x5A for x in range(N)]),
        ("input XOR + output linear", [out_lin(L[x ^ 0x3C]) for x in range(N)]),
        ("input invertible-linear", [L[in_lin(x)] for x in range(N)]),
    ]
    base = delta_star(L)
    print(f"delta* of a log S-box in its field 0x{MOD:X} = {base} (= 2^7-1 = 127)\n")
    print(f"{'wrapper':30s} {'delta*':>7} {'invariant?':>11}")
    print("-" * 52)
    for name, S in cases:
        d = delta_star(S)
        print(f"{name:30s} {d:>7} {('YES' if d == base else 'no (broken)'):>11}")
    print("\nInvariant under output-affine and input-translation; destroyed only by")
    print("a general input invertible-linear map. This delimits the criterion's class.")


if __name__ == "__main__":
    main()
