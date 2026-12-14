"""
Real-time statistical & analytical insights engine for DATA VISION X.
Every insight is computed directly from the active DataFrame—never fabricated.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from src.data_manager import get_column_types


def generate_insights(df: pd.DataFrame) -> list[dict[str, str]]:
    """Compute structured, human-readable analytical insights from `df`."""
    insights: list[dict[str, str]] = []
    if df.empty:
        return [
            {
                "category": "Dataset Status",
                "title": "Empty Dataset",
                "detail": "The current dataset has 0 rows. Adjust filters or load a dataset.",
            }
        ]

    num_cols, cat_cols = get_column_types(df)

    # 1. Missing data patterns
    missing_series = df.isna().sum()
    missing_cols = missing_series[missing_series > 0]
    if not missing_cols.empty:
        worst_col = str(missing_cols.idxmax())
        worst_cnt = int(missing_cols.max())
        pct = (worst_cnt / len(df)) * 100
        insights.append(
            {
                "category": "Data Quality",
                "title": f"Missing Values Detected in {len(missing_cols)} Column(s)",
                "detail": f"'{worst_col}' has the highest missing count: {worst_cnt} rows ({pct:.1f}%).",
            }
        )
    else:
        insights.append(
            {
                "category": "Data Quality",
                "title": "Zero Missing Values",
                "detail": "All columns are 100% populated with no null entries.",
            }
        )

    # 2. Highest & lowest numerical averages / extremes
    if num_cols:
        means = df[num_cols].mean(numeric_only=True)
        highest_col = str(means.idxmax())
        lowest_col = str(means.idxmin())
        insights.append(
            {
                "category": "Numerical Extremes",
                "title": f"Highest Mean: {highest_col}",
                "detail": f"Average = {means[highest_col]:.2f}, Max = {df[highest_col].max():.2f}.",
            }
        )
        if len(num_cols) > 1:
            insights.append(
                {
                    "category": "Numerical Extremes",
                    "title": f"Lowest Mean: {lowest_col}",
                    "detail": f"Average = {means[lowest_col]:.2f}, Min = {df[lowest_col].min():.2f}.",
                }
            )

    # 3. Strongest correlation pair
    if len(num_cols) >= 2:
        corr = df[num_cols].corr(numeric_only=True)
        corr_arr = corr.to_numpy(copy=True)
        np.fill_diagonal(corr_arr, 0.0)
        corr = pd.DataFrame(corr_arr, index=corr.index, columns=corr.columns)
        abs_corr = corr.abs()
        max_val = abs_corr.max().max()
        if pd.notna(max_val) and max_val > 0:
            col_a = str(abs_corr.max().idxmax())
            col_b = str(abs_corr[col_a].idxmax())
            signed_r = float(corr.loc[col_a, col_b])
            direction = "positive" if signed_r > 0 else "negative"
            strength = "strong" if abs(signed_r) >= 0.7 else ("moderate" if abs(signed_r) >= 0.4 else "weak")
            insights.append(
                {
                    "category": "Correlation",
                    "title": f"Strongest Pair: {col_a} vs {col_b}",
                    "detail": f"Pearson r = {signed_r:.3f} ({strength} {direction} linear relationship).",
                }
            )

    # 4. IQR Outlier detection
    outlier_summaries = []
    for col in num_cols:
        series = df[col].dropna()
        if len(series) < 4:
            continue
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        if iqr > 0:
            outliers = ((series < (q1 - 1.5 * iqr)) | (series > (q3 + 1.5 * iqr))).sum()
            if outliers > 0:
                outlier_summaries.append((col, int(outliers)))

    if outlier_summaries:
        outlier_summaries.sort(key=lambda x: x[1], reverse=True)
        top_col, top_cnt = outlier_summaries[0]
        insights.append(
            {
                "category": "Outlier Detection",
                "title": f"IQR Outliers Found in {len(outlier_summaries)} Feature(s)",
                "detail": f"'{top_col}' contains {top_cnt} statistical outlier(s) beyond 1.5×IQR.",
            }
        )

    # 5. Skewness / Distribution characteristic
    if num_cols:
        skews = df[num_cols].skew(numeric_only=True).dropna()
        if not skews.empty:
            most_skewed = str(skews.abs().idxmax())
            skew_val = float(skews[most_skewed])
            shape = "right-skewed" if skew_val > 0.5 else ("left-skewed" if skew_val < -0.5 else "approximately symmetric")
            insights.append(
                {
                    "category": "Distribution",
                    "title": f"Distribution Shape: {most_skewed}",
                    "detail": f"Skewness = {skew_val:.2f} ({shape}).",
                }
            )

    # 6. Category dominance
    if cat_cols:
        first_cat = cat_cols[0]
        vc = df[first_cat].value_counts(dropna=True)
        if not vc.empty:
            top_cat = str(vc.index[0])
            top_pct = (vc.iloc[0] / len(df)) * 100
            insights.append(
                {
                    "category": "Categorical Balance",
                    "title": f"Dominant Category in '{first_cat}'",
                    "detail": f"'{top_cat}' accounts for {vc.iloc[0]} records ({top_pct:.1f}%).",
                }
            )

    return insights


def build_markdown_report(df: pd.DataFrame, dataset_name: str) -> str:
    """Build a downloadable Markdown analytical report for the active dataset."""
    insights = generate_insights(df)
    num_cols, cat_cols = get_column_types(df)
    lines = [
        f"# DATA VISION X — Analytical Report",
        f"**Dataset:** {dataset_name}",
        f"**Shape:** {df.shape[0]} rows × {df.shape[1]} columns",
        f"**Numerical Features ({len(num_cols)}):** {', '.join(num_cols) if num_cols else 'None'}",
        f"**Categorical Features ({len(cat_cols)}):** {', '.join(cat_cols) if cat_cols else 'None'}",
        "",
        "## Automated Insights",
    ]
    for item in insights:
        lines.append(f"- **[{item['category']}] {item['title']}**: {item['detail']}")

    if num_cols:
        lines.extend(["", "## Descriptive Statistics", "", df[num_cols].describe().round(3).to_markdown()])

    return "\n".join(lines)
