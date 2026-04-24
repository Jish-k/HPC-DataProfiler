import numpy as np, pandas as pd
from scipy.stats import skew, kurtosis
from numba import njit, prange

@njit(parallel=True)
def fast_column_stats(arr: np.ndarray):
    """
    Numba JIT-compiled — prange = OpenMP-style parallelised loop.
    Single pass computes mean, std, min, max with SIMD vectorization.
    """
    n = len(arr)
    total = 0.0
    mn, mx = arr[0], arr[0]
    for i in prange(n):
        total += arr[i]
        if arr[i] < mn: mn = arr[i]
        if arr[i] > mx: mx = arr[i]
    mean = total / n
    var  = 0.0
    for i in prange(n):
        diff = arr[i] - mean
        var += diff * diff
    return mean, (var / n) ** 0.5, mn, mx

def profile_column(series: pd.Series) -> dict:
    clean = series.dropna().to_numpy(dtype=np.float64)
    if len(clean) == 0:
        return {"error": "all null"}

    mean, std, mn, mx = fast_column_stats(clean)
    
    return {
        "count":    int(series.notna().sum()),
        "null_pct": round(series.isna().mean() * 100, 2),
        "mean":     round(mean, 4),  "std":  round(std, 4),
        "min":      round(mn,   4),  "max":  round(mx,  4),
        "p25":      round(np.percentile(clean, 25), 4),
        "p50":      round(np.percentile(clean, 50), 4),
        "p75":      round(np.percentile(clean, 75), 4),
        "skewness": round(float(skew(clean)),     4),
        "kurtosis": round(float(kurtosis(clean)), 4),
        "range":    round(mx - mn, 4),
    }

def profile_all_columns(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include=np.number).columns
    return {col: profile_column(df[col]) for col in numeric}
