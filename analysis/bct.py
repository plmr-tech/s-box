"""Boomerang Connectivity Table (BCT) of the Kuznyechik S-box pi, and its structure.

BCT (Cid, Huang, Peyrin, Sasaki, Song, EUROCRYPT 2018):
    BCT[a][b] = #{ x : pi^{-1}(pi(x) XOR b) XOR pi^{-1}(pi(x XOR a) XOR b) = a },  a,b != 0.
Boomerang uniformity = max_{a,b!=0} BCT[a][b].

Stage 3C question: does the same "field mismatch" (0x1C3 cipher vs 0x11D hidden)
that governs the DIFFERENTIALS imprint on the BCT?

Step 1 (this file): compute the BCT, its maximum, where it is attained, and the
distribution of values. The structure vs the fields is checked separately.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from dilithium.sbox import PI, PI_INV        # noqa: E402

N = 256
P = bytes(PI)
Pi = bytes(PI_INV)


def boomerang_uniformity():
    """Return (maximum, list of (a,b) at the maximum, distribution of values)."""
    best = 0
    argmax = []
    dist = {}
    for a in range(1, N):
        Pa = [P[x ^ a] for x in range(N)]     # pi(x^a)
        Px = P                                 # pi(x)
        for b in range(1, N):
            cnt = 0
            for x in range(N):
                if Pi[Px[x] ^ b] ^ Pi[Pa[x] ^ b] == a:
                    cnt += 1
            dist[cnt] = dist.get(cnt, 0) + 1
            if cnt > best:
                best = cnt
                argmax = [(a, b)]
            elif cnt == best:
                argmax.append((a, b))
    return best, argmax, dist


def main():
    print("=" * 66)
    print("BCT of the Kuznyechik S-box pi: boomerang uniformity and distribution")
    print("=" * 66)
    best, argmax, dist = boomerang_uniformity()
    print(f"\nboomerang uniformity = {best}")
    print(f"(for comparison: differential uniformity of pi = 8)")
    print(f"number of cells (a,b) at the maximum: {len(argmax)}")
    print(f"first maxima (a,b): {[(f'{a:02X}',f'{b:02X}') for a,b in argmax[:12]]}")

    print("\ndistribution of BCT[a][b] values (value: how many cells):")
    for v in sorted(dist):
        bar = "#" * min(60, dist[v] // 50)
        print(f"   {v:3d}: {dist[v]:6d} {bar}")

    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"),
                exist_ok=True)
    path = os.path.join(os.path.dirname(__file__), "..", "results", "bct_summary.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"boomerang_uniformity={best}\n")
        f.write(f"num_argmax={len(argmax)}\n")
        f.write("argmax(a,b): " + ",".join(f"{a:02X}/{b:02X}" for a, b in argmax) + "\n")
        f.write("dist(value:count):\n")
        for v in sorted(dist):
            f.write(f"  {v}:{dist[v]}\n")
    print(f"\n[saved to results/bct_summary.txt]")


if __name__ == "__main__":
    main()
