"""
Data Visualization Studio for DATA VISION X.
Supports 10 chart types with auto-recommendations, Plotly interactivity, and PNG export.
"""

from __future__ import annotations

import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns
import streamlit as st
from components.metrics import render_page_header


CHART_TYPES = [
    "Histogram",
    "Bar Chart",
    "Line Chart",
    "Scatter Plot",
    "Pie Chart",
    "Box Plot",
    "Violin Plot",
    "Heatmap",
    "ECDF",
    "Correlation Matrix",
]


def recommend_charts(df: pd.DataFrame) -> list[str]:
    """Recommend suitable charts based on actual column types."""
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    recs = []
    if num_cols:
        recs.extend(["Histogram", "Box Plot", "ECDF"])
    if len(num_cols) >= 2:
        recs.extend(["Scatter Plot", "Correlation Matrix"])
    if cat_cols:
        recs.extend(["Bar Chart", "Pie Chart"])
    if num_cols and cat_cols:
        recs.append("Violin Plot")
    return recs or ["Bar Chart"]


def render_visualizations_page(df: pd.DataFrame | None) -> None:
    render_page_header(
        "Data Visualization Studio",
        "Auto-recommended and customizable interactive charts powered by Plotly, Seaborn, and Matplotlib.",
    )

    if df is None or df.empty:
        st.warning("No dataset loaded. Go to Create Dataset or Upload Dataset first.")
        return

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    all_cols = df.columns.tolist()

    recs = recommend_charts(df)
    st.caption(f"**Recommended for this dataset:** {', '.join(recs)}")

    ctrl, view = st.columns([1, 2.3])
    with ctrl:
        chart_type = st.selectbox("Chart Type", CHART_TYPES, index=CHART_TYPES.index(recs[0]))
        chart_title = st.text_input("Chart Title", value=f"{chart_type}")
        chart_color = st.color_picker("Chart Color", "#FF7900")
        chart_height = st.slider("Chart Height (px)", 320, 700, 440, 20)

        default_x_idx = (
            all_cols.index(num_cols[0])
            if (chart_type in ["Histogram", "Scatter Plot", "ECDF"] and num_cols)
            else 0
        )
        x_col = st.selectbox("X-Axis", all_cols, index=default_x_idx)
        y_col = st.selectbox("Y-Axis (if applicable)", ["None"] + num_cols, index=1 if len(num_cols) > 0 else 0)
        hue_col = st.selectbox("Color / Hue", ["None"] + cat_cols, index=0)

    use_hue = None if hue_col == "None" else hue_col
    use_y = None if y_col == "None" else y_col

    with view:
        try:
            if chart_type == "Histogram":
                if x_col not in num_cols:
                    st.error(f"Histogram requires a numerical X-axis. `{x_col}` is not numerical.")
                    return
                fig = px.histogram(
                    df, x=x_col, color=use_hue, title=chart_title,
                    color_discrete_sequence=[chart_color, "#FF9A24", "#FFFFFF", "#9CA3AF"],
                    template="plotly_dark", height=chart_height,
                )
                fig.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808")
                st.plotly_chart(fig, use_container_width=True)
                st.download_button("Download Chart (HTML)", fig.to_html(), "chart.html", "text/html")

            elif chart_type == "Bar Chart":
                vc = df[x_col].astype(str).value_counts().head(20).reset_index()
                vc.columns = [x_col, "Count"]
                fig = px.bar(
                    vc, x=x_col, y="Count", title=chart_title,
                    color_discrete_sequence=[chart_color], template="plotly_dark", height=chart_height,
                )
                fig.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808")
                st.plotly_chart(fig, use_container_width=True)
                st.download_button("Download Chart (HTML)", fig.to_html(), "chart.html", "text/html")

            elif chart_type == "Line Chart":
                if not use_y:
                    st.error("Line Chart requires a numerical Y-axis.")
                    return
                fig = px.line(
                    df, x=x_col, y=use_y, color=use_hue, title=chart_title,
                    color_discrete_sequence=[chart_color, "#FF9A24", "#FFFFFF"],
                    template="plotly_dark", height=chart_height,
                )
                fig.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808")
                st.plotly_chart(fig, use_container_width=True)
                st.download_button("Download Chart (HTML)", fig.to_html(), "chart.html", "text/html")

            elif chart_type == "Scatter Plot":
                if x_col not in num_cols or not use_y:
                    st.error("Scatter Plot requires numerical X and Y axes.")
                    return
                fig = px.scatter(
                    df, x=x_col, y=use_y, color=use_hue, title=chart_title,
                    color_discrete_sequence=[chart_color, "#FF9A24", "#FFFFFF"],
                    template="plotly_dark", height=chart_height,
                )
                fig.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808")
                st.plotly_chart(fig, use_container_width=True)
                st.download_button("Download Chart (HTML)", fig.to_html(), "chart.html", "text/html")

            elif chart_type == "Pie Chart":
                vc = df[x_col].astype(str).value_counts().head(10).reset_index()
                vc.columns = [x_col, "Count"]
                fig = px.pie(
                    vc, names=x_col, values="Count", title=chart_title,
                    color_discrete_sequence=["#FF7900", "#FF9A24", "#FBBF24", "#9CA3AF", "#4B5563"],
                    template="plotly_dark", height=chart_height,
                )
                fig.update_layout(paper_bgcolor="#111111")
                st.plotly_chart(fig, use_container_width=True)

            elif chart_type == "Box Plot":
                target_y = use_y or (num_cols[0] if num_cols else None)
                if not target_y:
                    st.error("Box Plot requires a numerical column.")
                    return
                fig = px.box(
                    df, x=x_col if x_col in cat_cols else None, y=target_y, color=use_hue,
                    title=chart_title, color_discrete_sequence=[chart_color, "#FF9A24"],
                    template="plotly_dark", height=chart_height,
                )
                fig.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808")
                st.plotly_chart(fig, use_container_width=True)
                st.download_button("Download Chart (HTML)", fig.to_html(), "chart.html", "text/html")

            elif chart_type == "Violin Plot":
                target_y = use_y or (num_cols[0] if num_cols else None)
                if not target_y:
                    st.error("Violin Plot requires a numerical column.")
                    return
                fig = px.violin(
                    df, x=x_col if x_col in cat_cols else None, y=target_y, color=use_hue,
                    box=True, title=chart_title, color_discrete_sequence=[chart_color, "#FF9A24"],
                    template="plotly_dark", height=chart_height,
                )
                fig.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808")
                st.plotly_chart(fig, use_container_width=True)
                st.download_button("Download Chart (HTML)", fig.to_html(), "chart.html", "text/html")

            elif chart_type in ["Heatmap", "Correlation Matrix"]:
                if len(num_cols) < 2:
                    st.error("Correlation Matrix / Heatmap requires at least 2 numerical columns.")
                    return
                corr = df[num_cols].corr().round(2)
                fig, ax = plt.subplots(figsize=(7.5, 4.8))
                fig.patch.set_facecolor("#111111")
                ax.set_facecolor("#111111")
                sns.heatmap(corr, annot=True, fmt=".2f", cmap="Oranges", ax=ax)
                ax.set_title(chart_title, color="#FFFFFF")
                ax.tick_params(colors="#9CA3AF")
                st.pyplot(fig, use_container_width=True)
                buf = io.BytesIO()
                fig.savefig(buf, format="png", dpi=160, bbox_inches="tight", facecolor="#111111")
                plt.close(fig)
                st.download_button("Download Heatmap PNG", buf.getvalue(), "heatmap.png", "image/png")

            elif chart_type == "ECDF":
                if x_col not in num_cols:
                    st.error(f"ECDF requires a numerical X-axis. `{x_col}` is not numerical.")
                    return
                fig = px.ecdf(
                    df, x=x_col, color=use_hue, title=chart_title,
                    color_discrete_sequence=[chart_color, "#FF9A24", "#FFFFFF"],
                    template="plotly_dark", height=chart_height,
                )
                fig.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808")
                st.plotly_chart(fig, use_container_width=True)
                st.download_button("Download Chart (HTML)", fig.to_html(), "chart.html", "text/html")

        except Exception as exc:
            st.error(f"Could not render {chart_type}: {exc}")
