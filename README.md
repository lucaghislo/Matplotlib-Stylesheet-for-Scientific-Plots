# Matplotlib Stylesheet for Scientific Plots

`plot_config.py` sets the style of Matplotlib figures for papers, theses and slides, with LaTeX
text rendering (`siunitx`, `mhchem`).

In article mode the figures are exactly coherent with the article they go into: exact column
width, figure text at the caption size, chosen font. The layout is measured from the article
`.tex` without modifying it, so the submitted source stays the journal template.

Every command below is exercised in `style_sheet_tester.ipynb`; section 10 of the notebook runs
the complete workflow on `example_ieee/paper.tex`. Code written for the old version
(`from plot_config import *`, `scalarMap`, `markers`, `format_table`) works unchanged.

## Files

| File | |
|---|---|
| `plot_config.py` | the stylesheet |
| `style_sheet_tester.ipynb` | overview of all modes, sizes, plot types and axis styles (figures in `output/`) |
| `example_ieee/` | plain IEEEtran example paper with figures generated in article mode |
| `plot_config_old.py` | previous version, kept for reference |

## Requirements

Python with `matplotlib` and `numpy`; a LaTeX distribution (MiKTeX or TeX Live) with `siunitx`,
`mhchem`, the font packages (`mathptmx`, `mathpazo`, `helvet`, `sfmath`, `dejavu`, `mathastext`) and the class of the
article.

## 1. Typical notebook for a paper

```python
from plot_config import *

DOC = r"C:\path\to\paper.tex"                 # the article, not modified
set_style(doc=DOC, font="times")              # IEEE: one column, 8 pt, Times New Roman

fig, ax = plt.subplots()
ax.plot(x, y, marker=markers[0], color=scalarMap.to_rgba(0), label=r"$C_d = \SI{10}{\pico\farad}$")
ax.set_xlabel(r"Peaking time (\si{\micro\second})")
ax.set_ylabel(r"ENC (\si{e^-} rms)")
ax.legend()
save(fig, "ENC-vs-tp")                        # plots/ENC-vs-tp.pdf + .png (600 dpi)

set_style(width="text", ratio=3)              # next figure: full page width (figure*)
...
```

In LaTeX, with no change to the template:

```latex
\begin{figure}[!t]
\centering
\includegraphics{plots/ENC-vs-tp.pdf}         % natural size, no width=
\caption{...}
\end{figure}
```

## 2. `set_style()`

Every argument left out keeps its current value, so after the first call you pass only what
changes. Restart the kernel after replacing `plot_config.py`.

### Article mode

| Option | Values | Default |
|---|---|---|
| `doc` | path to the article `.tex` | |
| `journal` | preset, no `.tex` needed: `"ieee"`, `"elsarticle-5p"`, `"elsarticle-3p"`, `"elsarticle-1p"`, `"elsarticle-preprint"`, `"revtex-prl"` | |
| `width` | `"column"`, `"text"`, `"0.48text"`, `"0.32text"`, `"0.5column"`, or mm | `"column"` |
| `ratio` | width / height | golden ratio (1.618) |
| `height` | height in mm | |
| `fontsize` | `"footnotesize"`, `"small"`, `"normalsize"`, `"scriptsize"` of the article, or pt | `"footnotesize"` |
| `font` | `"times"`, `"slide"`, any font of section 3, or `"doc"` = fonts detected in the article | `"doc"` |
| `preamble` | LaTeX font lines to use instead of the detected ones (`""` to reset) | |

* `doc`: only the preamble of the `.tex` is compiled, in a temporary folder, to read
  `\columnwidth`, `\textwidth`, font sizes and fonts. The article is not modified and nothing is
  written next to it. Local `.cls` and `\input` files are found. Needs LaTeX on the machine.
  The measure is cached and repeated only if the `.tex` changes.
* `width` resets `ratio` and `height` to the golden ratio unless you pass them too.
* `font` changes only the font, never the size.
* IEEE: plain IEEEtran has Times text but Computer Modern math. IEEE asks for Times New Roman in
  figures, so use `font="times"` (Times also in math and tick labels). `journal="ieee"` uses
  `"times"` already.

Widths in a two-column paper:

| Figure | LaTeX | `width` |
|---|---|---|
| one column | `figure` | `"column"` |
| full page | `figure*` | `"text"` |
| 2 subfigures side by side | `figure*` + `\subfloat` | `"0.48text"` |
| 3 subfigures side by side | `figure*` + `\subfloat` | `"0.32text"` |

### Free mode (quick plots, drafts)

```python
set_style(font="times", size="ieee1", fontsize=8)
set_style(size="default")              # back to free mode from article mode, 12 pt
```

| Option | Values | Default |
|---|---|---|
| `size` | `"default"` (6.4 x 4.8 in), `"ieee1"`, `"ieee2"`, `"mdpi"`, `"thesis"`, or `(w_mm, h_mm)` | `"default"` |
| `fontsize` | pt | 12 |
| `font` | section 3 | `"times"` |
| `mult_x`, `mult_y` | multipliers of the size | 1 |

Passing `size` always switches to free mode.

### Both modes

| Option | Values | Default |
|---|---|---|
| `palette` | `"tab10"`, `"okabe-ito"` (colorblind safe) | `"tab10"` |
| `auto_cycle` | `True`: `ax.plot()` picks color and marker by itself | `False` |
| `verbose` | print the style summary | `True` |

## 3. Fonts

| `font` | Number | Font |
|---|---|---|
| `"times"` | 0 | Times text and math (`mathptmx`) |
| `"slide"` | 1 | CMU Sans Serif, as in the PPTX template |
| `"palatino"` | 2 | Palatino (`mathpazo`) |
| `"nolatex"` | 3 | Matplotlib fonts, no LaTeX (fast; `\si`, `\SI`, `\ce` not available, use `$\mu$s`) |
| `"cmr"` | 4 | Computer Modern |
| `"arial"` | 5 | Helvetica with `sfmath` |
| `"dejavu"` | 6 | DejaVu Sans with LaTeX: Matplotlib look (also Greek and digits in math), with `siunitx` |
| `"doc"` | | fonts detected in the article (article mode only) |

## 4. Temporary style: `plot_style()`

```python
with plot_style(font="slide"):
    fig, ax = plt.subplots()
    ...
    save(fig, "NAME")
# previous style restored here
```

Same arguments as `set_style()`.

## 5. Saving: `save()`

```python
save(fig, "NAME")                                  # into plots/
save(fig, "NAME", folder="output")
save(fig, "NAME", formats=("png", "pdf", "svg"))
save(fig, "NAME", formats=("png",), dpi=2400)
save(fig, "NAME", transparent=True)                # other arguments go to fig.savefig
```

| Font in use | Default formats | PNG dpi |
|---|---|---|
| any font except slide | PNG + PDF | 600 |
| `"slide"` | PNG + SVG | 1200 |

In article mode `save()` warns if the PDF width differs from the requested width.

## 6. Slides (PPTX)

```python
set_style(doc=DOC, font="times")
with plot_style(font="slide"):          # same size as in the paper, CMU Sans Serif
    ...
    save(fig, "NAME")                   # NAME.svg + NAME.png (1200 dpi)
```

Insert the SVG in PowerPoint (Insert > Pictures): vector, sharp at any zoom. If you use the PNG,
set File > Options > Advanced > Image Size and Quality > "Do not compress images in file".

## 7. Colors and markers

```python
ax.plot(x, y, color=scalarMap.to_rgba(i), marker=markers[i], label=r"...")
```

`i` = series index. Line width 1 and marker size 5 are defaults. With `auto_cycle=True`
plain `ax.plot(x, y)` already gets color and marker.

## 8. Axis helpers

| Function | What it does |
|---|---|
| `eng_axis(ax, "x", unit="Hz")` | SI prefixes on tick labels: 10 Hz, 1 kHz, 10 MHz |
| `log_ticks(ax, "x", [0.5, 1, 2, 4, 8])` | log axis with plain numbers instead of 2x10^0 |
| `ax2 = twinx(ax)` | secondary y axis without duplicated ticks |
| `color_axis(ax2, color, "right")` | label, ticks and spine in the color of the series |
| `format_table(table, n_rows)` | booktabs rules on a Matplotlib table |

Secondary axis with a conversion:

```python
k = 2.355 * 3.6e-3                                     # ENC (e- rms) -> FWHM (keV) in Si
ax.tick_params(axis="y", which="both", right=False)
sec = ax.secondary_yaxis("right", functions=(lambda e: e * k, lambda w: w / k))
sec.set_ylabel(r"FWHM (\si{\kilo\electronvolt})")
```

Labels can use `siunitx` and `mhchem` (`\si{...}`, `\SI{...}{...}`, `\ce{...}`): they are
loaded by Matplotlib, not by the article.

## 9. Other functions and variables

| Name | Content |
|---|---|
| `measure_doc(tex, engine="pdflatex")` | dict with the measured values of an article; `engine="lualatex"` or `"xelatex"` if the template needs it, then `set_style(doc=measure_doc(...))` |
| `print_summary()` | prints the active style |
| `fontsize`, `font_info`, `x_dim_mm`, `y_dim_mm`, `exact` | active font size, font, figure size, article mode |
| `JOURNALS`, `FIG_SIZES`, `PALETTES`, `SLIDE_DPI` | presets |

The variables are kept up to date by `set_style()` also after `from plot_config import *`.

## 10. Pitfalls

* Article mode: no `bbox_inches="tight"` in `savefig`, no `width=` in `\includegraphics`.
  Either would rescale the figure and the font size would no longer match the caption.
* If measuring the `.tex` fails, the error shows the end of the LaTeX log (usually a missing
  `.cls`: keep it in the article folder). As a fallback use `journal=`.
* On log axes replace zeros and negative values with `np.nan` before plotting.
* Scatter with thousands of points or `imshow`: `rasterized=True` keeps the PDF light.
