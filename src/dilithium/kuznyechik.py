"""Блочный шифр «Кузнечик» (ГОСТ Р 34.12-2015 / RFC 7801).

Блок 128 бит, ключ 256 бит, 10 раундов. Реализация учебная и прямолинейная:
каждое преобразование (X, S, L, развёртка ключа) написано так, чтобы его можно
было построчно сверить с RFC 7801. Корректность проверяется контрольными
примерами в tests/.

Представление блока: объект `bytes` длины 16 в «естественном» порядке hex-строки,
то есть block[0] — старший байт a15 (левый в записи), block[15] — младший a0.
"""

from .gf import gf_mul
from .sbox import PI, PI_INV

BLOCK = 16   # байт в блоке (128 бит)
KEY = 32     # байт в ключе (256 бит)
ROUNDS = 10

# Коэффициенты линейного преобразования l, выровненные по позиции байта в блоке:
# COEF[0] умножает a15, ..., COEF[15] умножает a0 (RFC 7801, раздел 4.2).
COEF = (148, 32, 133, 16, 194, 192, 1, 251, 1, 192, 194, 16, 133, 32, 148, 1)


# --- элементарные преобразования над 128-битным блоком -----------------------

def x_transform(block: bytes, key: bytes) -> bytes:
    """X[k](a) = k XOR a."""
    return bytes(b ^ k for b, k in zip(block, key))


def s_transform(block: bytes) -> bytes:
    """S: побайтовая замена через π."""
    return bytes(PI[b] for b in block)


def s_inv_transform(block: bytes) -> bytes:
    """S^(-1): побайтовая замена через π^(-1)."""
    return bytes(PI_INV[b] for b in block)


def _l_func(block: bytes) -> int:
    """l(a15,...,a0): линейная комбинация байтов в поле GF(2^8). Возвращает байт."""
    acc = 0
    for coef, byte in zip(COEF, block):
        acc ^= gf_mul(coef, byte)
    return acc


def r_transform(block: bytes) -> bytes:
    """R(a15||...||a0) = l(...) || a15 || ... || a1 (один шаг LFSR)."""
    t = _l_func(block)
    return bytes((t,)) + block[:-1]


def r_inv_transform(block: bytes) -> bytes:
    """R^(-1): обратный шаг LFSR.

    R^(-1)(a15||...||a0) = a14||...||a0||l(a14,...,a0,a15):
    сдвигаем влево и дописываем справа l, посчитанную от сдвинутого состояния.
    """
    shifted = block[1:] + block[:1]      # a14..a0, a15 (a15 временно в конце)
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
    """LSX[k](a) = L(S(X[k](a))) — один полный раунд (X применяется первым)."""
    return l_transform(s_transform(x_transform(block, key)))


# --- развёртка ключа ----------------------------------------------------------

def _f(k: bytes, a1: bytes, a0: bytes):
    """F[k](a1,a0) = (LSX[k](a1) XOR a0, a1)."""
    return x_transform(lsx(a1, k), a0), a1


def _round_constants() -> list[bytes]:
    """C_i = L(Vec_128(i)), i = 1..32."""
    consts = []
    for i in range(1, 33):
        vec = i.to_bytes(BLOCK, "big")   # Vec_128(i): 128-битная запись числа i
        consts.append(l_transform(vec))
    return consts


def key_schedule(key: bytes) -> list[bytes]:
    """Возвращает 10 раундовых ключей K_1..K_10 из 256-битного ключа."""
    if len(key) != KEY:
        raise ValueError(f"ключ должен быть {KEY} байт (256 бит)")
    c = _round_constants()
    keys = [key[:BLOCK], key[BLOCK:]]    # K_1, K_2
    k_odd, k_even = keys[0], keys[1]
    for i in range(1, 5):                # четыре пары -> K_3..K_10
        a1, a0 = k_odd, k_even
        for j in range(8):               # восемь F-шагов на пару
            a1, a0 = _f(c[8 * (i - 1) + j], a1, a0)
        k_odd, k_even = a1, a0
        keys.append(k_odd)
        keys.append(k_even)
    return keys                          # ровно 10 ключей


# --- шифр ---------------------------------------------------------------------

def encrypt_block(block: bytes, round_keys: list[bytes]) -> bytes:
    """E(a) = X[K10] LSX[K9] ... LSX[K1](a)."""
    if len(block) != BLOCK:
        raise ValueError(f"блок должен быть {BLOCK} байт")
    for rk in round_keys[:ROUNDS - 1]:   # K_1..K_9
        block = lsx(block, rk)
    return x_transform(block, round_keys[ROUNDS - 1])   # финальный X[K_10]


def decrypt_block(block: bytes, round_keys: list[bytes]) -> bytes:
    """D(b): инверсия E. Поскольку (LSX[k])^(-1) = X[k] S^(-1) L^(-1),

        D(b) = X[K1] S^(-1) L^(-1) ... X[K9] S^(-1) L^(-1) X[K10](b),

    то есть сначала X[K10], затем для K_9..K_1 подряд: L^(-1), S^(-1), X[k].
    Порядок (L^(-1) раньше S^(-1)) сверен по разбору примера в RFC 7801 §5.6.
    """
    if len(block) != BLOCK:
        raise ValueError(f"блок должен быть {BLOCK} байт")
    block = x_transform(block, round_keys[ROUNDS - 1])          # X[K_10]
    for rk in reversed(round_keys[:ROUNDS - 1]):                # K_9, K_8, ..., K_1
        block = x_transform(s_inv_transform(l_inv_transform(block)), rk)
    return block
