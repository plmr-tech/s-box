"""Reconstruct the Kuznyechik S-box pi from Perrin's TKlog construction.

This is the "proof of structure": pi is built from a short algebraic formula. A
genuinely random permutation has no such description.

Source of the construction: L. Perrin, "Partitions in the S-Box of Streebog and
Kuznyechik", ToSC 2019, Appendix E (SAGE script). Here it is rewritten in pure
Python and checked byte for byte against the official pi table in
src/dilithium/sbox.py.

KEY DETAIL: pi's structure is defined over GF(2^8) with modulus
x^8+x^4+x^3+x^2+1 = 0x11D, whereas the Kuznyechik cipher itself works in the
field with modulus x^8+x^7+x^6+x+1 = 0x1C3. The hidden structure lives in a
DIFFERENT field from the cipher's linear layer; the 2025 paper also builds on
this mismatch.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from dilithium.sbox import PI  # noqa: E402

# --- the field in which pi's structure is defined (NOT the cipher field) ----
TKLOG_MODULUS = 0x11D   # x^8 + x^4 + x^3 + x^2 + 1
ALPHA = 0x02            # generator: a root of the modulus (the element x)


def _mul(a: int, b: int, mod: int) -> int:
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r & 0xFF


def _build_log_tables(mod: int, alpha: int):
    """exp[e] = alpha^e, log[v] = e. Check that alpha is a generator."""
    exp = [0] * 255
    log = [None] * 256
    v = 1
    for e in range(255):
        exp[e] = v
        log[v] = e
        v = _mul(v, alpha, mod)
    assert v == 1, "alpha is not a generator: the cycle did not close at 255"
    assert all(log[k] is not None for k in range(1, 256)), \
        "alpha is not a generator: not all nonzero elements are covered"
    return exp, log


EXP, LOG = _build_log_tables(TKLOG_MODULUS, ALPHA)

# --- TKlog parameters (from Appendix E of Perrin's paper) -------------------
S = [0, 12, 9, 8, 7, 4, 14, 6, 5, 10, 2, 11, 1, 3, 13]
LAMBDA_VECTORS = [0x12, 0x26, 0x24, 0x30]
CSTTE = 0xFC


def kappa(x: int) -> int:
    """kappa: an F2-linear map 4->8 bits plus a shift by the constant cstte."""
    result = 0
    for j in range(4):
        if (x >> j) & 1:
            result ^= LAMBDA_VECTORS[j]
    return result ^ CSTTE


def tklog_pi() -> list[int]:
    """Build the pi table from the TKlog construction."""
    pi = [kappa(0)]                       # pi[0]
    for x in range(1, 256):
        l = LOG[x]                        # discrete logarithm of x base alpha
        # alpha^255 = alpha^0 = 1: for x=1 take the logarithm as 255, not 0 — the
        # construction requires it (SAGE's ._log_repr() in Perrin behaves the same).
        if l == 0:
            l = 255
        i, j = l % 17, l // 17
        if i == 0:
            y = kappa(16 - j)
        else:
            gf_elmt = EXP[(17 * S[j]) % 255]   # (alpha^17)^{s[j]}
            y = kappa(16 - i) ^ gf_elmt
        pi.append(y)
    return pi


def main():
    built = tklog_pi()
    official = list(PI)

    print("=" * 64)
    print("Reconstructing Kuznyechik pi from the TKlog construction (Perrin, 2019)")
    print("=" * 64)
    print(f"\nStructure field : GF(2^8) mod 0x{TKLOG_MODULUS:03X} "
          f"(x^8+x^4+x^3+x^2+1)")
    print(f"Cipher field    : GF(2^8) mod 0x1C3 (x^8+x^7+x^6+x+1)  <- different!")
    print(f"Parameters      : {len(S)} numbers in s, 4 lambda vectors, "
          f"1 constant 0x{CSTTE:02X}")

    match = built == official
    diffs = [(x, built[x], official[x]) for x in range(256) if built[x] != official[x]]

    print(f"\npi[0] from the construction = 0x{built[0]:02X}  "
          f"(official 0x{official[0]:02X})")
    print(f"Match with the official pi table: "
          f"{'YES, bit for bit' if match else 'NO'}")
    if not match:
        print(f"  mismatches: {len(diffs)} (first 5: {diffs[:5]})")
    else:
        print("\n  Result: the whole 256-value pi table comes from ~20 constants")
        print("  and a discrete logarithm. A RANDOM permutation has no such short")
        print("  exact description. This is direct evidence that pi is")
        print("  deliberately constructed, not pseudo-random.")

    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"),
                exist_ok=True)
    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "tklog_check.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"match={match}\n")
        f.write(f"tklog_modulus=0x{TKLOG_MODULUS:X} cipher_modulus=0x1C3\n")
        f.write("built_pi=" + ",".join(str(v) for v in built) + "\n")
    print(f"\n[saved to results/tklog_check.txt]")
    return 0 if match else 1


if __name__ == "__main__":
    sys.exit(main())
