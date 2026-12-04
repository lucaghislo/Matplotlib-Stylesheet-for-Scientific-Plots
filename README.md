# Matplotlib Stylesheet for Scientific Plots

`plot_config.py` sets the style of Matplotlib figures for papers, theses and slides, with LaTeX
text rendering (`siunitx`, `mhchem`).

In article mode the figures are exactly coherent with the article they go into: exact column
width, figure text at the caption size, chosen font. The layout is measured from the article
`.tex` without modifying it, so the submitted source stays the journal template.

**Commands and options: [GUIDE.md](GUIDE.md).**

## Files

| File | |
|---|---|
| `plot_config.py` | the stylesheet |
| `GUIDE.md` | quick guide to commands and options |
| `style_sheet_tester.ipynb` | overview of all modes, sizes, plot types and axis styles (figures in `output/`) |
| `example_ieee/` | plain IEEEtran example paper with figures generated in article mode |
| `plot_config_old.py` | previous version, kept for reference |

## Quick start

```python
from plot_config import *

set_style(doc=r"C:\path\to\paper.tex", font="times")   # IEEE paper, one column

fig, ax = plt.subplots()
ax.plot(x, y, marker=markers[0], color=scalarMap.to_rgba(0), label=r"Data")
ax.set_xlabel(r"Time (\si{\micro\second})")
save(fig, "NAME")          # plots/NAME.pdf + plots/NAME.png (600 dpi)
```

```latex
\includegraphics{plots/NAME.pdf}    % natural size, no width=
```

Code written for the old version (`from plot_config import *`, `scalarMap`, `markers`,
`format_table`) works unchanged.

## Requirements

Python with `matplotlib` and `numpy`; a LaTeX distribution (MiKTeX or TeX Live) with `siunitx`,
`mhchem`, the font packages (`mathptmx`, `mathpazo`, `helvet`, `sfmath`) and the class of the
article.
