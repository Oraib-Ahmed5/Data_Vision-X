"""
Python code generator for the Code Explorer & Export Center in DATA VISION X.
"""

from __future__ import annotations


def generate_viz_code(
    chart_type: str,
    x_col: str | None = None,
    y_col: str | None = None,
    hue_col: str | None = None,
    bins: int = 25,
    kde: bool = True,
    regression: bool = False,
    color: str = "#22D3EE",
    alpha: float = 0.75,
) -> tuple[str, dict[str, str]]:
    """Return `(python_code, parameter_explanations)` for the selected chart."""
    hue_arg = f', hue="{hue_col}"' if hue_col and hue_col != "None" else ""

    header = (
        "import pandas as pd\n"
        "import seaborn as sns\n"
        "import matplotlib.pyplot as plt\n\n"
        "# Load your dataset\n"
        'df = pd.read_csv("dataset.csv")\n\n'
        'plt.style.use("dark_background")\n'
        "fig, ax = plt.subplots(figsize=(9, 5))\n\n"
    )

    params: dict[str, str] = {
        "data=df": "Passes the Pandas DataFrame containing your variables.",
        "ax=ax": "Binds the Seaborn plot to the Matplotlib Axes object for layout control.",
    }

    if chart_type == "Histogram":
        body = f'sns.histplot(data=df, x="{x_col}"{hue_arg}, bins={bins}, kde={kde}, color="{color}", alpha={alpha}, ax=ax)\n'
        params["bins"] = f"Divides `{x_col}` into {bins} equal-width intervals."
        params["kde"] = "Overlays a smooth Kernel Density Estimate curve when True."
    elif chart_type == "Scatter Plot":
        body = f'sns.scatterplot(data=df, x="{x_col}", y="{y_col}"{hue_arg}, color="{color}", alpha={alpha}, ax=ax)\n'
        if regression:
            body += f'sns.regplot(data=df, x="{x_col}", y="{y_col}", scatter=False, color="#A855F7", ax=ax)\n'
            params["regplot"] = "Fits and overlays a linear regression trendline."
    elif chart_type == "Hue Function":
        body = f'sns.scatterplot(data=df, x="{x_col}", y="{y_col}"{hue_arg}, palette="cool", alpha={alpha}, ax=ax)\n'
        params["hue"] = f"Color-codes observations by `{hue_col}`."
    elif chart_type == "Box Plot":
        body = f'sns.boxplot(data=df, x="{x_col}", y="{y_col}"{hue_arg}, palette="cool", ax=ax)\n'
    elif chart_type == "Violin Plot":
        body = f'sns.violinplot(data=df, x="{x_col}", y="{y_col}"{hue_arg}, inner="quartile", palette="cool", ax=ax)\n'
        params['inner="quartile"'] = "Draws quartile lines inside each violin density shape."
    elif chart_type == "Swarm Plot":
        body = f'sns.swarmplot(data=df, x="{x_col}", y="{y_col}"{hue_arg}, palette="cool", size=5, ax=ax)\n'
    elif chart_type == "Overlapping Plots":
        body = (
            f'sns.violinplot(data=df, x="{x_col}", y="{y_col}", color="{color}", inner=None, alpha=0.4, ax=ax)\n'
            f'sns.swarmplot(data=df, x="{x_col}", y="{y_col}"{hue_arg}, size=4, alpha={alpha}, ax=ax)\n'
        )
    elif chart_type == "ECDF":
        body = f'sns.ecdfplot(data=df, x="{x_col}"{hue_arg}, color="{color}", linewidth=2.2, ax=ax)\n'
    elif chart_type == "Heatmap":
        body = (
            "corr = df.select_dtypes(include='number').corr()\n"
            'sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax)\n'
        )
        params["annot=True"] = "Displays exact Pearson correlation values inside each cell."
    elif chart_type == "Bar Plot":
        body = (
            f'counts = df["{x_col}"].value_counts()\n'
            'sns.barplot(x=counts.index, y=counts.values, palette="cool", ax=ax)\n'
        )
    else:  # Joint Distribution Plot
        header = (
            "import pandas as pd\n"
            "import seaborn as sns\n"
            "import matplotlib.pyplot as plt\n\n"
            'df = pd.read_csv("dataset.csv")\n\n'
        )
        body = f'sns.jointplot(data=df, x="{x_col}", y="{y_col}"{hue_arg}, kind="scatter", height=6)\n'
        params['kind="scatter"'] = "Renders a central scatter plot with marginal histograms."

    footer = (
        f'ax.set_title("{chart_type}")\n' if chart_type != "Joint Distribution Plot" else ""
    ) + "plt.tight_layout()\nplt.show()\n"

    return header + body + footer, params
