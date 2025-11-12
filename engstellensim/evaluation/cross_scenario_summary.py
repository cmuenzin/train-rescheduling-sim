"""
Cross-Scenario Summary Report Generator

Creates a master summary table showing all dispatchers across all scenarios.
Complements the per-scenario detailed reports.
"""
import json
import csv
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Any


def aggregate_dispatcher_results(records: List[Dict]) -> Dict[str, float]:
    """Aggregate results for a dispatcher (handles multi-seed RL)."""
    if not records:
        return {}
    
    # Filter successful evaluations
    successful = [r for r in records if r['success']]
    
    if not successful:
        return {'count': len(records), 'success_rate': 0.0}
    
    return {
        'avg_delay': sum(r['avg_delay'] for r in successful) / len(successful),
        'utilization': sum(r['utilization'] for r in successful) / len(successful),
        'completion_rate': sum(r['completion_rate'] for r in successful) / len(successful),
        'success_rate': len(successful) / len(records),
        'count': len(records)
    }


def generate_cross_scenario_summary(results_path: Path, output_path: Path):
    """Generate master summary: All dispatchers × all scenarios."""
    
    # Load data
    with open(results_path) as f:
        data = json.load(f)
    
    # Group by scenario and dispatcher
    by_scenario_dispatcher = defaultdict(lambda: defaultdict(list))
    for record in data:
        scenario = record['scenario_name']
        dispatcher = record['dispatcher_name']
        by_scenario_dispatcher[scenario][dispatcher].append(record)
    
    # Prepare rows
    rows = []
    dispatcher_order = ['FCFS', 'EDD', 'MIP', 'RL-BASELINE', 'RL-CONSERVATIVE', 'RL-AGGRESSIVE', 'RL-CURRICULUM']
    
    for scenario in sorted(by_scenario_dispatcher.keys()):
        dispatchers = by_scenario_dispatcher[scenario]
        
        for dispatcher in dispatcher_order:
            if dispatcher not in dispatchers:
                continue
            
            records = dispatchers[dispatcher]
            metrics = aggregate_dispatcher_results(records)
            
            if not metrics:
                continue
            
            row = {
                'Scenario': scenario,
                'Dispatcher': dispatcher,
                'AVG-Delay [dt]': f"{metrics['avg_delay']:.2f}" if 'avg_delay' in metrics else "N/A",
                'Utilization [%]': f"{metrics['utilization']*100:.1f}" if 'utilization' in metrics else "N/A",
                'Completion [%]': f"{metrics['completion_rate']*100:.1f}" if 'completion_rate' in metrics else "N/A",
                'Success Rate [%]': f"{metrics['success_rate']*100:.1f}",
                'n': metrics['count']
            }
            rows.append(row)
    
    # Write CSV
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    fieldnames = ['Scenario', 'Dispatcher', 'AVG-Delay [dt]', 'Utilization [%]', 
                  'Completion [%]', 'Success Rate [%]', 'n']
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"✅ Cross-scenario summary: {output_path.name}")
    return len(rows)


def main():
    """Generate cross-scenario summary."""
    results_dir = Path("engstellensim/results")
    results_file = results_dir / "benchmark_results.json"
    output_file = results_dir / "scenario_reports" / "_cross_scenario_summary.csv"
    
    print("Generating cross-scenario summary...")
    count = generate_cross_scenario_summary(results_file, output_file)
    print(f"✅ Generated summary with {count} rows")


if __name__ == "__main__":
    main()
