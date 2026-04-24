import pandas as pd, numpy as np, os
from pathlib import Path

SUPPORTED = {".csv", ".json", ".parquet", ".xlsx", ".xls", ".feather"}

def load_dataset(path: str) -> pd.DataFrame:
    path = Path(path)
    ext  = path.suffix.lower()
    if ext not in SUPPORTED:
        raise ValueError(f"Unsupported format: {ext}")

    size_mb = path.stat().st_size / 1e6
    if size_mb > 500:
        return _load_dask(path, ext)

    readers = {
        ".csv":     lambda: pd.read_csv(path, low_memory=False),
        ".json":    lambda: pd.read_json(path, lines=True),
        ".parquet": lambda: pd.read_parquet(path),
        ".xlsx":    lambda: pd.read_excel(path, engine="openpyxl"),
        ".xls":     lambda: pd.read_excel(path),
        ".feather": lambda: pd.read_feather(path),
    }

    df = readers[ext]()
    print(f"[reader] {len(df):,} rows x {len(df.columns)} cols ({size_mb:.1f} MB)")
    return df

def _load_dask(path, ext):
    import dask.dataframe as dd
    print("[reader] Large file — using Dask out-of-core loader")
    if ext == ".csv":
        return dd.read_csv(path).compute()
    return dd.read_parquet(path).compute()

def generate_sample_dataset(n_rows=500_000, path="datasets/sample.csv"):
    np.random.seed(42)
    os.makedirs("datasets", exist_ok=True)
    df = pd.DataFrame({
        "age":      np.random.randint(18, 90, n_rows),
        "salary":   np.random.normal(55000, 15000, n_rows),
        "score":    np.random.beta(2, 5, n_rows) * 100,
        "category": np.random.choice(["A","B","C","D"], n_rows),
        "region":   np.random.choice(["North","South","East","West"], n_rows),
        "rating":   np.random.randint(1, 6, n_rows).astype(float),
        "revenue":  np.random.exponential(1000, n_rows),
    })

    for col in ["salary", "score", "rating"]:   # inject 5% nulls
        df.loc[np.random.random(n_rows) < 0.05, col] = np.nan

    dup_idx = np.random.choice(n_rows, int(n_rows*0.02), replace=False)
    df = pd.concat([df, df.iloc[dup_idx]], ignore_index=True)
    df.to_csv(path, index=False)
    print(f"[generator] {len(df):,} rows → {path}")
    return df
