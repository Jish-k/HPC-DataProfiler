# HPCA Performance Analysis Graphs

This document contains the two primary visualizations generated for the final project report. These graphs demonstrate the performance improvements achieved through parallelization and vectorization.

## 1. Execution Time Comparison (Primary Result)
This graph directly compares the performance of the sequential baseline against the optimized parallel and vectorized implementation.

![Execution Time Comparison](report/execution_comparison.png)

**Key Finding:**
- **Sequential Time:** 12.562s
- **Parallel Time:** 5.463s
- **Improvement:** Significant reduction in latency, proving the effectiveness of the optimized engine.

---

## 2. Parallel Speedup vs CPU Cores (Amdahl’s Law)
This graph illustrates how the system scales as more processing elements are added. It compares observed speedup against the theoretical "Ideal" linear speedup.

![Amdahl's Law Speedup](report/speedup_scaling_amdahl.png)

**Key Finding:**
- The curve follows **Amdahl's Law**, showing sub-linear scaling due to the serial fraction of the code.
- This visualization explains why doubling cores doesn't strictly halve the execution time, a core concept in High-Performance Computer Architecture (HPCA).

---
*Note: These graphs were generated using `generate_presentation_graphs.py` and are saved in the `report/` directory.*
