# About `evaluation/`

**Metrics & Measurement**

## TL;DR

Compute key performance indicators (KPIs) like average delay, 95th percentile, max delay, and throughput.

## What's Here

```
evaluation/
├── kpi.py              → KPI calculations
├── experiments.py      → Experiment definitions & runners
└── ABOUT.md            → This file
```

## ELI5 Explanation

After each simulation run, we ask: **"How well did the strategy work?"**

Answer by measuring:
- **Average Delay**: How many minutes late are trains on average?
- **P95 Delay**: The worst 5% of trains - how late are they?
- **Max Delay**: The single latestrain - how many minutes?
- **Throughput**: How many trains crossed per minute?
- **On-Time Rate**: What % of trains arrived on-time?

These metrics help us compare strategies fairly.

## KPI Definitions

### kpi.py

#### `compute_stats(env: BottleneckEnv) -> Dict`

**Inputs**: Finished simulation environment

**Outputs**: Dictionary with metrics

```python
stats = {
    'avg_delay': float,        # Mean delay of all trains
    'p95_delay': float,        # 95th percentile
    'p75_delay': float,        # 75th percentile
    'p50_delay': float,        # Median
    'max_delay': float,        # Maximum single delay
    'min_delay': float,        # Minimum (best train)
    'std_dev': float,          # Standard deviation
    'on_time_count': int,      # Trains with delay <= 0
    'on_time_rate': float,     # Percentage on-time
    'completed_trains': int,   # Total finished
    'total_trains': int,       # Scenario trains
    'completion_rate': float,  # Percentage completed
    'total_delay': float,      # Sum of all delays
    'throughput': float        # Trains per minute
}
```

#### `format_stats(stats: Dict) -> str`

Pretty-print statistics:
```
Average Delay: 3.87 minutes
P95 Delay:    11.00 minutes
Max Delay:    11.00 minutes
...
```

#### `compare_stats(stats1: Dict, stats2: Dict, label1: str, label2: str)`

Compare two runs:
```
FCFS vs EDD:
  Avg Delay:    4.60 → 3.87  (-15.9%) ✓
  P95 Delay:   14.00 → 11.00 (-21.4%) ✓
  Max Delay:   17.00 → 11.00 (-35.3%) ✓
```

### experiments.py

#### `run_experiment(scenario_name: str, dispatcher_name: str)`

Run single strategy on scenario:
```python
result = run_experiment("A", "edd")
# Returns: {scenario, dispatcher, stats, duration}
```

#### `run_all_scenarios(dispatcher_names: List[str])`

Compare multiple strategies on all scenarios:
```python
results = run_all_scenarios(["fcfs", "edd", "mip"])
# Returns: List of result dicts
```

#### `print_comparison_table(results: List)`

Beautiful formatted output:
```
Scenario  Strategy  Avg Delay  P95  Max  Completed
─────────────────────────────────────────────────
A         FCFS        4.60     14   17   15/15
A         EDD         3.87     11   11   15/15
A         MIP         3.87     11   11   15/15
B         FCFS        3.93      9   13   15/15
B         EDD         2.53      5    6   15/15
...
```

## Metrics Explained

### Average Delay
**Formula**: `mean([train.delay for train in completed])`

- Primary metric
- Lower is better
- Sensitive to outliers (high-delay trains)

### P95 Delay (95th Percentile)
**Formula**: `percentile(delays, 95)`

- How bad is "most trains" (excluding worst 5%)?
- Business KPI: "99% SLA" → P95 should be < X
- More stable than max_delay

### Max Delay
**Formula**: `max(delays)`

- Worst-case scenario
- Important for deadlines
- Outlier-sensitive

### On-Time Rate
**Formula**: `count(delay <= 0) / total * 100%`

- % of trains that arrived on-time or early
- Binary metric (on-time or not)
- Useful for SLA compliance

### Throughput
**Formula**: `completed_trains / total_duration (minutes)`

- How many trains per minute?
- Often similar across strategies (capacity limited)
- More variance with complex scenarios

## Comparing Strategies

### Improvement Calculation
```python
improvement = (baseline - new) / baseline * 100
# Positive = improvement, Negative = worse
```

**Example**: FCFS 4.60 → EDD 3.87
```
improvement = (4.60 - 3.87) / 4.60 * 100 = 15.9%
```

### Statistical Significance
With seed control:
- Same scenario + same seed = identical results
- Different seeds = distribution of performance

Robust strategy = consistent performance across seeds.

## Usage in Scripts

### run_scenarios_abcd.py
```python
from engstellensim.evaluation.kpi import compute_stats, format_stats
from engstellensim.evaluation.experiments import run_all_scenarios

# Run all
results = run_all_scenarios(["fcfs", "edd", "mip"])

# Print nicely
for result in results:
    print(f"{result['scenario']} - {result['dispatcher']}")
    print(format_stats(result['stats']))
```

### evaluate_holdout_simple.py
```python
from engstellensim.evaluation.kpi import compare_stats

stats_fcfs = run_fcfs(new_seed=20000)
stats_edd = run_edd(new_seed=20000)

compare_stats(stats_fcfs, stats_edd, "FCFS", "EDD")
```

## Files Map

| File | Key Functions |
|------|---------------|
| `kpi.py` | `compute_stats()`, `format_stats()`, `compare_stats()` |
| `experiments.py` | `run_experiment()`, `run_all_scenarios()`, `print_comparison_table()` |

## Integration

KPIs are used by:
- **Scripts**: `run_greedy.py`, `run_mip.py`, `run_scenarios_abcd.py`
- **RL**: Reward function (maximizes inverse of delay)
- **Tests**: Verify metrics computation

## Output Examples

### Single Run
```
Scenario A - EDD Strategy
─────────────────────────
Average Delay:      3.87 minutes
P95 Delay:         11.00 minutes
Max Delay:         11.00 minutes
Completed Trains:   15/15 (100%)
Total Delay:       58.05 minutes
Throughput:        0.33 trains/min
Duration:          46 seconds
```

### Comparison
```
FCFS vs EDD (Scenario A)
─────────────────────────
Metric           FCFS      EDD    Improvement
Avg Delay        4.60      3.87    +15.9% ✓
P95 Delay       14.00     11.00    +21.4% ✓
Max Delay       17.00     11.00    +35.3% ✓
```

### Full Table (4 Scenarios × 3 Strategies)
```
Scenario  Dispatcher  Avg Delay  P95     Max    Complete  Duration
A         FCFS          4.60    14.00  17.00   15/15      46s
A         EDD           3.87    11.00  11.00   15/15      46s
A         MIP           3.87    11.00  11.00   15/15      50s
B         FCFS          3.93     9.00  13.00   15/15      46s
B         EDD           2.53     5.00   6.00   15/15      46s
B         MIP           2.53     5.00   6.00   15/15      51s
...
```

---

**For math formulas**: See MATHEMATICAL_FOUNDATIONS.md
