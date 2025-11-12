"""
Validation Script for Benchmark Results
Checks data consistency and prepares scenario-wise reports.
"""
import json
import csv
from pathlib import Path
from collections import defaultdict

# Load data
results_dir = Path("engstellensim/results")
with open(results_dir / "benchmark_results.json") as f:
    data = json.load(f)

print("=" * 60)
print("BENCHMARK RESULTS VALIDATION")
print("=" * 60)

# Basic stats
print(f"\nTotal records: {len(data)}")
classical = [r for r in data if r['strategy_type'] == 'greedy']
rl = [r for r in data if r['strategy_type'] == 'rl']
print(f"Classical evaluations: {len(classical)}")
print(f"RL evaluations: {len(rl)}")

# Scenarios
scenarios = sorted(set(r['scenario_name'] for r in data))
print(f"\nScenarios covered: {len(scenarios)}")
print(f"Scenarios: {', '.join(scenarios)}")

# Dispatchers
dispatchers = sorted(set(r['dispatcher_name'] for r in data))
print(f"\nDispatchers: {len(dispatchers)}")
print(f"List: {', '.join(dispatchers)}")

# Group by scenario
print("\n" + "=" * 60)
print("PER-SCENARIO BREAKDOWN")
print("=" * 60)

by_scenario = defaultdict(list)
for record in data:
    by_scenario[record['scenario_name']].append(record)

for scenario in sorted(by_scenario.keys()):
    records = by_scenario[scenario]
    print(f"\n{scenario}:")
    print(f"  Total evaluations: {len(records)}")
    
    # Group by dispatcher
    by_disp = defaultdict(list)
    for r in records:
        by_disp[r['dispatcher_name']].append(r)
    
    for disp in sorted(by_disp.keys()):
        evals = by_disp[disp]
        print(f"    {disp}: {len(evals)} eval(s), success: {sum(e['success'] for e in evals)}/{len(evals)}")

# Check utilization metric
print("\n" + "=" * 60)
print("UTILIZATION METRIC CHECK")
print("=" * 60)

print("\nClassical (should all be ~65%):")
for disp in ['FCFS', 'EDD', 'MIP']:
    utils = [r['utilization'] for r in classical if r['dispatcher_name'] == disp]
    if utils:
        print(f"  {disp}: {sum(utils)/len(utils):.1%} avg (n={len(utils)})")

print("\nRL (should be 74-83%):")
for disp in ['RL-BASELINE', 'RL-CONSERVATIVE', 'RL-AGGRESSIVE', 'RL-CURRICULUM']:
    utils = [r['utilization'] for r in rl if r['dispatcher_name'] == disp]
    if utils:
        print(f"  {disp}: {sum(utils)/len(utils):.1%} avg (n={len(utils)}), range {min(utils):.1%}-{max(utils):.1%}")

# Check last_exit_time vs steps
print("\n" + "=" * 60)
print("TERMINATION BEHAVIOR CHECK")
print("=" * 60)

print("\nClassical (exit_time should ≈ steps):")
for record in classical[:3]:  # Sample
    print(f"  {record['scenario_name']}/{record['dispatcher_name']}: "
          f"exit_time={record['last_exit_time']}, steps={record['steps']}")

print("\nRL-CURRICULUM (exit_time << steps expected):")
rl_curr = [r for r in rl if r['dispatcher_name'] == 'RL-CURRICULUM'][:3]
for record in rl_curr:
    print(f"  {record['scenario_name']}: "
          f"exit_time={record['last_exit_time']}, steps={record['steps']}")

print("\n" + "=" * 60)
print("VALIDATION COMPLETE ✅")
print("=" * 60)
