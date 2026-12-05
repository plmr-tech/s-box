"""Воспроизведение S-box π «Кузнечика» из TKlog-конструкции Перрена.

Это и есть «доказательство структуры»: π строится короткой алгебраической
формулой. У честно случайной перестановки такого описания быть не может.

Источник конструкции — L. Perrin, "Partitions in the S-Box of Streebog and
Kuznyechik", ToSC 2019, приложение E (SAGE-скрипт). Здесь он переписан на
чистом Python и сверяется бит в бит с официальной таблицей π из
src/dilithium/sbox.py.

КЛЮЧЕВАЯ ДЕТАЛЬ: структура π задана в поле GF(2^8) с модулем
X^8+X^4+X^3+X^2+1 = 0x11D, тогда как сам шифр «Кузнечик» работает в поле с
модулем X^8+X^7+X^6+X+1 = 0x1C3. Скрытая структура живёт в ДРУГОМ поле, чем
линейный слой шифра — на это несоответствие обращают внимание и в работе 2025 г.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from dilithium.sbox import PI  # noqa: E402

# --- поле, в котором задана структура π (НЕ поле самого шифра) ---------------
TKLOG_MODULUS = 0x11D   # X^8 + X^4 + X^3 + X^2 + 1
ALPHA = 0x02            # образующий: корень модуля (элемент X)


def _mul(a: int, b: int, mod: int) -> int:
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r & 0xFF


def _build_log_tables(mod: int, alpha: int):
    """exp[e] = alpha^e, log[v] = e. Проверяем, что alpha — образующий."""
    exp = [0] * 255
    log = [None] * 256
    v = 1
    for e in range(255):
        exp[e] = v
        log[v] = e
        v = _mul(v, alpha, mod)
    assert v == 1, "alpha не образующий: цикл не замкнулся на 255"
    assert all(log[k] is not None for k in range(1, 256)), \
        "alpha не образующий: покрыты не все ненулевые элементы"
    return exp, log


EXP, LOG = _build_log_tables(TKLOG_MODULUS, ALPHA)

# --- параметры TKlog (из приложения E статьи Перрена) ------------------------
S = [0, 12, 9, 8, 7, 4, 14, 6, 5, 10, 2, 11, 1, 3, 13]
LAMBDA_VECTORS = [0x12, 0x26, 0x24, 0x30]
CSTTE = 0xFC


def kappa(x: int) -> int:
    """κ: линейная (над F2) функция 4->8 бит плюс сдвиг на константу cstte."""
    result = 0
    for j in range(4):
        if (x >> j) & 1:
            result ^= LAMBDA_VECTORS[j]
    return result ^ CSTTE


def tklog_pi() -> list[int]:
    """Строит таблицу π по TKlog-конструкции."""
    pi = [kappa(0)]                       # π[0]
    for x in range(1, 256):
        l = LOG[x]                        # дискретный логарифм x по основанию alpha
        # α^255 = α^0 = 1: для x=1 логарифм берём как 255, а не 0 — этого
        # требует конструкция (так же ведёт себя ._log_repr() в SAGE у Перрена).
        if l == 0:
            l = 255
        i, j = l % 17, l // 17
        if i == 0:
            y = kappa(16 - j)
        else:
            gf_elmt = EXP[(17 * S[j]) % 255]   # (alpha^17)^{s[j]}
            y = kappa(16 - i) ^ gf_elmt
        pi.append(y)
    return pi


def main():
    built = tklog_pi()
    official = list(PI)

    print("=" * 64)
    print("Воспроизведение π «Кузнечика» из TKlog-конструкции (Перрен, 2019)")
    print("=" * 64)
    print(f"\nПоле структуры : GF(2^8) mod 0x{TKLOG_MODULUS:03X} "
          f"(X^8+X^4+X^3+X^2+1)")
    print(f"Поле шифра     : GF(2^8) mod 0x1C3 (X^8+X^7+X^6+X+1)  <- другое!")
    print(f"Параметры      : {len(S)} чисел в s, 4 вектора λ, 1 константа 0x{CSTTE:02X}")

    match = built == official
    diffs = [(x, built[x], official[x]) for x in range(256) if built[x] != official[x]]

    print(f"\nπ[0] из конструкции = 0x{built[0]:02X}  (официальное 0x{official[0]:02X})")
    print(f"Совпадение с официальной таблицей π: "
          f"{'ДА, бит в бит' if match else 'НЕТ'}")
    if not match:
        print(f"  расхождений: {len(diffs)} (первые 5: {diffs[:5]})")
    else:
        print("\n  Итог: вся таблица из 256 значений π получена из ~20 констант")
        print("  и операции дискретного логарифма. Для СЛУЧАЙНОЙ перестановки")
        print("  такого короткого описания не существует. Это прямое")
        print("  подтверждение: π сконструирована намеренно, а не псевдослучайна.")

    # сохранить результат
    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"),
                exist_ok=True)
    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "tklog_check.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"match={match}\n")
        f.write(f"tklog_modulus=0x{TKLOG_MODULUS:X} cipher_modulus=0x1C3\n")
        f.write("built_pi=" + ",".join(str(v) for v in built) + "\n")
    print(f"\n[сохранено в results/tklog_check.txt]")
    return 0 if match else 1


if __name__ == "__main__":
    sys.exit(main())
