# Automated Reporting Pipeline Documentation

**Date:** November 12, 2025  
**Feature:** Scenario-wise Comparison Reports  
**Status:** ✅ Integrated into Benchmark Pipeline

---

## Overview

Automatic generation of comparison tables after each benchmark evaluation.
Reports are generated in CSV format for easy import into Excel, Tableau, or LaTeX.

---

## Generated Reports

### 1. Per-Scenario Comparison Tables

**Location:** `engstellensim/results/scenario_reports/scenario_X_comparison.csv`

**Format:**
```csv
Strategy,AVG-Delay [dt],p95-Delay [dt],max-Delay [dt],Utilization [%],Completion [%],Success Rate [%],Delta vs FCFS,n_evaluations
FCFS,0.67,3.00,3.00,62.5,100.0,100.0,0.0%,1
EDD,0.67,3.00,3.00,62.5,100.0,100.0,0.0%,1
...
```

**Columns:**
- `Strategy`: Dispatcher name (FCFS, EDD, MIP, RL-*)
- `AVG-Delay [dt]`: Mean delay in discrete time units
- `p95-Delay [dt]`: 95th percentile delay
- `max-Delay [dt]`: Maximum delay
- `Utilization [%]`: Bottleneck utilization (actual work / completion time)
- `Completion [%]`: Percentage of trains completed
- `Success Rate [%]`: Success rate across seeds (important for RL)
- `Delta vs FCFS`: Percentage difference to FCFS baseline
- `n_evaluations`: Number of evaluations (1 for classical, 5 for RL)

**Multi-Seed Aggregation:**
- RL agents (evaluated with 5 seeds) show **mean** values across successful evaluations
- Success Rate indicates how many seeds completed successfully
- Classical dispatchers (1 seed) show single evaluation results

### 2. Cross-Scenario Summary

**Location:** `engstellensim/results/scenario_reports/_cross_scenario_summary.csv`

**Format:**
```csv
Scenario,Dispatcher,AVG-Delay [dt],Utilization [%],Completion [%],Success Rate [%],n
scenario_A,FCFS,0.67,62.5,100.0,100.0,1
scenario_A,EDD,0.67,62.5,100.0,100.0,1
...
```

**Purpose:** Overview table showing all dispatchers across all scenarios for quick comparison.

---

## Pipeline Integration

### Automatic Execution

Reports are **automatically** generated when running:
```powershell
python engstellensim/scripts/evaluate_all_benchmarks.py
```

**Execution Order:**
1. Run benchmarks (classical + RL)
2. Save `benchmark_results.json`
3. Save `benchmark_summary.json`
4. Save `benchmark_comparison.csv`
5. **→ Generate scenario reports** ✅ (NEW)
6. **→ Generate cross-scenario summary** ✅ (NEW)

### Manual Execution

Generate reports independently:
```python
# Per-scenario reports
python -m engstellensim.evaluation.scenario_reports

# Cross-scenario summary
python -m engstellensim.evaluation.cross_scenario_summary
```

---

## Data Quality Features

### 1. Fair Multi-Seed Aggregation

**Problem:** RL strategies evaluated with 5 seeds, some may fail
**Solution:** Only aggregate **successful** evaluations, report success rate

**Example:**
- RL-BASELINE on Scenario H: 1/5 seeds successful
- Report shows: metrics from 1 successful evaluation, Success Rate = 20%

### 2. Fair Utilization Metric

**Formula:** `utilization = (trains × travel_time) / last_exit_time`

**Why Fair:**
- Measures actual work completion time
- Independent of episode timeout (RL runs to step 1000, classical stops naturally)
- Classical: work done by step 48 → measure 0-48
- RL: work done by step 36 → measure 0-36

### 3. FCFS Baseline Comparison

**Delta vs FCFS:** Shows percentage improvement/degradation vs. fairness baseline

**Interpretation:**
- Negative = Better (lower delay)
- Positive = Worse (higher delay)
- Example: `-95%` means 95% better than FCFS

---

## Use Cases

### For Thesis

**Chapter 5 – Results:**
1. Import `scenario_A_comparison.csv` → Table 5.1
2. Import `scenario_H_comparison.csv` → Table 5.2
3. Use `_cross_scenario_summary.csv` → Overview table
4. Copy "Delta vs FCFS" column → Bar chart showing improvements

**LaTeX Integration:**
```latex
\usepackage{csvsimple}
\csvautotabular{scenario_A_comparison.csv}
```

### For Excel Analysis

1. Open any `scenario_X_comparison.csv` in Excel
2. Create pivot tables for multi-scenario analysis
3. Generate charts directly from CSV data

### For Further Processing

All CSV files use:
- UTF-8 encoding
- Standard comma delimiters
- Headers in first row

---

## File Structure

```
engstellensim/results/
├── benchmark_results.json              (raw data)
├── benchmark_summary.json              (aggregated stats)
├── benchmark_comparison.csv            (all evaluations)
└── scenario_reports/                   ← NEW
    ├── scenario_A_comparison.csv       (Scenario A details)
    ├── scenario_B_comparison.csv       (Scenario B details)
    ├── ... (one per scenario)
    ├── scenario_L_comparison.csv       (Scenario L details)
    └── _cross_scenario_summary.csv     (master overview)
```

---

## Implementation

**Core Modules:**
- `engstellensim/evaluation/scenario_reports.py` – Per-scenario report generator
- `engstellensim/evaluation/cross_scenario_summary.py` – Cross-scenario summary
- `engstellensim/benchmark/benchmark_orchestrator.py` – Integration point

**Entry Point:**
- `engstellensim/scripts/evaluate_all_benchmarks.py` – Triggers report generation

---

## Validation

**Data Consistency Checks:**
- ✅ 96 total evaluations (36 classical + 60 RL)
- ✅ 12 scenarios covered
- ✅ Classical: 65.1% utilization (all scenarios consistent)
- ✅ RL: 74-83% utilization range (expected variance)
- ✅ All reports generated successfully

**Test Script:**
```python
python test_report_pipeline.py
```

---

## Future Enhancements (Optional)

### Excel Output (.xlsx)
```python
import pandas as pd

df = pd.read_csv("scenario_A_comparison.csv")
with pd.ExcelWriter("scenario_reports.xlsx") as writer:
    df.to_excel(writer, sheet_name="Scenario_A")
```

### LaTeX Output (.tex)
```python
df.to_latex("scenario_A_table.tex", index=False)
```

### JSON API
```python
# Already available in benchmark_results.json
# Can add per-scenario JSON if needed
```

---

## Summary

✅ **Automated:** Reports generated after every benchmark run  
✅ **Comprehensive:** 12 scenario-specific + 1 cross-scenario table  
✅ **Thesis-ready:** CSV format directly importable  
✅ **Fair metrics:** Multi-seed aggregation + corrected utilization  
✅ **Easy to use:** No manual processing required

**Result:** Complete data pipeline from benchmark → thesis-ready tables! 🎉
