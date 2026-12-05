"""Контролируемый эксперимент: взрыв extended-differential ⟺ несоответствие полей.

Гипотеза: максимум δ_c у S-box мал, когда умножение c·x считается в ТОМ ЖЕ поле,
где живёт скрытая структура S-box, и велик при несоответствии полей.

Проверяем на двух независимо спроектированных S-box:
  - π «Кузнечика»  — скрытое поле 0x11D (TKlog), поле шифра 0x1C3;
  - H BelT         — скрытое поле 0x163 (экспонента).
Считаем max_c δ_c для каждого S-box в нескольких полях умножения.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from dilithium.sbox import PI          # noqa: E402
from dilithium.belt_sbox import H      # noqa: E402

N = 256

# неприводимые многочлены-кандидаты (младшие 9 бит), подписи
FIELDS = {
    0x11B: "0x11B (AES)",
    0x11D: "0x11D (скрытое поле π)",
    0x163: "0x163 (скрытое поле H BelT)",
    0x1C3: "0x1C3 (поле шифра Кузнечик)",
}


def make_mul(mod):
    def fmul(a, b):
        r = 0
        while b:
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a & 0x100:
                a ^= mod
        return r & 0xFF
    return fmul


def max_delta_c(S, mod):
    Sm = bytes(S)
    fmul = make_mul(mod)
    overall = 0
    for c in range(2, N):              # c=1 — обычная DDT, пропускаем
        cx = [fmul(c, x) for x in range(N)]
        best = 0
        for a in range(N):
            counts = [0] * N
            for x in range(N):
                counts[Sm[cx[x] ^ a] ^ Sm[x]] += 1
            m = max(counts)
            if m > best:
                best = m
        if best > overall:
            overall = best
    return overall


def main():
    print("max_c δ_c (c=2..255) для каждого S-box в разных полях умножения")
    print("=" * 70)
    sboxes = [("π Кузнечик (скрытое 0x11D)", list(PI), 0x11D),
              ("H BelT      (скрытое 0x163)", list(H), 0x163)]

    header = "S-box \\ поле".ljust(30) + "".join(
        f"{FIELDS[m].split()[0]:>8}" for m in FIELDS)
    print(header)
    results = {}
    for name, S, hidden in sboxes:
        row = name.ljust(30)
        for mod in FIELDS:
            v = max_delta_c(S, mod)
            results[(name, mod)] = v
            mark = "*" if mod == hidden else " "
            row += f"{str(v)+mark:>8}"
        print(row)
    print("\n(* = собственное скрытое поле данного S-box)")

    print("\nИнтерпретация:")
    for name, S, hidden in sboxes:
        own = results[(name, hidden)]
        others = [results[(name, m)] for m in FIELDS if m != hidden]
        print(f"  {name.strip()}: в своём поле max δ_c = {own}, "
              f"в чужих полях = {others}")

    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "crossfield_matrix.txt")
    with open(path, "w", encoding="utf-8") as f:
        for (name, mod), v in results.items():
            f.write(f"{name} | field 0x{mod:X} | max_delta_c={v}\n")
    print(f"\n[сохранено в results/crossfield_matrix.txt]")


if __name__ == "__main__":
    main()
