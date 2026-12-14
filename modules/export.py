"""
Export Center for DATA VISION X.
Downloads Original & Cleaned datasets (CSV/Excel), Quality Report, and Descriptive Stats.
"""

from __future__ import annotations

import io
import pandas as pd
import streamlit as st
from components.metrics import render_page_header
from modules.data_quality import run_quality_checks
from modules.pdf_report import generate_pdf_report


def _df_to_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def _df_to_excel(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Data")
    return buf.getvalue()


def render_export_center(df: pd.DataFrame | None, original_df: pd.DataFrame | None, dataset_name: str) -> None:
    render_page_header(
        "Export Center",
        "Download original or cleaned datasets (CSV / Excel), Data Quality Reports, and Descriptive Statistics.",
    )

    if df is None or df.empty:
        st.warning("No dataset loaded. Go to Create Dataset or Upload Dataset first.")
        return

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("##### Cleaned / Active Dataset")
        st.download_button(
            "Download Active Dataset (CSV)",
            data=_df_to_csv(df),
            file_name=f"{dataset_name}_cleaned.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.download_button(
            "Download Active Dataset (Excel .xlsx)",
            data=_df_to_excel(df),
            file_name=f"{dataset_name}_cleaned.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    with c2:
        st.markdown("##### Original Dataset (Preserved)")
        orig = original_df if original_df is not None else df
        st.download_button(
            "Download Original Dataset (CSV)",
            data=_df_to_csv(orig),
            file_name=f"{dataset_name}_original.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.download_button(
            "Download Original Dataset (Excel .xlsx)",
            data=_df_to_excel(orig),
            file_name=f"{dataset_name}_original.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.markdown("---")
    r1, r2 = st.columns(2)
    with r1:
        q = run_quality_checks(df)
        q_md = (
            f"# DATA VISION X — Data Quality Report\n"
            f"- **Dataset:** {dataset_name}\n"
            f"- **Records:** {q['total_rows']}\n"
            f"- **Columns:** {q['total_cols']}\n"
            f"- **Missing Values:** {q['missing_total']} ({q['missing_pct']:.2f}%)\n"
            f"- **Duplicate Rows:** {q['duplicate_rows']}\n"
            f"- **Outliers (IQR):** {q['outlier_total']}\n"
            f"- **Data Quality Score:** {q['quality_score']}%\n"
        )
        st.download_button(
            "Download Data Quality Report (.md)",
            data=q_md.encode("utf-8"),
            file_name=f"{dataset_name}_quality_report.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with r2:
        num_cols = df.select_dtypes(include="number").columns.tolist()
        if num_cols:
            stats_csv = _df_to_csv(df[num_cols].describe().T.reset_index())
            st.download_button(
                "Download Descriptive Statistics (CSV)",
                data=stats_csv,
                file_name=f"{dataset_name}_descriptive_stats.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.info("No numerical columns for descriptive statistics export.")

    st.markdown("---")
    st.markdown("##### Full Visual Report (PDF)")
    st.caption("Includes Data Quality KPIs, missing values chart, data types breakdown, distributions, correlation heatmap, and top categories.")
    pdf_bytes = generate_pdf_report(df, dataset_name)
    st.download_button(
        "Download Visual Report (PDF)",
        data=pdf_bytes,
        file_name=f"{dataset_name}_report.pdf",
        mime="application/pdf",
        use_container_width=True,
    )
