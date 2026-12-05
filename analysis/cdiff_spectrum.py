"""Полный спектр extended-differential равномерности δ_c S-box π «Кузнечика».

Объект из статьи Станики и др. (2025), формула (4):

    ∇_c(a,b) = #{ x : π(c·x ⊕ a) ⊕ π(x) = b },   δ_c = max_{a,b} ∇_c(a,b),

умножение c·x — в поле шифра GF(2^8)/0x1C3. Для c=1 это обычная DDT (с a≠0).

Статья приводит δ_c лишь для c ∈ {02,03,04}. Здесь мы:
  1) независимо проверяем их числа (валидация нашего кода);
  2) считаем δ_c для ВСЕХ c ∈ {1..255} — полного спектра в статье нет;
  3) ищем структуру спектра, в т.ч. в «скрытом» поле 0x11D (лог c).

Ничего не подгоняем: печатаем и сохраняем сырые числа.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))   # чтобы импортировать tklog_reproduce
from dilithium.sbox import PI                 # noqa: E402
from dilithium.gf import gf_mul               # умножение в поле шифра 0x1C3

# лог-таблица в СКРЫТОМ поле структуры (0x11D), чтобы смотреть спектр по log(c)
from tklog_reproduce import LOG as LOG_HIDDEN  # noqa: E402

N = 256
PIm = bytes(PI)  # быстрый доступ


def extended_diff_uniformity(c: int) -> tuple[int, int, int]:
    """Возвращает (δ_c, a*, b*) — максимум таблицы ∇_c и где он достигается."""
    # предпосчитаем c·x для всех x (умножение в поле 0x1C3)
    cx = [gf_mul(c, x) for x in range(N)]
    best = (-1, -1, -1)
    a_start = 1 if c == 1 else 0            # при c=1 исключаем a=0
    for a in range(a_start, N):
        counts = [0] * N
        for x in range(N):
            b = PIm[cx[x] ^ a] ^ PIm[x]
            counts[b] += 1
        m = max(counts)
        if m > best[0]:
            best = (m, a, counts.index(m))
    return best


def main():
    print("=" * 70)
    print("Спектр extended-differential равномерности δ_c для π «Кузнечика»")
    print("умножение в поле шифра GF(2^8)/0x1C3")
    print("=" * 70)

    # --- 1. независимая проверка чисел статьи ---
    print("\n[1] Проверка значений из статьи (Станика и др., 2025):")
    expected = {0x02: 64, 0x04: 33, 0x03: 21}
    ok = True
    for c, exp in expected.items():
        d, a, b = extended_diff_uniformity(c)
        mark = "OK" if d == exp else "РАСХОЖДЕНИЕ"
        if d != exp:
            ok = False
        print(f"    c=0x{c:02X}: δ_c = {d:3d}  (в статье {exp:3d})  [{mark}]"
              f"  достигается a=0x{a:02X}, b=0x{b:02X}")
    print(f"    -> {'наши числа совпали со статьёй' if ok else 'ЕСТЬ РАСХОЖДЕНИЯ'}")

    # --- 2. полный спектр по всем c ---
    print("\n[2] Полный спектр δ_c по всем c = 1..255 (считаем)...")
    spectrum = {}
    for c in range(1, N):
        d, a, b = extended_diff_uniformity(c)
        spectrum[c] = d

    vals = list(spectrum.values())
    dist = {}
    for v in vals:
        dist[v] = dist.get(v, 0) + 1
    print(f"    δ_c: min={min(vals)}  max={max(vals)}  "
          f"среднее={sum(vals)/len(vals):.2f}")
    print("    распределение значений δ_c (значение: сколько c):")
    for v in sorted(dist):
        print(f"       δ={v:3d} : {dist[v]} шт.")

    # c с экстремальной равномерностью
    mx = max(vals)
    top = sorted([c for c in spectrum if spectrum[c] == mx])
    print(f"    c с максимальной δ_c={mx}: {[f'0x{c:02X}' for c in top]}")

    # --- 3. структура: лог c в скрытом поле 0x11D ---
    print("\n[3] Структура спектра относительно log_α(c) в СКРЫТОМ поле 0x11D:")
    # смотрим топ по равномерности и их логи
    ranked = sorted(spectrum.items(), key=lambda kv: -kv[1])[:12]
    print("    топ-12 c по δ_c  (c, δ_c, log_0x11D(c)):")
    for c, d in ranked:
        print(f"       c=0x{c:02X}  δ={d:3d}  log={LOG_HIDDEN[c]}")

    # сохранить полный спектр
    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"),
                exist_ok=True)
    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "cdiff_spectrum.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write("c_hex,c_dec,delta_c,log_hidden_0x11D\n")
        for c in range(1, N):
            f.write(f"{c:02X},{c},{spectrum[c]},{LOG_HIDDEN[c]}\n")
    print(f"\n[полный спектр сохранён в results/cdiff_spectrum.csv]")


if __name__ == "__main__":
    main()
