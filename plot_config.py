"""
Matplotlib stylesheet for scientific plots. Full reference: README.md

    from plot_config import *

    set_style(doc=r"C:\\path\\to\\paper.tex", font="times")   # article mode, IEEE
    set_style(width="text", ratio=3)                          # change only what you need
    with plot_style(font="slide"): ...                        # temporary style (slides)
    save(fig, "NAME")                                         # PNG 600 dpi + PDF in plots/

Article mode: the .tex is not modified; only its preamble is compiled in a temporary
folder to measure column width, font sizes and fonts. Include the PDF in LaTeX with
\\includegraphics{NAME.pdf}, no width=. Without the .tex: set_style(journal="ieee").
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import warnings
from contextlib import contextmanager

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.colors as colors
import matplotlib.cm as mplcm
from matplotlib.ticker import EngFormatter, FuncFormatter, NullFormatter, FixedLocator
from cycler import cycler

# =============================================================================
# DEFAULTS (edit here to change what "from plot_config import *" applies)
# =============================================================================
font_selector = 0      # 0 Times+Times math, 1 slide CMU Sans, 2 Palatino, 3 no LaTeX, 4 CMU Serif, 5 Arial, 6 DejaVu+LaTeX
fontsize = 12
FREE_FONTSIZE = fontsize   # restored when leaving document mode
size = "default"       # see FIG_SIZES, or (width_mm, height_mm)
mult_x = 1
mult_y = 1
palette = "tab10"      # "tab10" or "okabe-ito" (colorblind safe)
auto_cycle = False     # True: ax.plot() picks color AND marker automatically
verbose = True

# Document mode state (set by set_style(doc=...) or set_style(journal=...))
doc = None             # dict with the measured document, None = free mode
doc_font = None        # None = fonts of the document; or a font id (e.g. 0 = times, 1 = slide) on the document size
doc_width = "column"   # figure width in document mode, kept until changed
doc_height = None
doc_ratio = None
doc_fontsize = "footnotesize"
doc_preamble_override = None
exact = False          # True: figure saved at exactly the requested size
target_width_pt = None

# =============================================================================
# PRESETS
# =============================================================================
_SIUNITX = r"\usepackage{siunitx}\usepackage[version=4]{mhchem}\sisetup{detect-all}"

FONTS = {
    0: dict(name="Times New Roman + Times math (mathptmx)", family="serif",
            preamble=r"\usepackage{times}\usepackage{mathptmx}", packages=["times", "mathptmx"]),
    1: dict(name="CMU Sans Serif (slide)", family="sans-serif",
            preamble=r"\usepackage[cm]{sfmath}", packages=["sfmath"]),
    2: dict(name="Palatino (mathpazo)", family="serif",
            preamble=r"\usepackage{mathpazo}", packages=["mathpazo"]),
    3: dict(name="Standard Python, no LaTeX", family="sans-serif",
            preamble=None, packages=[]),
    4: dict(name="Plain LaTeX font (CMU Serif)", family="serif",
            preamble="", packages=[]),
    5: dict(name="Arial (Helvetica) + Sans Math", family="sans-serif",
            preamble=r"\usepackage{helvet}\usepackage{sfmath}\renewcommand{\familydefault}{\sfdefault}",
            packages=["helvet", "sfmath"]),
    6: dict(name="DejaVu Sans with LaTeX (Matplotlib look)", family="sans-serif",
            preamble=r"\usepackage[LGR,T1]{fontenc}\usepackage{DejaVuSans}\renewcommand{\familydefault}{\sfdefault}"
                     r"\usepackage[italic,LGRgreek]{mathastext}",
            packages=["DejaVuSans", "mathastext"]),
}
FONT_ALIASES = {"doc": None, "times": 0, "slide": 1, "sans": 1, "mdpi": 2, "palatino": 2,
                "nolatex": 3, "python": 3, "cmr": 4, "latex": 4, "arial": 5, "helvetica": 5,
                "dejavu": 6}

# Width in mm; height None = width / golden ratio
FIG_SIZES = {
    "default": (162.56, 121.92),   # 6.4 x 4.8 in, matplotlib default
    "ieee1":   (88.9, None),       # IEEE single column (3.5 in)
    "ieee2":   (181.9, None),      # IEEE double column (7.16 in)
    "mdpi":    (135.0, None),
    "thesis":  (150.0, None),
}

# Measured by compiling each class (TeX Live 2023).
# For any other class/template (MDPI, JINST, Springer, ...) use doc="paper.tex": it is always exact.
JOURNALS = {
    # IEEE: Times everywhere, also math and tick labels (IEEE asks Times New Roman in figures).
    # Plain IEEEtran would give CM math: load mathptmx (or newtxmath) in the article too.
    "ieee":                dict(cls="IEEEtran, Times text and Times math",
                                columnwidth="252.0pt", textwidth="516.0pt", normalsize="10", small="9",
                                footnotesize="8", scriptsize="7", text_font="ptmr7t", math_font="zptmcm7m", sf_font="phvr7t"),
    "elsarticle-5p":       dict(cls="elsarticle [final,5p,times,twocolumn]",
                                columnwidth="252.0pt", textwidth="522.0pt", normalsize="10", small="9",
                                footnotesize="8", scriptsize="7", text_font="txr", math_font="txmi", sf_font="txss"),
    "elsarticle-3p":       dict(cls="elsarticle [final,3p,times,twocolumn]",
                                columnwidth="222.0pt", textwidth="468.0pt", normalsize="10", small="9",
                                footnotesize="8", scriptsize="7", text_font="txr", math_font="txmi", sf_font="txss"),
    "elsarticle-1p":       dict(cls="elsarticle [final,1p,times]",
                                columnwidth="384.0pt", textwidth="384.0pt", normalsize="10", small="9",
                                footnotesize="8", scriptsize="7", text_font="txr", math_font="txmi", sf_font="txss"),
    "elsarticle-preprint": dict(cls="elsarticle [preprint,12pt]",
                                columnwidth="390.0pt", textwidth="390.0pt", normalsize="12", small="10.95",
                                footnotesize="10", scriptsize="8", text_font="cmr12", math_font="cmmi12", sf_font="cmss12"),
    "revtex-prl":          dict(cls="revtex4-2 [aps,prl,twocolumn]",
                                columnwidth="246.0pt", textwidth="510.0pt", normalsize="10", small="9",
                                footnotesize="8", scriptsize="7", text_font="cmr10", math_font="cmmi10", sf_font="cmss10"),
}

# TeX font name prefix -> package that reproduces it
_TEXT_FONTS = [("ptm", r"\usepackage{times}"), ("txr", r"\usepackage{txfonts}"),
               ("pxr", r"\usepackage{pxfonts}"), ("ppl", r"\usepackage{palatino}"),
               ("phv", r"\usepackage{helvet}"), ("ntx", r"\usepackage{newtxtext}"),
               ("npx", r"\usepackage{newpxtext}"), ("rm-lmr", r"\usepackage{lmodern}"),
               ("lmr", r"\usepackage{lmodern}"), ("cmr", "")]
_MATH_FONTS = [("zptmcm", r"\usepackage{mathptmx}"), ("txmi", r"\usepackage{txfonts}"),
               ("pxmi", r"\usepackage{pxfonts}"), ("zplm", r"\usepackage{mathpazo}"),
               ("ntxmi", r"\usepackage{newtxmath}"), ("npxmi", r"\usepackage{newpxmath}"),
               ("lmmi", r"\usepackage{lmodern}"), ("cmmi", "")]

PALETTES = {
    "tab10": list(plt.get_cmap("tab10").colors),
    "okabe-ito": ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7",
                  "#56B4E9", "#F0E442", "#000000", "#999999", "#882255"],
}

markers = ["o", "s", "v", "^", ">", "<", "P", "X", "D", "d", "o"]

cNorm = colors.Normalize(vmin=0, vmax=9)
scalarMap = mplcm.ScalarMappable(norm=cNorm, cmap="tab10")

MM = 1 / 25.4
TEXPT = 1 / 72.27      # TeX point in inches
GOLDEN = (1 + 5 ** 0.5) / 2


def figsize(width="default", height=None, ratio=None, mx=1, my=1):
    """Figure size in inches. width: preset name or mm. ratio = width/height."""
    if isinstance(width, str):
        w, h = FIG_SIZES[width]
    else:
        w, h = width, None
    if height is not None:
        h = height
    if h is None or ratio is not None:
        h = w / (ratio or GOLDEN)
    return w * MM * mx, h * MM * my


def _pt(s):
    return float(str(s).replace("pt", ""))


def _fontname(s):
    return str(s).split(" at ")[0].strip()


def doc_preamble(d):
    """Font preamble reproducing the document fonts, from the names measured by measure_doc()."""
    text, math, sf = _fontname(d["text_font"]), _fontname(d["math_font"]), _fontname(d["sf_font"])
    pk_text = next((p for k, p in _TEXT_FONTS if text.startswith(k)), None)
    pk_math = next((p for k, p in _MATH_FONTS if math.startswith(k)), None)
    if pk_text is None or pk_math is None:
        raise ValueError(f"Unknown document fonts (text={text}, math={math}). "
                         "Pass preamble= with the font lines copied from the article preamble.")
    pre = pk_math + (pk_text if pk_text not in pk_math else "")
    if text.endswith("8t") or text.endswith("8r"):
        pre = r"\usepackage[T1]{fontenc}" + pre
    sans_default = text == sf
    if sans_default:
        pre += r"\renewcommand{\familydefault}{\sfdefault}"
    return pre, ("sans-serif" if sans_default else "serif")


_MEASURE = r"""
\makeatletter
\AtBeginDocument{%
  \normalfont\normalsize
  \edef\ps@text{\fontname\font}%
  \sbox0{$x$}\edef\ps@math{\fontname\textfont1}%
  {\sffamily\xdef\ps@sf{\fontname\font}}%
  {\normalsize\xdef\ps@n{\f@size}}{\small\xdef\ps@s{\f@size}}%
  {\footnotesize\xdef\ps@f{\f@size}}{\scriptsize\xdef\ps@c{\f@size}}%
  \newwrite\ps@out\immediate\openout\ps@out=\jobname.json
  \immediate\write\ps@out{\@charlb "columnwidth": "\the\columnwidth", "textwidth": "\the\textwidth",
    "normalsize": "\ps@n", "small": "\ps@s", "footnotesize": "\ps@f", "scriptsize": "\ps@c",
    "text_font": "\ps@text", "math_font": "\ps@math", "sf_font": "\ps@sf"\@charrb}%
  \immediate\closeout\ps@out}
\makeatother
"""

_doc_cache = {}


def measure_doc(tex, engine="pdflatex"):
    """Measure column width, text width, font sizes and fonts of a LaTeX article.
    Only the preamble is compiled, in a temporary folder: the article is not modified
    and no file is written next to it. Needs LaTeX on the machine."""
    tex = os.path.abspath(tex)
    key = (tex, os.path.getmtime(tex), engine)
    if key in _doc_cache:
        return dict(_doc_cache[key])
    src = open(tex, encoding="utf-8", errors="replace").read()
    src = re.sub(r"(?<!\\)%.*", "", src)                     # drop comments
    m = re.search(r"\\begin\s*\{document\}", src)
    if not m:
        raise ValueError(f"No \\begin{{document}} in {tex}")
    body = src[:m.start()] + _MEASURE + "\\begin{document}\n\\end{document}\n"
    tmp = tempfile.mkdtemp(prefix="plotstyle_")
    try:
        job = os.path.join(tmp, "measure.tex")
        with open(job, "w", encoding="utf-8") as fh:
            fh.write(body)
        # run from the article folder so local .cls/.sty/\input files are found
        r = subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error",
                            f"-output-directory={tmp}", job],
                           cwd=os.path.dirname(tex), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=180)
        out = os.path.join(tmp, "measure.json")
        if not os.path.exists(out):
            tail = "\n".join(r.stdout.splitlines()[-15:])
            raise RuntimeError(f"Measuring {tex} failed ({engine}). Last lines of the log:\n{tail}")
        with open(out, encoding="utf-8", errors="replace") as fh:
            d = json.loads(fh.read().replace("\\", "\\\\"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    d["cls"] = os.path.basename(tex)
    _doc_cache[key] = d
    return dict(d)


def _load_doc(d):
    if isinstance(d, dict):
        return dict(d)
    if str(d).lower().endswith(".tex"):
        return measure_doc(d)
    with open(d, encoding="utf-8") as fh:
        out = json.load(fh)
    out.setdefault("cls", os.path.basename(d))
    return out


def _doc_width_pt(d, width):
    if isinstance(width, (int, float)):
        return width / MM / TEXPT          # mm
    m = re.fullmatch(r"\s*([\d.]*)\s*(column|text)\s*", str(width))
    if not m:
        raise ValueError('width must be "column", "text", "0.48text", ... or a number in mm')
    frac = float(m.group(1)) if m.group(1) else 1.0
    return frac * _pt(d["columnwidth" if m.group(2) == "column" else "textwidth"])


def _font_id(font):
    if isinstance(font, str):
        return FONT_ALIASES[font.lower()]
    return int(font)


def _apply_font(rc, fid):
    f = FONTS[fid]
    if f["preamble"] is None:
        rc.update({"text.usetex": False, "font.family": f["family"], "mathtext.fontset": "dejavusans"})
        return f["name"], []
    rc.update({"text.usetex": True, "font.family": f["family"],
               "text.latex.preamble": _SIUNITX + f["preamble"]})
    return f["name"], ["siunitx", "mhchem"] + f["packages"]


def set_style(font=None, size=None, fontsize=None, palette=None, auto_cycle=None,
              mult_x=None, mult_y=None, verbose=None,
              doc=None, journal=None, width=None, height=None, ratio=None, preamble=None):
    """
    Apply the stylesheet. Every argument left out keeps its current value.

    font only changes the font, never the figure size:
        set_style(journal="ieee", font="slide") -> IEEE column size, CMU Sans font
        font="doc" goes back to the fonts of the document.
    Free mode (as before): size, fontsize, mult_x, mult_y.
    Document mode, exact coherence with an article:
        doc      path to the article .tex (measured, not modified), or a dict / .json
        journal  measured preset instead of doc: see JOURNALS
        width    "column" (default), "text", "0.48text", "0.5column", or mm
        height   mm; default width/golden ratio, or use ratio=width/height
                 passing width resets height/ratio to the golden ratio unless given too
        fontsize "footnotesize" (default), "small", "normalsize", "scriptsize" or pt
        preamble override the detected font lines
    """
    g = globals()
    old_live = {k: g.get(k) for k in _LIVE}
    for k, v in dict(size=size, palette=palette, auto_cycle=auto_cycle,
                     mult_x=mult_x, mult_y=mult_y, verbose=verbose).items():
        if v is not None:
            g[k] = v
    fid = _font_id(font) if font is not None else None
    if fid is not None:
        g["font_selector"] = fid
    if doc is not None or journal is not None:
        g["doc"] = _load_doc(doc) if doc is not None else dict(JOURNALS[journal], source=journal)
    elif size is not None:
        if g["doc"] is not None and fontsize is None:
            fontsize = FREE_FONTSIZE
        g["doc"] = None

    # document mode settings, kept between calls
    if width is not None:
        _doc_width_pt(JOURNALS["ieee"], width)            # validate
        g["doc_width"] = width
        if height is None and ratio is None:
            g["doc_height"], g["doc_ratio"] = None, None
    if ratio is not None:
        g["doc_ratio"], g["doc_height"] = ratio, None
    if height is not None:
        g["doc_height"] = height
    if preamble is not None:
        g["doc_preamble_override"] = preamble or None
    if g["doc"] is not None:
        if font is not None:
            g["doc_font"] = fid
        if fontsize is not None:
            g["doc_fontsize"] = fontsize

    rc = matplotlib.rcParams
    d = g["doc"]

    if d is not None:
        # ---------- document mode ----------
        fsz = g["doc_fontsize"]
        g["fontsize"] = float(d[fsz]) if isinstance(fsz, str) else float(fsz)
        src = d.get('cls', d.get('source', ''))
        if g["doc_font"] is not None:
            name, g["packages"] = _apply_font(rc, g["doc_font"])
            g["font_info"] = f"{name}, on the size of {src}"
        else:
            pre_fonts, family = doc_preamble(d)
            if g["doc_preamble_override"] is not None:
                pre_fonts = g["doc_preamble_override"]
            rc.update({"text.usetex": True, "font.family": family,
                       "text.latex.preamble": _SIUNITX + pre_fonts})
            g["font_info"] = f"document: {src} (text {_fontname(d['text_font'])}, math {_fontname(d['math_font'])})"
            g["packages"] = ["siunitx", "mhchem"] + re.findall(r"\\usepackage(?:\[[^\]]*\])?\{([^}]*)\}", pre_fonts)
        w_pt = _doc_width_pt(d, g["doc_width"])
        w_in = w_pt * TEXPT
        h_in = g["doc_height"] * MM if g["doc_height"] else w_in / (g["doc_ratio"] or GOLDEN)
        g["x_dim"], g["y_dim"] = w_in, h_in
        g["target_width_pt"] = w_pt
        g["exact"] = True
    else:
        # ---------- free mode (unchanged behaviour) ----------
        if fontsize is not None:
            g["fontsize"] = fontsize
        g["font_info"], g["packages"] = _apply_font(rc, g["font_selector"] if g["font_selector"] is not None else 0)
        sz = g["size"]
        g["x_dim"], g["y_dim"] = figsize(sz if isinstance(sz, str) else sz[0],
                                         None if isinstance(sz, str) else sz[1],
                                         mx=g["mult_x"], my=g["mult_y"])
        g["target_width_pt"] = None
        g["exact"] = False

    fs = g["fontsize"]
    g["x_dim_mm"], g["y_dim_mm"] = g["x_dim"] / MM, g["y_dim"] / MM

    # Font sizes: every text element at the same size
    rc.update({"font.size": fs, "axes.labelsize": fs, "xtick.labelsize": fs, "ytick.labelsize": fs,
               "legend.fontsize": fs, "legend.title_fontsize": fs,
               "axes.titlesize": fs if g["exact"] else fs + 1})

    # Figure size and layout. Exact mode: constrained layout and no tight bbox,
    # so the saved PDF has exactly the requested width and is included at scale 1.
    rc.update({"figure.figsize": (g["x_dim"], g["y_dim"]), "figure.dpi": 120,
               "figure.max_open_warning": 100,
               "figure.constrained_layout.use": g["exact"],
               "figure.constrained_layout.h_pad": 0.01, "figure.constrained_layout.w_pad": 0.01,
               "savefig.bbox": "standard" if g["exact"] else "tight",
               "savefig.pad_inches": 0.01})

    # Axes, ticks, grid, legend
    rc.update({"axes.linewidth": 0.7,
               "xtick.major.width": 0.7, "ytick.major.width": 0.7,
               "xtick.minor.width": 0.5, "ytick.minor.width": 0.5,
               "xtick.direction": "in", "ytick.direction": "in",
               "xtick.minor.visible": True, "ytick.minor.visible": True,
               "xtick.top": True, "ytick.right": True,
               "legend.framealpha": 0, "grid.alpha": 0.3, "grid.linewidth": 0.7,
               "lines.linewidth": 1, "lines.markersize": 5,
               "axes.formatter.use_mathtext": True})

    # Colors
    cols = PALETTES[g["palette"]]
    g["NUM_COLORS"] = len(cols)
    g["cm"] = colors.ListedColormap(cols, name=g["palette"])
    cNorm.vmin, cNorm.vmax = 0, len(cols) - 1        # same objects, names imported with * stay valid
    scalarMap.set_cmap(g["cm"])
    cyc = cycler(color=cols)
    if g["auto_cycle"]:
        cyc = cyc + cycler(marker=markers[:len(cols)])
    rc["axes.prop_cycle"] = cyc

    # Embedded TrueType fonts in non-LaTeX PDFs (IEEE PDF eXpress friendly)
    rc.update({"pdf.fonttype": 42, "ps.fonttype": 42})

    _sync_importer(old_live)

    if g["verbose"]:
        print_summary()


# Names that "from plot_config import *" copies into the notebook: kept in sync by set_style
_LIVE = ["fontsize", "font_selector", "font_info", "packages", "x_dim", "y_dim", "x_dim_mm", "y_dim_mm",
         "NUM_COLORS", "cm", "palette", "exact", "doc", "doc_font", "size", "mult_x", "mult_y", "auto_cycle"]


def _sync_importer(old):
    """Update the copies made by 'from plot_config import *' in the notebook namespace,
    only where the notebook name still holds the value this module gave it."""
    main = sys.modules.get("__main__")
    if main is None:
        return
    ns = main.__dict__
    g = globals()
    for k in _LIVE:
        if k in ns and old.get(k) is not None and ns[k] is old[k]:
            ns[k] = g[k]


def print_summary():
    rc = matplotlib.rcParams
    rows = [("Mode", "document (exact size)" if exact else "free"),
            ("Font selector", "-" if exact else font_selector), ("Font style", font_info),
            ("Text usetex", rc["text.usetex"]), ("LaTeX packages", packages),
            ("Font size", f"{fontsize:g} pt"), ("Palette", f"{palette} ({NUM_COLORS} colors)"),
            ("Auto color+marker cycle", auto_cycle),
            ("Figure size", f"{x_dim:.3f} x {y_dim:.3f} in | {x_dim_mm:.1f} x {y_dim_mm:.1f} mm")]
    if exact:
        rows.append(("LaTeX", r"\includegraphics{NAME.pdf}  (natural size, scale 1)"))
    print("*** PLOT STYLESHEET SUMMARY ***")
    for k, v in rows:
        print(f"{k:>24}: {v}")


@contextmanager
def plot_style(**kwargs):
    """Temporary style: with plot_style(font="slide"): ...  (same size, CMU Sans font)"""
    keys = ["font_selector", "size", "fontsize", "palette", "auto_cycle", "mult_x", "mult_y", "verbose",
            "doc", "doc_font", "doc_width", "doc_height", "doc_ratio", "doc_fontsize", "doc_preamble_override"]
    old = {k: globals().get(k) for k in keys}
    with matplotlib.rc_context():
        set_style(verbose=False, **kwargs)
        try:
            yield
        finally:
            globals().update(old)
            set_style(verbose=False)
            globals()["verbose"] = old["verbose"]


def _pdf_width_bp(path):
    with open(path, "rb") as fh:
        m = re.search(rb"/MediaBox\s*\[\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", fh.read())
    return float(m.group(3)) - float(m.group(1)) if m else None


SLIDE_FORMATS = ("png", "svg")   # SVG: vector in PowerPoint 2019/2021/365, like PDF in LaTeX
SLIDE_DPI = 1200


def slide_active():
    """True when the slide font (CMU Sans) is in use."""
    return (doc_font == 1) if doc is not None else (font_selector == 1)


def save(fig, name, folder="plots", formats=None, dpi=None, **kwargs):
    """Save the same figure in several formats with the same base name.
    Default: PNG 600 dpi + PDF. With the slide font: PNG 1200 dpi + SVG.
    In document mode it checks that the PDF has exactly the target width."""
    if formats is None:
        formats = SLIDE_FORMATS if slide_active() else ("png", "pdf")
    if dpi is None:
        dpi = SLIDE_DPI if slide_active() else 600
    os.makedirs(folder, exist_ok=True)
    for ext in formats:
        path = os.path.join(folder, f"{name}.{ext}")
        if ext in ("pdf", "eps", "svg", "pgf"):
            fig.savefig(path, **kwargs)
        else:
            fig.savefig(path, dpi=dpi, **kwargs)
        if ext == "pdf" and exact and target_width_pt:
            w_bp = _pdf_width_bp(path)
            target_bp = target_width_pt * 72 / 72.27
            if w_bp is not None and abs(w_bp - target_bp) > 0.5:
                warnings.warn(f"{path}: width {w_bp:.1f} bp, expected {target_bp:.1f} bp. "
                              "Do not pass bbox_inches='tight' in document mode.")


def eng_axis(ax, axis="y", unit="", places=None):
    """SI prefixes on tick labels (e.g. 10 mV, 2 kHz). Put the unit here, not in the axis label."""
    fmt = EngFormatter(unit=unit, places=places, usetex=matplotlib.rcParams["text.usetex"])
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


def log_ticks(ax, axis="x", ticks=None):
    """Log axis with plain numbers (0.5, 1, 2, 4) instead of 2x10^0 labels on short ranges."""
    a = ax.xaxis if axis == "x" else ax.yaxis
    (ax.set_xscale if axis == "x" else ax.set_yscale)("log")
    if ticks is not None:
        a.set_major_locator(FixedLocator(ticks))
    a.set_major_formatter(FuncFormatter(lambda v, _: rf"$\mathdefault{{{v:g}}}$"))
    a.set_minor_formatter(NullFormatter())


def twinx(ax):
    """twinx without duplicated ticks: host keeps left ticks, twin keeps right ticks."""
    ax.tick_params(axis="y", which="both", right=False)
    ax2 = ax.twinx()
    ax2.tick_params(axis="y", which="both", left=False, right=True)
    return ax2


def color_axis(ax, color, side="left"):
    """Color label, ticks and spine of a twin axis to match its series."""
    ax.yaxis.label.set_color(color)
    ax.tick_params(axis="y", which="both", colors=color)
    ax.spines[side].set_color(color)


def format_table(table, n_rows, n_cols=None):
    """Booktabs-style matplotlib table: toprule, midrule under header, bottomrule."""
    for (row, col), cell in table.get_celld().items():
        cell.set_linewidth(0.5)
        cell.visible_edges = ""
        if row in (0, 1):
            cell.visible_edges += "T"
        if row == n_rows:
            cell.visible_edges += "B"


set_style()
