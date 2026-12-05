"""Run the field-scan detector on a battery of standard 8-bit S-boxes.

Goal: check specificity — does the detector light up ONLY on the log->linear
(Streebog/Kuznyechik) shape, with no false positives on independently designed
S-boxes? S-boxes are generated from their definitions (no transcription risk).
"""
import os
import random
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from sbox import PI                                    # noqa: E402
from field_scan import irreducible_degree8, detector_a0, pure_log, pure_exp  # noqa: E402

N = 256


def gmul(a, b, mod):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r & 0xFF


def inverse_table(mod=0x11B):
    """x -> x^{-1} in GF(2^8)/mod (0 -> 0): the AES power map x^254."""
    inv = [0] * N
    for x in range(1, N):
        for y in range(1, N):
            if gmul(x, y, mod) == 1:
                inv[x] = y
                break
    return inv


def aes_sbox():
    """AES S-box = inverse in GF(2^8)/0x11B then the AES affine map."""
    inv = inverse_table(0x11B)

    def rotl8(v, k):
        return ((v << k) | (v >> (8 - k))) & 0xFF
    s = []
    for x in range(N):
        a = inv[x]
        s.append(a ^ rotl8(a, 1) ^ rotl8(a, 2) ^ rotl8(a, 3) ^ rotl8(a, 4) ^ 0x63)
    return s


def random_perm(seed=1954):
    rng = random.Random(seed)
    p = list(range(N))
    rng.shuffle(p)
    return p


def scan(S):
    fields = irreducible_degree8()
    scores = sorted(((detector_a0(S, m)[0], m, detector_a0(S, m)[1])
                     for m in fields), reverse=True)
    return scores[0], scores[1]


def main():
    aes = aes_sbox()
    assert aes[0] == 0x63 and aes[1] == 0x7c and aes[0x53] == 0xed, \
        "AES S-box generation is wrong"
    print("AES S-box generated correctly (S[0]=0x63, S[1]=0x7c, S[0x53]=0xed)\n")

    battery = [
        ("Kuznyechik/Streebog pi", list(PI)),   # positive: log -> linear
        ("AES S-box", aes),                      # inverse + affine
        ("bare inverse x^254 (0x11B)", inverse_table(0x11B)),
        ("random permutation", random_perm()),
        ("pure log (0x11D) [control]", pure_log(0x11D)),
        ("pure exp (0x11D) [control]", pure_exp(0x11D)),
    ]

    print(f"{'S-box':32s} {'top field':>10} {'D':>5} {'gap':>5}  verdict")
    print("-" * 78)
    for name, S in battery:
        top, second = scan(S)
        gap = top[0] - second[0]
        verdict = (f"LOG -> field 0x{top[1]:X}, g=0x{top[2]:02X}"
                   if gap >= 8 else "flat (not log)")
        print(f"{name:32s} {('0x%X'%top[1]):>10} {top[0]:>5} {gap:>5}  {verdict}")


if __name__ == "__main__":
    main()
