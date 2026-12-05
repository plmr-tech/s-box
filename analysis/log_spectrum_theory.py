"""Замкнутая форма всего extended-differential спектра чистого лог-S-box.

Для L(x)=log_g(x) и c=g^k выполнено L(g^k·x) = L(x)+k (mod M), M=2^n-1. Срез a=0
даёт
    ∇_{g^k}(0,b) = #{ t ∈ Z/M : ((t+k) mod M) ⊕ t = b }  (+ член x=0).
Определим A(k) = max_b этого числа — «спектр циклического сложения-XOR».

Гипотеза: δ_{g^k}(L) = A(k) для всех k, т.е. полный спектр лога = спектр A(k).
Это сводит extended-differential логарифмического S-box к ДИФФЕРЕНЦИАЛУ
МОДУЛЬНОГО СЛОЖЕНИЯ (классическая теория Lipmaa–Moriai).

Проверяем: прямой δ_{g^k}(L) (полный max по a,b) против A(k) для всех k.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

N = 256
M = 255  # 2^8 - 1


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


def log_table(mod, g):
    fmul = make_mul(mod)
    log = [0] * N
    v = 1
    for e in range(255):
        log[v] = e
        v = fmul(v, g)
    return log


def delta_c_full(S, c, mod):
    """Полный max по a,b для ∇_c(a,b) данного S-box."""
    fmul = make_mul(mod)
    cx = [fmul(c, x) for x in range(N)]
    best = 0
    for a in range(N):
        cnt = [0] * N
        for x in range(N):
            cnt[S[cx[x] ^ a] ^ S[x]] += 1
        best = max(best, max(cnt))
    return best


def A(k):
    """max_b #{t in Z/M: ((t+k) mod M) XOR t = b}."""
    cnt = {}
    for t in range(M):
        b = ((t + k) % M) ^ t
        cnt[b] = cnt.get(b, 0) + 1
    return max(cnt.values())


def main():
    mod, g = 0x11D, 0x02
    L = log_table(mod, g)
    fmul = make_mul(mod)
    # лог по основанию g: c = g^k -> k
    clog = {}
    v = 1
    for k in range(255):
        clog[v] = k
        v = fmul(v, g)

    print("Проверка: δ_{g^k}(log) == A(k) для всех k=1..254 ?")
    mism = []
    rows = []
    for k in range(1, 255):
        c = pow_g(fmul, g, k)
        dk = delta_c_full(L, c, mod)
        ak = A(k)
        rows.append((k, c, dk, ak))
        if dk != ak:
            mism.append((k, c, dk, ak))
    if not mism:
        print("  СОВПАЛО для всех k. Полный спектр лога = спектр A(k)")
        print("  => extended-differential лог-S-box ≡ дифференциал (t+k)⊕t,")
        print("     т.е. ДИФФЕРЕНЦИАЛ МОДУЛЬНОГО СЛОЖЕНИЯ по mod (2^n-1).")
    else:
        print(f"  расхождения в {len(mism)} точках (первые 8): {mism[:8]}")
        print("  => δ_c не целиком определяется срезом a=0; max иногда на a≠0.")

    # сводка распределения A(k)
    from collections import Counter
    dist = Counter(ak for _, _, _, ak in rows)
    print("\nраспределение δ_c = A(k) по k:")
    for v in sorted(dist):
        print(f"   δ={v:3d}: {dist[v]} значений k")
    print(f"\nмакс A(k) = {max(dist)} (k=1, т.е. c=g) — согласуется с теоремой 2^7-1")

    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", "log_spectrum.csv"), "w", encoding="utf-8") as f:
        f.write("k,c_hex,delta_c,A_k\n")
        for k, c, dk, ak in rows:
            f.write(f"{k},{c:02X},{dk},{ak}\n")
    print("[сохранено в results/log_spectrum.csv]")


def pow_g(fmul, g, e):
    r = 1
    base = g
    while e:
        if e & 1:
            r = fmul(r, base)
        base = fmul(base, base)
        e >>= 1
    return r


if __name__ == "__main__":
    main()
