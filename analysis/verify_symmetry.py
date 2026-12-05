"""Численная проверка точного табличного тождества (не только максимумов):

    ∇_c(a,b) = ∇_{c^{-1}}(c^{-1}·a, b)   для всех a,b и всех c≠0,

откуда сразу δ_c = δ_{c^{-1}}. Доказательство — заменой x ↦ c^{-1} x (подробно
в docs/cdiff_notes.md). Здесь подтверждаем его для всех c на полных таблицах.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from dilithium.sbox import PI       # noqa: E402
from dilithium.gf import gf_mul     # поле шифра 0x1C3

N = 256
PIm = bytes(PI)


def nabla_table(c: int):
    """Полная таблица ∇_c(a,b), размер 256x256 (список списков)."""
    cx = [gf_mul(c, x) for x in range(N)]
    T = [[0] * N for _ in range(N)]
    for a in range(N):
        Ta = T[a]
        for x in range(N):
            Ta[PIm[cx[x] ^ a] ^ PIm[x]] += 1
    return T


def cipher_inverse():
    exp = [0] * 255
    log = [None] * 256
    v = 1
    for e in range(255):
        exp[e] = v
        log[v] = e
        v = gf_mul(v, 0x02)
    inv = [0] * N
    for c in range(1, N):
        inv[c] = exp[(255 - log[c]) % 255]
    return inv


def main():
    inv = cipher_inverse()
    print("Проверка тождества ∇_c(a,b) = ∇_{c^{-1}}(c^{-1}a, b) для всех c...")
    bad = 0
    checked = 0
    for c in range(2, N):              # c=1 тривиально
        ci = inv[c]
        Tc = nabla_table(c)
        Tci = nabla_table(ci)
        # c^{-1}·a как перестановка строк
        for a in range(N):
            ra = gf_mul(ci, a)
            if Tc[a] != Tci[ra]:
                bad += 1
                break
        checked += 1
    if bad == 0:
        print(f"    тождество ВЫПОЛНЯЕТСЯ для всех {checked} значений c (c=2..255).")
        print("    => δ_c = δ_{c^{-1}} доказано и численно подтверждено.")
    else:
        print(f"    НАРУШЕНО для {bad} значений c — доказательство неверно, разбираемся.")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
