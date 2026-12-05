"""Тесты для BelT: воспроизведение H и log-vs-exp разделение."""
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
    """H BelT строится из экспоненты в поле 0x163 бит в бит."""
    assert belt_H() == list(H)


def test_log_explodes_exp_flat():
    """В поле 0x11D: log-S-box имеет δ_c=127, exp-S-box остаётся низким."""
    exp, log = log_exp_tables(0x11D, 0x02)
    de, _ = max_delta_c(exp, 0x11D)
    dl, al = max_delta_c(log, 0x11D)
    assert de <= 12, f"exp δ_c неожиданно велико: {de}"
    assert dl == 127, f"log δ_c ожидали 127, получили {dl}"
    assert al[0] == 0x02, "взрыв должен быть при c=g (образующий)"


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"OK  {name}")
    print("BelT и log-vs-exp тесты пройдены.")
