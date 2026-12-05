"""Check: the TKlog construction reproduces pi bit for bit."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))

from dilithium.sbox import PI          # noqa: E402
from tklog_reproduce import tklog_pi   # noqa: E402


def test_tklog_reconstructs_pi():
    assert tklog_pi() == list(PI), "the TKlog construction did not match pi"


if __name__ == "__main__":
    test_tklog_reconstructs_pi()
    print("OK  TKlog reproduces pi bit for bit")
