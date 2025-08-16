# Marimo interactive notebook (Assignment)
# Author contact (required): 23f2004940@ds.study.iitm.ac.in
# PURPOSE: Demonstrate relationships between variables with interactive controls.
# DATA FLOW (high-level):
#   Cell A: Imports + base RNG -> exposes np, pd, plt, mo, rng
#   Cell B: Widgets (sliders/dropdown) -> exposes slope, noise, n_points, relation
#   Cell C: Generates data from widgets + rng -> exposes df, corr, beta, sigma, n, kind
#   Cell D: Plots df (depends on C) -> exposes fig
#   Cell E: Dynamic Markdown (depends on C + widget states) -> renders reactive summary

import marimo as mo

app = mo.App()

# ---- Cell A: Imports & reproducible RNG --------------------------------------
@app.cell
def __():
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    rng = np.random.default_rng(42)  # base RNG; noise scale is interactive
    return np, pd, plt, rng
# Exposes: np, pd, plt, rng

# ---- Cell B: UI controls (widgets) -------------------------------------------
@app.cell
def __():
    # Sliders & dropdown provide interactive parameters
    slope = mo.ui.slider(start=-3.0, stop=3.0, step=0.1, value=1.0, label="Slope β")
    noise = mo.ui.slider(start=0.0, stop=3.0, step=0.05, value=0.5, label="Noise σ")
    n_points = mo.ui.slider(start=50, stop=600, step=10, value=200, label="Sample size n")
    relation = mo.ui.dropdown(
        options=[("Linear", "linear"), ("Quadratic", "quadratic")],
        value="linear",
        label="Relationship"
    )

    mo.hstack([slope, noise, n_points, relation], gap="16px")  # display controls
    return slope, noise, n_points, relation
# Exposes: slope, noise, n_points, relation (widgets)

# ---- Cell C: Data generation from widgets (depends on A,B) -------------------
@app.cell
def __(np, pd, rng, slope, noise, n_points, relation):
    beta = slope.value
    sigma = noise.value
    n = n_points.value
    kind = relation.value

    x = np.linspace(-3, 3, n)
    if kind == "linear":
        y_true = beta * x + 1.0
    else:  # quadratic
        y_true = beta * x**2 + 0.5 * x + 1.0

    y = y_true + rng.normal(0.0, sigma, size=n)

    df = pd.DataFrame({"x": x, "y": y, "y_true": y_true})
    corr = float(pd.Series(x).corr(pd.Series(y)))  # simple dependence metric
    return df, corr, beta, sigma, n, kind
# Exposes: df (data), corr (metric), beta, sigma, n, kind

# ---- Cell D: Visualization (depends on C) ------------------------------------
@app.cell
def __(df, plt):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.0, 4.0))
    ax.scatter(df["x"], df["y"], s=14, alpha=0.6, label="Observed y")
    ax.plot(df["x"], df["y_true"], lw=2.0, label="True relationship")
    ax.set_title("Observed vs. True Relationship")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend()
    fig.tight_layout()
    fig  # display
    return fig
# Exposes: fig

# ---- Cell E: Dynamic Markdown (depends on C + widgets) -----------------------
@app.cell
def __(mo, corr, beta, sigma, n, kind):
    trend = "positive" if corr > 0 else "negative" if corr < 0 else "near zero"
    name = "Linear" if kind == "linear" else "Quadratic"

    mo.md(f"""
### Interactive Summary

- **Relationship:** **{name}**
- **Slope β:** **{beta:.2f}**
- **Noise σ:** **{sigma:.2f}**
- **Sample size n:** **{n}**
- **Pearson corr(x, y):** **{corr:.3f}** → _{trend}_

**Notes:**  
- Increasing noise σ generally reduces |correlation| even if a relationship exists.  
- For the **quadratic** case, global Pearson correlation can be small despite a strong non-linear pattern.
""")
    return
# Renders reactive markdown based on widget state and computed correlation

if __name__ == "__main__":
    app.run()
