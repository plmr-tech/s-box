"""ARX structure: A(k) is constant on cyclotomic cosets (rotation classes)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))
from arx_bridge import A, cyclotomic_cosets


def test_A_constant_on_cyclotomic_cosets():
    for n in (4, 5, 6, 8):
        for orbit in cyclotomic_cosets(n):
            vals = {A(k, n) for k in orbit}
            assert len(vals) == 1, (n, orbit, vals)


def test_coset_count_n8():
    assert len(cyclotomic_cosets(8)) == 34


if __name__ == "__main__":
    test_A_constant_on_cyclotomic_cosets()
    test_coset_count_n8()
    print("OK  A(k) constant on cyclotomic cosets; 34 cosets for n=8")
