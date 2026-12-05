"""Full extended-differential uniformity spectrum delta_c of the Kuznyechik pi.

Object from Stanica et al. (2025), eq. (4):

    nabla_c(a,b) = #{ x : pi(c*x XOR a) XOR pi(x) = b },   delta_c = max_{a,b} nabla_c(a,b),

with the multiplication c*x in the cipher field GF(2^8)/0x1C3. For c=1 this is
the ordinary DDT (with a != 0).

The paper gives delta_c only for c in {02,03,04}. Here we:
  1) independently check their numbers (validation of our code);
  2) compute delta_c for ALL c in {1..255} — no full spectrum in the paper;
  3) look for structure in the spectrum, including in the "hidden" field 0x11D.

Nothing is tuned: we print and save the raw numbers.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))   # to import tklog_reproduce
from dilithium.sbox import PI                 # noqa: E402
from dilithium.gf import gf_mul               # multiplication in the cipher field 0x1C3

# log table in the HIDDEN structure field (0x11D), to view the spectrum by log(c)
from tklog_reproduce import LOG as LOG_HIDDEN  # noqa: E402

N = 256
PIm = bytes(PI)  # fast access


def extended_diff_uniformity(c: int) -> tuple[int, int, int]:
    """Return (delta_c, a*, b*) — the maximum of the nabla_c table and where it is."""
    # precompute c*x for all x (multiplication in field 0x1C3)
    cx = [gf_mul(c, x) for x in range(N)]
    best = (-1, -1, -1)
    a_start = 1 if c == 1 else 0            # for c=1 exclude a=0
    for a in range(a_start, N):
        counts = [0] * N
        for x in range(N):
            b = PIm[cx[x] ^ a] ^ PIm[x]
            counts[b] += 1
        m = max(counts)
        if m > best[0]:
            best = (m, a, counts.index(m))
    return best


def main():
    print("=" * 70)
    print("Extended-differential uniformity spectrum delta_c for Kuznyechik pi")
    print("multiplication in the cipher field GF(2^8)/0x1C3")
    print("=" * 70)

    # --- 1. independent check of the paper's numbers ---
    print("\n[1] Checking the values from the paper (Stanica et al., 2025):")
    expected = {0x02: 64, 0x04: 33, 0x03: 21}
    ok = True
    for c, exp in expected.items():
        d, a, b = extended_diff_uniformity(c)
        mark = "OK" if d == exp else "MISMATCH"
        if d != exp:
            ok = False
        print(f"    c=0x{c:02X}: delta_c = {d:3d}  (paper {exp:3d})  [{mark}]"
              f"  at a=0x{a:02X}, b=0x{b:02X}")
    print(f"    -> {'our numbers match the paper' if ok else 'THERE ARE MISMATCHES'}")

    # --- 2. full spectrum over all c ---
    print("\n[2] Full spectrum delta_c over all c = 1..255 (computing)...")
    spectrum = {}
    for c in range(1, N):
        d, a, b = extended_diff_uniformity(c)
        spectrum[c] = d

    vals = list(spectrum.values())
    dist = {}
    for v in vals:
        dist[v] = dist.get(v, 0) + 1
    print(f"    delta_c: min={min(vals)}  max={max(vals)}  "
          f"mean={sum(vals)/len(vals):.2f}")
    print("    distribution of delta_c values (value: how many c):")
    for v in sorted(dist):
        print(f"       d={v:3d} : {dist[v]} of them")

    # c with extremal uniformity
    mx = max(vals)
    top = sorted([c for c in spectrum if spectrum[c] == mx])
    print(f"    c with maximal delta_c={mx}: {[f'0x{c:02X}' for c in top]}")

    # --- 3. structure: log of c in the hidden field 0x11D ---
    print("\n[3] Spectrum structure vs log_alpha(c) in the HIDDEN field 0x11D:")
    ranked = sorted(spectrum.items(), key=lambda kv: -kv[1])[:12]
    print("    top-12 c by delta_c  (c, delta_c, log_0x11D(c)):")
    for c, d in ranked:
        print(f"       c=0x{c:02X}  d={d:3d}  log={LOG_HIDDEN[c]}")

    # save the full spectrum
    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"),
                exist_ok=True)
    path = os.path.join(os.path.dirname(__file__), "..", "results",
                        "cdiff_spectrum.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write("c_hex,c_dec,delta_c,log_hidden_0x11D\n")
        for c in range(1, N):
            f.write(f"{c:02X},{c},{spectrum[c]},{LOG_HIDDEN[c]}\n")
    print(f"\n[full spectrum saved to results/cdiff_spectrum.csv]")


if __name__ == "__main__":
    main()
