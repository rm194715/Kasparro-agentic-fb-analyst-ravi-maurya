"""
Small metrics utilities for the FB Ads dataset.

Functions:
- load_data(path)
- simple_trend_slope(arr)
- summarize(df)
- weekly_aggregates(df, window_days=7)
- top_campaigns_by_spend(df, top_n=10)
- identify_low_ctr_campaigns(df, threshold=0.015)
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    # ensure numeric types
    for col in ["spend", "impressions", "clicks", "ctr", "purchases", "revenue", "roas"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def simple_trend_slope(arr) -> float:
    """Return slope of linear fit for 1D array-like (small regularization)."""
    arr = np.array(arr, dtype=float)
    if arr.size < 2:
        return 0.0
    x = np.arange(arr.size)
    # handle NANs
    mask = ~np.isnan(arr)
    if mask.sum() < 2:
        return 0.0
    x = x[mask]
    y = arr[mask]
    xm = x.mean()
    ym = y.mean()
    denom = ((x - xm) ** 2).sum()
    if denom == 0:
        return 0.0
    slope = ((x - xm) * (y - ym)).sum() / denom
    return float(slope)


def weekly_aggregates(df: pd.DataFrame, window_days: int = 7) -> pd.DataFrame:
    df = df.set_index("date")
    weekly = df.resample(f"{window_days}D").agg({
        "roas": "mean",
        "ctr": "mean",
        "spend": "sum",
        "impressions": "sum",
        "clicks": "sum",
        "purchases": "sum",
        "revenue": "sum"
    }).reset_index()
    return weekly


def top_campaigns_by_spend(df: pd.DataFrame, top_n: int = 10) -> List[Dict[str, Any]]:
    agg = df.groupby("campaign_name", dropna=False)["spend"].sum().sort_values(ascending=False).head(top_n)
    return [{"campaign_name": k, "spend": float(v)} for k, v in agg.items()]


def identify_low_ctr_campaigns(df: pd.DataFrame, threshold: float = 0.015) -> List[Dict[str, Any]]:
    out = []
    for name, g in df.groupby("campaign_name"):
        mean_ctr = g["ctr"].mean(skipna=True)
        out.append({"campaign_name": name, "mean_ctr": float(mean_ctr)})
    low = [x for x in out if (x["mean_ctr"] is not None and x["mean_ctr"] < threshold)]
    # sort by lowest CTR first
    low_sorted = sorted(low, key=lambda x: x["mean_ctr"])
    return low_sorted


def summarize(df: pd.DataFrame, window_days: int = 7) -> Dict[str, Any]:
    summary = {}
    summary["shape"] = df.shape
    summary["missing"] = df.isna().sum().to_dict()
    summary["top_campaigns"] = top_campaigns_by_spend(df, top_n=10)
    weekly = weekly_aggregates(df, window_days=window_days)
    summary["weekly"] = {
        "dates": weekly["date"].dt.strftime("%Y-%m-%d").tolist(),
        "roas": weekly["roas"].fillna(0).tolist(),
        "ctr": weekly["ctr"].fillna(0).tolist(),
        "spend": weekly["spend"].fillna(0).tolist(),
        "roas_slope": simple_trend_slope(weekly["roas"].fillna(0).values),
        "ctr_slope": simple_trend_slope(weekly["ctr"].fillna(0).values)
    }
    summary["creative_type_dist"] = df["creative_type"].value_counts(dropna=False).to_dict()
    summary["audience_type_dist"] = df["audience_type"].value_counts(dropna=False).to_dict()
    summary["low_ctr_campaigns"] = identify_low_ctr_campaigns(df)
    return summary


# Quick demo when run directly
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", type=str, default="data/sample_ads.csv")
    args = parser.parse_args()
    df = load_data(args.path)
    s = summarize(df)
    import json
    print(json.dumps(s, indent=2, default=str))
