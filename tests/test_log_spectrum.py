"""Theorem: the full log spectrum = the A(k) spectrum (modular-addition differential)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))
from log_spectrum_theory import log_table, delta_c_full, A, make_mul, pow_g


def test_log_spectrum_equals_addition_differential():
    mod, g = 0x11D, 0x02
    L = log_table(mod, g)
    fmul = make_mul(mod)
    for k in range(1, 255):
        c = pow_g(fmul, g, k)
        assert delta_c_full(L, c, mod) == A(k), f"k={k}: delta_c != A(k)"


def test_values_are_powers_of_two_shape():
    """All delta_c of the log are of the form 2^j or 2^j-1."""
    allowed = set()
    for j in range(1, 8):
        allowed.add(2**j); allowed.add(2**j - 1)
    for k in range(1, 255):
        v = A(k)
        assert v in allowed, f"k={k}: A(k)={v} is neither 2^j nor 2^j-1"


if __name__ == "__main__":
    test_log_spectrum_equals_addition_differential()
    test_values_are_powers_of_two_shape()
    print("OK  log spectrum = addition differential; values of the form 2^j / 2^j-1")
