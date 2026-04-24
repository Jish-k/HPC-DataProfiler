import pandas as pd, numpy as np, pytest
from analysis.stats         import profile_column
from analysis.quality       import check_quality, detect_outliers_iqr
from engine.parallel_engine import split_chunks

def make_df(n=1000):
    np.random.seed(0)
    df = pd.DataFrame({
        "a": np.random.randn(n),
        "b": np.random.randint(0, 100, n).astype(float),
        "c": np.random.choice(["x","y"], n),
    })
    df.loc[0:49, "a"] = np.nan   # 5% nulls in col a
    return df

def test_profile_column():
    stats = profile_column(make_df()["a"])
    assert "mean" in stats
    assert stats["null_pct"] == pytest.approx(5.0, abs=0.1)

def test_quality_score():
    q = check_quality(make_df())
    assert 0 <= q["quality_score"] <= 100
    assert q["total_rows"] == 1000

def test_outlier_detection():
    df = make_df()
    outliers = detect_outliers_iqr(df.select_dtypes(include=np.number))
    assert isinstance(outliers, dict) and "a" in outliers

def test_chunk_split():
    df = make_df(10000)
    chunks = split_chunks(df, n_workers=4)
    assert len(chunks) == 4
    assert sum(len(c) for c in chunks) == len(df)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
