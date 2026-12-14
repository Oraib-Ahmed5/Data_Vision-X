"""
Safe Data Cleaning module with Before / After preview and Original Dataset preservation.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st
from modules.data_quality import run_quality_checks


def render_data_cleaning_panel(df: pd.DataFrame) -> None:
    """Render an interactive cleaning panel with preview, apply/cancel, and restore."""
    st.markdown("---")
    st.subheader("Data Cleaning Actions (Preview Before Applying)")

    col_act, col_rest = st.columns([2, 1])
    with col_act:
        action = st.selectbox(
            "Select Cleaning Operation",
            [
                "Remove Duplicate Rows",
                "Fill Missing Numeric Values (Median)",
                "Fill Missing Numeric Values (Mean)",
                "Fill Missing Categorical Values (Mode)",
                "Drop Rows with Any Missing Values",
                "Strip Leading/Trailing Whitespace",
            ],
        )
    with col_rest:
        st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
        if st.button("Restore Original Dataset", use_container_width=True):
            if "original_df" in st.session_state and st.session_state.original_df is not None:
                st.session_state.df = st.session_state.original_df.copy()
                st.session_state.operations_log.append("Restored original dataset")
                st.rerun()

    # Compute preview
    preview_df = df.copy()
    if action == "Remove Duplicate Rows":
        preview_df = preview_df.drop_duplicates().reset_index(drop=True)
    elif action == "Fill Missing Numeric Values (Median)":
        for c in preview_df.select_dtypes(include=[np.number]).columns:
            preview_df[c] = preview_df[c].fillna(preview_df[c].median())
    elif action == "Fill Missing Numeric Values (Mean)":
        for c in preview_df.select_dtypes(include=[np.number]).columns:
            preview_df[c] = preview_df[c].fillna(preview_df[c].mean())
    elif action == "Fill Missing Categorical Values (Mode)":
        for c in preview_df.select_dtypes(exclude=[np.number]).columns:
            mode_val = preview_df[c].mode(dropna=True)
            if not mode_val.empty:
                preview_df[c] = preview_df[c].fillna(mode_val.iloc[0])
    elif action == "Drop Rows with Any Missing Values":
        preview_df = preview_df.dropna().reset_index(drop=True)
    elif action == "Strip Leading/Trailing Whitespace":
        for c in preview_df.select_dtypes(include=["object", "string"]).columns:
            preview_df[c] = preview_df[c].astype(str).str.strip()

    before_q = run_quality_checks(df)
    after_q = run_quality_checks(preview_df)

    b1, b2, b3 = st.columns(3)
    b1.metric("Rows (Before → After)", f"{len(df)} → {len(preview_df)}")
    b2.metric("Missing (Before → After)", f"{before_q['missing_total']} → {after_q['missing_total']}")
    b3.metric("Quality Score", f"{after_q['quality_score']}%", delta=f"{after_q['quality_score'] - before_q['quality_score']:+.1f}%")

    c_apply, c_cancel = st.columns(2)
    with c_apply:
        if st.button("Apply Cleaning Operation", use_container_width=True):
            st.session_state.df = preview_df
            st.session_state.operations_log.append(f"Applied cleaning: {action}")
            st.success(f"Applied: {action}")
            st.rerun()
    with c_cancel:
        if st.button("Cancel", use_container_width=True):
            st.info("No changes applied.")
