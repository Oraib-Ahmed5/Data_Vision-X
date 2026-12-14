# ◆ DATA VISION X — Smart Dataset Builder, Data Quality & Visualization Platform

**DATA VISION X** is a black-and-orange Data Analytics & Quality Inspection platform built with **Python, Streamlit, Pandas, NumPy, Plotly, Matplotlib, Seaborn, and Openpyxl**.

## Project Structure

```text
project/
├── app.py                  # Main Streamlit entry point
├── requirements.txt        # Python dependencies
├── README.md               # Documentation
├── .streamlit/config.toml  # Dark black & orange theme
├── assets/
│   └── style.css           # Custom black-and-orange dashboard styling
├── components/
│   ├── sidebar.py          # Fixed left navigation
│   ├── dashboard.py        # Overview dashboard
│   └── metrics.py          # KPI cards & status badges
└── modules/
    ├── dataset_builder.py  # Create Dataset from scratch
    ├── dataset_upload.py   # Upload CSV & Excel (.xlsx)
    ├── data_quality.py     # Missing, Duplicates, Invalid, IQR Outliers, Consistency
    ├── data_cleaning.py    # Preview Before/After & restore original
    ├── data_analysis.py    # Descriptive statistics & observations
    ├── visualizations.py   # 10 interactive charts + recommendations
    └── export.py           # CSV, Excel, Quality Report & Stats exports
```

## Windows Installation & Execution

```powershell
cd c:\Users\Acer\Desktop\first_senior_semester\social.media\project
pip install -r requirements.txt
streamlit run app.py
```
