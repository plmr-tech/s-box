"""ARX bridge, the clean part: A(k) is a one's-complement addition-by-constant
differential, and it is constant on cyclotomic cosets (rotation classes) of k.

A(k) = max_b #{ t in Z/M : ((t+k) mod M) XOR t = b },  M = 2^n - 1,
i.e. the differential of addition of the constant k modulo 2^n - 1 (one's-complement,
end-around carry). This is the ARX view of the log S-box spectrum.

A direct O(n) carry formula is complicated by the one's-complement wrap (whenever
the ordinary sum equals the all-ones word it folds to 0, changing the difference).
But the rotation symmetry A(2k) = A(k) (proved: *2 is a cyclic bit rotation in
Z/(2^n-1)) means A is constant on the cyclotomic coset {k, 2k, 4k, ...} of k.
So the whole spectrum is determined by one representative per coset (~36 for n=8),
which we verify here.
"""
import sys
from collections import Counter

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def A(k, n):
    M = (1 << n) - 1
    return max(Counter(((t + k) % M) ^ t for t in range(M)).values())


def cyclotomic_cosets(n):
    """Partition {1..M-1} into orbits under k -> 2k mod M, M = 2^n - 1."""
    M = (1 << n) - 1
    seen = [False] * M
    cosets = []
    for k in range(1, M):
        if seen[k]:
            continue
        orbit = []
        x = k
        while not seen[x]:
            seen[x] = True
            orbit.append(x)
            x = (2 * x) % M
        cosets.append(orbit)
    return cosets


def main():
    print("A(k) is constant on cyclotomic cosets (rotation classes) of k")
    print("=" * 62)
    all_ok = True
    for n in (4, 5, 6, 7, 8):
        M = (1 << n) - 1
        cosets = cyclotomic_cosets(n)
        ok = True
        for orbit in cosets:
            vals = {A(k, n) for k in orbit}
            if len(vals) != 1:
                ok = False
                break
        all_ok &= ok
        # fast spectrum from one rep per coset
        reps = [orbit[0] for orbit in cosets]
        spectrum_full = {k: A(k, n) for k in range(1, M)}
        spectrum_fast = {}
        for orbit in cosets:
            v = A(orbit[0], n)
            for k in orbit:
                spectrum_fast[k] = v
        match = spectrum_fast == spectrum_full
        print(f"  n={n}: {len(cosets):2d} cosets cover {M-1} values; "
              f"A constant on each: {ok}; fast==full: {match}")
    print()
    print("So the full extended-differential spectrum of a log S-box is determined")
    print("by ~one representative per cyclotomic coset (the rotation/ARX structure).")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
