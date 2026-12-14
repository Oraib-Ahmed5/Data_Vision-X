"""
Page 5: Pandas Data Wrangling Lab for DATA VISION X.
Demonstrates drop(axis=0/1), filtering, and melt() wide-to-long transformations.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
from src.data_manager import get_column_types
from src.theme import render_glass_card, render_hero


def render_wrangling_lab_page(df: pd.DataFrame) -> None:
    render_hero(
        "Pandas Data Wrangling Lab",
        "Interactive demonstrations of drop() with axis=0/1, boolean filtering, and melt() wide-to-long reshaping.",
        badges=["PANDAS LAB", "DROP & FILTER", "MELT RESHAPING"],
    )

    num_cols, cat_cols = get_column_types(df)
    op = st.radio(
        "Select Pandas Operation",
        ["drop() Columns (axis=1)", "drop() Rows (axis=0)", "DataFrame Filtering", "melt() Wide-to-Long"],
        horizontal=True,
    )

    transformed_df = df.copy()
    code_str = ""
    explanation = ""

    if op == "drop() Columns (axis=1)":
        cols_to_drop = st.multiselect("Select Columns to Drop", df.columns.tolist(), default=df.columns[:1].tolist())
        if cols_to_drop:
            transformed_df = df.drop(columns=cols_to_drop, axis=1)
        code_str = f"df_dropped = df.drop({cols_to_drop}, axis=1)"
        explanation = "`axis=1` tells Pandas to drop **columns** rather than rows. The original DataFrame remains unchanged unless `inplace=True`."

    elif op == "drop() Rows (axis=0)":
        n_drop = st.slider("Number of Top Rows to Drop (by index)", 1, min(20, max(1, len(df) - 1)), 3)
        idx_list = df.index[:n_drop].tolist()
        transformed_df = df.drop(idx_list, axis=0)
        code_str = f"df_dropped = df.drop({idx_list}, axis=0)"
        explanation = "`axis=0` (the default) tells Pandas to drop **rows** matching the specified index labels."

    elif op == "DataFrame Filtering":
        if num_cols:
            f_col = st.selectbox("Filter Column", num_cols)
            med = float(df[f_col].median())
            thresh = st.slider(f"Keep rows where `{f_col}` >=", float(df[f_col].min()), float(df[f_col].max()), med)
            transformed_df = df[df[f_col] >= thresh]
            code_str = f'df_filtered = df[df["{f_col}"] >= {thresh:.2f}]'
            explanation = "Boolean indexing evaluates a condition per row and retains only rows where the mask is `True`."
        else:
            st.info("No numerical columns available for threshold filtering.")

    elif op == "melt() Wide-to-Long":
        id_vars = st.multiselect("id_vars (Identifier Columns)", df.columns.tolist(), default=cat_cols[:1])
        value_candidates = [c for c in num_cols if c not in id_vars]
        value_vars = st.multiselect("value_vars (Columns to Unpivot)", value_candidates, default=value_candidates[:2])
        var_name = st.text_input("var_name", value="Metric")
        value_name = st.text_input("value_name", value="Value")

        if value_vars:
            transformed_df = pd.melt(
                df,
                id_vars=id_vars,
                value_vars=value_vars,
                var_name=var_name,
                value_name=value_name,
            )
            code_str = (
                f"df_melted = pd.melt(\n"
                f"    df,\n"
                f"    id_vars={id_vars},\n"
                f"    value_vars={value_vars},\n"
                f'    var_name="{var_name}",\n'
                f'    value_name="{value_name}",\n'
                f")"
            )
            explanation = "`pd.melt()` unpivots wide-format columns into two long-format columns (`var_name` and `value_name`), ideal for Seaborn grouped plots."

    # Shape Comparison
    s1, s2, s3 = st.columns(3)
    s1.metric("Original Shape", f"{df.shape[0]} × {df.shape[1]}")
    s2.metric("Transformed Shape", f"{transformed_df.shape[0]} × {transformed_df.shape[1]}")
    s3.metric("Row Delta", f"{transformed_df.shape[0] - df.shape[0]:+d}")

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("##### Original Dataset (Top 15)")
        st.dataframe(df.head(15), use_container_width=True, height=300)
    with c_right:
        st.markdown("##### Transformed Dataset (Top 15)")
        st.dataframe(transformed_df.head(15), use_container_width=True, height=300)

    if code_str:
        st.markdown("##### Executed Python Code")
        st.code(code_str, language="python")
        render_glass_card("How It Works", explanation)
