"""Structure of the delta_c spectrum: two hypotheses.

H1 (inversion symmetry): delta_c = delta_{c^{-1}} for all c, where c^{-1} is the
    inverse in the cipher field 0x1C3. The paper hints at it ("tables related by
    inversion") but gives no full-spectrum check. We verify all 255 values.

H2 (improving multipliers): there exist c with delta_c < 8 (below the ordinary
    uniformity). We find them and check whether they have a description.

Relies on the spectrum (recomputed here so the file is self-contained).
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from dilithium.sbox import PI          # noqa: E402
from dilithium.gf import gf_mul        # cipher field 0x1C3
from tklog_reproduce import LOG as LOG_HIDDEN, EXP as EXP_HIDDEN  # noqa: E402

N = 256
PIm = bytes(PI)
CIPHER_MOD = 0x1C3


def delta_c(c: int) -> int:
    cx = [gf_mul(c, x) for x in range(N)]
    best = 0
    a0 = 1 if c == 1 else 0
    for a in range(a0, N):
        counts = [0] * N
        for x in range(N):
            counts[PIm[cx[x] ^ a] ^ PIm[x]] += 1
        m = max(counts)
        if m > best:
            best = m
    return best


def cipher_inverse_table():
    """Inverses in the cipher field 0x1C3 via that field's log table."""
    exp = [0] * 255
    log = [None] * 256
    v = 1
    for e in range(255):
        exp[e] = v
        log[v] = e
        v = gf_mul(v, 0x02)        # is 0x02 a generator of field 0x1C3? check
    assert v == 1 and all(log[k] is not None for k in range(1, 256)), \
        "0x02 is not a generator of field 0x1C3"
    inv = [0] * N
    for c in range(1, N):
        inv[c] = exp[(255 - log[c]) % 255]
    return inv, log, exp


def main():
    print("=" * 70)
    print("Structure of the delta_c spectrum of the Kuznyechik S-box pi")
    print("=" * 70)

    spectrum = {c: delta_c(c) for c in range(1, N)}
    inv, clog, cexp = cipher_inverse_table()

    # --- H1: inversion symmetry ---
    print("\n[H1] Checking delta_c = delta_{c^{-1}} in the cipher field 0x1C3 (all c):")
    violations = []
    for c in range(1, N):
        ci = inv[c]
        if spectrum[c] != spectrum[ci]:
            violations.append((c, ci, spectrum[c], spectrum[ci]))
    if not violations:
        print("    HOLDS EXACTLY for all 255 values of c.")
        print("    So the spectrum is fully determined by the classes {c, c^{-1}},")
        print("    and the self-inverse c (c=c^{-1}) are special. Let's check them:")
        selfinv = [c for c in range(1, N) if inv[c] == c]
        print(f"    self-inverse c (c^2=1): {[f'0x{c:02X}' for c in selfinv]} "
              f"-> delta_c = {[spectrum[c] for c in selfinv]}")
    else:
        print(f"    VIOLATED in {len(violations)} cases (first 5):")
        for c, ci, d, di in violations[:5]:
            print(f"      c=0x{c:02X} (d={d}) vs c^-1=0x{ci:02X} (d={di})")

    # --- H2: improving multipliers delta_c < 8 ---
    print("\n[H2] Multipliers c with delta_c < 8 (better than the ordinary uniformity):")
    below = sorted([c for c in range(1, N) if spectrum[c] < 8])
    for c in below:
        print(f"    c=0x{c:02X}: delta_c={spectrum[c]}  "
              f"log_0x1C3(c)={clog[c]}  log_0x11D(c)={LOG_HIDDEN[c]}  "
              f"c^-1=0x{inv[c]:02X}")
    print(f"    total such c: {len(below)}")

    # --- extremal classes and their logs in BOTH fields ---
    print("\n[extra] Extremal c (delta_c >= 13) — logs in both fields:")
    extreme = sorted([c for c in range(1, N) if spectrum[c] >= 13],
                     key=lambda c: -spectrum[c])
    print("    c      delta_c   log(0x1C3)  log(0x11D)   c^-1")
    for c in extreme:
        print(f"    0x{c:02X}  {spectrum[c]:4d}   {clog[c]:9d}  {LOG_HIDDEN[c]:9d}"
              f"     0x{inv[c]:02X}")

    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "cdiff_structure.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"H1 symmetry violations: {len(violations)}\n")
        f.write(f"H2 c with delta<8: {[f'{c:02X}' for c in below]}\n")
        f.write("c_hex delta log_cipher log_hidden inv\n")
        for c in range(1, N):
            f.write(f"{c:02X} {spectrum[c]} {clog[c]} {LOG_HIDDEN[c]} {inv[c]:02X}\n")
    print(f"\n[saved to results/cdiff_structure.txt]")


if __name__ == "__main__":
    main()
