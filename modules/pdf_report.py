"""
PDF Report Generator for DATA VISION X.
Creates a multi-page PDF report with Data Quality KPIs, charts,
descriptive statistics, distributions, and correlation heatmaps.
"""

from __future__ import annotations

import io
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd
import seaborn as sns

from modules.data_quality import run_quality_checks


def _render_cover_and_quality_page(
    pdf: PdfPages,
    df: pd.DataFrame,
    dataset_name: str,
    quality: dict,
) -> None:
    """Render Page 1: Title, KPI summary, and Data Quality charts."""
    fig = plt.figure(figsize=(11, 8.5), facecolor="white")
    fig.suptitle(
        f"DATA VISION X — Analytics & Quality Report",
        fontsize=18,
        fontweight="bold",
        color="#1E293B",
        y=0.96,
    )
    fig.text(
        0.5,
        0.92,
        f"Dataset: {dataset_name}   |   Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        ha="center",
        fontsize=10,
        color="#475569",
    )

    gs = fig.add_gridspec(2, 2, top=0.86, bottom=0.08, left=0.07, right=0.95, hspace=0.38, wspace=0.28)

    # Top-left: KPI Summary Table
    ax_kpi = fig.add_subplot(gs[0, 0])
    ax_kpi.axis("off")
    ax_kpi.set_title("Dataset & Quality Summary", fontsize=12, fontweight="bold", color="#0F172A", loc="left", pad=8)

    kpi_rows = [
        ["Total Records", f"{quality['total_rows']:,}"],
        ["Total Columns", f"{quality['total_cols']:,}"],
        ["Missing Values", f"{quality['missing_total']:,} ({quality['missing_pct']:.2f}%)"],
        ["Duplicate Rows", f"{quality['duplicate_rows']:,}"],
        ["Outliers (IQR)", f"{quality['outlier_total']:,}"],
        ["Data Quality Score", f"{quality['quality_score']}%"],
    ]
    table = ax_kpi.table(
        cellText=kpi_rows,
        colLabels=["Metric", "Value"],
        loc="center",
        cellLoc="left",
        colWidths=[0.55, 0.45],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9.5)
    table.scale(1, 1.55)
    for (row, col), cell in table.get_celld().items():
        if row == 0:
            cell.set_facecolor("#1E293B")
            cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if row % 2 == 1 else "#FFFFFF")
            cell.set_edgecolor("#E2E8F0")

    # Top-right: Quality Score Gauge / Bar
    ax_score = fig.add_subplot(gs[0, 1])
    score = float(quality["quality_score"])
    bar_color = "#10B981" if score >= 85 else "#F59E0B" if score >= 65 else "#EF4444"
    ax_score.barh(["Quality Score"], [score], color=bar_color, height=0.4)
    ax_score.barh(["Quality Score"], [100 - score], left=[score], color="#E2E8F0", height=0.4)
    ax_score.set_xlim(0, 100)
    ax_score.set_title("Overall Data Quality Score (%)", fontsize=12, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax_score.text(min(score + 2, 88), 0, f"{score:.1f}%", va="center", fontsize=12, fontweight="bold", color="#0F172A")
    ax_score.spines["top"].set_visible(False)
    ax_score.spines["right"].set_visible(False)

    # Bottom-left: Missing Values per Column
    ax_miss = fig.add_subplot(gs[1, 0])
    missing_df = quality.get("missing_per_col")
    if isinstance(missing_df, pd.DataFrame) and not missing_df.empty and "Missing" in missing_df.columns:
        non_zero = missing_df[missing_df["Missing"] > 0].head(10)
        if not non_zero.empty:
            col_names = non_zero["Column"].astype(str) if "Column" in non_zero.columns else non_zero.index.astype(str)
            ax_miss.barh(col_names, non_zero["Missing"], color="#F97316")
            ax_miss.invert_yaxis()
            ax_miss.set_title("Top Columns with Missing Values", fontsize=11, fontweight="bold", color="#0F172A", loc="left")
            ax_miss.set_xlabel("Missing Count")
        else:
            ax_miss.axis("off")
            ax_miss.text(0.5, 0.5, "No missing values detected.", ha="center", va="center", fontsize=11, color="#10B981", fontweight="bold")
    else:
        ax_miss.axis("off")
        ax_miss.text(0.5, 0.5, "No missing values detected.", ha="center", va="center", fontsize=11, color="#10B981", fontweight="bold")

    # Bottom-right: Column Data Types Breakdown
    ax_types = fig.add_subplot(gs[1, 1])
    dtype_counts = df.dtypes.astype(str).value_counts().head(6)
    if not dtype_counts.empty:
        ax_types.pie(
            dtype_counts.values,
            labels=dtype_counts.index,
            autopct="%1.0f%%",
            startangle=140,
            colors=sns.color_palette("Set2", len(dtype_counts)),
        )
        ax_types.set_title("Column Data Types", fontsize=11, fontweight="bold", color="#0F172A")
    else:
        ax_types.axis("off")

    pdf.savefig(fig)
    plt.close(fig)


def _render_numeric_distributions_page(pdf: PdfPages, df: pd.DataFrame, num_cols: list[str]) -> None:
    """Render Page 2: Descriptive statistics table and distribution histograms."""
    cols_to_plot = num_cols[:4]
    fig = plt.figure(figsize=(11, 8.5), facecolor="white")
    fig.suptitle("Numerical Distributions & Descriptive Statistics", fontsize=15, fontweight="bold", color="#1E293B", y=0.96)

    gs = fig.add_gridspec(3, 2, top=0.90, bottom=0.07, left=0.07, right=0.95, hspace=0.45, wspace=0.25)

    # Top row spanning both columns: Descriptive stats table
    ax_tbl = fig.add_subplot(gs[0, :])
    ax_tbl.axis("off")
    stats = df[num_cols[:6]].describe().T[["count", "mean", "std", "min", "50%", "max"]].round(2)
    stats = stats.reset_index().rename(columns={"index": "Column"})
    table = ax_tbl.table(
        cellText=stats.values,
        colLabels=stats.columns,
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    table.scale(1, 1.35)
    for (row, col), cell in table.get_celld().items():
        if row == 0:
            cell.set_facecolor("#1E293B")
            cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if row % 2 == 1 else "#FFFFFF")
            cell.set_edgecolor("#E2E8F0")

    # Remaining 2x2 grid: Histograms
    positions = [(1, 0), (1, 1), (2, 0), (2, 1)]
    for idx, col in enumerate(cols_to_plot):
        r, c = positions[idx]
        ax = fig.add_subplot(gs[r, c])
        series = df[col].dropna()
        if not series.empty:
            sns.histplot(series, kde=True, ax=ax, color="#3B82F6", edgecolor="white")
        ax.set_title(f"Distribution: {col}", fontsize=10.5, fontweight="bold", color="#0F172A")
        ax.set_xlabel("")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    pdf.savefig(fig)
    plt.close(fig)


def _render_correlation_and_categories_page(
    pdf: PdfPages,
    df: pd.DataFrame,
    num_cols: list[str],
    cat_cols: list[str],
) -> None:
    """Render Page 3: Correlation Heatmap and Top Categorical Breakdowns."""
    fig = plt.figure(figsize=(11, 8.5), facecolor="white")
    fig.suptitle("Correlations & Categorical Breakdown", fontsize=15, fontweight="bold", color="#1E293B", y=0.96)

    gs = fig.add_gridspec(2, 2, top=0.89, bottom=0.08, left=0.08, right=0.95, hspace=0.42, wspace=0.32)

    # Left column (spanning both rows): Correlation Heatmap
    ax_corr = fig.add_subplot(gs[:, 0])
    if len(num_cols) >= 2:
        corr = df[num_cols[:8]].corr(numeric_only=True)
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax_corr, cbar_kws={"shrink": 0.8})
        ax_corr.set_title("Correlation Matrix", fontsize=11.5, fontweight="bold", color="#0F172A")
    else:
        ax_corr.axis("off")
        ax_corr.text(0.5, 0.5, "Need at least 2 numerical columns\nfor correlation matrix.", ha="center", va="center", fontsize=10, color="#64748B")

    # Right column: Top 2 categorical columns
    for idx in range(2):
        ax_cat = fig.add_subplot(gs[idx, 1])
        if idx < len(cat_cols):
            col = cat_cols[idx]
            vc = df[col].astype(str).value_counts().head(8)
            ax_cat.barh(vc.index, vc.values, color="#8B5CF6")
            ax_cat.invert_yaxis()
            ax_cat.set_title(f"Top Values: {col}", fontsize=11, fontweight="bold", color="#0F172A")
            ax_cat.set_xlabel("Count")
            ax_cat.spines["top"].set_visible(False)
            ax_cat.spines["right"].set_visible(False)
        else:
            ax_cat.axis("off")
            if idx == 0:
                ax_cat.text(0.5, 0.5, "No categorical columns available.", ha="center", va="center", fontsize=10, color="#64748B")

    pdf.savefig(fig)
    plt.close(fig)


def generate_pdf_report(df: pd.DataFrame, dataset_name: str) -> bytes:
    """Generate a multi-page PDF report with charts and return it as bytes."""
    quality = run_quality_checks(df)
    num_cols = df.select_dtypes(include="number").columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()

    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        _render_cover_and_quality_page(pdf, df, dataset_name, quality)
        if num_cols:
            _render_numeric_distributions_page(pdf, df, num_cols)
        if len(num_cols) >= 2 or cat_cols:
            _render_correlation_and_categories_page(pdf, df, num_cols, cat_cols)

    return buf.getvalue()
