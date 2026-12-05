"""The field-scan detector recovers pi's hidden field/generator; BelT H stays flat."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))

from sbox import PI, H                              # noqa: E402
from field_scan import irreducible_degree8, detector_a0  # noqa: E402


def _scan(S):
    fields = irreducible_degree8()
    scores = sorted(((detector_a0(S, m)[0], m, detector_a0(S, m)[1])
                     for m in fields), reverse=True)
    return scores[0], scores[1]


def test_pi_reveals_hidden_field_and_generator():
    top, second = _scan(list(PI))
    assert top[1] == 0x11D, f"expected hidden field 0x11D, got 0x{top[1]:X}"
    assert top[2] == 0x02, f"expected generator 0x02, got 0x{top[2]:02X}"
    assert top[0] - second[0] >= 20, "gap to the next field should be large"


def test_belt_H_is_flat():
    top, second = _scan(list(H))
    assert top[0] - second[0] < 8, "BelT H (exp) must not be flagged as log"


if __name__ == "__main__":
    test_pi_reveals_hidden_field_and_generator()
    print("OK  pi -> field 0x11D, generator 0x02")
    test_belt_H_is_flat()
    print("OK  BelT H stays flat")
    print("Detector tests pass.")
