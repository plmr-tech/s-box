"""Design criterion: the log weakness survives output wrappers, dies under input-linear.

Fast checks via the a=0 slice in the log's field 0x11D (input-XOR full invariance
is the slower check in analysis/criterion_full.py). The a=0 slice already shows:
output XOR-const and output-linear keep delta=127; an input invertible-linear map
destroys it.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))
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


def a0_delta(S):
    Sm = bytes(S)
    best = 0
    for c in range(2, N):
        cx = CX[c]
        cnt = [0] * N
        for x in range(N):
            cnt[Sm[cx[x]] ^ Sm[x]] += 1
        best = max(best, max(cnt))
    return best


def _rand_linear(seed):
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


def test_output_wrappers_preserve_weakness():
    L = pure_log(MOD, 0x02)
    out_lin = _rand_linear(7)
    assert a0_delta(L) == 127
    assert a0_delta([L[x] ^ 0x5A for x in range(N)]) == 127            # output XOR
    assert a0_delta([out_lin(L[x]) for x in range(N)]) == 127          # output linear
    assert a0_delta([out_lin(L[x]) ^ 0x5A for x in range(N)]) == 127   # output affine


def test_input_linear_destroys_weakness():
    L = pure_log(MOD, 0x02)
    in_lin = _rand_linear(11)
    assert a0_delta([L[in_lin(x)] for x in range(N)]) < 20


if __name__ == "__main__":
    test_output_wrappers_preserve_weakness()
    print("OK  output XOR/linear/affine keep delta=127")
    test_input_linear_destroys_weakness()
    print("OK  input invertible-linear destroys the weakness")
