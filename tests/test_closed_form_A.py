"""Theorems about A(k): structure (2^j/2^j-1) and the closed-form maximum."""
from collections import Counter


def A(k, n):
    M = 2**n - 1
    return max(Counter(((t + k) % M) ^ t for t in range(M)).values())


def is_pow2(x):
    return x != 0 and (x & (x - 1)) == 0


def test_shape_power_of_two():
    """Theorem 1: all A(k) are of the form 2^j or 2^j-1."""
    for n in (4, 5, 6, 8):
        for k in range(1, 2**n - 1):
            a = A(k, n)
            assert any(a == 2**j or a == 2**j - 1 for j in range(n + 1)), (n, k, a)


def test_maximum_closed_form():
    """Theorem 2: max A = 2^{n-1}-1, attained iff k or M-k is a power of two."""
    for n in (4, 5, 6, 8):
        M = 2**n - 1
        mx = 2**(n - 1) - 1
        maxers = {k for k in range(1, M) if A(k, n) == mx}
        charac = {k for k in range(1, M) if is_pow2(k) or is_pow2(M - k)}
        assert maxers == charac, n
        assert len(maxers) == 2 * n
        assert A(1, n) == mx                       # the headline case c=g


def test_rotation_symmetry():
    """A(2k mod M) = A(k) (the rotation symmetry used in the proof)."""
    for n in (5, 6, 8):
        M = 2**n - 1
        for k in range(1, M):
            assert A((2 * k) % M, n) == A(k, n), (n, k)


def test_inversion_symmetry():
    """A(k) = A(M-k) (our lemma delta_c = delta_{c^-1})."""
    for n in (5, 6, 8):
        M = 2**n - 1
        for k in range(1, M):
            assert A(M - k, n) == A(k, n), (n, k)


if __name__ == "__main__":
    test_shape_power_of_two(); print("OK  Theorem 1: shape 2^j / 2^j-1")
    test_maximum_closed_form(); print("OK  Theorem 2: maximum and its support")
    test_rotation_symmetry(); print("OK  rotation symmetry A(2k)=A(k)")
    test_inversion_symmetry(); print("OK  inversion symmetry A(k)=A(M-k)")
    print("All theorems about A(k) confirmed.")
