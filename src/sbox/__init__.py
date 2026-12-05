"""Implementation of the Kuznyechik block cipher (GOST R 34.12-2015) and the
BelT S-box, re-exported for convenient `from sbox import ...` access."""

from .kuznyechik import (
    encrypt_block,
    decrypt_block,
    key_schedule,
    s_transform,
    s_inv_transform,
    l_transform,
    l_inv_transform,
    r_transform,
    lsx,
)
from .sbox import PI, PI_INV
from .belt_sbox import H, H_INV
from .gf import gf_mul

__all__ = [
    "encrypt_block", "decrypt_block", "key_schedule",
    "s_transform", "s_inv_transform", "l_transform", "l_inv_transform",
    "r_transform", "lsx", "PI", "PI_INV", "H", "H_INV", "gf_mul",
]
