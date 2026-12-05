"""Verify the Kuznyechik implementation against the RFC 7801 test vectors.

All values are taken verbatim from sections 5.1-5.6 of RFC 7801. If any test
fails the implementation is wrong; this is the acceptance criterion for Stage 1.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from dilithium import (  # noqa: E402
    s_transform, r_transform, l_transform,
    encrypt_block, decrypt_block, key_schedule,
)


def h(s: str) -> bytes:
    return bytes.fromhex(s)


# --- 5.1 the S transform -----------------------------------------------------

def test_s_transform():
    steps = [
        ("ffeeddccbbaa99881122334455667700", "b66cd8887d38e8d77765aeea0c9a7efc"),
        ("b66cd8887d38e8d77765aeea0c9a7efc", "559d8dd7bd06cbfe7e7b262523280d39"),
        ("559d8dd7bd06cbfe7e7b262523280d39", "0c3322fed531e4630d80ef5c5a81c50b"),
        ("0c3322fed531e4630d80ef5c5a81c50b", "23ae65633f842d29c5df529c13f5acda"),
    ]
    for src, dst in steps:
        assert s_transform(h(src)).hex() == dst


# --- 5.2 the R transform -----------------------------------------------------

def test_r_transform():
    steps = [
        ("00000000000000000000000000000100", "94000000000000000000000000000001"),
        ("94000000000000000000000000000001", "a5940000000000000000000000000000"),
        ("a5940000000000000000000000000000", "64a59400000000000000000000000000"),
        ("64a59400000000000000000000000000", "0d64a594000000000000000000000000"),
    ]
    for src, dst in steps:
        assert r_transform(h(src)).hex() == dst


# --- 5.3 the L transform -----------------------------------------------------

def test_l_transform():
    steps = [
        ("64a59400000000000000000000000000", "d456584dd0e3e84cc3166e4b7fa2890d"),
        ("d456584dd0e3e84cc3166e4b7fa2890d", "79d26221b87b584cd42fbc4ffea5de9a"),
        ("79d26221b87b584cd42fbc4ffea5de9a", "0e93691a0cfc60408b7b68f66b513c13"),
        ("0e93691a0cfc60408b7b68f66b513c13", "e6a8094fee0aa204fd97bcb0b44b8580"),
    ]
    for src, dst in steps:
        assert l_transform(h(src)).hex() == dst


# --- 5.4 the key schedule ----------------------------------------------------

KEY = "8899aabbccddeeff0011223344556677fedcba98765432100123456789abcdef"

EXPECTED_ROUND_KEYS = [
    "8899aabbccddeeff0011223344556677",
    "fedcba98765432100123456789abcdef",
    "db31485315694343228d6aef8cc78c44",
    "3d4553d8e9cfec6815ebadc40a9ffd04",
    "57646468c44a5e28d3e59246f429f1ac",
    "bd079435165c6432b532e82834da581b",
    "51e640757e8745de705727265a0098b1",
    "5a7925017b9fdd3ed72a91a22286f984",
    "bb44e25378c73123a5f32f73cdb6e517",
    "72e9dd7416bcf45b755dbaa88e4a4043",
]


def test_key_schedule():
    rk = key_schedule(h(KEY))
    assert [k.hex() for k in rk] == EXPECTED_ROUND_KEYS


# --- 5.5 / 5.6 encryption and decryption -------------------------------------

PLAINTEXT = "1122334455667700ffeeddccbbaa9988"
CIPHERTEXT = "7f679d90bebc24305a468d42b9d4edcd"


def test_encrypt():
    rk = key_schedule(h(KEY))
    assert encrypt_block(h(PLAINTEXT), rk).hex() == CIPHERTEXT


def test_decrypt():
    rk = key_schedule(h(KEY))
    assert decrypt_block(h(CIPHERTEXT), rk).hex() == PLAINTEXT


def test_roundtrip():
    rk = key_schedule(h(KEY))
    for sample in ["00" * 16, "ff" * 16, "0123456789abcdeffedcba9876543210",
                   PLAINTEXT, CIPHERTEXT]:
        ct = encrypt_block(h(sample), rk)
        assert decrypt_block(ct, rk).hex() == sample


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"OK  {name}")
    print("All RFC 7801 test vectors pass.")
