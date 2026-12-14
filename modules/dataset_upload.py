"""
Option B: Dataset Upload (CSV & Excel XLSX) for DATA VISION X.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
from components.metrics import render_page_header


def render_dataset_upload() -> None:
    render_page_header(
        "Upload Dataset",
        "Upload a real CSV or Excel (.xlsx) file to inspect its schema, quality, and visualizations.",
    )

    uploaded = st.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx", "xls"])
    if uploaded is None:
        st.info("Upload a `.csv`, `.xlsx`, or `.xls` file above to begin.")
        return

    try:
        if uploaded.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded)
        elif uploaded.name.lower().endswith(".xlsx"):
            df = pd.read_excel(uploaded, engine="openpyxl")
        else:
            df = pd.read_excel(uploaded)
    except Exception as exc:
        st.error(f"Failed to read file: {exc}")
        return

    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", f"{df.shape[0]:,}")
    c2.metric("Columns", f"{df.shape[1]}")
    c3.metric("File", uploaded.name)

    schema_df = pd.DataFrame(
        {
            "Column": df.columns,
            "Detected Type": [str(dt) for dt in df.dtypes],
            "Non-Null": [int(df[c].notna().sum()) for c in df.columns],
            "Missing": [int(df[c].isna().sum()) for c in df.columns],
        }
    )

    left, right = st.columns([1.3, 1])
    with left:
        st.markdown("##### Data Preview")
        st.dataframe(df.head(20), use_container_width=True, height=320)
    with right:
        st.markdown("##### Detected Schema")
        st.dataframe(schema_df, use_container_width=True, height=320)

    if st.button("Activate Dataset for Quality Inspection & Analysis", use_container_width=True):
        st.session_state.original_df = df.copy()
        st.session_state.df = df.copy()
        st.session_state.dataset_name = uploaded.name
        st.session_state.operations_log.append(
            f"Uploaded '{uploaded.name}' ({df.shape[0]} rows × {df.shape[1]} cols)"
        )
        st.success(f"'{uploaded.name}' is now active!")
