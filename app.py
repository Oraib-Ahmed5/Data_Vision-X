"""
DATA VISION X — Advanced Automatic Data Analytics & Visualization Dashboard
Main Streamlit Application Entry Point.
"""

from __future__ import annotations

import streamlit as st
from components.dashboard import render_overview_dashboard
from components.metrics import load_css
from components.sidebar import render_sidebar
from modules.auto_viz import render_auto_viz_page
from modules.data_analysis import render_data_analysis_page
from modules.data_cleaning import render_data_cleaning_panel
from modules.data_quality import render_data_quality_page
from modules.dataset_builder import render_dataset_builder
from modules.dataset_upload import render_dataset_upload
from modules.export import render_export_center
from modules.visualizations import render_visualizations_page


st.set_page_config(
    page_title="DATA VISION X | Automatic Analytics",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_css()

if "df" not in st.session_state:
    st.session_state.df = None
if "original_df" not in st.session_state:
    st.session_state.original_df = None
if "dataset_name" not in st.session_state:
    st.session_state.dataset_name = "No dataset"
if "operations_log" not in st.session_state:
    st.session_state.operations_log = []

page = render_sidebar()
df = st.session_state.df
original_df = st.session_state.original_df
dataset_name = st.session_state.dataset_name

if page == "Home Dashboard":
    render_overview_dashboard(df, dataset_name, st.session_state.operations_log)
elif page == "Create Dataset":
    render_dataset_builder()
elif page == "Upload Dataset":
    render_dataset_upload()
elif page == "Automatic Visualization":
    render_auto_viz_page(df)
elif page == "Chart Studio":
    render_visualizations_page(df)
elif page == "Data Analysis":
    render_data_analysis_page(df)
elif page == "Data Quality":
    render_data_quality_page(df)
    if df is not None and not df.empty:
        render_data_cleaning_panel(df)
elif page == "Reports & Export":
    render_export_center(df, original_df, dataset_name)
