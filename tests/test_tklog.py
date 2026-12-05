"""Проверка: TKlog-конструкция воспроизводит π бит в бит."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))

from dilithium.sbox import PI          # noqa: E402
from tklog_reproduce import tklog_pi   # noqa: E402


def test_tklog_reconstructs_pi():
    assert tklog_pi() == list(PI), "TKlog-конструкция не совпала с π"


if __name__ == "__main__":
    test_tklog_reconstructs_pi()
    print("OK  TKlog воспроизводит π бит в бит")
