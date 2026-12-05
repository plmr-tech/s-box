"""Структура спектра δ_c: проверка двух гипотез.

H1 (симметрия инверсии): δ_c = δ_{c^{-1}} для всех c, где c^{-1} — обратный в
    поле шифра 0x1C3. Статья намекает («tables related by inversion»), но полной
    проверки по всему спектру не приводит. Проверяем численно все 255 значений.

H2 (улучшающие множители): существуют c с δ_c < 8 (ниже обычной равномерности).
    Находим их и смотрим, есть ли у них описание.

Опираемся на спектр из cdiff_spectrum.py (пересчитываем тут же, чтобы файл был
самодостаточным).
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from dilithium.sbox import PI          # noqa: E402
from dilithium.gf import gf_mul        # поле шифра 0x1C3
from tklog_reproduce import LOG as LOG_HIDDEN, EXP as EXP_HIDDEN  # noqa: E402

N = 256
PIm = bytes(PI)
CIPHER_MOD = 0x1C3


def delta_c(c: int) -> int:
    cx = [gf_mul(c, x) for x in range(N)]
    best = 0
    a0 = 1 if c == 1 else 0
    for a in range(a0, N):
        counts = [0] * N
        for x in range(N):
            counts[PIm[cx[x] ^ a] ^ PIm[x]] += 1
        m = max(counts)
        if m > best:
            best = m
    return best


def cipher_inverse_table():
    """Обратные элементы в поле шифра 0x1C3 через лог-таблицу этого поля."""
    exp = [0] * 255
    log = [None] * 256
    v = 1
    for e in range(255):
        exp[e] = v
        log[v] = e
        v = gf_mul(v, 0x02)        # 0x02 — образующий поля 0x1C3? проверим
    assert v == 1 and all(log[k] is not None for k in range(1, 256)), \
        "0x02 не образующий поля 0x1C3"
    inv = [0] * N
    for c in range(1, N):
        inv[c] = exp[(255 - log[c]) % 255]
    return inv, log, exp


def main():
    print("=" * 70)
    print("Структура спектра δ_c S-box π «Кузнечика»")
    print("=" * 70)

    spectrum = {c: delta_c(c) for c in range(1, N)}
    inv, clog, cexp = cipher_inverse_table()

    # --- H1: симметрия инверсии ---
    print("\n[H1] Проверка δ_c = δ_{c^{-1}} в поле шифра 0x1C3 (все c):")
    violations = []
    for c in range(1, N):
        ci = inv[c]
        if spectrum[c] != spectrum[ci]:
            violations.append((c, ci, spectrum[c], spectrum[ci]))
    if not violations:
        print("    ВЫПОЛНЯЕТСЯ ТОЧНО для всех 255 значений c.")
        print("    Значит спектр полностью определяется классами {c, c^{-1}},")
        print("    и самосопряжённые c (c=c^{-1}) особые. Проверим их:")
        selfinv = [c for c in range(1, N) if inv[c] == c]
        print(f"    самообратные c (c^2=1): {[f'0x{c:02X}' for c in selfinv]} "
              f"-> δ_c = {[spectrum[c] for c in selfinv]}")
    else:
        print(f"    НАРУШАЕТСЯ в {len(violations)} случаях (первые 5):")
        for c, ci, d, di in violations[:5]:
            print(f"      c=0x{c:02X} (δ={d}) vs c^-1=0x{ci:02X} (δ={di})")

    # --- H2: улучшающие множители δ_c < 8 ---
    print("\n[H2] Множители c с δ_c < 8 (лучше обычной равномерности):")
    below = sorted([c for c in range(1, N) if spectrum[c] < 8])
    for c in below:
        print(f"    c=0x{c:02X}: δ_c={spectrum[c]}  "
              f"log_0x1C3(c)={clog[c]}  log_0x11D(c)={LOG_HIDDEN[c]}  "
              f"c^-1=0x{inv[c]:02X}")
    print(f"    всего таких c: {len(below)}")

    # --- экстремальные классы и их логи в ОБОИХ полях ---
    print("\n[доп] Экстремальные c (δ_c >= 13) — логи в обоих полях:")
    extreme = sorted([c for c in range(1, N) if spectrum[c] >= 13],
                     key=lambda c: -spectrum[c])
    print("    c      δ_c   log(0x1C3)  log(0x11D)   c^-1")
    for c in extreme:
        print(f"    0x{c:02X}  {spectrum[c]:4d}   {clog[c]:9d}  {LOG_HIDDEN[c]:9d}"
              f"     0x{inv[c]:02X}")

    # сохранить
    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "cdiff_structure.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"H1 symmetry violations: {len(violations)}\n")
        f.write(f"H2 c with delta<8: {[f'{c:02X}' for c in below]}\n")
        f.write("c_hex delta log_cipher log_hidden inv\n")
        for c in range(1, N):
            f.write(f"{c:02X} {spectrum[c]} {clog[c]} {LOG_HIDDEN[c]} {inv[c]:02X}\n")
    print(f"\n[сохранено в results/cdiff_structure.txt]")


if __name__ == "__main__":
    main()
