import time, tracemalloc, multiprocessing as mp
import matplotlib.pyplot as plt, os

def benchmark(fn, *args, label=""):
    """Times a function and measures peak RAM usage."""
    tracemalloc.start()
    t0     = time.perf_counter()
    result = fn(*args)
    elapsed           = time.perf_counter() - t0
    _, peak_mem_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    peak_mb = peak_mem_bytes / 1e6
    print(f"  [{label:>12}]  Time: {elapsed:6.3f}s  |  Peak RAM: {peak_mb:5.1f} MB")
    return result, elapsed, peak_mb

def speedup_report(seq_time, par_time, n_cores=None):
    n          = n_cores or mp.cpu_count()
    speedup    = seq_time / par_time
    efficiency = (speedup / n) * 100
    print("\n" + "="*50)
    print("  BENCHMARK RESULTS")
    print("="*50)
    print(f"  Sequential time    : {seq_time:.3f}s")
    print(f"  Parallel time      : {par_time:.3f}s")
    print(f"  CPU cores used     : {n}")
    print(f"  Speedup achieved   : {speedup:.2f}x")
    print(f"  Parallel efficiency: {efficiency:.1f}%")
    print(f"  Amdahl max (theory): {n:.1f}x")
    print("="*50 + "\n")

def plot_speedup_chart(times_by_cores: dict, save_path="report/speedup.png"):
    """times_by_cores = {1: t1, 2: t2, 4: t4, 8: t8}"""
    os.makedirs("report", exist_ok=True)
    cores  = sorted(times_by_cores.keys())
    base   = times_by_cores[1]
    
    actual = [base / times_by_cores[c] for c in cores]
    ideal  = [float(c) for c in cores]
    
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(cores, ideal,  "k--", label="Ideal (linear)", linewidth=1.2)
    ax.plot(cores, actual, "o-",  label="Actual speedup",
            linewidth=2, color="#7c6af7", markersize=7)
    ax.fill_between(cores, actual, alpha=0.15, color="#7c6af7")
    
    ax.set_xlabel("CPU cores"); ax.set_ylabel("Speedup (x)")
    ax.set_title("Parallel Speedup vs Amdahl's Law")
    ax.legend(); ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    return save_path

def plot_detailed_scaling(times_by_cores: dict, save_path="report/scaling_analysis.png"):
    """Creates a 2-panel chart: Speedup and Latency with HPC notation."""
    os.makedirs("report", exist_ok=True)
    cores  = sorted(times_by_cores.keys())
    base_t = times_by_cores[1]
    
    speedups = [base_t / times_by_cores[c] for c in cores]
    efficiencies = [(s / n) * 100 for s, n in zip(speedups, cores)]
    times    = [times_by_cores[c] for c in cores]
    ideal    = [float(c) for c in cores]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    plt.style.use('dark_background')
    fig.patch.set_facecolor('#0b0e14')  # Solid deep dark
    for ax in [ax1, ax2]:
        ax.set_facecolor('#161b22')      # Slightly lighter panel
        ax.grid(True, alpha=0.25, color='#30363d', linestyle=':') 

    # 1. Speedup Chart (S = T1 / Tn)
    ax1.plot(cores, ideal, color="white", linestyle="--", label="Ideal Linear Speedup ($S = n$)", alpha=0.4)
    ax1.plot(cores, speedups, "o-", label="Observed Speedup ($S = T_1/T_n$)", 
             linewidth=3, color="#79c0ff", markersize=8) # Brighter Blue
    
    # Annotate Efficiency
    for i, n in enumerate(cores):
        ax1.annotate(f"{efficiencies[i]:.1f}% Eff.", 
                     (n, speedups[i]), textcoords="offset points", 
                     xytext=(0, 12), ha='center', fontsize=10, 
                     color="#56d364", weight='bold') # Brighter Green

    ax1.fill_between(cores, speedups, alpha=0.15, color="#79c0ff")
    ax1.set_title("Parallel Speedup Analysis", color="#79c0ff", pad=20, fontsize=15, weight='bold')
    ax1.set_xlabel("Number of Processing Elements ($n$)", fontsize=11, color="#8b949e")
    ax1.set_ylabel("Speedup Ratio ($S$)", fontsize=11, color="#8b949e")
    ax1.legend(loc="upper left", fontsize=10, frameon=True, facecolor='#0d1117')

    # 2. Latency Chart (Execution Time)
    ax2.plot(cores, times, "o-", label="Measured Latency ($T_n$)", 
             linewidth=3, color="#ffa657", markersize=8) # Brighter Orange
    
    # Add time labels
    for i, n in enumerate(cores):
        ax2.annotate(f"{times[i]:.2f}s", (n, times[i]), 
                     textcoords="offset points", xytext=(0, 12), 
                     ha='center', fontsize=10, color="#ffa657", weight='bold')

    ax2.set_title("Execution Time (Latency) Scaling", color="#ffa657", pad=20, fontsize=15, weight='bold')
    ax2.set_xlabel("Number of Processing Elements ($n$)", fontsize=11, color="#8b949e")
    ax2.set_ylabel("Time in Seconds ($T$)", fontsize=11, color="#8b949e")
    ax2.set_ylim(0, max(times) * 1.4)
    ax2.legend(loc="upper right", fontsize=10, frameon=True, facecolor='#0d1117')
    
    plt.suptitle(f"HPC Performance Evaluation: Amdahl's Law Analysis\n(Scaling from 1 to {max(cores)} cores)", 
                 color="white", fontsize=12, y=0.98)
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.savefig(save_path, dpi=200, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    return save_path
