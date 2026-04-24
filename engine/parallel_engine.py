import multiprocessing as mp
from joblib import Parallel, delayed
import numpy as np, pandas as pd
from tqdm import tqdm

def get_optimal_workers() -> int:
    """Capped at 8 to avoid memory contention on large datasets."""
    return min(mp.cpu_count(), 8)

def split_chunks(df: pd.DataFrame, n_workers: int = None) -> list:
    """Splits DataFrame into equal chunks for parallel dispatch."""
    n = n_workers or get_optimal_workers()
    chunk_size = int(np.ceil(len(df) / n))
    return [df.iloc[i : i + chunk_size] for i in range(0, len(df), chunk_size)]

def run_parallel(df: pd.DataFrame, analysis_fn, n_workers: int = None) -> list:
    """
    Dispatches analysis_fn(chunk, idx) across all CPU cores.
    loky backend = separate processes, no GIL, true parallelism.
    Returns list of partial result dicts, one per worker.
    """
    chunks = split_chunks(df, n_workers)
    n      = len(chunks)
    print(f"[engine] {n} workers — ~{len(df)//n:,} rows each")

    results = Parallel(n_jobs=-1, backend="loky", verbose=0)(
        delayed(analysis_fn)(chunk, idx)
        for idx, chunk in enumerate(tqdm(chunks, desc="Workers", ncols=60))
    )
    return results

def run_sequential(df: pd.DataFrame, analysis_fn) -> list:
    """Sequential baseline — same function, single process, for benchmarking."""
    return [analysis_fn(df, 0)]
