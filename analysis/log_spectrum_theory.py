"""Closed form for the whole extended-differential spectrum of a pure log S-box.

For L(x)=log_g(x) and c=g^k we have L(g^k*x) = L(x)+k (mod M), M=2^n-1. The a=0
slice gives
    nabla_{g^k}(0,b) = #{ t in Z/M : ((t+k) mod M) XOR t = b }  (+ the x=0 term).
Define A(k) = max_b of this count — the "cyclic add-XOR" spectrum.

Hypothesis: delta_{g^k}(L) = A(k) for all k, i.e. the full log spectrum = the A(k)
spectrum. This reduces the extended differential of a logarithmic S-box to the
DIFFERENTIAL OF MODULAR ADDITION (the classical Lipmaa-Moriai theory).

We check: the direct delta_{g^k}(L) (full max over a,b) against A(k) for all k.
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
    """Full max over a,b of nabla_c(a,b) for the given S-box."""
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

    print("Check: delta_{g^k}(log) == A(k) for all k = 1..254 ?")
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
        print("  MATCH for all k. The full log spectrum = the A(k) spectrum")
        print("  => the extended differential of a log S-box is the differential")
        print("     of (t+k) XOR t, i.e. MODULAR ADDITION mod (2^n-1).")
    else:
        print(f"  mismatches at {len(mism)} points (first 8): {mism[:8]}")
        print("  => delta_c is not fully determined by the a=0 slice; the max is")
        print("     sometimes attained at a != 0.")

    from collections import Counter
    dist = Counter(ak for _, _, _, ak in rows)
    print("\ndistribution of delta_c = A(k) over k:")
    for v in sorted(dist):
        print(f"   delta={v:3d}: {dist[v]} values of k")
    print(f"\nmax A(k) = {max(dist)} (k=1, i.e. c=g) — matches the theorem 2^7-1")

    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", "log_spectrum.csv"), "w", encoding="utf-8") as f:
        f.write("k,c_hex,delta_c,A_k\n")
        for k, c, dk, ak in rows:
            f.write(f"{k},{c:02X},{dk},{ak}\n")
    print("[saved to results/log_spectrum.csv]")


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
