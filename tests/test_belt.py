"""Tests for BelT: reconstruction of H and the log-vs-exp separation."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))

from dilithium.belt_sbox import H              # noqa: E402
from belt_exp_reproduce import belt_H          # noqa: E402
from log_vs_exp import log_exp_tables, max_delta_c  # noqa: E402


def test_belt_sbox_is_permutation():
    assert sorted(H) == list(range(256))


def test_belt_exp_reconstruction():
    """BelT H is built from an exponential in field 0x163, bit for bit."""
    assert belt_H() == list(H)


def test_log_explodes_exp_flat():
    """In field 0x11D: the log S-box has delta_c=127, the exp S-box stays low."""
    exp, log = log_exp_tables(0x11D, 0x02)
    de, _ = max_delta_c(exp, 0x11D)
    dl, al = max_delta_c(log, 0x11D)
    assert de <= 12, f"exp delta_c unexpectedly large: {de}"
    assert dl == 127, f"expected log delta_c 127, got {dl}"
    assert al[0] == 0x02, "the explosion must be at c=g (the generator)"


def test_log_proposition_lower_bound():
    """nabla_g(0,1) = 2^{n-1}-1 for the pure log (n=8 -> 127), at c=g, a=0, b=1."""
    exp, log = log_exp_tables(0x11D, 0x02)
    def fmul(a, b, mod=0x11D):
        r = 0
        while b:
            if b & 1: r ^= a
            b >>= 1; a <<= 1
            if a & 0x100: a ^= mod
        return r & 0xFF
    cnt = [0]*256
    for x in range(256):
        cnt[log[fmul(2, x) ^ 0] ^ log[x]] += 1
    assert cnt[1] == 2**7 - 1 == 127
    assert max(cnt) == 127


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"OK  {name}")
    print("BelT and log-vs-exp tests pass.")
