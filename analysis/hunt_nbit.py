"""General-n log-detector hunt. Default n=4 for the lightweight-cipher corpus.

Scans S-box tables for hidden logarithmic structure: for each irreducible GF(2^n)
field, the a=0 detector D_m = max_c max_b #{x: S(c*x) XOR S(x) = b}; a field whose
D stands out (large gap) signals a logarithm there. We first calibrate the gap
threshold on random permutations, then scan the corpus.
"""
import os
import random
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def irreducible_degree_n(n):
    """All irreducible degree-n polynomials over GF(2), as (n+1)-bit moduli."""
    def polymod(a, b):
        if b == 0:
            return a
        db = b.bit_length() - 1
        while a.bit_length() - 1 >= db and a:
            a ^= b << (a.bit_length() - 1 - db)
        return a

    def mulmod(a, b, mod):
        r = 0
        while b:
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a >> n & 1:
                a ^= mod
            a &= (1 << n) - 1 | (1 << n)
        return r & ((1 << n) - 1)

    def xpow2k(k, mod):
        r = 0x2
        for _ in range(k):
            r = mulmod(r, r, mod)
        return r

    out = []
    for m in range((1 << n) + 1, 1 << (n + 1), 2):
        # irreducible iff x^(2^n) == x and gcd(x^(2^d)-x, m)=1 for maximal proper d|n
        if xpow2k(n, m) != 0x2:
            continue
        ok = True
        for d in range(1, n):
            if n % d == 0 and d < n:
                # check only maximal proper divisors
                if all((n // p) != d for p in range(2, n + 1) if n % p == 0):
                    continue
                g = polymod(m, xpow2k(d, m) ^ 0x2) if (xpow2k(d, m) ^ 0x2) else m
                # gcd(m, x^(2^d)-x)
                a, b = m, (xpow2k(d, m) ^ 0x2)
                while b:
                    a, b = b, polymod(a, b)
                if a != 1:
                    ok = False
                    break
        if ok:
            out.append(m)
    return out


def make_mul(mod, n):
    mask = (1 << n) - 1
    hi = 1 << n
    def fmul(a, b):
        r = 0
        while b:
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a & hi:
                a ^= mod
        return r & mask
    return fmul


def build(n):
    N = 1 << n
    fields = irreducible_degree_n(n)
    CX = {m: [[make_mul(m, n)(c, x) for x in range(N)] for c in range(N)]
          for m in fields}
    return N, fields, CX


def detector(S, N, fields, CX):
    Sb = bytes(S)
    rows = []
    for m in fields:
        cxm = CX[m]
        best = (0, 0)
        for c in range(2, N):
            cx = cxm[c]
            cnt = [0] * N
            for x in range(N):
                cnt[Sb[cx[x]] ^ Sb[x]] += 1
            mx = max(cnt)
            if mx > best[0]:
                best = (mx, c)
        rows.append((best[0], m, best[1]))
    rows.sort(reverse=True)
    top = rows[0]
    second = rows[1] if len(rows) > 1 else (0, 0, 0)
    return top, top[0] - second[0]


def pure_log(mod, n, g=None):
    N = 1 << n
    fmul = make_mul(mod, n)
    if g is None:
        g = 0x2
    log = [0] * N
    v = 1
    for e in range(N - 1):
        log[v] = e
        v = fmul(v, g)
    return log


def parse_tables(path, n):
    N = 1 << n
    text = open(path, encoding="utf-8").read()
    cur = None
    out = []
    buf = None
    for ln in text.splitlines():
        m = re.match(r"^([A-Za-z0-9_.\-]+):\s*$", ln)
        if m:
            cur = m.group(1)
            continue
        if buf is not None:
            buf += " " + ln.strip()
            if "]" in ln:
                nums = [int(t) for t in re.findall(r"-?\d+", buf)]
                if len(nums) == N:
                    out.append((cur, nums))
                buf = None
            continue
        mm = re.search(r"lookup_table:\s*\[(.*)", ln)
        if mm:
            buf = mm.group(1)
            if "]" in ln:
                nums = [int(t) for t in re.findall(r"-?\d+", buf)]
                if len(nums) == N:
                    out.append((cur, nums))
                buf = None
    return out


def main():
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    N, fields, CX = build(n)
    print(f"n={n}: irreducible fields = {[hex(f) for f in fields]}")

    # --- calibrate on random permutations ---
    trials = 4000
    rng = random.Random(1954)
    gaps = []
    for _ in range(trials):
        p = list(range(N))
        rng.shuffle(p)
        _, g = detector(p, N, fields, CX)
        gaps.append(g)
    gaps.sort()
    gmax = gaps[-1]
    print(f"random baseline ({trials} perms): gap max={gmax}, "
          f"p99={gaps[int(trials*0.99)-1]}")
    thr = gmax + 1

    # --- controls ---
    for m in fields:
        top, g = detector(pure_log(m, n), N, fields, CX)
        print(f"  control pure-log in {hex(m)}: top field {hex(top[1])}, "
              f"D={top[0]}, gap={g}")

    # --- scan corpus ---
    paths = sys.argv[1].split(",")
    allt = []
    for p in paths:
        allt += parse_tables(p, n)
    perms = [(nm, t) for nm, t in allt if sorted(t) == list(range(N))]
    print(f"\nscanning {len(perms)} bijective {n}-bit S-boxes "
          f"(LOG threshold gap>={thr})...")
    hits = []
    for nm, t in perms:
        top, g = detector(t, N, fields, CX)
        if g >= thr:
            hits.append((g, nm, top[1], top[0], top[2]))
    hits.sort(reverse=True)
    print(f"\nLOG hits (gap>={thr}): {len(hits)}")
    for g, nm, field, D, c in hits[:40]:
        print(f"   {nm:18s} field {hex(field)} g={hex(c)} D={D} gap={g}")
    if not hits:
        print("   none — no hidden logarithm in this corpus at this n.")


if __name__ == "__main__":
    main()
