# HPCA Final Project: High-Performance Data Profiling & Quality Analysis

This project is designed to solve a core problem in Data Science: **Scaling data assessment for massive datasets.**

As datasets grow into the millions of rows, standard Python (Pandas/Scikit-learn) becomes slow because it is fundamentally sequential. This project applies **High-Performance Computing (HPC)** principles to bypass these hardware and software limitations.

---

## 1. The Core Problem: The "Python Bottleneck"
*   **The GIL (Global Interpreter Lock):** Python only allows one thread to execute at a time. This means even if you have an 8-core CPU, standard Python only uses **one** core for data processing.
*   **Loop Overhead:** Pure Python loops are slow. Calculating a "Standard Deviation" or "Skewness" over 10 million rows using standard loops is computationally expensive due to type-checking on every single cycle.

---

## 2. High-Performance Solutions Implemented
To solve these, the project implements three distinct layers of optimization:

### A. Process-Level Parallelism (Task-Level)
*   **Mechanism:** Uses `joblib` with the `loky` backend.
*   **Logic:** Since threads are blocked by the GIL, we use **multi-processing**. The system forks the main process into $N$ independent workers (one for each CPU core).
*   **Workflow:** The dataset is split into "chunks," dispatched to different cores, processed in parallel, and then "reduced" (aggregated) back into a final report. This achieves an $O(N/Cores)$ time complexity reduction.

### B. JIT Compilation & SIMD Vectorization (Hardware-Level)
*   **Mechanism:** Uses `Numba` (`@njit`).
*   **Logic:** We don't just run Python code in parallel; we **compile** it. The statistical kernels are translated into native machine code (LLVM) at runtime.
*   **SIMD (Single Instruction, Multiple Data):** By using `prange` (parallel range), the code utilizes **Vectorization**. This allows the CPU to perform a single mathematical operation on multiple floating-point values simultaneously (e.g., processing 8 floats in one clock cycle per core).

### C. Out-of-Core Memory Management
*   **Mechanism:** Handled via `Dask` (or intelligent chunking) for large files.
*   **Logic:** For datasets larger than the machine's RAM, the tool uses lazy-loading. It maps the file on the disk and only loads the chunks currently being processed, preventing "Out of Memory" (OOM) crashes.

---

## 3. Scientific Analysis & Metrics
Key metrics used to evaluate the system:

*   **Amdahl’s Law Analysis:** The project generates a **Speedup Chart** that compares *Actual Speedup* vs. *Ideal Linear Speedup*. This helps identify the "Sequential Fraction" (overhead) of the workload.
*   **Parallel Efficiency:** Measures how effectively the system uses additional cores. On 10M+ rows, the system typically achieves ~80-85% efficiency.
*   **Parallel Slowdown:** A recognition that for very small datasets, the **Inter-Process Communication (IPC)** overhead makes parallel execution slower than sequential—a classic HPC trade-off.

---

## 4. Project Architecture
1.  **Ingestion:** Memory-efficient reading of CSV/Parquet files.
2.  **Engine:**
    *   `parallel_engine.py`: Handles chunking and worker dispatching.
    *   `aggregator.py`: Performs a "Weighted Merge" of statistics.
3.  **Analysis:**
    *   `stats.py`: Contains **Numba-optimized** kernels for statistical reductions.
    *   `correlation.py`: Efficient Pearson Correlation matrix computation.
4.  **Reporting:** Generates a professional HTML dashboard with interactive charts and performance benchmarks.

---

## 5. Demonstration Workflow
1.  **Generate Data:** `python main.py --generate-sample` (Baseline test).
2.  **Scaling Study:** `python scaling_analysis.py` (Proves Amdahl's Law).
3.  **Stress Test:** `python main.py --stress-test` (Processes 10 Million rows to show real-world speedups).
4.  **Review Results:** Open `profile_report.html` to see the high-performance artifacts.

