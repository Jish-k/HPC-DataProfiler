# HPC Data Profiling & Quality Analysis Tool: Implementation Steps

This document outlines the complete implementation procedure and the steps required to run, test, and understand the HPC project.

## 1. Prerequisites and Setup

Ensure you have Python 3.11+ installed. The project relies on specific HPC-oriented libraries like NumPy, Pandas, Numba, joblib, and Dask.

### Setting up the Environment
Open your terminal and navigate to this folder (`HPCA_final_project`), then run the following commands:
```bash
# 1. Create a virtual environment
python3 -m venv venv

# 2. Activate the virtual environment
source venv/bin/activate       # Mac/Linux
# venv\Scripts\activate       # Windows

# 3. Install all necessary dependencies
pip install -r requirements.txt
```

## 2. Generating the Sample Dataset

To test the system, we need a large dataset. The project includes a built-in generator that builds a 500,000-row dataset mimicking real-world conditions (including injected nulls and duplicates).

To generate `datasets/sample.csv` and run an automated analysis:
```bash
python main.py --generate-sample
```
*This command will output benchmark timings to your terminal and generate an HTML report in `report/report.html`.*

## 3. Running Benchmarks (Amdahl's Law)

To measure the theoretical vs. actual speedup achieved via multi-processing, you can run the tool incrementally, forcing different worker core limits. Note the times produced.

```bash
python main.py --file datasets/sample.csv --workers 1
python main.py --file datasets/sample.csv --workers 2
python main.py --file datasets/sample.csv --workers 4
python main.py --file datasets/sample.csv --workers 8
```
*By plotting these numbers, you can directly demonstrate Amdahl’s Law and parallel scaling efficiency in your presentation.*

## 4. Running Unit Tests

To ensure the logic is statistically and structurally sound:
```bash
pytest tests/ -v
```

## 5. Implementation Summary

The project consists of several modular components that are stitched together via `main.py`:

1. **Ingestion Layer (`ingestion/reader.py`)** 
   - Detects file formats automatically (.csv, .xlsx, .parquet).
   - If the file is >500MB, it delegates loading to `dask.dataframe` to enforce out-of-core reading (avoiding RAM overflow).
   
2. **Parallel Dispatcher (`engine/parallel_engine.py`)**
   - Splits the `pandas.DataFrame` into equal-sized partitions based on CPU core availability.
   - Pushes each chunk to a separate core using `joblib` (with `loky` backend), avoiding Python's Global Interpreter Lock (GIL).
   
3. **Vectorized Analysis (`analysis/stats.py` & `analysis/quality.py`)**
   - Utilizes `Numba` `@njit(parallel=True)` decorators to compile inner stat calculation loops to native C/LLVM code.
   - This invokes SIMD vectorization (AVX-256), resolving mathematical ops (Standard Deviation, Skewness) significantly faster than conventional looping.
   
4. **Aggregation Engine (`engine/aggregator.py`)**
   - Harvests the split worker results and applies aggregate algorithms to merge chunked percentiles, means, and quality scores.
   
5. **Report Generation (`report/generator.py`)**
   - Feeds the aggregated statistical dict into a `Jinja2` HTML template that provides a beautiful UI and embeds Matplotlib graphical benchmarks.
