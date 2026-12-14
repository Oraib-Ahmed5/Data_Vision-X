"""
Matplotlib & Seaborn visualization engine for DATA VISION X.
Supports all 11 academic Topic 3 techniques with futuristic dark styling.
"""

from __future__ import annotations

import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


NEON_PALETTE = ["#A855F7", "#22D3EE", "#3B82F6", "#F472B6", "#34D399", "#FBBF24"]

VISUALIZATION_CATALOG = {
    "Histogram": {
        "short": "Explore numerical distributions, frequency bins, and optional KDE curves.",
        "edu": "A **Histogram** groups continuous numerical data into discrete intervals (bins) to reveal distribution shape, central tendency, skewness, and modality.",
    },
    "Scatter Plot": {
        "short": "Explore relationships between two numerical variables with optional regression.",
        "edu": "A **Scatter Plot** maps two numerical variables onto X and Y axes to uncover linear/non-linear correlations, clusters, and anomalies.",
    },
    "Hue Function": {
        "short": "Color-code data points by a categorical variable to compare subgroups.",
        "edu": "The **Hue Function** (`hue=...` in Seaborn) encodes a third categorical dimension using color, enabling instant subgroup comparison.",
    },
    "Box Plot": {
        "short": "Display median, quartiles (IQR), spread, and statistical outliers.",
        "edu": "A **Box Plot** summarizes five-number statistics: minimum, Q1 (25%), median (50%), Q3 (75%), maximum, plus IQR-based outliers.",
    },
    "Violin Plot": {
        "short": "Visualize full distribution density and compare categories.",
        "edu": "A **Violin Plot** combines a box plot with a Kernel Density Estimate (KDE), showing where data points are most concentrated.",
    },
    "Swarm Plot": {
        "short": "Display every individual observation grouped by category without overlap.",
        "edu": "A **Swarm Plot** plots each individual data point along a categorical axis, adjusting positions so points do not overlap.",
    },
    "Overlapping Plots": {
        "short": "Combine Violin Plot and Swarm Plot with custom opacity and colors.",
        "edu": "**Overlapping Plots** layer a Swarm Plot on top of a Violin Plot, uniting macro density estimation with micro individual observations.",
    },
    "ECDF": {
        "short": "Display empirical cumulative distributions and compare variables.",
        "edu": "An **ECDF (Empirical Cumulative Distribution Function)** plot shows the proportion of observations less than or equal to each value—no binning required.",
    },
    "Heatmap": {
        "short": "Calculate correlation matrices and visualize relationships with gradients.",
        "edu": "A **Heatmap** renders a 2D matrix (such as Pearson correlations) using color intensity to highlight strong positive or negative relationships.",
    },
    "Bar Plot": {
        "short": "Analyze categorical distributions and compare category frequencies.",
        "edu": "A **Bar Plot** compares discrete categories by frequency count or aggregated numerical metric.",
    },
    "Joint Distribution Plot": {
        "short": "Combine scatter/KDE plots with marginal histograms for bivariate analysis.",
        "edu": "A **Joint Distribution Plot** (`sns.jointplot`) displays the bivariate relationship in the center alongside univariate marginal distributions.",
    },
}


def apply_dark_mpl_style() -> None:
    """Configure Matplotlib & Seaborn for the futuristic dark theme."""
    plt.rcParams.update(
        {
            "figure.facecolor": "#0B111E",
            "axes.facecolor": "#101827",
            "axes.edgecolor": "#334155",
            "axes.labelcolor": "#E2E8F0",
            "text.color": "#F8FAFC",
            "xtick.color": "#94A3B8",
            "ytick.color": "#94A3B8",
            "grid.color": "#1E293B",
            "grid.linestyle": "--",
            "grid.alpha": 0.65,
            "legend.facecolor": "#0F172A",
            "legend.edgecolor": "#334155",
            "savefig.facecolor": "#0B111E",
        }
    )
    sns.set_palette(NEON_PALETTE)


def fig_to_png_bytes(fig: plt.Figure) -> bytes:
    """Convert a Matplotlib Figure to PNG bytes for download."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    buf.seek(0)
    return buf.getvalue()


def render_chart(
    df: pd.DataFrame,
    chart_type: str,
    x_col: str | None = None,
    y_col: str | None = None,
    hue_col: str | None = None,
    color: str = "#22D3EE",
    bins: int = 25,
    kde: bool = True,
    regression: bool = False,
    alpha: float = 0.75,
    point_size: int = 55,
    figsize: tuple[float, float] = (8.5, 4.8),
) -> tuple[plt.Figure, str]:
    """
    Render the requested visualization and return `(figure, interpretation_text)`.
    """
    apply_dark_mpl_style()
    use_hue = hue_col if (hue_col and hue_col != "None" and hue_col in df.columns) else None
    interpretation = ""

    if chart_type == "Joint Distribution Plot":
        clean_df = df[[c for c in [x_col, y_col, use_hue] if c]].dropna()
        g = sns.jointplot(
            data=clean_df,
            x=x_col,
            y=y_col,
            hue=use_hue,
            kind="scatter",
            height=5.6,
            palette=NEON_PALETTE if use_hue else None,
            color=None if use_hue else color,
            joint_kws={"alpha": alpha, "s": point_size * 0.8},
        )
        g.fig.patch.set_facecolor("#0B111E")
        g.ax_joint.set_facecolor("#101827")
        g.ax_marg_x.set_facecolor("#101827")
        g.ax_marg_y.set_facecolor("#101827")
        g.fig.suptitle(f"Joint Distribution: {x_col} vs {y_col}", y=1.02, color="#F8FAFC", fontweight="bold")
        r_val = clean_df[x_col].corr(clean_df[y_col]) if len(clean_df) > 1 else np.nan
        interpretation = (
            f"Bivariate joint distribution of `{x_col}` and `{y_col}` across {len(clean_df)} observations "
            f"(Pearson r = {r_val:.3f}). Marginal histograms show each variable's individual spread."
        )
        return g.fig, interpretation

    fig, ax = plt.subplots(figsize=figsize)
    ax.grid(True, alpha=0.4)

    if chart_type == "Histogram":
        sns.histplot(
            data=df,
            x=x_col,
            hue=use_hue,
            bins=bins,
            kde=kde,
            color=None if use_hue else color,
            palette=NEON_PALETTE if use_hue else None,
            alpha=alpha,
            ax=ax,
        )
        ax.set_title(f"Histogram of {x_col} (bins={bins})", fontweight="bold", pad=12)
        s = df[x_col].dropna()
        interpretation = (
            f"`{x_col}` spans from {s.min():.2f} to {s.max():.2f} with mean {s.mean():.2f} "
            f"and median {s.median():.2f} (std = {s.std():.2f})."
        )

    elif chart_type == "Scatter Plot":
        sns.scatterplot(
            data=df,
            x=x_col,
            y=y_col,
            hue=use_hue,
            color=None if use_hue else color,
            palette=NEON_PALETTE if use_hue else None,
            alpha=alpha,
            s=point_size,
            ax=ax,
        )
        if regression and x_col and y_col:
            sns.regplot(
                data=df,
                x=x_col,
                y=y_col,
                scatter=False,
                color="#A855F7",
                line_kws={"linewidth": 2.2, "linestyle": "--"},
                ax=ax,
            )
        ax.set_title(f"Scatter Plot: {x_col} vs {y_col}", fontweight="bold", pad=12)
        r_val = df[[x_col, y_col]].dropna().corr().iloc[0, 1] if len(df[[x_col, y_col]].dropna()) > 1 else np.nan
        interpretation = f"Pearson correlation between `{x_col}` and `{y_col}` is **r = {r_val:.3f}**."

    elif chart_type == "Hue Function":
        sns.scatterplot(
            data=df,
            x=x_col,
            y=y_col,
            hue=use_hue,
            palette=NEON_PALETTE,
            alpha=alpha,
            s=point_size,
            ax=ax,
        )
        ax.set_title(f"Hue-Encoded Scatter: {x_col} vs {y_col} (hue={use_hue})", fontweight="bold", pad=12)
        n_groups = df[use_hue].nunique() if use_hue else 0
        interpretation = f"Data points are segmented into **{n_groups} categories** using `{use_hue}`."

    elif chart_type == "Box Plot":
        sns.boxplot(
            data=df,
            x=x_col,
            y=y_col,
            hue=use_hue,
            palette=NEON_PALETTE if (use_hue or x_col) else None,
            color=color if not (use_hue or x_col) else None,
            ax=ax,
        )
        ax.set_title(f"Box Plot: {y_col} by {x_col}", fontweight="bold", pad=12)
        s = df[y_col].dropna()
        q1, med, q3 = s.quantile(0.25), s.median(), s.quantile(0.75)
        interpretation = f"`{y_col}` median is **{med:.2f}** (IQR: {q1:.2f} – {q3:.2f})."

    elif chart_type == "Violin Plot":
        sns.violinplot(
            data=df,
            x=x_col,
            y=y_col,
            hue=use_hue,
            palette=NEON_PALETTE,
            inner="quartile",
            ax=ax,
        )
        ax.set_title(f"Violin Plot: {y_col} by {x_col}", fontweight="bold", pad=12)
        interpretation = f"Kernel density distribution of `{y_col}` across `{x_col}` categories."

    elif chart_type == "Swarm Plot":
        sample_df = df.sample(n=min(len(df), 250), random_state=42)
        sns.swarmplot(
            data=sample_df,
            x=x_col,
            y=y_col,
            hue=use_hue,
            palette=NEON_PALETTE,
            size=max(3, int(point_size / 12)),
            ax=ax,
        )
        ax.set_title(f"Swarm Plot: {y_col} by {x_col}", fontweight="bold", pad=12)
        interpretation = f"Displaying {len(sample_df)} individual observations of `{y_col}` grouped by `{x_col}`."

    elif chart_type == "Overlapping Plots":
        sample_df = df.sample(n=min(len(df), 220), random_state=42)
        sns.violinplot(
            data=sample_df,
            x=x_col,
            y=y_col,
            color=color,
            inner=None,
            alpha=max(0.15, min(alpha, 0.55)),
            ax=ax,
        )
        sns.swarmplot(
            data=sample_df,
            x=x_col,
            y=y_col,
            hue=use_hue,
            palette=NEON_PALETTE if use_hue else None,
            color=None if use_hue else "#F8FAFC",
            size=max(3, int(point_size / 13)),
            alpha=min(1.0, alpha + 0.15),
            ax=ax,
        )
        ax.set_title(f"Overlapping Violin + Swarm: {y_col} by {x_col}", fontweight="bold", pad=12)
        interpretation = f"Layered density (Violin) + individual points (Swarm) for `{y_col}` across `{x_col}`."

    elif chart_type == "ECDF":
        sns.ecdfplot(
            data=df,
            x=x_col,
            hue=use_hue,
            palette=NEON_PALETTE if use_hue else None,
            color=None if use_hue else color,
            linewidth=2.4,
            ax=ax,
        )
        ax.set_title(f"ECDF Plot of {x_col}", fontweight="bold", pad=12)
        med = df[x_col].median()
        interpretation = f"50% of `{x_col}` observations fall at or below **{med:.2f}**."

    elif chart_type == "Heatmap":
        num_df = df.select_dtypes(include=[np.number])
        corr = num_df.corr(numeric_only=True)
        sns.heatmap(
            corr,
            annot=True,
            fmt=".2f",
            cmap="coolwarm",
            center=0,
            linewidths=0.6,
            linecolor="#080B12",
            ax=ax,
        )
        ax.set_title("Pearson Correlation Heatmap", fontweight="bold", pad=12)
        interpretation = f"Correlation matrix computed across **{len(num_df.columns)} numerical features**."

    elif chart_type == "Bar Plot":
        vc = df[x_col].value_counts().head(15)
        sns.barplot(x=vc.index.astype(str), y=vc.values, palette=NEON_PALETTE, ax=ax)
        ax.set_title(f"Category Frequency: {x_col}", fontweight="bold", pad=12)
        ax.set_ylabel("Count")
        plt.setp(ax.get_xticklabels(), rotation=25, ha="right")
        interpretation = f"Top category in `{x_col}` is **{vc.index[0]}** with **{vc.iloc[0]}** records."

    fig.tight_layout()
    return fig, interpretation
