"""
Home Dashboard component for DATA VISION X (8 Dynamic KPI Cards).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from components.metrics import render_kpi_card, render_page_header, render_status_badge
from modules.data_quality import run_quality_checks


def render_overview_dashboard(df: pd.DataFrame | None, dataset_name: str, operations_log: list[str]) -> None:
    render_page_header(
        "Home Dashboard",
        "Automatic dataset telemetry, 8-point KPI overview, and distribution diagnostics.",
    )

    if df is None or df.empty:
        st.markdown(
            """
            <div class="dvx-card" style="text-align:center; padding: 2.5rem 1.5rem;">
                <h3 style="color:#FF7900; margin-bottom:0.5rem;">No Dataset Loaded</h3>
                <p style="color:#9CA3AF; max-width:520px; margin:0 auto;">
                    Go to <b>Upload Dataset</b> to import a CSV or Excel (.xlsx / .xls) file and
                    automatically generate your analytics & visualization dashboard.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    report = run_quality_checks(df)
    score = report["quality_score"]
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    mem_kb = df.memory_usage(deep=True).sum() / 1024.0
    mem_str = f"{mem_kb / 1024:.2f} MB" if mem_kb >= 1024 else f"{mem_kb:.1f} KB"

    # 8 Dynamic KPI Cards (2 rows of 4)
    r1c1, r1c2, r1c3, r1c4 = st.columns(4)
    with r1c1:
        render_kpi_card("Total Rows", f"{report['total_rows']:,}", "Active records")
    with r1c2:
        render_kpi_card("Total Columns", f"{report['total_cols']}", "Features")
    with r1c3:
        render_kpi_card("Numeric Columns", f"{len(num_cols)}", "Quantitative")
    with r1c4:
        render_kpi_card("Categorical Columns", f"{len(cat_cols)}", "Qualitative / Date")

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

    r2c1, r2c2, r2c3, r2c4 = st.columns(4)
    with r2c1:
        render_kpi_card("Missing Values", f"{report['missing_total']:,}", f"{report['missing_pct']:.1f}% of cells")
    with r2c2:
        render_kpi_card("Duplicate Rows", f"{report['duplicate_rows']:,}", "Exact dupes")
    with r2c3:
        render_kpi_card("Memory Usage", mem_str, "In-memory size")
    with r2c4:
        render_kpi_card("Dataset Quality", f"{score:.1f}%", render_status_badge(score))

    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

    # Preview & Data Types
    left, right = st.columns([1.4, 1])
    with left:
        st.markdown("##### Dataset Preview")
        st.dataframe(df.head(12), use_container_width=True, height=300)

    with right:
        st.markdown("##### Data Types Distribution")
        dtype_counts = df.dtypes.astype(str).value_counts().reset_index()
        dtype_counts.columns = ["Data Type", "Count"]
        fig_dt = px.bar(
            dtype_counts, x="Data Type", y="Count",
            color_discrete_sequence=["#FF7900"], template="plotly_dark",
        )
        fig_dt.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808", margin=dict(l=15, r=15, t=20, b=15), height=300)
        st.plotly_chart(fig_dt, use_container_width=True)

    # Recent Operations
    st.markdown("##### Recent Operations")
    if operations_log:
        for item in reversed(operations_log[-6:]):
            st.markdown(f"- `{item}`")
    else:
        st.caption("No operations recorded yet.")
