"""
Page 1: Overview Dashboard for DATA VISION X.
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st
from src.analytics_engine import generate_insights
from src.data_manager import compute_dataset_quality, get_column_types
from src.theme import render_glass_card, render_hero, render_kpi_card


def render_overview_page(df, dataset_name: str, activity_log: list[str]) -> None:
    render_hero(
        "DATA VISION X — AI Analytics Control Center",
        f"Active Dataset: <b>{dataset_name}</b> • Real-time telemetry, quality diagnostics, and interactive visual intelligence.",
        badges=["TOPIC 3: DATA ANALYSIS & VISUALIZATION", "LIVE ENGINE", "FUTURISTIC LAB"],
    )

    metrics = compute_dataset_quality(df)
    num_cols, cat_cols = get_column_types(df)

    # 6 Animated KPI Cards
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        render_kpi_card("Total Records", f"{metrics['rows']:,}", "Active rows")
    with c2:
        render_kpi_card("Total Features", f"{metrics['cols']}", "Columns")
    with c3:
        render_kpi_card("Numerical", f"{metrics['num_cols']}", "Numeric features")
    with c4:
        render_kpi_card("Categorical", f"{metrics['cat_cols']}", "Object / Category")
    with c5:
        render_kpi_card("Missing Values", f"{metrics['missing_cells']:,}", f"Dupes: {metrics['duplicate_rows']}")
    with c6:
        render_kpi_card("Quality Score", f"{metrics['quality_score']}%", "Health index")

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    # Interactive Plotly Overview Charts
    col_left, col_right = st.columns([1.3, 1])
    with col_left:
        st.markdown("#### Interactive Feature Explorer")
        if len(num_cols) >= 2:
            x_f = num_cols[0]
            y_f = num_cols[1]
            color_f = cat_cols[0] if cat_cols else None
            fig = px.scatter(
                df,
                x=x_f,
                y=y_f,
                color=color_f,
                template="plotly_dark",
                color_discrete_sequence=["#A855F7", "#22D3EE", "#3B82F6", "#F472B6", "#34D399"],
                title=f"{x_f} vs {y_f}",
            )
            fig.update_layout(
                paper_bgcolor="rgba(16,24,39,0.7)",
                plot_bgcolor="rgba(8,11,18,0.8)",
                margin=dict(l=20, r=20, t=45, b=20),
                height=360,
            )
            st.plotly_chart(fig, use_container_width=True)
        elif num_cols:
            fig = px.histogram(
                df,
                x=num_cols[0],
                template="plotly_dark",
                color_discrete_sequence=["#22D3EE"],
                title=f"Distribution of {num_cols[0]}",
            )
            fig.update_layout(paper_bgcolor="rgba(16,24,39,0.7)", plot_bgcolor="rgba(8,11,18,0.8)", height=360)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Load a dataset with numerical columns to view interactive scatter/distribution telemetry.")

    with col_right:
        st.markdown("#### Missing & Feature Breakdown")
        miss_df = df.isna().sum().reset_index()
        miss_df.columns = ["Feature", "Missing"]
        fig_bar = px.bar(
            miss_df,
            x="Feature",
            y="Missing",
            template="plotly_dark",
            color_discrete_sequence=["#A855F7"],
            title="Missing Values per Feature",
        )
        fig_bar.update_layout(
            paper_bgcolor="rgba(16,24,39,0.7)",
            plot_bgcolor="rgba(8,11,18,0.8)",
            margin=dict(l=20, r=20, t=45, b=20),
            height=360,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # Bottom Row: Insights & Recent Activity
    b1, b2 = st.columns([1.2, 1])
    with b1:
        insights = generate_insights(df)[:4]
        items_html = "".join(
            f"<div style='margin-bottom:0.65rem;'><span class='dvx-badge dvx-badge-cyan'>{i['category']}</span> "
            f"<b>{i['title']}</b><br><span style='color:#94A3B8;'>{i['detail']}</span></div>"
            for i in insights
        )
        render_glass_card("Automated Data Insights", items_html)

    with b2:
        logs_html = "".join(
            f"<div style='margin-bottom:0.45rem; font-family:JetBrains Mono, monospace; font-size:0.82rem;'>"
            f"<span style='color:#22D3EE;'>▸</span> {entry}</div>"
            for entry in reversed(activity_log[-6:])
        )
        render_glass_card("Recent Analysis Activity", logs_html or "Session initialized.")
