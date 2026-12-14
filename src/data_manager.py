"""
Data loading, built-in sample datasets, synthetic data generation,
and DataFrame inspection utilities for DATA VISION X.
"""

from __future__ import annotations

import io
import os
import numpy as np
import pandas as pd
import seaborn as sns


SAMPLE_DATASETS = [
    "AI Compute Telemetry (Sample CSV)",
    "Iris Botanical Dataset",
    "Penguins Ecological Dataset",
    "Tips Restaurant Dataset",
    "Synthetic Business Analytics",
]


def get_sample_csv_path() -> str:
    """Return the path to the bundled sample CSV dataset."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "data", "sample_ai_telemetry.csv")


def generate_ai_telemetry_df(n_rows: int = 240, seed: int = 42) -> pd.DataFrame:
    """Generate a realistic AI Compute & Cloud Telemetry dataset."""
    rng = np.random.default_rng(seed)
    clusters = rng.choice(["US-East-Alpha", "EU-West-Nexus", "AP-South-Core"], size=n_rows, p=[0.4, 0.35, 0.25])
    model_tiers = rng.choice(["Vision-Pro", "LLM-Ultra", "Edge-Lite"], size=n_rows, p=[0.35, 0.4, 0.25])

    gpu_util = np.clip(rng.normal(68, 16, n_rows), 12, 99).round(2)
    memory_gb = np.clip(gpu_util * 0.65 + rng.normal(12, 6, n_rows), 8, 96).round(2)
    latency_ms = np.clip(18 + (gpu_util * 0.85) + rng.normal(0, 11, n_rows), 10, 160).round(2)
    throughput_rps = np.clip(450 - (latency_ms * 1.9) + rng.normal(0, 28, n_rows), 40, 480).round(1)
    energy_kwh = np.clip(gpu_util * 0.14 + memory_gb * 0.08 + rng.normal(0, 1.5, n_rows), 2.5, 28.0).round(2)
    error_rate_pct = np.clip(rng.exponential(0.8, n_rows), 0.01, 6.5).round(3)

    df = pd.DataFrame(
        {
            "Cluster": clusters,
            "Model_Tier": model_tiers,
            "GPU_Utilization_Pct": gpu_util,
            "Memory_Usage_GB": memory_gb,
            "Latency_ms": latency_ms,
            "Throughput_RPS": throughput_rps,
            "Energy_kWh": energy_kwh,
            "Error_Rate_Pct": error_rate_pct,
        }
    )

    # Inject a few realistic missing values for data-quality demonstrations
    miss_idx = rng.choice(n_rows, size=max(3, n_rows // 40), replace=False)
    df.loc[miss_idx[: len(miss_idx) // 2], "Latency_ms"] = np.nan
    df.loc[miss_idx[len(miss_idx) // 2 :], "Energy_kWh"] = np.nan
    return df


def generate_business_df(n_rows: int = 200, seed: int = 7) -> pd.DataFrame:
    """Generate a synthetic SaaS / E-Commerce analytics dataset."""
    rng = np.random.default_rng(seed)
    regions = rng.choice(["North America", "Europe", "Asia-Pacific", "LATAM"], size=n_rows)
    segments = rng.choice(["Enterprise", "Mid-Market", "Startup"], size=n_rows, p=[0.3, 0.4, 0.3])

    ad_spend = np.clip(rng.normal(4200, 1500, n_rows), 500, 9500).round(2)
    conversions = np.clip((ad_spend / 48) + rng.normal(12, 10, n_rows), 5, 250).round(0).astype(int)
    revenue = np.clip(conversions * rng.normal(145, 22, n_rows), 800, 45000).round(2)
    churn_risk = np.clip(rng.beta(2, 7, n_rows) * 100, 1, 95).round(2)

    return pd.DataFrame(
        {
            "Region": regions,
            "Segment": segments,
            "Ad_Spend_USD": ad_spend,
            "Conversions": conversions,
            "Revenue_USD": revenue,
            "Churn_Risk_Pct": churn_risk,
        }
    )


def load_sample_dataset(name: str, n_rows: int = 240, seed: int = 42) -> pd.DataFrame:
    """Load one of the built-in sample datasets."""
    if name == "AI Compute Telemetry (Sample CSV)":
        csv_path = get_sample_csv_path()
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            if n_rows < len(df):
                return df.sample(n=n_rows, random_state=seed).reset_index(drop=True)
            return df
        return generate_ai_telemetry_df(n_rows=n_rows, seed=seed)
    if name == "Iris Botanical Dataset":
        df = sns.load_dataset("iris")
        return df.sample(n=min(n_rows, len(df)), random_state=seed).reset_index(drop=True)
    if name == "Penguins Ecological Dataset":
        df = sns.load_dataset("penguins").dropna(how="all")
        return df.sample(n=min(n_rows, len(df)), random_state=seed).reset_index(drop=True)
    if name == "Tips Restaurant Dataset":
        df = sns.load_dataset("tips")
        return df.sample(n=min(n_rows, len(df)), random_state=seed).reset_index(drop=True)
    return generate_business_df(n_rows=n_rows, seed=seed)


def get_column_types(df: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Return (numerical_columns, categorical_columns) for a DataFrame."""
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    return num_cols, cat_cols


def compute_dataset_quality(df: pd.DataFrame) -> dict[str, object]:
    """Compute real dataset health metrics and a 0-100 quality score."""
    total_cells = max(1, df.shape[0] * df.shape[1])
    missing_cells = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    missing_ratio = missing_cells / total_cells
    dup_ratio = duplicate_rows / max(1, len(df))

    score = max(0.0, min(100.0, 100.0 - (missing_ratio * 65.0) - (dup_ratio * 35.0)))
    num_cols, cat_cols = get_column_types(df)

    return {
        "rows": int(df.shape[0]),
        "cols": int(df.shape[1]),
        "num_cols": len(num_cols),
        "cat_cols": len(cat_cols),
        "missing_cells": missing_cells,
        "duplicate_rows": duplicate_rows,
        "quality_score": round(score, 1),
    }


def get_dataframe_info_df(df: pd.DataFrame) -> pd.DataFrame:
    """Return a clean DataFrame summarizing column dtypes, non-null counts, and uniques."""
    return pd.DataFrame(
        {
            "Column": df.columns,
            "Data Type": [str(dt) for dt in df.dtypes],
            "Non-Null Count": [int(df[c].notna().sum()) for c in df.columns],
            "Missing Count": [int(df[c].isna().sum()) for c in df.columns],
            "Unique Values": [int(df[c].nunique(dropna=True)) for c in df.columns],
        }
    )


def df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Serialize a DataFrame to UTF-8 CSV bytes."""
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")
