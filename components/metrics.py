"""
Reusable KPI cards, status badges, and header helpers for DATA VISION X.
"""

from __future__ import annotations

import os
import streamlit as st


def load_css() -> None:
    """Load assets/style.css into the Streamlit app."""
    css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str) -> None:
    """Render a clean black-and-orange page header."""
    st.markdown(
        f"""
        <div style="margin-bottom: 1.25rem; padding-bottom: 0.75rem; border-bottom: 1px solid #242424;">
            <h1 style="margin:0; font-size:1.85rem; font-weight:800; color:#FFFFFF;">
                <span style="color:#FF7900;">▸</span> {title}
            </h1>
            <p style="margin:0.35rem 0 0 0; color:#9CA3AF; font-size:0.95rem;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "") -> None:
    """Render a compact dark charcoal KPI card with orange accent."""
    st.markdown(
        f"""
        <div class="dvx-kpi">
            <div class="dvx-kpi-label">{label}</div>
            <div class="dvx-kpi-value">{value}</div>
            <div class="dvx-kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_badge(score: float) -> str:
    """Return HTML for Green (Good), Orange (Needs Attention), or Red (Critical) status."""
    if score >= 85:
        return '<span class="dvx-status-good">● Good</span>'
    if score >= 60:
        return '<span class="dvx-status-warn">● Needs Attention</span>'
    return '<span class="dvx-status-crit">● Critical</span>'
