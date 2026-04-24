# HPCA Final Project: High-Performance Data Profiling & Quality Analysis

## 1. Introduction
This project, developed for the **High-Performance Computer Architecture (HPCA)** course, represents a state-of-the-art solution for **High-Performance Data Assessment**. Its primary objective is to scale data profiling—calculating statistical distributions, quality metrics, and feature relationships—to massive datasets (10M+ rows) that would typically cause standard Python libraries like Pandas or Scikit-learn to crawl or crash.

By bridging the gap between **Big Data** and **Low-Level Architecture**, this system demonstrates how hardware-aware programming can unlock performance that is order-of-magnitude faster than conventional sequential code.

---

## 2. The Problem: The "Python Bottleneck"
In traditional data science workflows, Python's ease of use comes at a significant cost:
- **Global Interpreter Lock (GIL)**: Prevents multi-threaded Python code from using more than one CPU core for computational tasks.
- **Dynamic Typing Overhead**: Every single addition or comparison in a loop involving millions of rows requires type-checking, which is a massive waste of CPU cycles.
- **Sequential Execution**: Standard DataFrames process one row or one column at a time, leaving thousands of floating-point units in modern CPUs idle.

---

## 3. Techniques Used
To overcome these limitations, the project implements a multi-layered optimization strategy:

### A. Process-Level Parallelism (Task-Level)
- **Mechanism**: Utilizes `joblib` with the `loky` backend.
- **Implementation**: The system bypasses the GIL by forking the main process into multiple independent workers—one for each physical/logical core on the machine.
- **Workload Partitioning**: The dataset is split into optimized "chunks," which are dispatched to separate CPU cores. The results are then aggregated in a "Reduce" phase, effectively implementing a localized Map-Reduce architecture.

### B. JIT Compilation & SIMD Vectorization (Hardware-Level)
- **Mechanism**: Powered by `Numba` (`@njit`).
- **Implementation**: Statistical kernels (Mean, Variance, Min, Max) are written in Python but **compiled into native machine code (LLVM)** at runtime.
- **Vectorization**: By using `@njit(parallel=True)` and `prange` (parallel range), the code enables **Single Instruction, Multiple Data (SIMD)**. This allows the CPU to process multiple floating-point values (e.g., 4 or 8) in a single instruction per core, maximizing throughput.

### C. Out-of-Core Memory Management
- **Mechanism**: Intelligent chunking and optional `Dask` integration.
- **Implementation**: For "Stress Test" scenarios (10M rows), the system prevents "Out of Memory" (OOM) crashes by streaming data from the disk. It only maps necessary segments into RAM, allowing profiling of datasets that are significantly larger than the system's memory capacity.

### D. Scientific Benchmarking
- **Amdahl’s Law Analysis**: Calculates the theoretical vs. actual speedup to identify the serial fraction of the code.
- **Parallel Efficiency**: Measures the return on investment for each added CPU core.

---

## 4. Project Architecture
The system is built with a modular, scalable directory structure:
- **`ingestion/`**: Handles memory-efficient data loading (CSV/Parquet).
- **`engine/`**: The "Heart" of the system.
    - `parallel_engine.py`: Manages the worker orchestration and chunking.
    - `aggregator.py`: Performs weighted merging of partial statistics from different workers.
- **`analysis/`**:
    - `stats.py`: High-performance Numba kernels for math.
    - `quality.py`: Scans for missing values, unique counts, and outliers.
    - `correlation.py`: Computes the Pearson Correlation matrix across features.
- **`report/`**: A visualization layer that generates an interactive HTML dashboard.

---

## 5. How the Project is Processed & Executed
The project follows a rigorous execution pipeline to prove its performance:

### Step 1: Environment Preparation
Users install dependencies and activate a virtual environment to ensure the Numba JIT compiler has access to the correct LLVM versions.
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Baseline Benchmark
Running `python main.py --generate-sample` creates a 500,000-row dataset and runs both sequential and parallel engines. This serves as the baseline to prove that parallelism is working.

### Step 3: Scaling Study
Running `python scaling_analysis.py` executes the profiler across a range of core counts (1, 2, 4, 8, etc.) to generate the **Speedup Curve**. This data is plotted to visualize Amdahl's Law in action.

### Step 4: Stress Testing (The "Proof")
Running `python main.py --stress-test` initiates a 10 Million row analysis (~700MB+ in memory). At this scale, the performance gap between sequential and parallel becomes massive, showcasing the "Real" utility of the HPC engine.

---

## 6. Detailed Project Functionality
Exactly what happens inside the engine?
1. **Data Ingestion**: The file is read, and numeric columns are isolated.
2. **Chunking**: The rows are divided. For a 4-core system, a 10M row file is split into four 2.5M row blocks.
3. **Parallel Compute**:
    - Worker 1 processes Block 1 using compiled JIT kernels.
    - Worker 2 processes Block 2 simultaneously... and so on.
4. **Weighted Aggregation**: You cannot just "average the averages" of chunks. The system uses weighted means and pooled variances to ensure the final statistics are mathematically perfect as if the whole file was processed at once.
5. **Quality Check**: Simultaneously, the system identifies outliers using the Interquartile Range (IQR) method and flags missing values.
6. **Correlation Matrix**: A global correlation analysis is performed to find hidden patterns in the data.

---

## 7. Results & Achievement
### Key Metrics Achieved:
Based on testing on MacBook M4 architecture:
- **Baseline (500k rows)**: Small speedup due to the "Parallel Slowdown" phenomenon (overhead of spawning processes).
- **Massive Scale (10M rows)**: Sequential execution takes ~12-15 seconds, while Parallel execution takes ~4-5 seconds, achieving a **3x - 5x Speedup** on a standard machine.
- **Scalability**: The system demonstrates near-linear scaling up to 6 cores, after which the "Sequential Fraction" (IO and aggregation) becomes the dominant factor.

### The "Amdahl Analysis":
The project successfully generates a **Speedup Chart** that highlights:
- **The Ideal Line**: Where 1 core = 1x, 8 cores = 8x.
- **The Actual Curve**: Shows the real-world performance.
- **Parallel Slowdown**: Proves that for very small data, sequential is better (an important HPC lesson regarding IPC overhead).

---

## 8. Conclusion
This High-Performance Data Profiler demonstrates that by applying **HPC Principles**—specifically multi-processing, JIT compilation, and vectorization—we can transform a standard laptop into a data-processing powerhouse. 

The project proves that modern data science is not just about algorithms, but about understanding the underlying **Computer Architecture** to process data at the speed of hardware.

**Future Scope**:
- Porting kernels to **NVIDIA GPU (CUDA)**.
- Implementing **Distributed Profiling** across a cluster using MPI.
- Real-time **Streaming Profiling** for live IoT sensors.
