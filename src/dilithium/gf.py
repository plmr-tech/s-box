"""Finite field GF(2^8) arithmetic for the Kuznyechik cipher.

The field is GF(2)[x] / p(x) with p(x) = x^8 + x^7 + x^6 + x + 1 (RFC 7801,
section 3.2, denoted Q). In bit form the modulus polynomial is

    x^8 + x^7 + x^6 + x + 1  ->  1 1100 0011b = 0x1C3.

Field elements are integers 0..255: bit i is the coefficient of x^i (the least
significant bit is the constant term), as fixed by the map delta in RFC 7801.
"""

# Irreducible polynomial of the Kuznyechik field: x^8+x^7+x^6+x+1.
MODULUS = 0x1C3  # 451


def gf_mul(a: int, b: int) -> int:
    """Multiplication in GF(2^8) modulo p(x)=x^8+x^7+x^6+x+1.

    Classic "Russian peasant" multiplication: XOR the shifts of a, and on
    overflow past bit 8 reduce modulo the polynomial (by XOR).
    """
    a &= 0xFF
    b &= 0xFF
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:          # left the 8-bit range -> reduce modulo p(x)
            a ^= MODULUS
        a &= 0x1FF             # keep room for the potential 9th bit before the check
    return result & 0xFF
