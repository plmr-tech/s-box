"""Воспроизведение S-box H шифра BelT из экспоненциальной конструкции.

Источник: Perrin & Udovenko, "Exponential S-Boxes: a Link Between the S-Boxes of
BelT and Kuznyechik/Streebog", ToSC 2016(2), приложение A (SAGE-скрипт).
Здесь переписано на чистый Python и сверяется с таблицей H (src/dilithium/belt_sbox.py).

Конструкция: H = ω_H ∘ exp_{λ,10}, где
  - поле GF(2^8) с модулем x^8+x^6+x^5+x+1 = 0x163;
  - база g = 0x4A; «экспонента» x↦g^x со вставкой нуля на позицию 10;
  - ω_H — линейная матрица γ 8×8 над F2.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from dilithium.belt_sbox import H as H_OFFICIAL  # noqa: E402

BELT_MOD = 0x163      # x^8 + x^6 + x^5 + x + 1
G = 0x4A              # база экспоненты (из SAGE-скрипта статьи)

# матрица γ (ω_H) из приложения A, по строкам
GAMMA = [
    [1, 1, 1, 0, 1, 1, 1, 0],
    [1, 1, 0, 1, 1, 1, 0, 0],
    [1, 0, 1, 1, 1, 0, 0, 0],
    [0, 1, 1, 1, 0, 0, 0, 1],
    [1, 1, 1, 0, 0, 0, 1, 1],
    [1, 1, 0, 0, 0, 1, 1, 1],
    [1, 0, 0, 0, 1, 1, 1, 0],
    [0, 0, 0, 1, 1, 1, 0, 1],
]


def fmul(a, b, mod=BELT_MOD):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r & 0xFF


def applymat(x, mat=GAMMA):
    """Точно как applymat в SAGE: вектор [b7..b0], умножение над F2, разворот."""
    bits = [(x >> i) & 1 for i in range(8)][::-1]        # [b7,b6,...,b0]
    y = []
    for row in mat:
        y.append(sum(row[c] & bits[c] for c in range(8)) & 1)
    yr = y[::-1]
    return sum((1 << i) for i in range(8) if yr[i])


def belt_H():
    # exp: g^x для x=1..255 (255 значений), затем вставить 0 на позицию 10
    pre = []
    val = 1
    for _ in range(1, 256):
        val = fmul(val, G)
        pre.append(val)          # pre[k] = g^(k+1)
    pre.insert(10, 0)            # теперь длина 256, pre[10]=0
    # линейный слой ω_H
    return [applymat(pre[x]) for x in range(256)]


def main():
    built = belt_H()
    official = list(H_OFFICIAL)
    match = built == official
    diffs = [x for x in range(256) if built[x] != official[x]]
    print("Воспроизведение S-box H шифра BelT из экспоненциальной конструкции")
    print(f"поле GF(2^8)/0x{BELT_MOD:X}, база g=0x{G:02X}, линейный слой γ 8×8")
    print(f"совпадение с официальной таблицей H: {'ДА, бит в бит' if match else 'НЕТ'}")
    if not match:
        print(f"  расхождений: {len(diffs)} на позициях {diffs[:8]}")
        for x in diffs[:4]:
            print(f"    x={x:02X}: построено {built[x]:02X}, официально {official[x]:02X}")
    else:
        print("  H полностью задаётся экспонентой в поле 0x163 и линейной матрицей.")
        print("  У BelT, как и у «Кузнечика», S-box имеет скрытую полевую структуру.")
    return 0 if match else 1


if __name__ == "__main__":
    sys.exit(main())
