"""Механизм δ_2=64: кросс-полевой disagreement-оператор M_C⊕M_H (ранг 1),
a* = XOR модулей полей, делёж 128-класса пополам. См. docs/why_delta2_is_64.md.

ВНИМАНИЕ: это воспроизведение главного результата статьи 2025 (disagreement
rank), а не новый результат. Скрипт — проверка понимания.
"""
import os, sys
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from dilithium.sbox import PI
from dilithium.gf import gf_mul            # поле шифра 0x1C3
from tklog_reproduce import LOG as LOG_H   # скрытое поле 0x11D

N = 256; PIm = bytes(PI)
MOD_C, MOD_H = 0x1C3, 0x11D

def mul(a, b, mod):
    r = 0
    while b:
        if b & 1: r ^= a
        b >>= 1; a <<= 1
        if a & 0x100: a ^= mod
    return r & 0xFF

def disagreement_cols(c):
    return [mul(c, 1 << i, MOD_C) ^ mul(c, 1 << i, MOD_H) for i in range(8)]

def apply_op(cols, x):
    r = 0
    for i in range(8):
        if (x >> i) & 1: r ^= cols[i]
    return r

def report():
    import math
    print("a* = модуль_C ⊕ модуль_H =",
          f"0x{(MOD_C & 0xFF) ^ (MOD_H & 0xFF):02X}",
          "(ожидали 0xDE)")
    assert (MOD_C & 0xFF) ^ (MOD_H & 0xFF) == 0xDE
    # (M_C⊕M_H)(x) == bit7(x)*0xDE
    assert all(apply_op(disagreement_cols(2), x) == (0xDE if (x >> 7) & 1 else 0)
               for x in range(N))
    print("(M_C⊕M_H)(x) = bit7(x)·0xDE для всех x: OK (ранг 1)")
    # связь ранга и δ для степеней образующего
    a, b = 0xDE, 0x12
    S = [x for x in range(N) if PIm[gf_mul(2, x) ^ a] ^ PIm[x] == b]
    assert len(S) == 64 and all(x >= 0x80 for x in S)
    assert all((LOG_H[gf_mul(2, x) ^ a] - LOG_H[x]) % 255 == 1 for x in S)
    print(f"64 решения ⊂ класс {{bit7=1}} (128), на них 2⊗_C x⊕a = 2⊙_H x: OK")
    for c in (2, 4, 8):
        ker = [x for x in range(N) if apply_op(disagreement_cols(c), x) == 0]
        print(f"  c=0x{c:02X}: dim ядра (M_C⊕M_H) = {round(math.log2(len(ker)))}")

if __name__ == "__main__":
    report()
    print("\nПроверка механизма пройдена. (Это результат статьи 2025, не наш.)")
