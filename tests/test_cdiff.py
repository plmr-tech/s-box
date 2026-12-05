"""Фиксируем проверенные утверждения этапа 3 как регрессионные тесты."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))

from cdiff_spectrum import extended_diff_uniformity  # noqa: E402


def test_paper_values():
    """Независимое подтверждение чисел статьи 2025 (64/33/21)."""
    assert extended_diff_uniformity(0x02)[0] == 64
    assert extended_diff_uniformity(0x04)[0] == 33
    assert extended_diff_uniformity(0x03)[0] == 21


def test_classical_ddt_is_8():
    """c=1 даёт обычную дифференциальную равномерность 8."""
    assert extended_diff_uniformity(0x01)[0] == 8


def test_min_is_6_at_6d():
    """Глобальный минимум спектра δ_c = 6 на паре {0x6D,0x6E}."""
    assert extended_diff_uniformity(0x6D)[0] == 6
    assert extended_diff_uniformity(0x6E)[0] == 6


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"OK  {name}")
    print("Проверенные утверждения этапа 3 зафиксированы.")
