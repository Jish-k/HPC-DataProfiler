import pandas as pd, numpy as np
import matplotlib.pyplot as plt, seaborn as sns, os

def correlation_analysis(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include=np.number)
    if numeric.shape[1] < 2:
        return {"error": "Need at least 2 numeric columns"}
    
    pearson  = numeric.corr(method="pearson")
    spearman = numeric.corr(method="spearman")
    
    return {"pearson": pearson, "spearman": spearman,
            "top_pairs": get_top_correlated_pairs(pearson)}

def get_top_correlated_pairs(corr_matrix, top_n=5):
    pairs = (corr_matrix
        .where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        .stack().reset_index())
    pairs.columns = ["col_a", "col_b", "correlation"]
    pairs["abs_corr"] = pairs["correlation"].abs()
    return pairs.nlargest(top_n, "abs_corr").to_dict("records")

def plot_heatmap(corr_matrix, save_path="report/heatmap.png"):
    os.makedirs("report", exist_ok=True)
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="coolwarm",
                center=0, square=True, linewidths=0.5, ax=ax)
    ax.set_title("Pearson Correlation Heatmap", fontsize=12, pad=10)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    return save_path
