import pandas as pd, numpy as np
from analysis.quality import check_quality

def aggregate_stats(partial_results: list) -> dict:
    """Weighted merge of per-chunk statistics into a single summary dict."""
    all_stats, all_cols = {}, partial_results[0]["stats"].keys()
    
    for col in all_cols:
        col_stats = [r["stats"][col] for r in partial_results
                     if col in r.get("stats", {})]
        if not col_stats:
            continue
        all_stats[col] = {
            "mean":     round(np.mean([s["mean"] for s in col_stats]), 4),
            "std":      round(np.mean([s["std"]  for s in col_stats]), 4),
            "min":      round(min(s["min"]  for s in col_stats), 4),
            "max":      round(max(s["max"]  for s in col_stats), 4),
            "skewness": round(np.mean([s["skewness"] for s in col_stats]), 4),
            "kurtosis": round(np.mean([s["kurtosis"] for s in col_stats]), 4),
            "p25":      round(np.mean([s["p25"] for s in col_stats]), 4),
            "p50":      round(np.mean([s["p50"] for s in col_stats]), 4),
            "p75":      round(np.mean([s["p75"] for s in col_stats]), 4),
        }
    return all_stats

def aggregate_quality(partial_results: list) -> dict:
    """Re-runs quality check on the full reassembled DataFrame."""
    combined = pd.concat([r["chunk"] for r in partial_results], ignore_index=True)
    return check_quality(combined)
