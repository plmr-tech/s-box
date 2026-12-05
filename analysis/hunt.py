"""Hunt: run the log-detector over a big public collection of real 8-bit S-boxes.

Parses the 'Big Fat SBox List' 8bit.yaml (name -> lookup_table) and runs the
cheap a=0 field-scan detector on every bijective table. Kuznyechik/Streebog pi
should light up (positive control); anything else with a large gap is a candidate
for a previously-unsuspected logarithmic S-box.
"""
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from field_scan import irreducible_degree8  # noqa: E402

N = 256
FIELDS = irreducible_degree8()


def _fmul(a, b, mod):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r & 0xFF


# precompute c*x per field once
CX = {m: [[_fmul(c, x, m) for x in range(N)] for c in range(N)] for m in FIELDS}


def detector_a0_fast(S, m):
    Sm = S
    cxm = CX[m]
    best = (0, 0)
    for c in range(2, N):
        cx = cxm[c]
        cnt = [0] * N
        for x in range(N):
            cnt[Sm[cx[x]] ^ Sm[x]] += 1
        mx = max(cnt)
        if mx > best[0]:
            best = (mx, c)
    return best


def parse_yaml_tables(path):
    """Yield (name, table) for each 'lookup_table: [...]' of length 256."""
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    cur_name = None
    out = []
    buf = None
    for ln in lines:
        m = re.match(r"^([A-Za-z0-9_.\-]+):\s*$", ln)
        if m:
            cur_name = m.group(1)
            continue
        if buf is not None:
            buf += " " + ln.strip()
            if "]" in ln:
                nums = [int(t) for t in re.findall(r"-?\d+", buf)]
                if len(nums) == 256:
                    out.append((cur_name, nums))
                buf = None
            continue
        m2 = re.search(r"lookup_table:\s*\[(.*)", ln)
        if m2:
            buf = m2.group(1)
            if "]" in ln:
                nums = [int(t) for t in re.findall(r"-?\d+", buf)]
                if len(nums) == 256:
                    out.append((cur_name, nums))
                buf = None
    return out


def scan(S):
    Sb = bytes(S)
    rows = []
    for m in FIELDS:
        val, c = detector_a0_fast(Sb, m)
        rows.append((val, m, c))
    rows.sort(reverse=True)
    return rows[0], rows[1]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/sboxhunt/8bit.yaml"
    tables = parse_yaml_tables(path)
    # keep only genuine permutations
    perms = [(n, t) for n, t in tables if sorted(t) == list(range(256))]
    print(f"parsed {len(tables)} tables; {len(perms)} are bijective 8-bit S-boxes")
    print("running the a=0 log-detector on each...\n")

    results = []
    for name, t in perms:
        top, second = scan(t)
        gap = top[0] - second[0]
        results.append((gap, name, top[1], top[0], top[2]))
    results.sort(reverse=True)

    print(f"{'gap':>4}  {'S-box':22s} {'field':>8} {'D':>5} {'c':>5}  verdict")
    print("-" * 66)
    for gap, name, field, D, c in results:
        verdict = f"LOG -> 0x{field:X}, g=0x{c:02X}" if gap >= 4 else "flat"
        if gap >= 4 or results.index((gap, name, field, D, c)) < 12:
            print(f"{gap:>4}  {name:22s} {('0x%X'%field):>8} {D:>5} "
                  f"{('0x%02X'%c):>5}  {verdict}")

    hits = [r for r in results if r[0] >= 4]
    print(f"\nLOG hits (gap>=4): {len(hits)}")
    for gap, name, field, D, c in hits:
        print(f"   {name}: field 0x{field:X}, g=0x{c:02X}, gap {gap}")


if __name__ == "__main__":
    main()
