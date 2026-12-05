"""Numerical analysis of the Kuznyechik S-box pi.

We compute the basic cryptographic metrics of pi and compare them with a typical
random bijection 8->8. The point is to reproduce the motivation of the
Biryukov-Perrin-Udovenko and Perrin work: to show that pi does not behave like a
random permutation, hence it has structure.

All numbers are printed and saved to results/sbox_metrics.txt. Nothing is tuned:
whatever is computed is reported.
"""
import os
import random
import sys

try:                                   # on Windows the console is cp1251 by default
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from dilithium.sbox import PI  # noqa: E402

N = 256


def ddt_max(sbox) -> int:
    """Differential uniformity: max over (a!=0,b) of #{x: S(x)^S(x^a)=b}.

    Lower is better against differential cryptanalysis. The ideal for 8-bit (AES)
    is 4; a random permutation is usually noticeably higher.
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
    """Linearity: max over nonzero masks (a,b) of the Walsh correlation modulus.

    Lower is better. AES is 32.
    """
    best = 0
    for b in range(1, N):
        f = [1 - 2 * (bin(b & sbox[x]).count("1") & 1) for x in range(N)]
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
    """Algebraic degree: max degree of the ANF over all 255 components b.S(x).

    A low degree is dangerous (algebraic attacks). A good 8-bit S-box is 7.
    """
    def anf_degree(truth):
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
    """Distribution of differential uniformity and linearity over random permutations."""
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
    log("Analysis of the Kuznyechik S-box pi (GOST R 34.12-2015)")
    log("=" * 64)

    du = ddt_max(PI)
    lin = linearity(PI)
    deg = algebraic_degree(PI)
    fps = fixed_points(PI)

    log("\nMetrics of pi:")
    log(f"  differential uniformity (DDT max) : {du}")
    log(f"  linearity (Walsh max)             : {lin}")
    log(f"  algebraic degree                  : {deg}")
    log(f"  fixed points pi(x)=x              : "
        f"{len(fps)} {fps if fps else ''}")
    log(f"  is an involution                  : {is_involution(PI)}")

    log("\nFor comparison — the AES S-box (known values):")
    log("  differential uniformity 4, linearity 32, degree 7")

    trials = 300
    log(f"\nRandom permutations 8->8 (sample {trials}, seed=1954):")
    rdu, rlin = random_baseline(trials)
    log(f"  differential uniformity: min={min(rdu)} mean={sum(rdu)/trials:.1f} "
        f"max={max(rdu)}")
    log(f"  linearity              : min={min(rlin)} mean={sum(rlin)/trials:.1f} "
        f"max={max(rlin)}")
    worse_du = sum(1 for v in rdu if v <= du)
    log(f"  randoms with differential uniformity <= {du}: {worse_du}/{trials}")

    log("\nConclusion (numeric, without interpreting the structure):")
    log("  pi is not an involution and has full degree — that is normal.")
    log("  The key point of Perrin's work is not these numbers themselves but")
    log("  that pi is reproduced exactly by a short algebraic construction (TKlog),")
    log("  which a genuinely random permutation cannot have. Reproducing the")
    log("  construction itself is the next step (see PLAN.md, Stage 2).")

    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"),
                exist_ok=True)
    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "sbox_metrics.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"\n[saved to results/sbox_metrics.txt]")


if __name__ == "__main__":
    main()
