"""Теоремы о A(k): структура (2^j/2^j-1) и замкнутая форма максимума."""
from collections import Counter


def A(k, n):
    M = 2**n - 1
    return max(Counter(((t + k) % M) ^ t for t in range(M)).values())


def is_pow2(x):
    return x != 0 and (x & (x - 1)) == 0


def test_shape_power_of_two():
    """Теорема 1: все A(k) вида 2^j или 2^j-1."""
    for n in (4, 5, 6, 8):
        for k in range(1, 2**n - 1):
            a = A(k, n)
            assert any(a == 2**j or a == 2**j - 1 for j in range(n + 1)), (n, k, a)


def test_maximum_closed_form():
    """Теорема 2: max A = 2^{n-1}-1, достигается ⟺ k или M-k степень двойки."""
    for n in (4, 5, 6, 8):
        M = 2**n - 1
        mx = 2**(n - 1) - 1
        maxers = {k for k in range(1, M) if A(k, n) == mx}
        charac = {k for k in range(1, M) if is_pow2(k) or is_pow2(M - k)}
        assert maxers == charac, n
        assert len(maxers) == 2 * n
        assert A(1, n) == mx                       # головной случай c=g


def test_rotation_symmetry():
    """A(2k mod M) = A(k) (ротационная симметрия доказательства)."""
    for n in (5, 6, 8):
        M = 2**n - 1
        for k in range(1, M):
            assert A((2 * k) % M, n) == A(k, n), (n, k)


def test_inversion_symmetry():
    """A(k) = A(M-k) (наша лемма δ_c=δ_{c^-1})."""
    for n in (5, 6, 8):
        M = 2**n - 1
        for k in range(1, M):
            assert A(M - k, n) == A(k, n), (n, k)


if __name__ == "__main__":
    test_shape_power_of_two(); print("OK  Теорема 1: форма 2^j / 2^j-1")
    test_maximum_closed_form(); print("OK  Теорема 2: максимум и его носитель")
    test_rotation_symmetry(); print("OK  ротационная симметрия A(2k)=A(k)")
    test_inversion_symmetry(); print("OK  инверсная симметрия A(k)=A(M-k)")
    print("Все теоремы о A(k) подтверждены.")
