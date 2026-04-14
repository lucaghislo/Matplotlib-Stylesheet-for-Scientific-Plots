# Matplotlib Stylesheet for Scientific Plots

This repository provides a configuration file (`plot_config.py`) for **Matplotlib**, designed to standardize and improve the quality of plots for scientific publications, theses, and presentations. 

The script automatically sets parameters such as figure dimensions, resolution, line widths, and tick directions. Most importantly, it offers native integration with **LaTeX**, allowing you to use specific typographic fonts based on your publication target (e.g., IEEE, MDPI, slides).

## 🚀 Key Features

* **Font Presets:** 6 predefined configurations to adapt your text to major academic styles.
* **LaTeX Integration:** Native support for packages like `siunitx` and `mhchem` for flawless rendering of units of measurement and chemical equations.
* **Automatic Sizing:** Optimized dimension configurations (in both inches and millimeters) to prevent scaling issues that can make images blurry in papers.
* **Clean Style:** Automated management of ticks (inward), grids (semi-transparent), legend frames (transparent), and padding for a highly professional look.
* **Booktabs-Style Tables:** Includes a utility function to format Matplotlib's built-in tables following the standard LaTeX `booktabs` typographical rules.

## ⚙️ Usage Instructions

1. Download or clone this repository.
2. Place the `plot_config.py` file in the same directory as your analysis or plotting script.
3. Import the module at the beginning of your Python code to automatically apply the style globally:

```python
import matplotlib.pyplot as plt
import plot_config # Importing this file automatically updates the global rcParams

# Create your plot as usual...
plt.plot([1, 2, 3], [4, 5, 6], label="Experimental data")
plt.xlabel(r"Time (\unit{\second})") # Example using siunitx
plt.ylabel(r"Concentration (\ce{H2O})") # Example using mhchem
plt.legend()
plt.show()
```

When the script is imported or executed, it will print a handy summary of the active configuration (dimensions, DPI, chosen font, etc.) in your terminal.

## 🔠 Font Selector (`font_selector`)

You can change the font by opening `plot_config.py` and editing the `font_selector` variable:

* `0`: **Times New Roman (IEEE Style)** - Uses `times` and `mathptmx`. Ideal for standard double-column scientific papers. *(Default)*
* `1`: **CMU Sans Serif** - Perfect for presentations and slides, offering great on-screen readability.
* `2`: **Palatino (MDPI Style)** - Uses `mathpazo`. A common requirement for many open-access journals.
* `3`: **Standard Python (No LaTeX)** - Disables the LaTeX interpreter. Useful for quick data exploration or if you do not have a local LaTeX distribution installed.
* `4`: **Plain LaTeX (CMU Serif)** - The classic, highly recognizable default font of LaTeX documents.
* `5`: **Arial (Helvetica + Sans Math)** - A clean, modern sans-serif font required by some publishers.

## 📊 Table Formatting (Booktabs)

The script includes a utility function named `format_table(table, n_rows, n_cols)` that transforms a standard Matplotlib table into a clean, academic table (mimicking the LaTeX `booktabs` package, showing only the main horizontal rules).

**Usage Example:**
```python
from plot_config import format_table

# Assuming 'tab' is a matplotlib table object
# and it has 5 rows and 3 columns:
format_table(tab, n_rows=5, n_cols=3)
```

## 📋 Requirements

* `matplotlib`
* A local LaTeX distribution (e.g., TeX Live, MiKTeX, or MacTeX) if you intend to use font selectors `0` to `2` or `4` to `5`. Ensure you have installed the required packages: `siunitx`, `mhchem`, and the necessary font packages (e.g., `mathptmx`, `sfmath`, `helvet`, etc.).

## 📄 License

This project is freely distributed and can be integrated, modified, and used for scientific publications without any restrictions. Contributions and suggestions are always welcome!
