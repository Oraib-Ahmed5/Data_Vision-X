"""
Page 3: Visualization Playground (All 11 Topic 3 Techniques) for DATA VISION X.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from src.charts import VISUALIZATION_CATALOG, fig_to_png_bytes, render_chart
from src.data_manager import get_column_types
from src.theme import render_glass_card, render_hero


def render_viz_playground_page(df: pd.DataFrame) -> None:
    render_hero(
        "Visualization Playground",
        "Interactive laboratory for all 11 Topic 3 visualization techniques with live configuration, filtering, and interpretation.",
        badges=["11 TECHNIQUES", "LIVE PREVIEW", "EDUCATIONAL LAB"],
    )

    num_cols, cat_cols = get_column_types(df)
    if df.empty:
        st.warning("The active dataset is empty. Load a dataset in Dataset Lab.")
        return

    chart_names = list(VISUALIZATION_CATALOG.keys())
    selected_chart = st.selectbox("Select Visualization Technique", chart_names)
    meta = VISUALIZATION_CATALOG[selected_chart]

    ctrl_col, chart_col = st.columns([1, 2.2])

    with ctrl_col:
        st.markdown("##### Chart Configuration")
        # Dynamic axis options depending on chart type
        if selected_chart in ["Histogram", "ECDF"]:
            if not num_cols:
                st.error("Requires at least 1 numerical column.")
                return
            x_col = st.selectbox("X-Axis (Numerical)", num_cols, index=0)
            y_col = None
        elif selected_chart == "Bar Plot":
            opts = cat_cols if cat_cols else df.columns.tolist()
            x_col = st.selectbox("Category Column", opts, index=0)
            y_col = None
        elif selected_chart == "Heatmap":
            if len(num_cols) < 2:
                st.error("Heatmap requires at least 2 numerical columns.")
                return
            x_col, y_col = None, None
        elif selected_chart in ["Box Plot", "Violin Plot", "Swarm Plot", "Overlapping Plots"]:
            if not num_cols:
                st.error("Requires at least 1 numerical column.")
                return
            x_opts = cat_cols if cat_cols else df.columns.tolist()
            x_col = st.selectbox("Category (X-Axis)", x_opts, index=0)
            y_col = st.selectbox("Numerical (Y-Axis)", num_cols, index=0)
        else:  # Scatter, Hue Function, Joint Distribution Plot
            if len(num_cols) < 2:
                st.error("Requires at least 2 numerical columns.")
                return
            x_col = st.selectbox("X-Axis (Numerical)", num_cols, index=0)
            y_col = st.selectbox("Y-Axis (Numerical)", num_cols, index=min(1, len(num_cols) - 1))

        hue_opts = ["None"] + cat_cols
        default_hue_idx = 1 if (selected_chart == "Hue Function" and cat_cols) else 0
        hue_col = st.selectbox("Hue (Color Group)", hue_opts, index=default_hue_idx)

        color = st.color_picker("Primary Accent Color", "#22D3EE")
        alpha = st.slider("Opacity (alpha)", 0.15, 1.0, 0.78, 0.05)

        bins = 25
        kde = True
        regression = False
        if selected_chart == "Histogram":
            bins = st.slider("Number of Bins", 5, 60, 25)
            kde = st.checkbox("Overlay KDE Curve", value=True)
        elif selected_chart == "Scatter Plot":
            regression = st.checkbox("Add Regression Line", value=False)

        # Dynamic Filter
        work_df = df.copy()
        if cat_cols:
            filter_cat = st.selectbox("Quick Category Filter", ["All"] + cat_cols)
            if filter_cat != "All":
                vals = work_df[filter_cat].dropna().unique().tolist()
                keep = st.multiselect("Include Categories", vals, default=vals)
                if keep:
                    work_df = work_df[work_df[filter_cat].isin(keep)]

    with chart_col:
        with st.spinner("Rendering visualization..."):
            fig, interpretation = render_chart(
                work_df,
                selected_chart,
                x_col=x_col,
                y_col=y_col,
                hue_col=hue_col,
                color=color,
                bins=bins,
                kde=kde,
                regression=regression,
                alpha=alpha,
            )
            st.pyplot(fig, use_container_width=True)
            png_bytes = fig_to_png_bytes(fig)
            plt.close(fig)

        st.download_button(
            "Download Chart as PNG",
            data=png_bytes,
            file_name=f"{selected_chart.lower().replace(' ', '_')}.png",
            mime="image/png",
        )

        c_edu, c_int = st.columns(2)
        with c_edu:
            render_glass_card("Educational Concept", meta["edu"])
        with c_int:
            render_glass_card("Live Chart Interpretation", interpretation)
