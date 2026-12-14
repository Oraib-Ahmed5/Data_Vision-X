"""
Descriptive Statistics & Real Analytical Observations for DATA VISION X.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st
from components.metrics import render_page_header


def render_data_analysis_page(df: pd.DataFrame | None) -> None:
    render_page_header(
        "Data Analysis",
        "Descriptive statistics for numerical and categorical features with automated observations.",
    )

    if df is None or df.empty:
        st.warning("No dataset loaded. Go to Create Dataset or Upload Dataset first.")
        return

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

    if num_cols:
        st.markdown("##### Numerical Descriptive Statistics")
        stats = df[num_cols].describe().T
        stats["median"] = df[num_cols].median()
        stats = stats[["count", "mean", "median", "std", "min", "25%", "50%", "75%", "max"]].round(3)
        st.dataframe(stats, use_container_width=True)
    else:
        st.info("No numerical columns in this dataset.")

    if cat_cols:
        st.markdown("##### Categorical Summary")
        cat_rows = []
        for c in cat_cols:
            vc = df[c].dropna().value_counts()
            top_val = str(vc.index[0]) if not vc.empty else "N/A"
            top_freq = int(vc.iloc[0]) if not vc.empty else 0
            cat_rows.append(
                {
                    "Column": c,
                    "Unique Values": int(df[c].nunique(dropna=True)),
                    "Most Frequent": top_val,
                    "Top Frequency": top_freq,
                }
            )
        st.dataframe(pd.DataFrame(cat_rows), use_container_width=True)

        sel_cat = st.selectbox("Inspect Frequency Distribution", cat_cols)
        vc_df = df[sel_cat].astype(str).value_counts().head(15).reset_index()
        vc_df.columns = [sel_cat, "Count"]
        st.dataframe(vc_df, use_container_width=True)

    # Real Analytical Observations
    st.markdown("##### Automated Analytical Observations")
    if num_cols:
        means = df[num_cols].mean()
        st.markdown(f"- **Highest Mean Feature:** `{means.idxmax()}` ({means.max():.2f})")
        st.markdown(f"- **Lowest Mean Feature:** `{means.idxmin()}` ({means.min():.2f})")
    if len(num_cols) >= 2:
        corr = df[num_cols].corr()
        corr_arr = corr.to_numpy(copy=True)
        np.fill_diagonal(corr_arr, 0.0)
        corr_clean = pd.DataFrame(corr_arr, index=corr.index, columns=corr.columns)
        col_a = str(corr_clean.abs().max().idxmax())
        col_b = str(corr_clean[col_a].abs().idxmax())
        r_val = float(corr_clean.loc[col_a, col_b])
        st.markdown(f"- **Strongest Linear Correlation:** `{col_a}` & `{col_b}` (r = {r_val:.3f})")
