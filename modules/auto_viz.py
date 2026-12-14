"""
Intelligent Automatic Visualization Engine for DATA VISION X.
Automatically selects and renders all suitable charts based on actual column types.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from components.metrics import render_page_header


ORANGE_SEQ = ["#FF7900", "#FF9A24", "#FBBF24", "#F97316", "#9CA3AF", "#4B5563"]


def _style_fig(fig, height: int = 370):
    fig.update_layout(
        paper_bgcolor="#111111",
        plot_bgcolor="#080808",
        margin=dict(l=20, r=20, t=42, b=20),
        height=height,
    )
    return fig


def render_auto_viz_page(df: pd.DataFrame | None) -> None:
    render_page_header(
        "Automatic Visualization Engine",
        "Intelligently generated charts tailored to your dataset's numerical, categorical, and date columns.",
    )

    if df is None or df.empty:
        st.warning("No dataset loaded. Go to **Upload Dataset** first.")
        return

    # Sample for responsiveness on very large datasets
    work_df = df.sample(n=5000, random_state=42) if len(df) > 5000 else df
    if len(df) > 5000:
        st.info(f"Dataset has {len(df):,} rows; sampling 5,000 rows for fast interactive rendering.")

    num_cols = work_df.select_dtypes(include=[np.number]).columns.tolist()
    date_cols = work_df.select_dtypes(include=["datetime64[ns]", "datetime64"]).columns.tolist()
    cat_cols = [
        c for c in work_df.select_dtypes(exclude=[np.number, "datetime64[ns]", "datetime64"]).columns
        if 2 <= work_df[c].nunique(dropna=True) <= 25
    ]

    t_cat, t_num, t_rel, t_stat = st.tabs(
        ["Categorical", "Numerical", "Relationships", "Statistical"]
    )

    # 1. CATEGORICAL VISUALIZATIONS
    with t_cat:
        if not cat_cols:
            st.info("No low-cardinality categorical columns (2–25 unique values) detected.")
        else:
            for col in cat_cols[:4]:
                vc = work_df[col].astype(str).value_counts().head(12).reset_index()
                vc.columns = [col, "Count"]
                c1, c2 = st.columns(2)
                with c1:
                    fig_bar = _style_fig(
                        px.bar(vc, x=col, y="Count", title=f"Bar Chart: {col}", color_discrete_sequence=["#FF7900"], template="plotly_dark")
                    )
                    st.plotly_chart(fig_bar, use_container_width=True)
                    st.caption(f"**Columns:** `{col}` • Frequency distribution across categories.")
                with c2:
                    fig_donut = _style_fig(
                        px.pie(vc, names=col, values="Count", hole=0.45, title=f"Donut Chart: {col}", color_discrete_sequence=ORANGE_SEQ, template="plotly_dark")
                    )
                    st.plotly_chart(fig_donut, use_container_width=True)
                    st.caption(f"**Columns:** `{col}` • Proportional share of each category.")

    # 2. NUMERICAL VISUALIZATIONS
    with t_num:
        if not num_cols:
            st.info("No numerical columns detected.")
        else:
            for col in num_cols[:4]:
                c1, c2 = st.columns(2)
                with c1:
                    fig_hist = _style_fig(
                        px.histogram(work_df, x=col, title=f"Histogram: {col}", color_discrete_sequence=["#FF7900"], template="plotly_dark")
                    )
                    st.plotly_chart(fig_hist, use_container_width=True)
                    st.caption(f"**Columns:** `{col}` • Value distribution and frequency bins.")
                with c2:
                    fig_box = _style_fig(
                        px.box(work_df, y=col, title=f"Box Plot: {col}", color_discrete_sequence=["#FF9A24"], template="plotly_dark")
                    )
                    st.plotly_chart(fig_box, use_container_width=True)
                    st.caption(f"**Columns:** `{col}` • Median, quartiles (IQR), and outliers.")

            # ECDF for first numerical column
            fig_ecdf = _style_fig(
                px.ecdf(work_df, x=num_cols[0], title=f"ECDF Plot: {num_cols[0]}", color_discrete_sequence=["#FF7900"], template="plotly_dark"),
                height=340,
            )
            st.plotly_chart(fig_ecdf, use_container_width=True)
            st.caption(f"**Columns:** `{num_cols[0]}` • Cumulative proportion of observations.")

    # 3. RELATIONSHIP VISUALIZATIONS
    with t_rel:
        shown_rel = False
        if len(num_cols) >= 2:
            shown_rel = True
            hue = cat_cols[0] if cat_cols else None
            fig_sc = _style_fig(
                px.scatter(
                    work_df, x=num_cols[0], y=num_cols[1], color=hue,
                    title=f"Scatter Plot: {num_cols[0]} vs {num_cols[1]}",
                    color_discrete_sequence=ORANGE_SEQ, template="plotly_dark",
                )
            )
            st.plotly_chart(fig_sc, use_container_width=True)
            st.caption(f"**Columns:** `{num_cols[0]}`, `{num_cols[1]}`" + (f", `{hue}`" if hue else "") + " • Bivariate relationship.")

        if date_cols and num_cols:
            shown_rel = True
            d_col, n_col = date_cols[0], num_cols[0]
            ts_df = work_df[[d_col, n_col]].dropna().sort_values(d_col)
            fig_line = _style_fig(
                px.area(ts_df, x=d_col, y=n_col, title=f"Time Series Area: {n_col} over {d_col}", color_discrete_sequence=["#FF7900"], template="plotly_dark")
            )
            st.plotly_chart(fig_line, use_container_width=True)
            st.caption(f"**Columns:** `{d_col}`, `{n_col}` • Trend over time.")

        if cat_cols and num_cols:
            shown_rel = True
            fig_v = _style_fig(
                px.violin(
                    work_df, x=cat_cols[0], y=num_cols[0], box=True,
                    title=f"Violin Plot: {num_cols[0]} by {cat_cols[0]}",
                    color_discrete_sequence=["#FF9A24"], template="plotly_dark",
                )
            )
            st.plotly_chart(fig_v, use_container_width=True)
            st.caption(f"**Columns:** `{cat_cols[0]}`, `{num_cols[0]}` • Distribution density across categories.")

        if not shown_rel:
            st.info("Need at least 2 numerical columns, or 1 date/categorical + 1 numerical column for relationship charts.")

    # 4. STATISTICAL VISUALIZATIONS
    with t_stat:
        if len(num_cols) >= 2:
            corr = work_df[num_cols[:12]].corr().round(2)
            fig_hm = _style_fig(
                px.imshow(
                    corr, text_auto=True, color_continuous_scale="Oranges",
                    title="Correlation Matrix Heatmap", template="plotly_dark",
                ),
                height=460,
            )
            st.plotly_chart(fig_hm, use_container_width=True)
            st.caption(f"**Columns:** {', '.join(f'`{c}`' for c in num_cols[:12])} • Pearson correlation coefficients.")
        else:
            st.info("Correlation Heatmap requires at least 2 numerical columns.")
