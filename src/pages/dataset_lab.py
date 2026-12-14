"""
Page 2: Dataset Lab for DATA VISION X.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
from src.data_manager import (
    SAMPLE_DATASETS,
    get_column_types,
    get_dataframe_info_df,
    load_sample_dataset,
)
from src.theme import render_hero


def render_dataset_lab_page() -> None:
    render_hero(
        "Dataset Lab",
        "Upload CSVs, load built-in datasets, inspect schemas, clean duplicates/missing values, and filter dynamically.",
        badges=["DATA INGESTION", "SCHEMA INSPECTOR", "LIVE FILTERING"],
    )

    col_src, col_up = st.columns([1, 1])
    with col_src:
        selected_sample = st.selectbox("Built-in Sample Datasets", SAMPLE_DATASETS, index=0)
        if st.button("Load Selected Sample Dataset", use_container_width=True):
            st.session_state.df = load_sample_dataset(selected_sample)
            st.session_state.dataset_name = selected_sample
            st.session_state.activity_log.append(f"Loaded sample dataset: {selected_sample}")
            st.rerun()

    with col_up:
        uploaded = st.file_uploader("Or Upload Your Own CSV File", type=["csv"])
        if uploaded is not None:
            try:
                new_df = pd.read_csv(uploaded)
                if st.button("Activate Uploaded CSV", use_container_width=True):
                    st.session_state.df = new_df
                    st.session_state.dataset_name = uploaded.name
                    st.session_state.activity_log.append(f"Uploaded CSV: {uploaded.name} ({new_df.shape[0]} rows)")
                    st.rerun()
            except Exception as exc:
                st.error(f"Could not parse CSV: {exc}")

    df: pd.DataFrame = st.session_state.df
    num_cols, cat_cols = get_column_types(df)

    st.markdown("---")
    tab_prev, tab_info, tab_stats, tab_clean = st.tabs(
        ["Dataset Preview & Filter", "DataFrame Info & Missing", "Descriptive Statistics", "Modify & Clean"]
    )

    with tab_prev:
        filtered_df = df.copy()
        if cat_cols:
            f_col = st.selectbox("Filter by Categorical Column", ["None"] + cat_cols)
            if f_col != "None":
                opts = filtered_df[f_col].dropna().unique().tolist()
                chosen = st.multiselect(f"Keep values in `{f_col}`", opts, default=opts)
                if chosen:
                    filtered_df = filtered_df[filtered_df[f_col].isin(chosen)]

        if num_cols:
            n_col = st.selectbox("Filter by Numerical Range", ["None"] + num_cols)
            if n_col != "None":
                min_v, max_v = float(filtered_df[n_col].min()), float(filtered_df[n_col].max())
                if min_v < max_v:
                    lo, hi = st.slider(f"Range for `{n_col}`", min_v, max_v, (min_v, max_v))
                    filtered_df = filtered_df[(filtered_df[n_col] >= lo) & (filtered_df[n_col] <= hi)]

        st.caption(f"Showing **{len(filtered_df):,}** of **{len(df):,}** rows.")
        st.dataframe(filtered_df, use_container_width=True, height=360)

    with tab_info:
        c1, c2 = st.columns([1.4, 1])
        with c1:
            st.markdown("##### Column Schema & Types")
            st.dataframe(get_dataframe_info_df(df), use_container_width=True)
        with c2:
            st.markdown("##### Data Quality Diagnostics")
            st.metric("Duplicate Records", int(df.duplicated().sum()))
            st.metric("Total Missing Cells", int(df.isna().sum().sum()))
            st.metric("Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")

    with tab_stats:
        st.markdown("##### Numerical Descriptive Statistics")
        if num_cols:
            st.dataframe(df[num_cols].describe().T.round(3), use_container_width=True)
        else:
            st.info("No numerical columns found.")

        if cat_cols:
            st.markdown("##### Categorical Summary")
            st.dataframe(df[cat_cols].describe().T, use_container_width=True)

    with tab_clean:
        st.markdown("##### Instant Dataset Modifications")
        m1, m2, m3 = st.columns(3)
        with m1:
            if st.button("Drop Missing Rows (dropna)", use_container_width=True):
                before = len(df)
                st.session_state.df = df.dropna().reset_index(drop=True)
                st.session_state.activity_log.append(f"Dropped {before - len(st.session_state.df)} rows with NaN")
                st.rerun()
        with m2:
            if st.button("Remove Duplicate Rows", use_container_width=True):
                before = len(df)
                st.session_state.df = df.drop_duplicates().reset_index(drop=True)
                st.session_state.activity_log.append(f"Removed {before - len(st.session_state.df)} duplicate rows")
                st.rerun()
        with m3:
            if st.button("Fill Numeric NaNs with Median", use_container_width=True):
                new_df = df.copy()
                for c in num_cols:
                    new_df[c] = new_df[c].fillna(new_df[c].median())
                st.session_state.df = new_df
                st.session_state.activity_log.append("Imputed numeric NaNs with column medians")
                st.rerun()
