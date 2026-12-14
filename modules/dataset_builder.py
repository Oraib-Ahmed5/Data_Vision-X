"""
Option A: Interactive Dataset Builder for DATA VISION X.
Allows users to define schema, add/remove columns & rows, and edit cells directly.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
from components.metrics import render_page_header


TYPE_MAP = {
    "Integer": "Int64",
    "Float": "float64",
    "Text": "string",
    "Category": "category",
    "Date": "datetime64[ns]",
}


def render_dataset_builder() -> None:
    render_page_header(
        "Create Dataset",
        "Build your own dataset from scratch: define columns, choose data types, and enter records.",
    )

    if "builder_schema" not in st.session_state:
        st.session_state.builder_schema = [
            {"name": "ID", "type": "Integer"},
            {"name": "Category", "type": "Category"},
            {"name": "Value", "type": "Float"},
        ]

    if "builder_df" not in st.session_state:
        st.session_state.builder_df = pd.DataFrame(columns=[c["name"] for c in st.session_state.builder_schema])

    ds_name = st.text_input("Dataset Name", value="custom_dataset")

    with st.expander("Manage Columns (Add / Remove)", expanded=True):
        c1, c2, c3 = st.columns([1.4, 1, 0.8])
        with c1:
            new_col = st.text_input("New Column Name", placeholder="e.g., Price")
        with c2:
            new_type = st.selectbox("Data Type", list(TYPE_MAP.keys()))
        with c3:
            st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
            if st.button("Add Column", use_container_width=True):
                col_clean = new_col.strip()
                if col_clean and col_clean not in st.session_state.builder_df.columns:
                    st.session_state.builder_schema.append({"name": col_clean, "type": new_type})
                    st.session_state.builder_df[col_clean] = pd.Series(dtype="object")
                    st.rerun()
                elif not col_clean:
                    st.warning("Enter a column name.")
                else:
                    st.warning("Column already exists.")

        if st.session_state.builder_df.columns.tolist():
            r1, r2 = st.columns([2, 0.8])
            with r1:
                rem_col = st.selectbox("Remove Column", st.session_state.builder_df.columns.tolist())
            with r2:
                st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
                if st.button("Drop Column", use_container_width=True):
                    st.session_state.builder_df = st.session_state.builder_df.drop(columns=[rem_col])
                    st.session_state.builder_schema = [
                        c for c in st.session_state.builder_schema if c["name"] != rem_col
                    ]
                    st.rerun()

    st.markdown("##### Interactive Data Editor (Add/Remove Rows & Edit Cells)")
    edited_df = st.data_editor(
        st.session_state.builder_df,
        num_rows="dynamic",
        use_container_width=True,
        key="custom_data_editor",
    )
    st.session_state.builder_df = edited_df

    if st.button("Save Dataset for Analysis", use_container_width=True):
        if edited_df.empty:
            st.warning("Please add at least one row before saving.")
            return

        final_df = edited_df.copy()
        for col_meta in st.session_state.builder_schema:
            cname = col_meta["name"]
            ctype = col_meta["type"]
            if cname not in final_df.columns:
                continue
            try:
                if ctype == "Integer":
                    final_df[cname] = pd.to_numeric(final_df[cname], errors="coerce").astype("Int64")
                elif ctype == "Float":
                    final_df[cname] = pd.to_numeric(final_df[cname], errors="coerce")
                elif ctype == "Date":
                    final_df[cname] = pd.to_datetime(final_df[cname], errors="coerce")
                elif ctype == "Category":
                    final_df[cname] = final_df[cname].astype("string")
                else:
                    final_df[cname] = final_df[cname].astype("string")
            except Exception:
                pass

        st.session_state.original_df = final_df.copy()
        st.session_state.df = final_df.copy()
        st.session_state.dataset_name = ds_name.strip() or "custom_dataset"
        st.session_state.operations_log.append(
            f"Created dataset '{st.session_state.dataset_name}' ({final_df.shape[0]} rows × {final_df.shape[1]} cols)"
        )
        st.success(f"Dataset '{st.session_state.dataset_name}' saved and activated!")
