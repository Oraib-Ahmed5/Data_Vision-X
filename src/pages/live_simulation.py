"""
Page 4: Live Simulation Mode (Before / After Comparison) for DATA VISION X.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import streamlit as st
from src.charts import render_chart
from src.data_manager import SAMPLE_DATASETS, get_column_types, load_sample_dataset
from src.theme import render_hero


def render_live_simulation_page() -> None:
    render_hero(
        "Live Simulation Mode",
        "Modify sample size, random seed, parameters, and filters in real time—compare Before vs After side by side.",
        badges=["REAL-TIME SIMULATION", "BEFORE / AFTER", "SYNTHETIC GENERATOR"],
    )

    if "sim_seed" not in st.session_state:
        st.session_state.sim_seed = 42

    c_top1, c_top2, c_top3, c_top4 = st.columns([1.4, 1.2, 1, 0.9])
    with c_top1:
        sim_dataset = st.selectbox("Simulation Dataset", SAMPLE_DATASETS, index=0, key="sim_ds")
    with c_top2:
        sim_chart = st.selectbox(
            "Visualization Technique",
            ["Histogram", "Scatter Plot", "Box Plot", "Violin Plot", "ECDF", "Joint Distribution Plot"],
            key="sim_chart",
        )
    with c_top3:
        n_obs = st.slider("Observations (N)", 40, 300, 160, 10, key="sim_n")
    with c_top4:
        st.markdown("<div style='height:1.65rem;'></div>", unsafe_allow_html=True)
        if st.button("Generate New Sample", use_container_width=True):
            st.session_state.sim_seed += 1

    base_df = load_sample_dataset(sim_dataset, n_rows=240, seed=42)
    sim_df = load_sample_dataset(sim_dataset, n_rows=n_obs, seed=st.session_state.sim_seed)
    num_cols, cat_cols = get_column_types(sim_df)

    # Parameter controls
    p1, p2, p3, p4, p5 = st.columns(5)
    with p1:
        if sim_chart in ["Box Plot", "Violin Plot"] and cat_cols:
            x_col = st.selectbox("X-Axis", cat_cols, key="sim_x")
        else:
            x_col = st.selectbox("X-Axis", num_cols, key="sim_x")
    with p2:
        if sim_chart in ["Histogram", "ECDF"]:
            y_col = None
            bins = st.slider("Bins", 5, 50, 20, key="sim_bins")
        else:
            y_col = st.selectbox("Y-Axis", num_cols, index=min(1, len(num_cols) - 1), key="sim_y")
            bins = 20
    with p3:
        hue_col = st.selectbox("Hue", ["None"] + cat_cols, key="sim_hue")
    with p4:
        after_color = st.color_picker("After Color", "#A855F7", key="sim_color")
    with p5:
        alpha = st.slider("Opacity", 0.2, 1.0, 0.8, 0.05, key="sim_alpha")

    # Optional numeric filter on After dataset
    if num_cols:
        f_col = num_cols[0]
        lo_val, hi_val = float(sim_df[f_col].min()), float(sim_df[f_col].max())
        if lo_val < hi_val:
            f_range = st.slider(f"Filter `{f_col}` (After)", lo_val, hi_val, (lo_val, hi_val), key="sim_filter")
            sim_df = sim_df[(sim_df[f_col] >= f_range[0]) & (sim_df[f_col] <= f_range[1])]

    col_before, col_after = st.columns(2)
    with col_before:
        st.markdown(f"##### BEFORE (Baseline • {len(base_df)} rows)")
        fig_b, interp_b = render_chart(
            base_df,
            sim_chart,
            x_col=x_col,
            y_col=y_col,
            hue_col=hue_col,
            color="#3B82F6",
            bins=20,
            alpha=0.7,
            figsize=(6.2, 4.2),
        )
        st.pyplot(fig_b, use_container_width=True)
        plt.close(fig_b)
        st.caption(interp_b)

    with col_after:
        st.markdown(f"##### AFTER (Simulated • {len(sim_df)} rows • Seed {st.session_state.sim_seed})")
        fig_a, interp_a = render_chart(
            sim_df,
            sim_chart,
            x_col=x_col,
            y_col=y_col,
            hue_col=hue_col,
            color=after_color,
            bins=bins,
            alpha=alpha,
            figsize=(6.2, 4.2),
        )
        st.pyplot(fig_a, use_container_width=True)
        plt.close(fig_a)
        st.caption(interp_a)
