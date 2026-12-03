# Matplotlib Stylesheet for Scientific Plots

`plot_config.py` sets the style of Matplotlib figures for papers, theses and slides, with LaTeX
text rendering (`siunitx`, `mhchem`). `plotstyle.sty` makes figures exactly coherent with the
article they go into: same text font, same math font, same font size, exact column width.

Quick reference of all commands and options: [GUIDE.md](GUIDE.md).

## Files

| File | |
|---|---|
| `plot_config.py` | the stylesheet |
| `GUIDE.md` | quick guide to commands and options |
| `plotstyle.sty` | LaTeX package that exports the article geometry and fonts |
| `style_sheet_tester.ipynb` | overview of all modes, sizes, plot types and axis styles (figures in `output/`) |
| `plot_config_old.py` | previous version, kept for reference |

## Quick start (unchanged)

```python
from plot_config import *

fig, ax = plt.subplots()
ax.plot(x, y, marker=markers[0], color=scalarMap.to_rgba(0), label=r"Data")
ax.set_xlabel(r"Time (\si{\micro\second})")
save(fig, "NAME")          # plots/NAME.png (600 dpi) + plots/NAME.pdf
```

## Figures coherent with an article (recommended for papers)

1. Copy `plotstyle.sty` into the article folder and add it as the **last** package of the preamble:
   ```latex
   \usepackage{plotstyle}
   ```
   Compile once. Next to the `.tex` you get `<jobname>.plotstyle.json` with the real
   `\columnwidth`, `\textwidth`, font sizes, text font and math font of the document.
   It works with any class (IEEEtran, elsarticle, MDPI, JINST, Springer, revtex, ...).

2. In the notebook:
   ```python
   from plot_config import *
   set_style(doc=r"path/to/article.plotstyle.json", width="column")
   ```

3. In LaTeX include the PDF at its natural size, without `width=`:
   ```latex
   \includegraphics{plots/NAME.pdf}
   ```

What this guarantees:

* **Width**: the PDF is exactly `\columnwidth` wide, so LaTeX does not rescale it and the
  font size in the figure is the real one. `save()` checks the PDF width and warns if it differs.
* **Fonts**: the figure uses the same text and math fonts as the document, detected from the
  compiled document. Note: plain IEEEtran gives Times text but Computer Modern math, so tick
  labels and `$...$` would come out in CM. Load `\usepackage{mathptmx}` in the article to have
  Times everywhere, in the text and in the figures. `journal="ieee"` is Times everywhere.
* **Size**: all figure text at `\footnotesize` of the document by default (8 pt in IEEEtran,
  the same size as the captions). Change it with `fontsize="small"`, `"normalsize"` or a number.

Options of document mode:

| Argument | Values |
|---|---|
| `width` | `"column"`, `"text"` (figure*), `"0.48text"`, `"0.5column"` (subfigures), or mm |
| `height` / `ratio` | height in mm, or width/height ratio (default golden ratio) |
| `fontsize` | `"footnotesize"` (default), `"small"`, `"normalsize"`, `"scriptsize"`, or pt |
| `preamble` | override the detected font lines, for fonts the script does not recognise |

Without the `.sty`, measured presets are available with `set_style(journal=...)`:
`"ieee"`, `"elsarticle-5p"`, `"elsarticle-3p"`, `"elsarticle-1p"`, `"elsarticle-preprint"`,
`"revtex-prl"`. The `.sty` is always exact; presets are exact only if the article uses the
class with default fonts.

Rules in document mode:
* do not pass `bbox_inches="tight"` to `savefig`, and do not use `width=` in `\includegraphics`;
* layout is handled by constrained layout, so labels are never cut.

## Same figure for slides

`font` changes only the font, never the size. To put an article figure in a PPTX with
CMU Sans Serif, keep the article size and switch the font:

```python
set_style(doc=r"path/to/article.plotstyle.json", width="column", font="slide")
# or, for a single figure:
with plot_style(font="slide"):
    ...
```

`font="doc"` goes back to the fonts of the article.

With the slide font `save()` writes **PNG at 1200 dpi + SVG** instead of PNG 600 dpi + PDF.
The SVG is the PowerPoint equivalent of the PDF in LaTeX: vector, sharp at any zoom
(PowerPoint 2019/2021/365, Insert > Pictures). Use the PNG only where SVG is not accepted.
In PowerPoint set File > Options > Advanced > Image Size and Quality: "Do not compress images
in file" (per presentation), otherwise PowerPoint downsamples the PNG on save.
Override with `save(fig, name, formats=("png",), dpi=...)`.

## Free mode (quick plots)

```python
set_style(size="default")                 # leaves document mode, fontsize back to 12
with plot_style(font="nolatex"):          # temporary style, restored at the end of the block
    ...
```

| `font` | |
|---|---|
| `0` / `"times"` | Times text and Times math (`mathptmx`), default |
| `1` / `"slide"` | CMU Sans Serif (same font as the PPTX template) |
| `2` / `"palatino"` | Palatino (`mathpazo`) |
| `3` / `"nolatex"` | Matplotlib fonts, no LaTeX |
| `4` / `"cmr"` | Computer Modern |
| `5` / `"arial"` | Helvetica with `sfmath` |

`size`: `"default"` (6.4 x 4.8 in), `"ieee1"`, `"ieee2"`, `"mdpi"`, `"thesis"`, or `(w_mm, h_mm)`.
`palette`: `"tab10"` or `"okabe-ito"` (colorblind safe). `auto_cycle=True`: automatic color and marker.

## Helpers

* `save(fig, name, folder="plots", formats=None, dpi=None)`: PNG 600 dpi + PDF, or PNG 1200 dpi + SVG with the slide font
* `eng_axis(ax, "x", unit="Hz")`: SI prefixes on tick labels (10 kHz, 1 MHz)
* `log_ticks(ax, "x", [0.5, 1, 2, 4, 8])`: log axis with plain numbers on short ranges
* `twinx(ax)`: secondary axis without duplicated ticks; `color_axis(ax2, color, "right")`
* `format_table(table, n_rows)`: booktabs-style Matplotlib table

Names imported with `from plot_config import *` (`fontsize`, `font_info`, `x_dim_mm`, ...) are
updated by `set_style`, so they always reflect the active style.

## Requirements

`matplotlib`, a LaTeX distribution with `siunitx`, `mhchem`, `dvipng` and the font packages used
by the article.
