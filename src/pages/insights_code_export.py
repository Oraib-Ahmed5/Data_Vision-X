"""
Pages 6-9: Analytics Insights, Code Explorer, Export Center, and About Project.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from src.analytics_engine import build_markdown_report, generate_insights
from src.charts import VISUALIZATION_CATALOG, fig_to_png_bytes, render_chart
from src.code_generator import generate_viz_code
from src.data_manager import df_to_csv_bytes, get_column_types
from src.theme import render_glass_card, render_hero


def render_analytics_insights_page(df: pd.DataFrame, dataset_name: str) -> None:
    render_hero(
        "Analytics Insights",
        f"Automated, data-driven observations computed directly from <b>{dataset_name}</b>.",
        badges=["ZERO FABRICATION", "IQR OUTLIERS", "CORRELATION SCAN"],
    )

    insights = generate_insights(df)
    cols = st.columns(2)
    for idx, item in enumerate(insights):
        with cols[idx % 2]:
            render_glass_card(
                f"<span class='dvx-badge dvx-badge-cyan'>{item['category']}</span> {item['title']}",
                item["detail"],
            )


def render_code_explorer_page(df: pd.DataFrame) -> None:
    render_hero(
        "Code Explorer",
        "Inspect syntax-highlighted Python code, parameter explanations, and how Pandas, Matplotlib, and Seaborn work together.",
        badges=["PYTHON CODE", "PARAMETER GUIDE", "COPY & LEARN"],
    )

    num_cols, cat_cols = get_column_types(df)
    chart_type = st.selectbox("Choose Visualization", list(VISUALIZATION_CATALOG.keys()))
    x_default = num_cols[0] if num_cols else df.columns[0]
    y_default = num_cols[1] if len(num_cols) > 1 else x_default
    hue_default = cat_cols[0] if cat_cols else "None"

    if chart_type in ["Box Plot", "Violin Plot", "Swarm Plot", "Overlapping Plots", "Bar Plot"] and cat_cols:
        x_default = cat_cols[0]

    code, params = generate_viz_code(
        chart_type,
        x_col=x_default,
        y_col=y_default,
        hue_col=hue_default,
    )

    st.code(code, language="python")

    st.markdown("##### Key Parameter Breakdown")
    for k, v in params.items():
        st.markdown(f"- **`{k}`**: {v}")


def render_export_center_page(df: pd.DataFrame, dataset_name: str) -> None:
    render_hero(
        "Export Center",
        "Download processed datasets, publication-ready PNG charts, analytical reports, descriptive statistics, and Python scripts.",
        badges=["CSV", "PNG", "MARKDOWN REPORT", "PYTHON"],
    )

    num_cols, cat_cols = get_column_types(df)
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("##### Data & Statistics Exports")
        st.download_button(
            "Download Processed Dataset (CSV)",
            data=df_to_csv_bytes(df),
            file_name="data_vision_x_processed.csv",
            mime="text/csv",
            use_container_width=True,
        )

        if num_cols:
            stats_csv = df_to_csv_bytes(df[num_cols].describe().T.reset_index())
            st.download_button(
                "Download Descriptive Statistics (CSV)",
                data=stats_csv,
                file_name="descriptive_statistics.csv",
                mime="text/csv",
                use_container_width=True,
            )

        report_md = build_markdown_report(df, dataset_name)
        st.download_button(
            "Download Analytical Report (Markdown)",
            data=report_md.encode("utf-8"),
            file_name="analytical_report.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with c2:
        st.markdown("##### Chart & Code Exports")
        export_chart = st.selectbox("Select Chart to Export", list(VISUALIZATION_CATALOG.keys()), key="exp_chart")
        x_col = cat_cols[0] if (export_chart == "Bar Plot" and cat_cols) else (num_cols[0] if num_cols else df.columns[0])
        y_col = num_cols[1] if len(num_cols) > 1 else x_col
        if export_chart in ["Box Plot", "Violin Plot", "Swarm Plot", "Overlapping Plots"] and cat_cols:
            x_col = cat_cols[0]
            y_col = num_cols[0] if num_cols else df.columns[0]

        fig, _ = render_chart(df, export_chart, x_col=x_col, y_col=y_col, hue_col=cat_cols[0] if cat_cols else None)
        png_data = fig_to_png_bytes(fig)
        plt.close(fig)

        st.download_button(
            "Download Chart (PNG)",
            data=png_data,
            file_name=f"{export_chart.lower().replace(' ', '_')}.png",
            mime="image/png",
            use_container_width=True,
        )

        code_str, _ = generate_viz_code(export_chart, x_col=x_col, y_col=y_col, hue_col=cat_cols[0] if cat_cols else None)
        st.download_button(
            "Download Python Script (.py)",
            data=code_str.encode("utf-8"),
            file_name=f"{export_chart.lower().replace(' ', '_')}.py",
            mime="text/x-python",
            use_container_width=True,
        )


def render_about_page() -> None:
    render_hero(
        "About DATA VISION X",
        "An interactive Data Analysis & Visualization Simulation Laboratory inspired by Academic Topic 3.",
        badges=["STREAMLIT", "PANDAS", "SEABORN", "PLOTLY"],
    )

    render_glass_card(
        "Project Mission & Architecture",
        """
        <b>DATA VISION X</b> transforms theoretical Data Analysis and Visualization concepts into a hands-on,
        futuristic analytics laboratory. Every metric, insight, and chart is computed live from your active dataset.<br><br>
        <b>Core Modules:</b>
        <ul>
            <li><b>Overview Dashboard:</b> Real-time KPIs, quality scoring, and interactive Plotly telemetry.</li>
            <li><b>Dataset Lab:</b> CSV ingestion, schema inspection, missing/duplicate cleaning, and dynamic filtering.</li>
            <li><b>Visualization Playground:</b> 11 interactive Topic 3 techniques with educational notes and interpretations.</li>
            <li><b>Live Simulation Mode:</b> Before/After comparison with live sample-size and parameter controls.</li>
            <li><b>Pandas Data Wrangling Lab:</b> Hands-on <code>drop()</code>, boolean filtering, and <code>melt()</code> reshaping.</li>
        </ul>
        """,
    )
