# Matplotlib-Stylesheet-for-Scientific-Plots

Personalized Matplotlib styles and helpers for Luca's plots.

This repository provides a set of custom `.mplstyle` themes and a convenient Python interface to activate them, along with your original `plot_config.py` for backward compatibility.

---

## 🚀 Installation

Clone the repository and install it locally:

```bash
git clone https://github.com/<your-username>/luca-plotstyle.git
cd luca-plotstyle
pip install -e .
```

Or install directly from GitHub:

```bash
pip install git+https://github.com/<your-username>/luca-plotstyle.git
```

---

## 🛠 Quick Start

```python
import matplotlib.pyplot as plt
import numpy as np
import luca_plotstyle as lps

# Activate one of the packaged styles
lps.use("luca-ieee")      # or "luca-latex-serif", "luca-cmu-sans"

# Generate sample data
x = np.linspace(0, 2*np.pi, 400)
y = np.sin(x**2)

plt.plot(x, y, label="demo")
plt.xlabel("x")
plt.ylabel("sin(x²)")
plt.legend()
plt.tight_layout()
plt.show()
```

---

## 🎨 Packaged Styles

| Style name            | Description                                        | Requires LaTeX |
| --------------------- | -------------------------------------------------- | -------------- |
| **luca-ieee**         | IEEE-style serif font, clean grid, no top/right spines | ❌ |
| **luca-latex-serif**  | LaTeX-rendered Computer Modern serif font          | ✅ |
| **luca-cmu-sans**     | CMU Sans font, no LaTeX, great for slides          | ❌ |

List available styles:

```python
import luca_plotstyle as lps
print(lps.available())
```

---

## 📜 Using Your Legacy Config

Your original `plot_config.py` is included for compatibility:

```python
import luca_plotstyle.plot_config
# This applies rcParams on import, just like before.
```

---

## 📂 Project Structure

```
luca-plotstyle/
├─ README.md
├─ LICENSE
├─ pyproject.toml
├─ .gitignore
├─ src/
│  └─ luca_plotstyle/
│     ├─ __init__.py                # API for managing styles
│     ├─ plot_config.py             # Original rcParams config
│     └─ styles/
│        ├─ luca-ieee.mplstyle
│        ├─ luca-latex-serif.mplstyle
│        └─ luca-cmu-sans.mplstyle
└─ examples/
   ├─ demo.py                       # Generates demo_*.png for all styles
   ├─ style_sheet_tester.ipynb      # Your original notebook
   ├─ plot_test1.png / plot_test2.png / ...
```

---

## 🧪 Example Demo Script

Run the included demo to generate example plots for all styles:

```bash
python examples/demo.py
```

This creates images like:

```
examples/demo_luca-ieee.png
examples/demo_luca-latex-serif.png
examples/demo_luca-cmu-sans.png
```

---

## ⚙️ Requirements

- Python ≥ 3.9
- Matplotlib ≥ 3.5
- Optional: a working LaTeX installation for `luca-latex-serif`.

---

## 🧩 Development

After cloning:

```bash
pip install -e ".[dev]"
```

---

## 📄 License

This project is licensed under the **MIT License**.

---

## ✨ Next Steps

- [ ] Fine-tune the `.mplstyle` files to exactly match your current rcParams.
- [ ] Add more predefined themes if needed (e.g., MDPI, Nature style).
- [ ] Add automated tests for style activation.

---

## 🤝 Contributing

Feel free to fork, customize, and open pull requests to improve style presets or add new themes.
