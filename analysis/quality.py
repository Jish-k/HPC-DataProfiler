import pandas as pd, numpy as np

def check_quality(df: pd.DataFrame) -> dict:
    """Fully vectorized quality analysis — zero Python loops over rows."""
    total   = len(df)
    numeric = df.select_dtypes(include=np.number)
    return {
        "total_rows":     total,
        "total_cols":     len(df.columns),
        "missing_count":  df.isnull().sum().to_dict(),
        "missing_pct":    (df.isnull().sum() / total * 100).round(2).to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_pct":  round(df.duplicated().mean() * 100, 2),
        "outliers":       detect_outliers_iqr(numeric),
        "type_map":       df.dtypes.astype(str).to_dict(),
        "quality_score":  compute_quality_score(df),
    }

def detect_outliers_iqr(numeric_df: pd.DataFrame) -> dict:
    """IQR method — vectorized across all numeric columns simultaneously."""
    if numeric_df.empty: return {}
    Q1  = numeric_df.quantile(0.25)
    Q3  = numeric_df.quantile(0.75)
    IQR = Q3 - Q1
    mask = (numeric_df < Q1 - 1.5*IQR) | (numeric_df > Q3 + 1.5*IQR)
    return mask.sum().to_dict()

def compute_quality_score(df: pd.DataFrame) -> float:
    """60% completeness + 40% uniqueness — composite 0-100 score."""
    completeness = 1.0 - df.isnull().mean().mean()
    uniqueness   = 1.0 - df.duplicated().mean()
    return round((completeness * 0.6 + uniqueness * 0.4) * 100, 2)
