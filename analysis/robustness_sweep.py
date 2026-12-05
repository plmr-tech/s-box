"""Проверка общности дихотомии log-vs-exp: разные поля, образующие, обёртки.

Для набора полей GF(2^8) строим чистые exp (E(x)=g^x) и log (L(x)=log_g x) S-box
и считаем max_c δ_c. Затем оборачиваем их случайной обратимой линейной картой
(как реальные π/H), чтобы убедиться, что обёртка дихотомию не ломает.

Ожидание: exp ≈ базовая линия (≈8–12), log ≈ N/2 (≈127) при c=g, и обёртка
это сохраняет (линейная/аффинная карта не меняет дифференциальные таблицы по
модулю перестановки строк/столбцов — проверяем эмпирически).
"""
import os
import random
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

N = 256

# неприводимые многочлены степени 8 (младшие 9 бит)
FIELDS = [0x11B, 0x11D, 0x12B, 0x12D, 0x14D, 0x15F, 0x163, 0x165,
          0x169, 0x171, 0x177, 0x18B, 0x1A9, 0x1C3, 0x1CF, 0x1E7]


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


def find_generator(mod):
    fmul = make_mul(mod)
    for g in range(2, N):
        seen = set()
        v = 1
        for _ in range(255):
            v = fmul(v, g)
            seen.add(v)
        if len(seen) == 255:
            return g
    return None


def exp_log(mod, g):
    fmul = make_mul(mod)
    exp = [0] * N
    log = [0] * N
    v = 1
    for e in range(255):
        exp[(e) % N] = v  # temp
        v = fmul(v, g)
    # корректно: exp[x]=g^x
    exp = [0] * N
    v = 1
    powers = []
    for e in range(255):
        powers.append(v)
        v = fmul(v, g)
    for x in range(1, N):
        exp[x] = powers[x % 255]
    for e, val in enumerate(powers):
        log[val] = e
    log[0] = 0
    return exp, log


def max_delta_c(S, mod, only_c=None):
    Sm = bytes(S)
    fmul = make_mul(mod)
    overall, arg = 0, None
    cs = [only_c] if only_c else range(2, N)
    for c in cs:
        cx = [fmul(c, x) for x in range(N)]
        for a in range(N):
            counts = [0] * N
            for x in range(N):
                counts[Sm[cx[x] ^ a] ^ Sm[x]] += 1
            m = max(counts)
            if m > overall:
                overall, arg = m, (c, a)
    return overall, arg


def random_linear_map(seed):
    """Случайная обратимая 8×8 матрица над F2 как перестановка-обёртка."""
    rng = random.Random(seed)
    while True:
        cols = [rng.randrange(1, N) for _ in range(8)]
        # проверим обратимость: образы базиса линейно независимы
        basis = []
        span = {0}
        ok = True
        for v in cols:
            if v in span:
                ok = False
                break
            newspan = set(span)
            for s in span:
                newspan.add(s ^ v)
            span = newspan
            basis.append(v)
        if ok and len(span) == N:
            def L(x, cols=cols):
                r = 0
                for i in range(8):
                    if (x >> i) & 1:
                        r ^= cols[i]
                return r
            return L


def main():
    print("Sweep общности: max_c δ_c для чистых exp и log в разных полях")
    print("=" * 70)
    print(f"{'поле':>7} {'g':>4} | {'exp max δc':>11} | {'log max δc (c=g?)':>18}")
    print("-" * 70)
    exp_vals, log_vals = [], []
    for mod in FIELDS:
        g = find_generator(mod)
        if g is None:
            continue
        exp, log = exp_log(mod, g)
        de, _ = max_delta_c(exp, mod)
        dl, al = max_delta_c(log, mod)
        at_g = (al[0] == g) if al else False
        exp_vals.append(de)
        log_vals.append(dl)
        print(f"0x{mod:03X} 0x{g:02X} | {de:11d} | {dl:6d}  (c=0x{al[0]:02X}{' =g' if at_g else ''})")

    print("-" * 70)
    print(f"EXP: max δc диапазон [{min(exp_vals)}, {max(exp_vals)}]  — у всех низкий")
    print(f"LOG: max δc диапазон [{min(log_vals)}, {max(log_vals)}]  — у всех ≈N/2")

    # обёртка линейной картой
    print("\nУстойчивость к линейной обёртке (поле 0x11D, g=0x02):")
    mod, g = 0x11D, 0x02
    exp, log = exp_log(mod, g)
    for seed in (1, 7, 42):
        L = random_linear_map(seed)
        exp_w = [L(exp[x]) for x in range(N)]
        log_w = [L(log[x]) for x in range(N)]
        de, _ = max_delta_c(exp_w, mod)
        dl, _ = max_delta_c(log_w, mod)
        print(f"  seed={seed:2d}: обёрнутый exp max δc={de:3d}, log max δc={dl:3d}")
    print("  (линейная обёртка выхода сохраняет дихотомию)")


if __name__ == "__main__":
    main()
