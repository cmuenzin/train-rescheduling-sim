"""
Scenario-wise Report Generator

Creates detailed per-scenario comparison tables in CSV format.
Each scenario gets its own table with all dispatchers compared to FCFS baseline.

Automatically runs after benchmark evaluation completes.

NOTE: For RL agents with multiple seeds, this module properly recalculates p95_delay,
max_delay, and avg_delay across all seeds by merging individual train delays,
rather than averaging individual evaluation metrics.
"""
import json
import csv
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Any
import numpy as np


def load_benchmark_results(results_path: Path) -> List[Dict[str, Any]]:
    """Load benchmark results from JSON file."""
    with open(results_path) as f:
        return json.load(f)


def calculate_fcfs_baseline(scenario_records: List[Dict]) -> Dict[str, float]:
    """Extract FCFS metrics as baseline for comparison."""
    fcfs_records = [r for r in scenario_records if r['dispatcher_name'] == 'FCFS']
    
    if not fcfs_records:
        return {'avg_delay': 0.0, 'utilization': 0.0}
    
    # Take first FCFS record (should be only one for classical)
    fcfs = fcfs_records[0]
    return {
        'avg_delay': fcfs['avg_delay'],
        'utilization': fcfs['utilization'],
        'completion_rate': fcfs['completion_rate']
    }


def aggregate_multi_seed_results(records: List[Dict]) -> Dict[str, float]:
    """
    Aggregate results for dispatchers evaluated with multiple seeds (RL).
    
    For statistical correctness: if raw_delays are available, merge them across
    all seeds and recalculate p95/max/avg from the merged distribution.
    Otherwise fall back to averaging individual metrics (less accurate but ok).
    """
    if not records:
        return {}
    
    # Check if single evaluation (classical) or multi-seed (RL)
    if len(records) == 1:
        r = records[0]
        return {
            'avg_delay': r['avg_delay'],
            'max_delay': r['max_delay'],
            'p95_delay': r['p95_delay'],
            'utilization': r['utilization'],
            'completion_rate': r['completion_rate'],
            'success_rate': 1.0 if r['success'] else 0.0,
            'count': 1
        }
    
    # Multi-seed aggregation
    successful = [r for r in records if r['success']]
    
    if not successful:
        return {}
    
    # If raw_delays available: merge and recalculate (statistically correct)
    if 'raw_delays' in successful[0]:
        all_delays = []
        for r in successful:
            if 'raw_delays' in r:
                all_delays.extend(r['raw_delays'])
        
        if all_delays:
            all_delays.sort()
            # Recalculate p95 from merged distribution
            # Correct index: int(len * 0.95) gives the 95th percentile
            p95_idx = int(len(all_delays) * 0.95)
            p95_idx = min(p95_idx, len(all_delays) - 1)  # Ensure valid index
            p95_delay = all_delays[p95_idx]
            
            return {
                'avg_delay': float(np.mean(all_delays)),
                'max_delay': float(np.max(all_delays)),
                'p95_delay': p95_delay,
                'utilization': float(np.mean([r['utilization'] for r in successful])),
                'completion_rate': float(np.mean([r['completion_rate'] for r in successful])),
                'success_rate': len(successful) / len(records),
                'count': len(records),
                'aggregation_method': 'merged_delays'
            }
    
    # Fallback: average individual metrics (less accurate for p95)
    return {
        'avg_delay': float(np.mean([r['avg_delay'] for r in successful])),
        'max_delay': float(np.mean([r['max_delay'] for r in successful])),
        'p95_delay': float(np.mean([r['p95_delay'] for r in successful])),
        'utilization': float(np.mean([r['utilization'] for r in successful])),
        'completion_rate': float(np.mean([r['completion_rate'] for r in successful])),
        'success_rate': len(successful) / len(records),
        'count': len(records),
        'aggregation_method': 'averaged_metrics'
    }


def calculate_delta_vs_fcfs(value: float, fcfs_value: float) -> str:
    """Calculate percentage difference vs FCFS baseline."""
    if fcfs_value == 0:
        return "N/A"
    
    delta = ((value - fcfs_value) / fcfs_value) * 100
    sign = "+" if delta > 0 else ""
    return f"{sign}{delta:.1f}%"


def generate_scenario_report(scenario_name: str, records: List[Dict], output_dir: Path):
    """Generate a CSV report for a single scenario."""
    
    # Group by dispatcher
    by_dispatcher = defaultdict(list)
    for record in records:
        by_dispatcher[record['dispatcher_name']].append(record)
    
    # Get FCFS baseline
    fcfs_baseline = calculate_fcfs_baseline(records)
    
    # Prepare rows
    rows = []
    dispatcher_order = ['FCFS', 'EDD', 'MIP', 'RL-BASELINE', 'RL-CONSERVATIVE', 'RL-AGGRESSIVE', 'RL-CURRICULUM']
    
    for dispatcher in dispatcher_order:
        if dispatcher not in by_dispatcher:
            continue
        
        disp_records = by_dispatcher[dispatcher]
        metrics = aggregate_multi_seed_results(disp_records)
        
        if not metrics:
            continue
        
        # Calculate delta vs FCFS for avg_delay
        delta_delay = calculate_delta_vs_fcfs(metrics['avg_delay'], fcfs_baseline['avg_delay'])
        
        row = {
            'Strategy': dispatcher,
            'AVG-Delay [dt]': f"{metrics['avg_delay']:.2f}",
            'p95-Delay [dt]': f"{metrics['p95_delay']:.2f}",
            'max-Delay [dt]': f"{metrics['max_delay']:.2f}",
            'Utilization [%]': f"{metrics['utilization']*100:.1f}",
            'Completion [%]': f"{metrics['completion_rate']*100:.1f}",
            'Success Rate [%]': f"{metrics['success_rate']*100:.1f}",
            'Delta vs FCFS': delta_delay,
            'n_evaluations': metrics['count']
        }
        rows.append(row)
    
    # Write CSV
    output_file = output_dir / f"{scenario_name}_comparison.csv"
    
    if rows:
        fieldnames = ['Strategy', 'AVG-Delay [dt]', 'p95-Delay [dt]', 'max-Delay [dt]', 
                      'Utilization [%]', 'Completion [%]', 'Success Rate [%]', 
                      'Delta vs FCFS', 'n_evaluations']
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        
        print(f"✅ Created: {output_file.name}")
        return True
    
    return False


def generate_all_scenario_reports(results_path: Path, output_dir: Path):
    """Generate comparison reports for all scenarios."""
    
    # Load data
    print("Loading benchmark results...")
    data = load_benchmark_results(results_path)
    print(f"Loaded {len(data)} evaluation records")
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Output directory: {output_dir}")
    
    # Group by scenario
    by_scenario = defaultdict(list)
    for record in data:
        by_scenario[record['scenario_name']].append(record)
    
    print(f"\nGenerating reports for {len(by_scenario)} scenarios...\n")
    
    # Generate report for each scenario
    created_count = 0
    for scenario_name in sorted(by_scenario.keys()):
        records = by_scenario[scenario_name]
        if generate_scenario_report(scenario_name, records, output_dir):
            created_count += 1
    
    print(f"\n✅ Successfully created {created_count} scenario reports")
    print(f"📁 Location: {output_dir}")
    
    return created_count


def main():
    """Main entry point."""
    # Paths
    results_dir = Path("engstellensim/results")
    results_file = results_dir / "benchmark_results.json"
    reports_dir = results_dir / "scenario_reports"
    
    print("=" * 60)
    print("SCENARIO-WISE REPORT GENERATOR")
    print("=" * 60)
    print()
    
    # Check if results exist
    if not results_file.exists():
        print(f"❌ Error: Results file not found: {results_file}")
        return
    
    # Generate reports
    count = generate_all_scenario_reports(results_file, reports_dir)
    
    print("\n" + "=" * 60)
    print(f"REPORT GENERATION COMPLETE - {count} files created")
    print("=" * 60)


if __name__ == "__main__":
    main()
