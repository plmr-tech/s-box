# Preprint

`main.tex` — a short note showing that the extended differential of a
logarithmic S-box is the differential of modular addition, with the contrast
between Kuznyechik (log) and BelT (exp).

## Building
LaTeX is not installed in the development environment; CI builds the PDF on
every push (see `.github/workflows/ci.yml`, artifact `preprint`). To build
locally, any of:
- Overleaf: upload `main.tex`;
- `pdflatex main.tex` (twice, for references);
- `tectonic main.tex`.

Dependencies are standard packages (amsmath, amssymb, amsthm, hyperref,
booktabs).
