"""Численный анализ S-box π шифра «Кузнечик».

Считаем базовые криптографические показатели подстановки π и сравниваем их с
типичной случайной биекцией 8->8. Цель — воспроизвести мотивацию работ
Бирюкова–Перрена–Удовенко и Перрена: показать, что π ведёт себя не как
случайная перестановка, а значит, в ней есть структура.

Все числа печатаются и сохраняются в results/sbox_metrics.txt. Ничего не
«подгоняем»: что посчиталось, то и докладываем.
"""
import os
import random
import sys

try:                                   # на Windows консоль по умолчанию cp1251
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from dilithium.sbox import PI  # noqa: E402

N = 256


def ddt_max(sbox) -> int:
    """Дифференциальная равномерность: max по (a!=0,b) числа x с S(x)^S(x^a)=b.

    Чем меньше — тем лучше шифр сопротивляется дифференциальному криптоанализу.
    Идеал для 8-бит (AES) = 4; у случайной перестановки обычно заметно больше.
    """
    best = 0
    for a in range(1, N):
        row = [0] * N
        for x in range(N):
            row[sbox[x] ^ sbox[x ^ a]] += 1
        m = max(row)
        if m > best:
            best = m
    return best


def linearity(sbox) -> int:
    """Линейность: max по ненулевым маскам (a,b) модуля корреляции Уолша.

    linearity = max |#{x: a·x = b·S(x)} - 128| * 2 (в терминах Уолш-спектра).
    Меньше — лучше. У AES = 32.
    """
    best = 0
    for b in range(1, N):
        # преобразование Уолша–Адамара компоненты b·S(x)
        f = [1 - 2 * (bin(b & sbox[x]).count("1") & 1) for x in range(N)]
        # полное WHT
        spec = f[:]
        length = 1
        while length < N:
            for i in range(0, N, length * 2):
                for j in range(i, i + length):
                    u, v = spec[j], spec[j + length]
                    spec[j], spec[j + length] = u + v, u - v
            length *= 2
        m = max(abs(v) for v in spec)
        if m > best:
            best = m
    return best


def algebraic_degree(sbox) -> int:
    """Алгебраическая степень: макс степень АНФ по всем 255 компонентам b·S(x).

    Низкая степень опасна (алгебраические атаки). У хорошей 8-бит S-box = 7.
    """
    def anf_degree(truth):
        # Мёбиус-преобразование -> АНФ; степень = макс вес индекса с коэф. 1
        a = truth[:]
        step = 1
        while step < N:
            for i in range(0, N, step * 2):
                for j in range(i, i + step):
                    a[j + step] ^= a[j]
            step *= 2
        return max((bin(i).count("1") for i in range(N) if a[i]), default=0)

    best = 0
    for b in range(1, N):
        truth = [bin(b & sbox[x]).count("1") & 1 for x in range(N)]
        d = anf_degree(truth)
        if d > best:
            best = d
    return best


def fixed_points(sbox):
    return [x for x in range(N) if sbox[x] == x]


def is_involution(sbox):
    return all(sbox[sbox[x]] == x for x in range(N))


def random_baseline(trials: int, seed: int = 1954):
    """Распределение дифф. равномерности и линейности у случайных перестановок."""
    rng = random.Random(seed)
    du, lin = [], []
    for _ in range(trials):
        perm = list(range(N))
        rng.shuffle(perm)
        du.append(ddt_max(perm))
        lin.append(linearity(perm))
    return du, lin


def main():
    out = []

    def log(s=""):
        print(s)
        out.append(s)

    log("=" * 64)
    log("Анализ S-box π шифра «Кузнечик» (ГОСТ Р 34.12-2015)")
    log("=" * 64)

    du = ddt_max(PI)
    lin = linearity(PI)
    deg = algebraic_degree(PI)
    fps = fixed_points(PI)

    log("\nПоказатели π:")
    log(f"  дифференциальная равномерность (DDT max) : {du}")
    log(f"  линейность (Walsh max)                   : {lin}")
    log(f"  алгебраическая степень                   : {deg}")
    log(f"  неподвижные точки π(x)=x                 : "
        f"{len(fps)} {fps if fps else ''}")
    log(f"  является инволюцией                       : {is_involution(PI)}")

    log("\nДля сравнения — эталонная S-box AES (известные значения):")
    log("  дифф. равномерность 4, линейность 32, степень 7")

    trials = 300
    log(f"\nСлучайные перестановки 8->8 (выборка {trials}, seed=1954):")
    rdu, rlin = random_baseline(trials)
    log(f"  дифф. равномерность: min={min(rdu)} среднее={sum(rdu)/trials:.1f} "
        f"max={max(rdu)}")
    log(f"  линейность        : min={min(rlin)} среднее={sum(rlin)/trials:.1f} "
        f"max={max(rlin)}")
    worse_du = sum(1 for v in rdu if v <= du)
    log(f"  случайных с дифф. равномерностью <= {du}: {worse_du}/{trials}")

    log("\nВывод (численный, без интерпретации структуры):")
    log("  π не является инволюцией и имеет полную степень — это нормально.")
    log("  Ключевой момент работ Перрена — не сами эти числа, а то, что π")
    log("  точно воспроизводится короткой алгебраической конструкцией (TKlog),")
    log("  чего у честно случайной перестановки быть не может. Воспроизведение")
    log("  самой конструкции — следующий шаг (см. PLAN.md, этап 2, пункт 2).")

    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"),
                exist_ok=True)
    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "sbox_metrics.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"\n[сохранено в results/sbox_metrics.txt]")


if __name__ == "__main__":
    main()
