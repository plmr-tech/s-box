"""Task 3, maximised: broad battery + a statistical baseline for the detector.

We characterise the field-scan detector rigorously:
  - a random baseline (many permutations) gives the false-positive gap threshold;
  - a battery of real / def-generated S-boxes is scanned for hidden log structure.

Detector: for a permutation S, the a=0 slice
    D_m(S) = max_{c != 0,1} max_b #{ x : S(c*x) XOR S(x) = b }  in field m,
scanned over all 30 irreducible GF(2^8) fields. The "gap" = top D minus 2nd D
across fields; a large gap means a single field resonates (log structure there).
"""
import os
import random
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from sbox import PI, H                                   # noqa: E402
from field_scan import irreducible_degree8, pure_log, pure_exp  # noqa: E402

N = 256
FIELDS = irreducible_degree8()


def _fmul(a, b, mod):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r & 0xFF


# precompute, per field, the list cx[c] = [c*x for x in 0..255]
CX = {}
for m in FIELDS:
    CX[m] = [[_fmul(c, x, m) for x in range(N)] for c in range(N)]


def top2_gap(S):
    """Return (top_val, top_field, top_c, gap) of the detector over all fields."""
    Sm = bytes(S)
    best = []
    for m in FIELDS:
        cxm = CX[m]
        fbest = 0
        fc = 0
        for c in range(2, N):
            cx = cxm[c]
            counts = [0] * N
            for x in range(N):
                counts[Sm[cx[x]] ^ Sm[x]] += 1
            mx = max(counts)
            if mx > fbest:
                fbest, fc = mx, c
        best.append((fbest, m, fc))
    best.sort(reverse=True)
    return best[0][0], best[0][1], best[0][2], best[0][0] - best[1][0]


def main():
    # --- statistical baseline over random permutations ---
    trials = 400
    print(f"Random baseline: {trials} permutations (establishing the gap threshold)...")
    rng = random.Random(1954)
    gaps = []
    t0 = time.time()
    for _ in range(trials):
        p = list(range(N))
        rng.shuffle(p)
        _, _, _, g = top2_gap(p)
        gaps.append(g)
    gaps.sort()
    print(f"  done in {time.time()-t0:.0f}s")
    print(f"  gap: min={gaps[0]} median={gaps[trials//2]} "
          f"p99={gaps[int(trials*0.99)-1]} max={gaps[-1]}")
    threshold = gaps[-1] + 1
    print(f"  => false-positive threshold (max random gap + 1): {threshold}")

    # --- battery ---
    battery = [
        ("Kuznyechik/Streebog pi", list(PI)),
        ("BelT H", list(H)),
        ("pure log 0x11D (g=02)", pure_log(0x11D, 0x02)),
        ("pure log 0x163 (g=02)", pure_log(0x163, 0x02)),
        ("pure exp 0x11D (g=02)", pure_exp(0x11D, 0x02)),
        ("AES S-box", _aes()),
        ("bare inverse x^254 (0x11B)", _inverse(0x11B)),
    ]
    print(f"\nBattery scan (threshold for LOG verdict: gap >= {threshold}):")
    print(f"{'S-box':30s} {'field':>8} {'D':>5} {'c':>5} {'gap':>5}  verdict")
    print("-" * 74)
    for name, S in battery:
        val, m, c, gap = top2_gap(S)
        verdict = (f"LOG -> 0x{m:X}, g=0x{c:02X}" if gap >= threshold
                   else "flat")
        print(f"{name:30s} {('0x%X'%m):>8} {val:>5} {('0x%02X'%c):>5} {gap:>5}  {verdict}")


def _inverse(mod):
    inv = [0] * N
    for x in range(1, N):
        for y in range(1, N):
            if _fmul(x, y, mod) == 1:
                inv[x] = y
                break
    return inv


def _aes():
    inv = _inverse(0x11B)
    def r(v, k): return ((v << k) | (v >> (8 - k))) & 0xFF
    return [inv[x] ^ r(inv[x], 1) ^ r(inv[x], 2) ^ r(inv[x], 3) ^ r(inv[x], 4) ^ 0x63
            for x in range(N)]


if __name__ == "__main__":
    main()
