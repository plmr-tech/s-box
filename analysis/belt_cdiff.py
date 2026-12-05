"""Extended-differential spectrum delta_c of the BelT S-box H.

nabla_c(a,b) = #{x : H(c*x XOR a) XOR H(x) = b}, with c*x in GF(2^8)/0x163
(BelT's own "hidden" field, where H is exponential o linear).
delta_c = max_{a,b} nabla_c(a,b).

As far as we know, the extended differential (the 2025 tool) had not been applied
to BelT. We compute the full spectrum and look for anomalies. Nothing is tuned.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from dilithium.belt_sbox import H  # noqa: E402

N = 256
Hm = bytes(H)
BELT_MOD = 0x163


def fmul(a, b, mod=BELT_MOD):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r & 0xFF


def delta_c(c):
    cx = [fmul(c, x) for x in range(N)]
    best = (0, 0, 0)
    a0 = 1 if c == 1 else 0
    for a in range(a0, N):
        counts = [0] * N
        for x in range(N):
            counts[Hm[cx[x] ^ a] ^ Hm[x]] += 1
        m = max(counts)
        if m > best[0]:
            best = (m, a, counts.index(m))
    return best


def main():
    print("=" * 66)
    print("Extended-differential spectrum delta_c of the BelT S-box H")
    print("multiplication in BelT's own hidden field GF(2^8)/0x163")
    print("=" * 66)

    spec = {}
    argmax = {}
    for c in range(1, N):
        d, a, b = delta_c(c)
        spec[c] = d
        argmax[c] = (a, b)

    vals = list(spec.values())
    dist = {}
    for v in vals:
        dist[v] = dist.get(v, 0) + 1
    print(f"\ndelta_c: min={min(vals)}  max={max(vals)}  mean={sum(vals)/len(vals):.2f}")
    print("distribution of delta_c (value: how many c):")
    for v in sorted(dist):
        print(f"   d={v:3d}: {dist[v]} of them")

    mx = max(vals)
    top = sorted([c for c in spec if spec[c] == mx])
    print(f"\nmaximum delta_c={mx} at c = {[f'0x{c:02X}' for c in top]}")
    ranked = sorted(spec.items(), key=lambda kv: -kv[1])[:10]
    print("top-10 c by delta_c  (c, delta_c, a*, b*):")
    for c, d in ranked:
        a, b = argmax[c]
        print(f"   c=0x{c:02X}  d={d:3d}  a=0x{a:02X} b=0x{b:02X}")

    print("\nfor comparison: Kuznyechik (cipher field 0x1C3) has max delta_c=64 (c=02),")
    print("and the ordinary differential uniformity of BelT H = 8 (c=1).")

    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"),
                exist_ok=True)
    with open(os.path.join(os.path.dirname(__file__), "..", "results",
              "belt_cdiff_spectrum.csv"), "w", encoding="utf-8") as f:
        f.write("c_hex,delta_c,a_star,b_star\n")
        for c in range(1, N):
            a, b = argmax[c]
            f.write(f"{c:02X},{spec[c]},{a:02X},{b:02X}\n")
    print("\n[saved to results/belt_cdiff_spectrum.csv]")


if __name__ == "__main__":
    main()
