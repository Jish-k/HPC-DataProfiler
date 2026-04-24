"""
Run: python main.py --file datasets/sample.csv --workers 4
     python main.py --generate-sample
"""
import argparse, pandas as pd, os, webbrowser
from ingestion.reader       import load_dataset, generate_sample_dataset
from engine.parallel_engine import run_parallel, run_sequential, get_optimal_workers
from engine.aggregator      import aggregate_stats, aggregate_quality
from analysis.stats         import profile_all_columns
from analysis.quality       import check_quality
from analysis.correlation   import correlation_analysis
from benchmark.timer        import benchmark, speedup_report
from report.generator       import generate_report

def analyze_chunk(chunk: pd.DataFrame, chunk_idx: int) -> dict:
    """Worker function — runs inside each parallel process."""
    return {
        "stats":   profile_all_columns(chunk),
        "quality": check_quality(chunk),
        "chunk":   chunk,
        "idx":     chunk_idx,
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file",            type=str, default=None)
    parser.add_argument("--workers",         type=int, default=None)
    parser.add_argument("--generate-sample", action="store_true")
    parser.add_argument("--stress-test",     action="store_true")
    args = parser.parse_args()

    if args.stress_test:
        print("\n!!! STRESS TEST MODE !!! Generating 10 million rows (~700MB)...")
        generate_sample_dataset(n_rows=10_000_000, path="datasets/stress_test.csv")
        args.file = "datasets/stress_test.csv"
    elif args.generate_sample or args.file is None:
        generate_sample_dataset(n_rows=500_000)
        args.file = "datasets/sample.csv"

    n = args.workers or get_optimal_workers()
    print(f"\nFile: {args.file} | Workers: {n}\n")

    df = load_dataset(args.file)

    print("Running sequential baseline...")
    _, seq_time, _ = benchmark(
        lambda: run_sequential(df, analyze_chunk), label="Sequential")

    print("Running parallel analysis...")
    par_results, par_time, _ = benchmark(
        lambda: run_parallel(df, analyze_chunk, args.workers), label="Parallel")

    speedup_report(seq_time, par_time, n)

    stats   = aggregate_stats(par_results)
    quality = aggregate_quality(par_results)
    corr    = correlation_analysis(df)

    # For speedup chart, running 1, 2, n to get the curve
    print("Gathering data for speedup chart (cores: 1, 2, n)...")
    times_by_cores = {1: seq_time, n: par_time}
    if n > 2:
        _, t2, _ = benchmark(lambda: run_parallel(df, analyze_chunk, 2), label="2 Cores")
        times_by_cores[2] = t2

    report_path = generate_report(
        profile_data={
            "dataset_name":  args.file,
            "total_rows":    quality["total_rows"],
            "total_cols":    quality["total_cols"],
            "quality_score": quality["quality_score"],
            "missing_pct":   quality["missing_pct"],
            "outliers":      quality["outliers"],
            "stats":         stats,
        },
        bench_data={
            "seq_time": round(seq_time, 3),
            "par_time": round(par_time, 3),
            "speedup":  round(seq_time / par_time, 2),
            "n_cores":  n,
            "times_by_cores": times_by_cores,
        },
        corr_data=corr,
    )
    
    print(f"[DONE] Open {report_path} in your browser.")
    
    # Auto-open in browser
    absolute_path = "file://" + os.path.abspath(report_path)
    webbrowser.open(absolute_path)

if __name__ == "__main__":
    main()
