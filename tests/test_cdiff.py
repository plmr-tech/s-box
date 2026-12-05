"""Lock the verified Stage-3 claims as regression tests."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))

from cdiff_spectrum import extended_diff_uniformity  # noqa: E402


def test_paper_values():
    """Independent confirmation of the 2025 paper's numbers (64/33/21)."""
    assert extended_diff_uniformity(0x02)[0] == 64
    assert extended_diff_uniformity(0x04)[0] == 33
    assert extended_diff_uniformity(0x03)[0] == 21


def test_classical_ddt_is_8():
    """c=1 gives the ordinary differential uniformity 8."""
    assert extended_diff_uniformity(0x01)[0] == 8


def test_min_is_6_at_6d():
    """The global minimum of the spectrum delta_c = 6 at the pair {0x6D,0x6E}."""
    assert extended_diff_uniformity(0x6D)[0] == 6
    assert extended_diff_uniformity(0x6E)[0] == 6


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"OK  {name}")
    print("Verified Stage-3 claims locked.")
