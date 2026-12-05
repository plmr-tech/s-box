"""Таблица бумеранг-связности (BCT) S-box π «Кузнечика» и её структура.

BCT (Cid, Huang, Peyrin, Sasaki, Song, EUROCRYPT 2018):
    BCT[a][b] = #{ x : π⁻¹(π(x) ⊕ b) ⊕ π⁻¹(π(x ⊕ a) ⊕ b) = a },  a,b ≠ 0.
Бумеранг-равномерность = max_{a,b≠0} BCT[a][b].

Вопрос этапа 3C: отпечатывается ли в BCT то же «несоответствие полей»
(0x1C3 шифра vs 0x11D скрытой структуры), что и в дифференциалах у статьи 2025?

Шаг 1 (этот файл): посчитать BCT, её максимум, где он достигается, и
распределение значений. Структуру относительно полей проверим отдельно.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from dilithium.sbox import PI, PI_INV        # noqa: E402

N = 256
P = bytes(PI)
Pi = bytes(PI_INV)


def boomerang_uniformity():
    """Возвращает (максимум, список (a,b) с максимумом, распределение значений)."""
    best = 0
    argmax = []
    dist = {}
    for a in range(1, N):
        Pa = [P[x ^ a] for x in range(N)]     # π(x⊕a)
        Px = P                                 # π(x)
        for b in range(1, N):
            cnt = 0
            for x in range(N):
                if Pi[Px[x] ^ b] ^ Pi[Pa[x] ^ b] == a:
                    cnt += 1
            dist[cnt] = dist.get(cnt, 0) + 1
            if cnt > best:
                best = cnt
                argmax = [(a, b)]
            elif cnt == best:
                argmax.append((a, b))
    return best, argmax, dist


def main():
    print("=" * 66)
    print("BCT S-box π «Кузнечика»: бумеранг-равномерность и распределение")
    print("=" * 66)
    best, argmax, dist = boomerang_uniformity()
    print(f"\nбумеранг-равномерность = {best}")
    print(f"(для сравнения: дифференциальная равномерность π = 8)")
    print(f"число ячеек (a,b) с максимумом: {len(argmax)}")
    print(f"первые максимумы (a,b): {[(f'{a:02X}',f'{b:02X}') for a,b in argmax[:12]]}")

    print("\nраспределение значений BCT[a][b] (значение: сколько ячеек):")
    for v in sorted(dist):
        bar = "#" * min(60, dist[v] // 50)
        print(f"   {v:3d}: {dist[v]:6d} {bar}")

    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"),
                exist_ok=True)
    path = os.path.join(os.path.dirname(__file__), "..", "results", "bct_summary.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"boomerang_uniformity={best}\n")
        f.write(f"num_argmax={len(argmax)}\n")
        f.write("argmax(a,b): " + ",".join(f"{a:02X}/{b:02X}" for a, b in argmax) + "\n")
        f.write("dist(value:count):\n")
        for v in sorted(dist):
            f.write(f"  {v}:{dist[v]}\n")
    print(f"\n[сохранено в results/bct_summary.txt]")


if __name__ == "__main__":
    main()
