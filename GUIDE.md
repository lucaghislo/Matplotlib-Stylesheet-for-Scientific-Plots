# Quick guide

Commands and options of `plot_config.py`. For the full overview with examples run
`style_sheet_tester.ipynb`.

## 1. Import

```python
from plot_config import *
```

Applies the default style (Times, 12 pt, 6.4 x 4.8 in) and gives you `plt`, `scalarMap`,
`markers` and all the functions below. Restart the kernel after replacing `plot_config.py`.

## 2. Choose the style: `set_style()`

Call it once at the top of the notebook, or again whenever you change target.
Arguments left out keep their current value.

### Article mode (papers)

The figure gets exactly the width, fonts and font size of the article.

```python
set_style(doc=r"C:\path\to\paper.tex", width="column", font="times")   # measured from the article
set_style(journal="ieee", width="column")                                # preset, no .tex needed
```

| Option | Values | Default |
|---|---|---|
| `doc` | path to the article `.tex`: only the preamble is compiled, in a temporary folder; the article is not modified | |
| `journal` | `"ieee"`, `"elsarticle-5p"`, `"elsarticle-3p"`, `"elsarticle-1p"`, `"elsarticle-preprint"`, `"revtex-prl"` | |
| `width` | `"column"`, `"text"`, `"0.48text"`, `"0.5column"`, or a number in mm | `"column"` |
| `ratio` | width / height | golden ratio (1.618) |
| `height` | height in mm (overrides `ratio`) | |
| `fontsize` | `"footnotesize"`, `"small"`, `"normalsize"`, `"scriptsize"`, or pt | `"footnotesize"` |
| `font` | `"times"` (IEEE), `"slide"` or any font of section 3; `"doc"` = fonts detected in the article | article fonts |
| `preamble` | font lines to use instead of the detected ones | |

Typical widths in a two-column paper:

| Figure | LaTeX | `width` |
|---|---|---|
| one column | `figure` | `"column"` |
| full page | `figure*` | `"text"` |
| two subfigures side by side | `figure*` + `\subfloat` | `"0.48text"` |
| three subfigures side by side | `figure*` + `\subfloat` | `"0.32text"` |

### Free mode (quick plots, thesis drafts)

```python
set_style(font="times", size="ieee1", fontsize=8)
set_style(size="default")          # leaves article mode, font size back to 12
```

| Option | Values | Default |
|---|---|---|
| `font` | see section 3 | `0` |
| `size` | `"default"` (6.4 x 4.8 in), `"ieee1"`, `"ieee2"`, `"mdpi"`, `"thesis"`, or `(w_mm, h_mm)` | `"default"` |
| `fontsize` | pt | 12 |
| `mult_x`, `mult_y` | multipliers of the figure size | 1 |

### Options valid in both modes

| Option | Values | Default |
|---|---|---|
| `palette` | `"tab10"`, `"okabe-ito"` (colorblind safe) | `"tab10"` |
| `auto_cycle` | `True`: `ax.plot()` picks color and marker by itself | `False` |
| `verbose` | print the style summary | `True` |

## 3. Fonts

| `font` | Number | Font |
|---|---|---|
| `"times"` | 0 | Times text and Times math (`mathptmx`) |
| `"slide"` | 1 | CMU Sans Serif, same as the PPTX template |
| `"palatino"` | 2 | Palatino (`mathpazo`) |
| `"nolatex"` | 3 | Matplotlib fonts, no LaTeX |
| `"cmr"` | 4 | Computer Modern |
| `"arial"` | 5 | Helvetica with `sfmath` |

`font` only changes the font, never the figure size.

## 4. Temporary style: `plot_style()`

```python
with plot_style(font="slide"):
    fig, ax = plt.subplots()
    ...
    save(fig, "NAME")
# here the previous style is back
```

Accepts the same arguments as `set_style()`.

## 5. Save: `save()`

```python
save(fig, "NAME")                                   # into plots/
save(fig, "NAME", folder="output")
save(fig, "NAME", formats=("png", "pdf", "svg"))
save(fig, "NAME", formats=("png",), dpi=2400)
```

| Font in use | Default formats | PNG dpi |
|---|---|---|
| article / any other font | PNG + PDF | 600 |
| `"slide"` | PNG + SVG | 1200 |

In article mode `save()` checks that the PDF has exactly the requested width and warns if not.
Extra keyword arguments go to `fig.savefig` (for example `transparent=True`).

## 6. Colors and markers

```python
ax.plot(x, y, color=scalarMap.to_rgba(i), marker=markers[i], label=r"...")
```

`i` = series index. Line width 1 and marker size 5 are the defaults, no need to pass them.
With `auto_cycle=True` plain `ax.plot(x, y)` already gets color and marker.

## 7. Axis helpers

| Function | What it does |
|---|---|
| `eng_axis(ax, "x", unit="Hz")` | SI prefixes on tick labels: 10 Hz, 1 kHz, 10 MHz |
| `log_ticks(ax, "x", [0.5, 1, 2, 4, 8])` | log axis with plain numbers instead of 2x10^0 |
| `ax2 = twinx(ax)` | secondary y axis without duplicated ticks |
| `color_axis(ax2, color, "right")` | color label, ticks and spine like the series |
| `format_table(table, n_rows)` | booktabs rules on a Matplotlib table |

Secondary axis with a unit conversion (no helper needed):

```python
k = 2.355 * 3.6e-3                                      # ENC (e- rms) to FWHM (keV) in Si
ax.tick_params(axis="y", which="both", right=False)
sec = ax.secondary_yaxis("right", functions=(lambda e: e * k, lambda w: w / k))
sec.set_ylabel(r"FWHM (\si{\kilo\electronvolt})")
```

## 8. LaTeX side

Nothing to add to the article: the `.tex` stays the journal template.
`set_style(doc="paper.tex")` reads the preamble, compiles it in a temporary folder (from the
article folder, so local `.cls` and `\input` files are found) and measures widths, font sizes
and fonts. `measure_doc("paper.tex")` returns the measured values. If the template needs
XeLaTeX or LuaLaTeX: `set_style(doc=measure_doc("paper.tex", engine="lualatex"), ...)`.

Include the figures at natural size, without `width=`:

```latex
\begin{figure}[!t]
\centering
\includegraphics{plots/NAME.pdf}
\caption{...}
\end{figure}
```

Labels use `siunitx` and `mhchem` inside Matplotlib only: `r"Time (\si{\micro\second})"`,
`r"\ce{^{241}Am}"`. They do not need to be loaded in the article.

## 9. Slides (PPTX)

```python
set_style(doc=r"...\paper.tex", width="column")
with plot_style(font="slide"):
    ...
    save(fig, "NAME")          # NAME.svg + NAME.png at 1200 dpi
```

Insert the **SVG** in PowerPoint (Insert > Pictures): vector, like the PDF in LaTeX.
If you use the PNG, set File > Options > Advanced > Image Size and Quality >
"Do not compress images in file".

## 10. Useful variables

| Name | Content |
|---|---|
| `fontsize`, `font_info`, `packages` | active font size, font description, LaTeX packages |
| `x_dim`, `y_dim` / `x_dim_mm`, `y_dim_mm` | figure size in inches / mm |
| `exact` | `True` in article mode |
| `JOURNALS`, `FIG_SIZES`, `PALETTES` | presets |
| `measure_doc(tex)` | dict with the measured values of an article |
| `SLIDE_FORMATS`, `SLIDE_DPI` | slide save defaults |

`set_style()` keeps these names up to date also after `from plot_config import *`.
`print_summary()` prints the active style.

## 11. Pitfalls

* Do not pass `bbox_inches="tight"` to `savefig` and do not use `width=` in `\includegraphics`
  in article mode: the figure would be rescaled and the font size would no longer match.
* Plain IEEEtran has Computer Modern math: for IEEE figures pass `font="times"` (Times New Roman
  everywhere, as IEEE asks), without touching the article.
* After changing `plot_config.py`, restart the kernel.
* On log axes replace zeros and negative values with `np.nan` before plotting.
* For scatter plots with thousands of points or `imshow`, pass `rasterized=True` to keep the PDF light.
