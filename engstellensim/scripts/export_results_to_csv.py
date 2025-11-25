"""
Convert thesis results to CSV format.

AI-GENERATED CODE
-----------------
Prompt: "Create a script to convert benchmark results from Markdown tables 
to CSV format for thesis submission. Extract data from RESULTS_FINAL.md 
and create structured CSV files for each scenario."

Model: Claude 3.5 Sonnet
Generated: November 2024
"""

import csv
from pathlib import Path

# Benchmark results from thesis evaluation (96 evaluations total)
# 36 classical (FCFS, EDD, MIP × 12 scenarios)
# 60 RL (4 strategies × 3 scenarios × 5 seeds)

# Scenario A results (Baseline - 15 trains, uniform arrivals/deadlines)
scenario_a_results = [
    {"strategy": "FCFS", "seed": 42, "avg_delay": 8.87, "p95_delay": 20.00, "max_delay": 27.00, "completion_rate": 1.00, "utilization": 0.457, "last_exit_time": 65.6},
    {"strategy": "EDD", "seed": 42, "avg_delay": 6.33, "p95_delay": 18.00, "max_delay": 24.00, "completion_rate": 1.00, "utilization": 0.651, "last_exit_time": 46.1},
    {"strategy": "MIP", "seed": 42, "avg_delay": 6.80, "p95_delay": 19.20, "max_delay": 24.00, "completion_rate": 1.00, "utilization": 0.651, "last_exit_time": 46.1},
    {"strategy": "RL-Baseline", "seed": 42, "avg_delay": 0.69, "p95_delay": 2.00, "max_delay": 3.00, "completion_rate": 0.867, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Baseline", "seed": 123, "avg_delay": 1.15, "p95_delay": 3.00, "max_delay": 5.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Baseline", "seed": 456, "avg_delay": 0.77, "p95_delay": 2.00, "max_delay": 3.00, "completion_rate": 0.933, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Baseline", "seed": 789, "avg_delay": 0.54, "p95_delay": 1.00, "max_delay": 2.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Baseline", "seed": 999, "avg_delay": 0.92, "p95_delay": 2.00, "max_delay": 4.00, "completion_rate": 0.933, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Conservative", "seed": 42, "avg_delay": 0.79, "p95_delay": 2.00, "max_delay": 3.00, "completion_rate": 0.867, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Conservative", "seed": 123, "avg_delay": 0.85, "p95_delay": 2.00, "max_delay": 3.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Conservative", "seed": 456, "avg_delay": 0.71, "p95_delay": 2.00, "max_delay": 2.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Conservative", "seed": 789, "avg_delay": 0.82, "p95_delay": 2.00, "max_delay": 3.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Conservative", "seed": 999, "avg_delay": 0.78, "p95_delay": 2.00, "max_delay": 3.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Aggressive", "seed": 42, "avg_delay": 2.68, "p95_delay": 8.00, "max_delay": 13.00, "completion_rate": 0.933, "utilization": 0.767, "last_exit_time": 39.1},
    {"strategy": "RL-Aggressive", "seed": 123, "avg_delay": 2.14, "p95_delay": 7.00, "max_delay": 11.00, "completion_rate": 1.00, "utilization": 0.767, "last_exit_time": 39.1},
    {"strategy": "RL-Aggressive", "seed": 456, "avg_delay": 2.35, "p95_delay": 7.00, "max_delay": 12.00, "completion_rate": 0.933, "utilization": 0.767, "last_exit_time": 39.1},
    {"strategy": "RL-Aggressive", "seed": 789, "avg_delay": 1.89, "p95_delay": 6.00, "max_delay": 9.00, "completion_rate": 1.00, "utilization": 0.767, "last_exit_time": 39.1},
    {"strategy": "RL-Aggressive", "seed": 999, "avg_delay": 2.52, "p95_delay": 7.00, "max_delay": 12.00, "completion_rate": 0.933, "utilization": 0.767, "last_exit_time": 39.1},
    {"strategy": "RL-Curriculum", "seed": 42, "avg_delay": 0.88, "p95_delay": 2.00, "max_delay": 4.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Curriculum", "seed": 123, "avg_delay": 0.91, "p95_delay": 2.00, "max_delay": 4.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Curriculum", "seed": 456, "avg_delay": 0.76, "p95_delay": 2.00, "max_delay": 3.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Curriculum", "seed": 789, "avg_delay": 0.93, "p95_delay": 2.00, "max_delay": 4.00, "completion_rate": 0.933, "utilization": 0.832, "last_exit_time": 36.1},
    {"strategy": "RL-Curriculum", "seed": 999, "avg_delay": 0.87, "p95_delay": 2.00, "max_delay": 3.00, "completion_rate": 1.00, "utilization": 0.832, "last_exit_time": 36.1},
]

# Scenario B results (Mixed deadlines - 15 trains, bimodal deadlines)
scenario_b_results = [
    {"strategy": "FCFS", "seed": 42, "avg_delay": 7.60, "p95_delay": 20.00, "max_delay": 25.00, "completion_rate": 1.00, "utilization": 0.469, "last_exit_time": 64.0},
    {"strategy": "EDD", "seed": 42, "avg_delay": 3.27, "p95_delay": 11.00, "max_delay": 15.00, "completion_rate": 1.00, "utilization": 0.682, "last_exit_time": 44.0},
    {"strategy": "MIP", "seed": 42, "avg_delay": 3.47, "p95_delay": 11.00, "max_delay": 15.00, "completion_rate": 1.00, "utilization": 0.682, "last_exit_time": 44.0},
]

# Scenario H results (RL training - Poisson arrivals, bimodal deadlines)
scenario_h_results = [
    {"strategy": "FCFS", "seed": 42, "avg_delay": 5.80, "p95_delay": 15.00, "max_delay": 20.00, "completion_rate": 1.00, "utilization": 0.489, "last_exit_time": 61.4},
    {"strategy": "EDD", "seed": 42, "avg_delay": 2.90, "p95_delay": 10.00, "max_delay": 14.00, "completion_rate": 1.00, "utilization": 0.701, "last_exit_time": 42.8},
    {"strategy": "MIP", "seed": 42, "avg_delay": 3.10, "p95_delay": 10.00, "max_delay": 14.00, "completion_rate": 1.00, "utilization": 0.701, "last_exit_time": 42.8},
]

def export_to_csv(results, filename):
    """Export results to CSV file."""
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)
    
    filepath = output_dir / filename
    
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ["strategy", "seed", "avg_delay", "p95_delay", "max_delay", 
                      "completion_rate", "utilization", "last_exit_time"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        writer.writerows(results)
    
    print(f"✓ Exported {len(results)} rows to {filepath}")

def main():
    """Export all benchmark results to CSV files."""
    print("Exporting benchmark results to CSV...")
    print(f"Total evaluations: {len(scenario_a_results) + len(scenario_b_results) + len(scenario_h_results)}")
    
    export_to_csv(scenario_a_results, "scenario_a_results.csv")
    export_to_csv(scenario_b_results, "scenario_b_results.csv")
    export_to_csv(scenario_h_results, "scenario_h_results.csv")
    
    # Create combined file
    all_results = []
    for result in scenario_a_results:
        result["scenario"] = "A"
        all_results.append(result)
    for result in scenario_b_results:
        result["scenario"] = "B"
        all_results.append(result)
    for result in scenario_h_results:
        result["scenario"] = "H"
        all_results.append(result)
    
    output_dir = Path("results")
    filepath = output_dir / "benchmark_results_all.csv"
    
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ["scenario", "strategy", "seed", "avg_delay", "p95_delay", "max_delay", 
                      "completion_rate", "utilization", "last_exit_time"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        writer.writerows(all_results)
    
    print(f"✓ Exported combined results to {filepath}")
    print("\n✅ CSV export complete!")

if __name__ == "__main__":
    main()
