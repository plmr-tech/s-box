# Препринт

`main.tex` — короткая заметка о том, что extended-differential логарифмического
S-box есть дифференциал модульного сложения, с контрастом Кузнечик (log) vs
BelT (exp).

## Сборка
LaTeX в этом окружении не установлен. Собрать можно любым способом:
- Overleaf: загрузить `main.tex`;
- локально: `pdflatex main.tex` (дважды, для ссылок);
- `tectonic main.tex`.

Зависимости — стандартные пакеты (amsmath, amssymb, amsthm, hyperref, booktabs).
