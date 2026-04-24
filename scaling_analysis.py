import os, pandas as pd, time
from ingestion.reader       import load_dataset, generate_sample_dataset
from engine.parallel_engine import run_parallel, run_sequential, get_optimal_workers
from benchmark.timer        import benchmark, plot_detailed_scaling
from main import analyze_chunk

def run_scaling_study(n_rows=2_000_000):
    print(f"\n{'='*60}")
    print(f"  AUTOMATED SCALING ANALYSIS (HPC EXPERIMENT)")
    print(f"{'='*60}")
    
    # 1. Prepare Data
    data_path = "datasets/scaling_data.csv"
    if not os.path.exists(data_path):
        print(f"Generating scaling dataset ({n_rows:,} rows)...")
        generate_sample_dataset(n_rows=n_rows, path=data_path)
    
    df = load_dataset(data_path)
    
    # 2. Sequential Baseline
    print("\n[Step 1] Measuring Sequential Baseline (1 Core)...")
    _, t_seq, _ = benchmark(lambda: run_sequential(df, analyze_chunk), label="Sequential")
    
    results = {1: t_seq}
    
    # 3. Parallel Scaling
    max_cores = get_optimal_workers()
    core_counts = [2, 4]
    if max_cores > 4: core_counts.append(max_cores)
    
    for n in core_counts:
        print(f"\n[Step 2] Measuring Parallel Scaling ({n} Cores)...")
        _, t_par, _ = benchmark(lambda: run_parallel(df, analyze_chunk, n), label=f"{n} Cores")
        results[n] = t_par
    
    # 4. Generate Professional Analysis Chart
    print("\n[Step 3] Generating Scaling Analysis Visualization...")
    chart_path = plot_detailed_scaling(results, save_path="report/scaling_analysis.png")
    
    print(f"\n{'='*60}")
    print(f"  ANALYSIS COMPLETE")
    print(f"{'='*60}")
    print(f"  - Results saved to: report/scaling_analysis.png")
    print(f"  - Theoretical Max Speedup: {max_cores:.1f}x")
    print(f"  - Actual Max Speedup: {t_seq/results[max_cores]:.2f}x")
    print(f"{'='*60}\n")
    
    # Auto-open the result
    try:
        import webbrowser
        abs_path = "file://" + os.path.abspath(chart_path)
        webbrowser.open(abs_path)
    except:
        pass

if __name__ == "__main__":
    # Using 2 million rows for a balanced scaling demonstration
    run_scaling_study(n_rows=2_000_000)
