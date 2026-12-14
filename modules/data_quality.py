"""
Data Quality Checker engine & UI for DATA VISION X.
Detects Missing Values, Duplicates, Invalid Data, IQR Outliers, and Consistency issues.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from components.metrics import render_kpi_card, render_page_header, render_status_badge


def run_quality_checks(
    df: pd.DataFrame,
    non_negative_cols: list[str] | None = None,
) -> dict:
    """Run transparent, rule-based data quality checks on `df`."""
    total_rows, total_cols = df.shape
    total_cells = max(1, total_rows * total_cols)

    # 1. Missing Values
    missing_series = df.isna().sum()
    missing_total = int(missing_series.sum())
    missing_pct = (missing_total / total_cells) * 100
    missing_per_col = pd.DataFrame(
        {
            "Column": df.columns,
            "Missing": [int(missing_series[c]) for c in df.columns],
            "Missing %": [round((missing_series[c] / max(1, total_rows)) * 100, 2) for c in df.columns],
        }
    )

    # 2. Duplicates
    duplicate_rows = int(df.duplicated().sum())

    # 3. Invalid Data (negatives in non-negative cols, etc.)
    invalid_count = 0
    invalid_details = []
    if non_negative_cols:
        for col in non_negative_cols:
            if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                neg_cnt = int((df[col].dropna() < 0).sum())
                if neg_cnt > 0:
                    invalid_count += neg_cnt
                    invalid_details.append(f"`{col}` has {neg_cnt} negative value(s).")

    # 4. IQR Outliers
    outlier_total = 0
    outlier_cols = {}
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    for col in num_cols:
        s = df[col].dropna()
        if len(s) < 4:
            continue
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        if iqr > 0:
            mask = (s < (q1 - 1.5 * iqr)) | (s > (q3 + 1.5 * iqr))
            cnt = int(mask.sum())
            if cnt > 0:
                outlier_total += cnt
                outlier_cols[col] = cnt

    # 5. Consistency (leading/trailing spaces, empty strings)
    consistency_issues = 0
    consistency_details = []
    obj_cols = df.select_dtypes(include=["object", "string", "category"]).columns.tolist()
    for col in obj_cols:
        s = df[col].dropna().astype(str)
        ws_cnt = int((s != s.str.strip()).sum())
        empty_cnt = int((s.str.strip() == "").sum())
        if ws_cnt > 0:
            consistency_issues += ws_cnt
            consistency_details.append(f"`{col}` has {ws_cnt} value(s) with leading/trailing spaces.")
        if empty_cnt > 0:
            consistency_issues += empty_cnt
            consistency_details.append(f"`{col}` has {empty_cnt} empty string(s).")

    # Transparent Quality Score (0 - 100)
    dup_pct = (duplicate_rows / max(1, total_rows)) * 100
    inv_pct = (invalid_count / total_cells) * 100
    cons_pct = (consistency_issues / total_cells) * 100
    score = max(0.0, min(100.0, 100.0 - (missing_pct * 1.2) - (dup_pct * 0.8) - (inv_pct * 1.5) - (cons_pct * 0.8)))

    return {
        "total_rows": total_rows,
        "total_cols": total_cols,
        "missing_total": missing_total,
        "missing_pct": missing_pct,
        "missing_per_col": missing_per_col,
        "duplicate_rows": duplicate_rows,
        "invalid_count": invalid_count,
        "invalid_details": invalid_details,
        "outlier_total": outlier_total,
        "outlier_cols": outlier_cols,
        "consistency_issues": consistency_issues,
        "consistency_details": consistency_details,
        "quality_score": round(score, 1),
    }


def render_data_quality_page(df: pd.DataFrame | None) -> None:
    render_page_header(
        "Data Quality Checker",
        "Automated inspection for missing values, duplicates, invalid entries, IQR outliers, and consistency.",
    )

    if df is None or df.empty:
        st.warning("No dataset loaded. Go to Create Dataset or Upload Dataset first.")
        return

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    non_neg_cols = st.multiselect(
        "Validation Rule: Select columns that must be Non-Negative (>= 0)",
        num_cols,
        default=[],
    )

    report = run_quality_checks(df, non_negative_cols=non_neg_cols)
    score = report["quality_score"]

    # KPI Row
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    with k1:
        render_kpi_card("Records", f"{report['total_rows']:,}", f"{report['total_cols']} cols")
    with k2:
        render_kpi_card("Missing", f"{report['missing_total']:,}", f"{report['missing_pct']:.1f}%")
    with k3:
        render_kpi_card("Duplicates", f"{report['duplicate_rows']:,}", "Exact rows")
    with k4:
        render_kpi_card("Invalid", f"{report['invalid_count']:,}", "Rule violations")
    with k5:
        render_kpi_card("Outliers (IQR)", f"{report['outlier_total']:,}", "Flagged values")
    with k6:
        render_kpi_card("Quality Score", f"{score:.1f}%", render_status_badge(score))

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    t1, t2, t3, t4, t5 = st.tabs(
        ["Missing Values", "Duplicates", "Invalid Data", "IQR Outliers", "Consistency"]
    )

    with t1:
        st.dataframe(report["missing_per_col"], use_container_width=True)
        fig = px.bar(
            report["missing_per_col"],
            x="Column",
            y="Missing",
            color_discrete_sequence=["#FF7900"],
            template="plotly_dark",
            title="Missing Values per Column",
        )
        fig.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808")
        st.plotly_chart(fig, use_container_width=True)

    with t2:
        st.metric("Duplicate Rows Detected", report["duplicate_rows"])
        if report["duplicate_rows"] > 0:
            st.dataframe(df[df.duplicated(keep=False)], use_container_width=True)
        else:
            st.success("No duplicate rows found.")

    with t3:
        if report["invalid_details"]:
            for d in report["invalid_details"]:
                st.warning(d)
        else:
            st.success("No validation rule violations detected.")

    with t4:
        if report["outlier_cols"]:
            sel_out_col = st.selectbox("Inspect Outliers in Column", list(report["outlier_cols"].keys()))
            fig_box = px.box(
                df,
                y=sel_out_col,
                color_discrete_sequence=["#FF7900"],
                template="plotly_dark",
                title=f"IQR Box Plot: {sel_out_col} ({report['outlier_cols'][sel_out_col]} outliers)",
            )
            fig_box.update_layout(paper_bgcolor="#111111", plot_bgcolor="#080808")
            st.plotly_chart(fig_box, use_container_width=True)
        else:
            st.success("No IQR outliers detected in numerical columns.")

    with t5:
        if report["consistency_details"]:
            for d in report["consistency_details"]:
                st.warning(d)
        else:
            st.success("No whitespace or empty-string consistency issues detected.")
