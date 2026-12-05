"""The Kuznyechik block cipher (GOST R 34.12-2015 / RFC 7801).

128-bit block, 256-bit key, 10 rounds. The implementation is deliberately
straightforward: each transformation (X, S, L, key schedule) is written so it
can be checked line by line against RFC 7801. Correctness is verified by the
tests in tests/.

Block representation: a `bytes` object of length 16 in the natural hex-string
order, i.e. block[0] is the most significant byte a15 (leftmost in writing) and
block[15] is the least significant a0.
"""

from .gf import gf_mul
from .sbox import PI, PI_INV

BLOCK = 16   # bytes per block (128 bits)
KEY = 32     # bytes per key (256 bits)
ROUNDS = 10

# Coefficients of the linear transform l, aligned with the byte position in the
# block: COEF[0] multiplies a15, ..., COEF[15] multiplies a0 (RFC 7801, 4.2).
COEF = (148, 32, 133, 16, 194, 192, 1, 251, 1, 192, 194, 16, 133, 32, 148, 1)


# --- elementary transforms on a 128-bit block -------------------------------

def x_transform(block: bytes, key: bytes) -> bytes:
    """X[k](a) = k XOR a."""
    return bytes(b ^ k for b, k in zip(block, key))


def s_transform(block: bytes) -> bytes:
    """S: byte-wise substitution through pi."""
    return bytes(PI[b] for b in block)


def s_inv_transform(block: bytes) -> bytes:
    """S^(-1): byte-wise substitution through pi^(-1)."""
    return bytes(PI_INV[b] for b in block)


def _l_func(block: bytes) -> int:
    """l(a15,...,a0): a linear combination of the bytes in GF(2^8). Returns a byte."""
    acc = 0
    for coef, byte in zip(COEF, block):
        acc ^= gf_mul(coef, byte)
    return acc


def r_transform(block: bytes) -> bytes:
    """R(a15||...||a0) = l(...) || a15 || ... || a1 (one LFSR step)."""
    t = _l_func(block)
    return bytes((t,)) + block[:-1]


def r_inv_transform(block: bytes) -> bytes:
    """R^(-1): the inverse LFSR step.

    R^(-1)(a15||...||a0) = a14||...||a0||l(a14,...,a0,a15): shift left and append
    on the right the l computed from the shifted state.
    """
    shifted = block[1:] + block[:1]      # a14..a0, a15 (a15 temporarily at the end)
    t = _l_func(shifted)
    return block[1:] + bytes((t,))


def l_transform(block: bytes) -> bytes:
    """L = R^16."""
    for _ in range(BLOCK):
        block = r_transform(block)
    return block


def l_inv_transform(block: bytes) -> bytes:
    """L^(-1) = (R^(-1))^16."""
    for _ in range(BLOCK):
        block = r_inv_transform(block)
    return block


def lsx(block: bytes, key: bytes) -> bytes:
    """LSX[k](a) = L(S(X[k](a))) — one full round (X applied first)."""
    return l_transform(s_transform(x_transform(block, key)))


# --- key schedule -----------------------------------------------------------

def _f(k: bytes, a1: bytes, a0: bytes):
    """F[k](a1,a0) = (LSX[k](a1) XOR a0, a1)."""
    return x_transform(lsx(a1, k), a0), a1


def _round_constants() -> list[bytes]:
    """C_i = L(Vec_128(i)), i = 1..32."""
    consts = []
    for i in range(1, 33):
        vec = i.to_bytes(BLOCK, "big")   # Vec_128(i): the 128-bit representation of i
        consts.append(l_transform(vec))
    return consts


def key_schedule(key: bytes) -> list[bytes]:
    """Return the 10 round keys K_1..K_10 from a 256-bit key."""
    if len(key) != KEY:
        raise ValueError(f"key must be {KEY} bytes (256 bits)")
    c = _round_constants()
    keys = [key[:BLOCK], key[BLOCK:]]    # K_1, K_2
    k_odd, k_even = keys[0], keys[1]
    for i in range(1, 5):                # four pairs -> K_3..K_10
        a1, a0 = k_odd, k_even
        for j in range(8):               # eight F-steps per pair
            a1, a0 = _f(c[8 * (i - 1) + j], a1, a0)
        k_odd, k_even = a1, a0
        keys.append(k_odd)
        keys.append(k_even)
    return keys                          # exactly 10 keys


# --- the cipher -------------------------------------------------------------

def encrypt_block(block: bytes, round_keys: list[bytes]) -> bytes:
    """E(a) = X[K10] LSX[K9] ... LSX[K1](a)."""
    if len(block) != BLOCK:
        raise ValueError(f"block must be {BLOCK} bytes")
    for rk in round_keys[:ROUNDS - 1]:   # K_1..K_9
        block = lsx(block, rk)
    return x_transform(block, round_keys[ROUNDS - 1])   # final X[K_10]


def decrypt_block(block: bytes, round_keys: list[bytes]) -> bytes:
    """D(b): inverse of E. Since (LSX[k])^(-1) = X[k] S^(-1) L^(-1),

        D(b) = X[K1] S^(-1) L^(-1) ... X[K9] S^(-1) L^(-1) X[K10](b),

    i.e. first X[K10], then for K_9..K_1 in turn: L^(-1), S^(-1), X[k].
    The order (L^(-1) before S^(-1)) was checked against the worked example in
    RFC 7801 section 5.6.
    """
    if len(block) != BLOCK:
        raise ValueError(f"block must be {BLOCK} bytes")
    block = x_transform(block, round_keys[ROUNDS - 1])          # X[K_10]
    for rk in reversed(round_keys[:ROUNDS - 1]):                # K_9, K_8, ..., K_1
        block = x_transform(s_inv_transform(l_inv_transform(block)), rk)
    return block
