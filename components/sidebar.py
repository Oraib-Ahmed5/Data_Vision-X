"""
Fixed left sidebar navigation for DATA VISION X.
"""

from __future__ import annotations

import streamlit as st

NAV_ITEMS = [
    "Home Dashboard",
    "Create Dataset",
    "Upload Dataset",
    "Automatic Visualization",
    "Chart Studio",
    "Data Analysis",
    "Data Quality",
    "Reports & Export",
]


def render_sidebar() -> str:
    """Render the DATA VISION X sidebar and return the selected page name."""
    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 0.35rem 0 1rem 0; border-bottom: 1px solid #242424; margin-bottom: 1rem;">
                <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; letter-spacing:-0.02em;">
                    <span style="color:#FF7900;">◆</span> DATA VISION <span style="color:#FF7900;">X</span>
                </div>
                <div style="font-size:0.75rem; color:#9CA3AF; margin-top:2px;">
                    Automatic Analytics & Visualization
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected = st.radio("Navigation", NAV_ITEMS, label_visibility="collapsed")

        st.markdown("---")
        df = st.session_state.get("df")
        ds_name = st.session_state.get("dataset_name", "No dataset loaded")
        if df is not None:
            st.caption(f"**Active:** {ds_name}")
            st.caption(f"**Shape:** {df.shape[0]:,} rows × {df.shape[1]} cols")
        else:
            st.caption("**Status:** No dataset loaded")

    return selected
